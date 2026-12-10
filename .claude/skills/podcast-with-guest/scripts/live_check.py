#!/usr/bin/env python3
"""Checks an episode's YouTube and Spotify copy before it is sent, and the episode and its Shorts once they are live.

usage:
  live_check.py lint  <copy.md> [episode length in seconds]
        Anywhere, no network. Run it before the copy package goes to David.
  live_check.py live  <video id> [copy.md] [thumbnail.jpg]
        In the Higgsfield sandbox (the cloud session cannot reach YouTube). Reads the public page: the title, the
        description, the chapter list as the PLAYER shows it, and the thumbnail. With the copy file it also says where
        the live text differs from what was delivered; with the thumbnail file, whether YouTube shows that picture.
  live_check.py short <short id> [episode id] [cover.jpg]
        In the sandbox. The Short's title, whether its description carries the link to the episode, and whether it has
        a cover of its own (sardefault.jpg; saved as <short id>_cover_live.jpg: look at it through image_paths).
  live_check.py spotify [copy.md] [thumbnail.jpg]
        In the sandbox. The newest episode on the show's public Spotify page: its title, release time, length and the
        video thumbnail. It reads only what the page shows to anyone; it does not log in and uses no key.

The copy file is the episode's lo8f-ep<NN>-copy.md: under "## YouTube" one fenced block after a line with "Title", one
after "Description" and one after "Tags"; under "## Spotify" one fenced block.

Lines that begin with PROBLEM need a fix (lint) or a word to David (live); NOTE lines are for reading. Exit code 1 when
there is a PROBLEM. What no public page shows, and so is never checked here: the tags, the end screen, the pinned
comment, a Short's "Related video", and on Spotify the description and the square episode art.

Why it exists: on episode 69 (Dec 8 2026) two chapter titles began with "$" and the player's chapter list showed them
without it ("160,000 in Old Receivables ..."). The description itself was right, so only a look at the live page found it.
"""
import difflib
import json
import re
import sys
import urllib.error
import urllib.request

SPOTIFY_SHOW = '7FDLtIIMu8IdIlA7lkpPda'  # the show's public id, the one the website links to
UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36'
PROBLEMS = []


def problem(text):
    PROBLEMS.append(text)
    print('PROBLEM  ' + text)


def note(text):
    print('NOTE     ' + text)


def ok(text):
    print('ok       ' + text)


# ---------- the copy file ----------

def section(md, name):
    m = re.search(r'(?im)^##\s+' + re.escape(name) + r'\b.*$', md)
    if not m:
        return ''
    rest = md[m.end():]
    n = re.search(r'(?m)^##\s', rest)
    return rest[:n.start()] if n else rest


def fenced_after(text, label):
    """The first fenced block that follows a line (outside any fence) containing the label."""
    lines = text.splitlines()
    inside = False
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.strip().startswith('```'):
            inside = not inside
        elif not inside and re.search(label, line, re.I):
            for j in range(i + 1, min(i + 6, len(lines))):
                if lines[j].strip().startswith('```'):
                    body = []
                    for k in range(j + 1, len(lines)):
                        if lines[k].strip().startswith('```'):
                            return '\n'.join(body)
                        body.append(lines[k])
                    return '\n'.join(body)
        i += 1
    return None


def read_copy(path):
    md = open(path, encoding='utf-8').read()
    yt = section(md, 'YouTube')
    sp = section(md, 'Spotify')
    title = fenced_after(yt, r'\btitle\b')
    desc = fenced_after(yt, r'\bdescription\b')
    tags = fenced_after(yt, r'\btags\b')
    if tags is None:
        m = re.search(r'(?im)^\s*tags:\s*(\S.*)$', yt)
        tags = m.group(1) if m else None
    spotify = fenced_after(sp, r'\bdescription\b') if sp else None
    return {'md': md, 'title': title, 'description': desc, 'tags': tags, 'spotify': spotify}


# ---------- chapters ----------

CHAPTER = re.compile(r'^\s*((?:(\d{1,2}):)?(\d{1,2}):(\d{2}))\s+(\S.*?)\s*$')


def chapters_of(text):
    out = []
    for line in (text or '').splitlines():
        m = CHAPTER.match(line)
        if m:
            stamp, h, mi, s, title = m.groups()
            out.append((int(h or 0) * 3600 + int(mi) * 60 + int(s), title, stamp))
    return out


