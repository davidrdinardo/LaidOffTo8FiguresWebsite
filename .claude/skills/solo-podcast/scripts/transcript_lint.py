#!/usr/bin/env python3
"""Reads a Descript transcript export for the mistakes that end up burned into the captions.

usage: python3 transcript_lint.py <export.txt | export.srt> [<earlier export of the same composition>]
Runs anywhere (the repo checkout or the sandbox), no network, standard library only.

Save the export of the "YouTube – Full Edit" composition to a file after EVERY Underlord job, text-only fixes
included, and run this on it before the next render. With the earlier export as second argument it also lists
every place where the words changed, so a fix that was meant to touch one sentence shows what else it touched.

PROBLEM lines need a fix before rendering; NOTE lines are for a look. Exit code 1 when there is a PROBLEM.

Why it exists: on episode 67 (Nov 24 2026) a text-only job that removed a stray quotation mark at 8:04 also
turned "They" at 0:16 into T"Hey, and the episode went out with that caption. The same export held a doubled
phrase ("the done the done button"), sentences that began in lower case after a filler was removed, and
commas left behind by removed words. Each rule below is one of those.
"""
import difflib
import re
import sys

MISHEARD = {  # what Descript writes -> what it should be (add to this list when a new one is found)
    'Taxify': 'Taxifi', 'taxify': 'Taxifi', 'NetLibby': 'Netlify', 'SaaSNorth': 'SaaS North', 'Sass Nor': 'SaaS North',
    'Involt': 'Envolta', 'Involta': 'Envolta',
}
ABBREV = re.compile(r'(?:\b(?:e\.g|i\.e|vs|etc|a\.m|p\.m|Mr|Mrs|Ms|Dr|St|No)\.|\.\.\.)\s*$')
STARTERS = ("And|But|So|It's|We|We're|You|You're|This|That|That's|The|They|Then|Because|Now|Once|If|When|Here|"
            "There|What|Every|Thank|Technology|Version")
PROBLEMS = []


def problem(where, text):
    PROBLEMS.append(text)
    print(f'PROBLEM  [{where}] {text}')


def note(where, text):
    print(f'NOTE     [{where}] {text}')


def blocks(raw):
    """(timecode, text) for every paragraph of a txt export or every cue of an srt export."""
    out, last = [], '00:00:00'
    for block in re.split(r'\n\s*\n', raw.replace('\r', '')):
        lines = [l for l in block.strip().split('\n') if l.strip()]
        if not lines:
            continue
        if re.fullmatch(r'\d+', lines[0].strip()) and len(lines) > 1 and '-->' in lines[1]:  # srt cue
            last = lines[1].split(',')[0].strip()
            lines = lines[2:]
        text = ' '.join(l.strip() for l in lines)
        m = re.match(r'\[(\d\d:\d\d:\d\d)\]\s*', text)
        if m:
            last, text = m.group(1), text[m.end():]
        text = re.sub(r'\s*\[\d\d:\d\d:\d\d\]\s*', ' ', text)  # timecodes inside a paragraph
        if text.strip():
            out.append((last, text.strip()))
    return out


def around(text, pos, width=34):
    return '…' + text[max(0, pos - width):pos + width].strip() + '…'