def clock(seconds):
    h, rest = divmod(int(seconds), 3600)
    return ('%d:%02d:%02d' % (h, rest // 60, rest % 60)) if h else ('%02d:%02d' % (rest // 60, rest % 60))


def lint_chapters(chapters, length=None):
    if not chapters:
        note('no chapter lines found in the description')
        return
    before = len(PROBLEMS)
    if chapters[0][0] != 0:
        problem('the first chapter is %s, not 00:00: YouTube shows no chapters at all' % chapters[0][2])
    if len(chapters) < 3:
        problem('only %d chapter lines: YouTube needs at least three' % len(chapters))
    for (t0, _, s0), (t1, _, s1) in zip(chapters, chapters[1:]):
        if t1 <= t0:
            problem('chapter %s comes after %s but is not later: the list must go upward' % (s1, s0))
        elif t1 - t0 < 10:
            problem('the chapter at %s is %d seconds long: under 10 seconds YouTube shows no chapters at all' % (s0, t1 - t0))
    if length:
        last = chapters[-1]
        if last[0] > length - 10:
            problem('the last chapter starts at %s, less than 10 seconds before the end (%s)' % (last[2], clock(length)))
    for t, title, stamp in chapters:
        if not re.match(r'[A-Za-z0-9]', title):
            problem('chapter %s "%s" begins with "%s": the player\'s chapter list drops a leading symbol '
                    '(episode 69 showed "$160,000 in ..." as "160,000 in ..."). Begin with a word or a digit' % (stamp, title, title[0]))
        want = clock(t)
        if stamp != want:
            note('chapter time "%s" is written differently from the rest of the list (expected "%s")' % (stamp, want))
    if len(PROBLEMS) == before:
        ok('%d chapters, first at 00:00, upward, none under 10 seconds, every title begins with a word or a digit' % len(chapters))


# ---------- lint ----------

def tag_cost(tags):
    """YouTube's count: a tag with a space counts two more (it is quoted), and the commas between tags count."""
    return sum(len(t) + (2 if ' ' in t else 0) for t in tags) + max(0, len(tags) - 1)


def lint(path, length=None):
    c = read_copy(path)
    if c['title'] is None or c['description'] is None:
        problem('could not find the YouTube title or description: the file needs "## YouTube", then a fenced block '
                'after a "Title" line and one after a "Description" line')
        return
    titles = [x.strip() for x in c['title'].splitlines() if x.strip()]
    title = titles[0]
    if len(titles) > 1:
        note('%d lines in the title block: checking the first, "%s"' % (len(titles), title))
    n = len(title)
    if n > 100:
        problem('the title is %d characters: YouTube stops at 100' % n)
    elif n > 70:
        note('the title is %d characters: lists and search show about the first 60 to 70 ("%s")' % (n, title[:66]))
    else:
        ok('title, %d characters' % n)
    desc = c['description']
    for name, text in (('title', title), ('description', desc)):
        if '<' in text or '>' in text:
            problem('the %s contains "<" or ">": YouTube refuses to save it' % name)
    size = len(desc.encode('utf-8'))
    if size > 5000:
        problem('the description is %d bytes (%d characters): YouTube stops at 5,000' % (size, len(desc)))
    else:
        ok('description, %d characters (%d bytes of 5,000)' % (len(desc), size))
    lint_chapters(chapters_of(desc), length)
    required = [('📬 Get in Touch with David', 'the Get in Touch block'),
                ('https://www.instagram.com/davidrdinardo', 'his Instagram link'),
                ('https://www.linkedin.com/in/davidrdinardo', 'his LinkedIn link'),
                ('https://laidoffto8figures.com', 'the podcast site'),
                ('🚀 Powered by', 'the Powered by block'),
                ('https://taxifi.ai', 'the Taxifi link'),
                ('LAIDOFFTO8FIGURES', 'the promo code')]
    missing = [what for needle, what in required if needle not in desc]
    if missing:
        problem('the description is missing: ' + ', '.join(missing))
    else:
        ok('standing blocks present (Get in Touch, Powered by, promo code)')
    if 'not financial, tax or legal advice' not in desc:
        note('no disclaimer line (it belongs on any episode that touches money, tax or investing)')
    hashtags = re.findall(r'(?<!\w)#\w+', desc)
    for must in ('#LaidOffTo8Figures', '#OttawaBusiness'):
        if must not in hashtags:
            problem('the description has no %s' % must)
    if len(hashtags) != 5:
        note('%d hashtags in the description (the format is five)' % len(hashtags))
    else:
        ok('five hashtags')
    for bad, right in (('Taxify', 'Taxifi'),):
        if bad in c['md']:
            problem('"%s" appears in the file: it is %s' % (bad, right))
    left = re.findall(r'\[[A-Z][A-Z ]{3,}\]', c['md'])
    if left:
        note('placeholders still in the file: %s' % ', '.join(sorted(set(left))))
    if c['tags']:
        tags = [t.strip() for t in c['tags'].replace('\n', ' ').split(',') if t.strip()]
        cost = tag_cost(tags)
        if cost > 500:
            problem('the tags come to %d characters by YouTube\'s count (%d tags): the limit is 500, drop some' % (cost, len(tags)))
        else:
            ok('%d tags, %d of 500 characters by YouTube\'s count' % (len(tags), cost))
    else:
        note('no Tags block found')
    sp = c['spotify']
    if sp:
        if len(sp) > 4000:
            problem('the Spotify description is %d characters: the limit is 4,000' % len(sp))
        else:
            ok('Spotify description, %d of 4,000 characters' % len(sp))
        if re.search(r'(?<!\w)#\w+', sp):
            problem('the Spotify description has a hashtag (the format has none)')
        if 'http' in sp:
            problem('the Spotify description has a link (links do not work there: say what to search for)')
    else:
        note('no Spotify description found')


# ---------- the live pages ----------

def fetch(url, binary=False, timeout=25):
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'en-US,en;q=0.8',
                                               'Cookie': 'CONSENT=YES+1'})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            data = r.read()
            return r.status, (data if binary else data.decode('utf-8', 'replace'))
    except urllib.error.HTTPError as e:
        return e.code, (b'' if binary else '')
    except Exception as e:  # network down, timeout
        print('NOTE     could not fetch %s (%s)' % (url, type(e).__name__))
        return 0, (b'' if binary else '')


def player_chapters(page):
    out = []
    for m in re.finditer(r'"chapterRenderer":\{"title":\{"simpleText":"((?:[^"\\]|\\.)*)"\},"timeRangeStartMillis":(\d+)', page):
        item = (int(m.group(2)) // 1000, json.loads('"' + m.group(1) + '"'))
        if item not in out:
            out.append(item)
    return out


def live_description(page):
    key = '"attributedDescription":'
    i = page.find(key)
    if i < 0:
        return None
    try:
        obj, _ = json.JSONDecoder().raw_decode(page[i + len(key):])
        return obj.get('content')
    except Exception:
        return None


def squash(text):
    return re.sub(r'[ \t ]+', ' ', text).strip()


def same_picture(path_a, path_b):
    try:
        from PIL import Image, ImageChops, ImageStat
    except ImportError:
        return None
    a = Image.open(path_a).convert('L').resize((320, 180))
    b = Image.open(path_b).convert('L').resize((320, 180))
    return ImageStat.Stat(ImageChops.difference(a, b)).mean[0]


def live(video_id, copy_path=None, thumb_path=None):
    code, body = fetch('https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v=%s&format=json' % video_id)
    if code != 200:
        problem('the video does not answer as public (oembed %s): private, scheduled, or a wrong id' % code)
        return
    live_title = json.loads(body).get('title', '')
    print('title    ' + live_title)
    code, page = fetch('https://www.youtube.com/watch?v=%s' % video_id)
    if code != 200 or not page:
        problem('the watch page did not load (%s)' % code)
        return
    desc = live_description(page)
    if desc is None:
        note('the page came without a description (YouTube sometimes serves a thin page): run this again in a minute')
        desc = ''
    else:
        open('%s_description_live.txt' % video_id, 'w', encoding='utf-8').write(desc)
    written = chapters_of(desc)
    shown = player_chapters(page)
    if written and not shown:
        before = len(PROBLEMS)
        lint_chapters(written)
        if len(PROBLEMS) == before:
            note('the description has %d chapter lines but the player shows no chapter list yet: it can take a while '
                 'after the upload. Look again later' % len(written))
    elif not written:
        note('no chapter lines in the live description')
    else:
        bad = 0
        if len(written) != len(shown):
            bad += 1
            problem('the description lists %d chapters, the player shows %d' % (len(written), len(shown)))
        for (wt, wtitle, stamp), (st, stitle) in zip(written, shown):
            if wt != st:
                bad += 1
                problem('chapter "%s": written at %s, the player starts it at %s' % (wtitle, stamp, clock(st)))
            elif squash(wtitle) != squash(stitle):
                bad += 1
                problem('chapter %s shows in the player as "%s" (written: "%s")' % (stamp, stitle, wtitle))
        if not bad:
            ok('the player shows all %d chapters exactly as written' % len(shown))
    if copy_path:
        c = read_copy(copy_path)
        want_title = [x.strip() for x in (c['title'] or '').splitlines() if x.strip()]
        if want_title and want_title[0] == live_title:
            ok('the title is the one in the copy file')
        elif want_title:
            note('the live title differs from the first title in the copy file ("%s"): if he chose another, '
                 'use the live one everywhere' % want_title[0])
        if c['description'] and desc:
            a = [squash(x) for x in c['description'].splitlines()]
            b = [squash(x) for x in desc.splitlines()]
            shortened = 0
            diffs = []
            for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
                if tag == 'equal':
                    continue
                left, right = a[i1:i2], b[j1:j2]
                if tag == 'replace' and len(left) == len(right) and all('http' in x for x in left):
                    shortened += len(left)
                    continue
                diffs.append((left, right))
            if not diffs:
                ok('the live description is the delivered one' +
                   (' (%d links are shown in YouTube\'s short form, which is normal)' % shortened if shortened else ''))
            else:
                problem('the live description differs from the copy file in %d place(s):' % len(diffs))
                for left, right in diffs[:12]:
                    print('           copy: ' + ' / '.join(left)[:200])
                    print('           live: ' + ' / '.join(right)[:200])
    code, img = fetch('https://i.ytimg.com/vi/%s/maxresdefault.jpg' % video_id, binary=True)
    if code != 200 or not img:
        note('no full-size thumbnail yet (maxresdefault %s): YouTube is still processing it, or none was uploaded' % code)
    else:
        out = '%s_thumbnail_live.jpg' % video_id
        open(out, 'wb').write(img)
        if thumb_path:
            diff = same_picture(out, thumb_path)
            if diff is None:
                note('thumbnail saved as %s (Pillow is not installed, so compare by eye)' % out)
            elif diff <= 6:
                ok('YouTube shows the delivered thumbnail (difference %.1f of 255)' % diff)
            else:
                problem('YouTube shows a different picture from %s (difference %.1f of 255): look at %s' % (thumb_path, diff, out))
        else:
            note('thumbnail saved as %s: look at it' % out)
    print('not checked here: the tags, the end screen, the pinned comment and Spotify (YouTube Studio and the Spotify app show them)')


def short(short_id, episode_id=None, cover_path=None):
    code, page = fetch('https://www.youtube.com/shorts/%s' % short_id)
    if code != 200 or not page:
        problem('the Short\'s page did not load (%s)' % code)
        return
    m = re.search(r'<meta name="title" content="(.*?)">', page)
    import html as htmllib
    print('title    ' + (htmllib.unescape(m.group(1)) if m else '(not found)'))
    m = re.search(r'"shortDescription":"((?:[^"\\]|\\.)*)"', page)
    desc = json.loads('"' + m.group(1) + '"') if m else ''
    if not desc:
        note('the page came without the description: run this again in a minute')
    elif episode_id:
        if episode_id in desc:
            ok('the description carries the link to the episode')
        else:
            problem('the description has no link to the episode (%s): David sets "Related video" by hand, '
                    'and the line cannot be added to a Short that is already out' % episode_id)
    if desc:
        tags = re.findall(r'(?<!\w)#\w+', desc)
        if not tags or tags[-1].lower() != '#shorts':
            note('the hashtags do not end with #Shorts: %s' % ' '.join(tags))
    # A Short with a cover of its own (uploaded in Studio, or sent with the post as videoThumbnailUrl) answers at
    # sardefault.jpg, and that is the picture the channel's Shorts tab shows. Without one that address answers 404 and
    # the Shorts tab shows a frame of the clip (oar1/oar2/oar3.jpg). oar2.jpg is ALWAYS a frame of the clip, cover or
    # not: on Dec 8 2026 this check read it and reported "no cover" for two Shorts that had one.
    out = '%s_cover_live.jpg' % short_id
    code, img = fetch('https://i.ytimg.com/vi/%s/sardefault.jpg' % short_id, binary=True)
    if code == 200 and img:
        open(out, 'wb').write(img)
        if cover_path:
            try:
                from PIL import Image, ImageChops, ImageStat
                a = Image.open(out).convert('L').resize((180, 320))
                b = Image.open(cover_path).convert('L').resize((180, 320))
                diff = ImageStat.Stat(ImageChops.difference(a, b)).mean[0]
                if diff <= 8:
                    ok('the Short shows the designed cover (difference %.1f of 255; saved as %s)' % (diff, out))
                else:
                    problem('the Short has a cover, but not %s (difference %.1f of 255): look at %s'
                            % (cover_path, diff, out))
            except ImportError:
                note('the Short has a cover of its own, saved as %s: compare it with the designed cover by eye' % out)
        else:
            note('the Short has a cover of its own, saved as %s: look at it' % out)
        return
    if code != 404:
        note('the cover address did not answer (%s): run this again in a few minutes' % code)
        return
    code, img = fetch('https://i.ytimg.com/vi/%s/oar2.jpg' % short_id, binary=True)
    if code == 200 and img:
        open(out, 'wb').write(img)
    note('the Short has NO cover of its own: YouTube shows a frame of the clip%s. Give it ten minutes after it went '
         'out, then David uploads the cover in Studio (Content, Shorts, the pencil, Thumbnail, Upload file)'
         % (' (saved as %s)' % out if code == 200 and img else ''))


def spotify(copy_path=None, thumb_path=None):
    code, page = fetch('https://open.spotify.com/embed/show/' + SPOTIFY_SHOW)
    m = re.search(r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>', page or '', re.S)
    try:
        ent = json.loads(m.group(1))['props']['pageProps']['state']['data']['entity']
    except Exception:
        note('Spotify\'s public page did not give the episode (%s): look in the Spotify app instead' % code)
        return
    title = ent.get('title') or ''
    released = (ent.get('releaseDate') or {}).get('isoString', '?').replace('T', ' ').replace(':00Z', ' UTC')
    print('newest   %s (released %s, %s)' % (title, released, clock((ent.get('duration') or 0) / 1000)))
    if copy_path:
        want = [x.strip() for x in (read_copy(copy_path)['title'] or '').splitlines() if x.strip()]
        if want and want[0] == title:
            ok('Spotify\'s newest episode carries the title in the copy file')
        elif want:
            problem('Spotify\'s newest episode is not titled like the copy file ("%s"): either the episode is not on '
                    'Spotify yet, or its title differs from YouTube\'s' % want[0])
    pics = ent.get('videoThumbnailImage') or []
    if isinstance(pics, dict):
        pics = pics.get('image') or []
    if pics:
        best = sorted(pics, key=lambda i: -(i.get('maxWidth') or 0))[0].get('url')
        code, img = fetch(best, binary=True)
        if code == 200 and img:
            open('spotify_thumbnail_live.jpg', 'wb').write(img)
            diff = same_picture('spotify_thumbnail_live.jpg', thumb_path) if thumb_path else None
            if diff is None:
                note('Spotify\'s video thumbnail saved as spotify_thumbnail_live.jpg: look at it')
            elif diff <= 6:
                ok('Spotify shows the delivered thumbnail on the video (difference %.1f of 255)' % diff)
            else:
                problem('Spotify\'s video thumbnail is a different picture from %s (difference %.1f of 255): '
                        'look at spotify_thumbnail_live.jpg' % (thumb_path, diff))
    else:
        note('no video thumbnail on Spotify\'s page (an audio-only episode, or still processing)')
    print('not checked here: the Spotify description and the square episode art (the public page shows the show\'s '
          'cover in that place): David sees both in Spotify for Creators')


def main(argv):
    if len(argv) < 2 or argv[1] not in ('lint', 'live', 'short', 'spotify') or (argv[1] != 'spotify' and len(argv) < 3):
        print(__doc__)
        return 2
    if argv[1] == 'lint':
        lint(argv[2], float(argv[3]) if len(argv) > 3 else None)
    elif argv[1] == 'live':
        copy_path = next((a for a in argv[3:] if a.lower().endswith('.md')), None)
        thumb = next((a for a in argv[3:] if a.lower().endswith(('.jpg', '.jpeg', '.png'))), None)
        live(argv[2], copy_path, thumb)
    elif argv[1] == 'spotify':
        spotify(next((a for a in argv[2:] if a.lower().endswith('.md')), None),
                next((a for a in argv[2:] if a.lower().endswith(('.jpg', '.jpeg', '.png'))), None))
    else:
        rest = argv[3:]
        cover = next((a for a in rest if a.lower().endswith(('.jpg', '.jpeg', '.png'))), None)
        episode = next((a for a in rest if a != cover), None)
        short(argv[2], episode, cover)
    print('%d problem(s)' % len(PROBLEMS))
    return 1 if PROBLEMS else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