def lint(paragraphs):
    quotes = 0
    for where, t in paragraphs:
        lab = re.match(r"(Speaker(?: \d+)?|[A-Z][\w.'-]*(?: [A-Z][\w.'-]*){0,2}):\s+", t)
        if lab:
            note(where, f'speaker label "{lab.group(1)}:" at the start of the paragraph. Captions do not show it; '
                        'take it out of the file that goes to the website script if it is not a real name')
            t = t[lab.end():]
        quotes += t.count('"')
        for m in re.finditer(r'[A-Za-z]["“”«»#@^*_=+<>|~`\\][A-Za-z]', t):
            problem(where, f'a symbol inside a word: {around(t, m.start())}')
        for m in re.finditer(r'"\s*"', t):
            problem(where, f'two quotation marks in a row: {around(t, m.start())}')
        for m in re.finditer(r'\s[,;:?!](?=\s|$)|\s\.(?=\s|$)|,,|,\.|\.,|(?<!\.)\.\.(?!\.)', t):
            problem(where, f'punctuation out of place: {around(t, m.start())}')
        for m in re.finditer(r'(?:^|[.?!]["”]?\s+)([a-z])', t):
            before = t[:m.start(1)]
            if ABBREV.search(before):
                continue
            if m.start(1) == 0:
                note(where, f'the paragraph starts in lower case (fine if it continues a sentence): {around(t, 0)}')
            else:
                problem(where, f'a sentence starts in lower case: {around(t, m.start(1))}')
        for m in re.finditer(r'[a-z0-9,] (' + STARTERS + r')\b', t):
            note(where, f'a capital in the middle of a sentence, or a missing full stop: {around(t, m.start(1))}')
        for m in re.finditer(r'\b(your|my|our|their|his|her|the|a|an|to|of|with|from)\s*,\s', t, re.I):
            note(where, f'a comma that a removed word may have left behind: {around(t, m.start())}')
        for wrong, right in MISHEARD.items():
            for m in re.finditer(r'\b' + re.escape(wrong) + r'\b', t):
                problem(where, f'"{wrong}" should read "{right}": {around(t, m.start())}')
        for m in re.finditer(r'\b(um+|uh+|uhm|erm)\b', t, re.I):
            note(where, f'a filler word is still in the text: {around(t, m.start())}')
        for m in re.finditer(r"\b[A-Za-z']+-(?=[\s,.])|\b([A-Za-z]{1,5})-\1[a-z]+", t):
            note(where, f'a stutter may be left: {around(t, m.start())}')
        raw = t.split()
        words = [re.sub(r"[^\w'%$]", '', w).lower() for w in raw]
        i, seen = 0, set()
        while i < len(words):
            hit = False
            for n in (5, 4, 3, 2, 1):
                a, b = words[i:i + n], words[i + n:i + 2 * n]
                if len(b) == n and a == b and all(a) and (i, n) not in seen:
                    phrase = ' '.join(raw[i:i + 2 * n])
                    split_by_punct = bool(re.search(r'[.?!,;:]["”]?$', raw[i + n - 1]))
                    if n == 1 or split_by_punct:
                        note(where, f'repeated: "{phrase}"')
                    else:
                        problem(where, f'the same words twice in a row: "{phrase}"')
                    seen.add((i, n)); i += n; hit = True
                    break
            if not hit:
                i += 1
    if paragraphs and not re.search(r'[.?!]["”]?$', paragraphs[-1][1]):
        note(paragraphs[-1][0], f'the last sentence has no full stop: {around(paragraphs[-1][1], len(paragraphs[-1][1]))}')
    if quotes % 2:
        problem('whole file', f'{quotes} straight quotation marks: one is unpaired')


def words_of(paragraphs):
    out = []
    for where, t in paragraphs:
        t = re.sub(r"^(Speaker(?: \d+)?):\s+", '', t)
        out += [(w, where) for w in t.split()]
    return out


def compare(new, old):
    a, b = words_of(old), words_of(new)
    sm = difflib.SequenceMatcher(None, [w for w, _ in a], [w for w, _ in b], autojunk=False)
    n = 0
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            continue
        n += 1
        where = b[min(j1, len(b) - 1)][1] if b else '?'
        was = ' '.join(w for w, _ in a[max(0, i1 - 3):i2 + 3])
        now = ' '.join(w for w, _ in b[max(0, j1 - 3):j2 + 3])
        print(f'CHANGE   [{where}] was: "{was}"\n                    now: "{now}"')
    print(f'{n} place(s) differ from the earlier export' if n else 'no words differ from the earlier export')


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    new = blocks(open(sys.argv[1], encoding='utf-8').read())
    print(f'{sys.argv[1]}: {len(new)} paragraphs, {sum(len(t.split()) for _, t in new)} words')
    lint(new)
    if len(sys.argv) > 2:
        compare(new, blocks(open(sys.argv[2], encoding='utf-8').read()))
    print(f'{len(PROBLEMS)} PROBLEM line(s)' if PROBLEMS else 'no PROBLEM lines')
    sys.exit(1 if PROBLEMS else 0)


if __name__ == '__main__':
    main()
