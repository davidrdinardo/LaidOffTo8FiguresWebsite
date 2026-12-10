#!/usr/bin/env python3
"""Reads the captions that are burned into a rendered episode and compares every word with the transcript.

usage, in the Higgsfield sandbox, as a BACKGROUND command (it takes a little under half the video's length):
  PYTHONPATH=/pkg/:/home/user/pylib python3 /home/user/skill/solo/caption_check.py <final.mp4> <export.txt> <outdir> [start s] [end s]

<export.txt> is the transcript export of the same composition (txt or srt), put into the sandbox with a quoted heredoc.
A background job is stopped at 15 minutes, so read at most 20 minutes of video per run: a 30-minute edit goes as
"... capcheck1 0 1200" and "... capcheck2 1200", one after the other, each with its own outdir.

It needs the text reader, which sandbox_sync.sh's command installs. By hand, once per sandbox:
  PYTHONPATH=/pkg/ python3 -m pip install -q --no-cache-dir --target /home/user/pylib rapidocr-onnxruntime
(the sandbox's own PYTHONPATH names a folder pip cannot read, hence the override).

What it does: four frames a second, the lower part of the picture where the captions sit. Only the pure white
lettering is kept (the words already spoken: the karaoke style shows the words still to come in grey, and those
are judged when their turn comes), so an app screen or a b-roll clip behind the caption is not read as a caption.
Only large text counts. Every word read is compared with the transcript:
  PROBLEM  a caption word with a symbol inside it, or one that is not a word of the transcript and not close to one.
  NOTE     a caption word that is close to a transcript word but not equal: nearly always a misreading by the text
           reader, now and then a real one-letter typo. Each is on the sheet; look.
The frames are saved in <outdir>/flags.jpg (PROBLEM first): look at that sheet through image_paths. It also prints
how much of the transcript was seen in a caption (under 85 % means captions are missing for part of the video, or
the export is of another composition) and the longest stretch with no caption on screen.
Exit code 1 when there is a PROBLEM.

Why it exists: episode 67 (Nov 24 2026) went out with the caption T"Hey, at 0:16. Underlord's report, the frames
that were looked at and a read of one sentence all missed it. Run on that file this prints the word at 0:16;
run on the corrected file it prints no PROBLEM (tested Dec 10 2026).
"""
import difflib
import os
import re
import subprocess
import sys

import cv2
import numpy as np
from rapidocr_onnxruntime import RapidOCR

video, ref, out = sys.argv[1], sys.argv[2], sys.argv[3]
t0 = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
t1 = float(sys.argv[5]) if len(sys.argv) > 5 else None
os.makedirs(out, exist_ok=True)
W, H = 1920, 1080
TOP, BOT = 700, 1060            # the band the captions sit in: centred at y 864 on camera, 950 over a screen share
SCALE = 0.5                     # read at half size: 52 px caption text is still 26 px tall
MIN_H = 30                      # at half size a caption line's box is 45-60 px tall; app and b-roll text is under 25
FPS = 4                         # the last word of a line is white for a fraction of a second only
WHITE = 200                     # a caption letter is at least this bright in all three colours; the grey words to come are not
BIG_W, BIG_AREA = 500, 40000    # at half size: a white area this large is a light app screen, not lettering


def norm(word):
    word = word.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    return re.sub(r'^[\s"\'(\[]+|[\s"\').,?!:;\]…]+$', '', word).lower()


def plain(word):
    return re.sub(r'[^a-z0-9]', '', word.lower())


def canon(word):
    """Letters the text reader mixes up count as one: I, l and 1; O and 0; "fi" and "f" ("AI" is read as "Al", "10" as
    "l0", "profit" as "proft")."""
    w = re.sub(r'[o0]', 'o', re.sub(r'[il1]', 'l', plain(word)))
    return w.replace('fl', 'f')                    # the font joins "fi" into one shape, and the reader drops the i


raw = open(ref, encoding='utf-8').read()
raw = re.sub(r'(?m)^\d+\s*$|^\d\d:\d\d:\d\d[,.]\d+ --> .*$', ' ', raw)        # srt numbers and times
raw = re.sub(r'\[\d\d:\d\d:\d\d\]', ' ', raw)                                   # txt timecodes
raw = re.sub(r'(?m)^\s*Speaker(?: \d+)?:\s+', ' ', raw)
ref_words = [norm(w) for w in raw.split()]
ref_words = [w for w in ref_words if w]
vocab = set(ref_words)
for w in list(vocab):                                    # "month-to-month" may be read as three words, "$3" as "3"
    vocab.update(p for p in re.split(r'[-/]', w) if p)
joined = set()
pl = [plain(w) for w in ref_words]
for n in (1, 2, 3, 4):
    for i in range(len(pl) - n + 1):
        joined.add(''.join(pl[i:i + n]))

joined_c = {canon(x) for x in joined} | {canon(x) for x in vocab}
canon_list = sorted(joined_c)


def close(word):
    """True when the word is within a letter or two of a transcript word or of a few of them run together."""
    k = canon(word)
    if len(k) <= 3:                                # too short to tell a misreading from a mistake: a NOTE at most
        return True
    return bool(difflib.get_close_matches(k, [v for v in canon_list if abs(len(v) - len(k)) <= 3], n=1, cutoff=0.74))


ocr = RapidOCR(det_limit_type='max', det_limit_side_len=960)   # without the limit a 960x180 band is enlarged: 1.2 s a frame
cmd = ['ffmpeg', '-v', 'error', '-ss', str(t0)] + (['-to', str(t1)] if t1 else []) + [
    '-i', video, '-vf', f'fps={FPS},crop={W}:{BOT - TOP}:0:{TOP},scale={int(W * SCALE)}:{int((BOT - TOP) * SCALE)}',
    '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-']
dec = subprocess.Popen(cmd, stdout=subprocess.PIPE)
fw, fh = int(W * SCALE), int((BOT - TOP) * SCALE)
seen, n, empty_run, worst_empty, worst_at = set(), 0, 0, 0, 0.0
problems, notes = [], []
told = {}                       # flagged word -> the last time it was printed, so one caption line gives one line here


def stamp(t):
    return f'{int(t) // 60}:{int(t) % 60:02d}'


while True:
    buf = dec.stdout.read(fw * fh * 3)
    if len(buf) < fw * fh * 3:
        break
    t = t0 + n / FPS
    n += 1
    img = np.frombuffer(buf, np.uint8).reshape(fh, fw, 3)
    mask = (img.min(axis=2) >= WHITE).astype(np.uint8) * 255
    # A white area that fills most of the band is a light app screen: take it out, and the dark interface text inside it
    # goes with it (reading all of it made a screen share six times slower). Only the very largest areas go. A bright
    # object in a b-roll clip stays, because a caption letter that touches it would be removed with it: with a tighter
    # limit the episode 67 typo, which sat over a bright b-roll clip, was no longer read (tested Dec 10 2026).
    count, labels, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    big = np.where((stats[:, cv2.CC_STAT_WIDTH] > BIG_W) | (stats[:, cv2.CC_STAT_AREA] > BIG_AREA))[0]
    big = big[big != 0]
    if len(big):
        mask[np.isin(labels, big)] = 0
    res, _ = ocr(cv2.cvtColor(255 - mask, cv2.COLOR_GRAY2BGR))      # black letters on white, as the reader likes them
    words = []
    for box, text, score in sorted(res or [], key=lambda r: (round(min(p[1] for p in r[0]) / 30), min(p[0] for p in r[0]))):
        xs, ys = [p[0] for p in box], [p[1] for p in box]
        if max(ys) - min(ys) < MIN_H:
            continue
        words += text.split()
    if n % (240 * FPS) == 0:
        print(f'... {n // FPS} s read', flush=True)
    if not words:
        empty_run += 1
        if empty_run > worst_empty:
            worst_empty, worst_at = empty_run, t - (empty_run - 1) / FPS
        continue
    empty_run = 0
    bad, near = [], []
    for w in words:
        k = norm(w)
        if len(plain(k)) < 2:                      # a lone letter is a logo or a scrap of the background
            continue
        if len(plain(k)) == 2 and k not in vocab and not re.search(r'["“”#@^*_=+<>|~`\\]', w):
            continue                               # two letters that match nothing: a scrap of a half-lit word
        inner = re.search(r'[A-Za-z]["“”#@^*_=+<>|~`\\][A-Za-z]', w)
        if not inner and (k in vocab or plain(k) in joined or canon(k) in joined_c):
            seen.add(k)
            seen.update(p for p in re.split(r'[-/]', k) if p)
        elif t - told.get(w, -99) < 4:             # the same word of the same caption line, already printed
            told[w] = t
        elif not inner and close(k):
            near.append(w); told[w] = t
        else:
            bad.append(w); told[w] = t
    line = ' '.join(words)
    if bad:
        cv2.imwrite(f'{out}/p_{int(t * 10):06d}.jpg', img, [cv2.IMWRITE_JPEG_QUALITY, 80])
        problems.append((t, bad, line))
        print(f'PROBLEM  {stamp(t)}  not in the transcript: {" ".join(bad)}   (caption read as: {line})', flush=True)
    elif near:
        cv2.imwrite(f'{out}/n_{int(t * 10):06d}.jpg', img, [cv2.IMWRITE_JPEG_QUALITY, 80])
        notes.append((t, near, line))
        print(f'NOTE     {stamp(t)}  close to the transcript, not equal: {" ".join(near)}   (caption read as: {line})', flush=True)

have = sum(1 for w in set(ref_words) if w in seen)
share = have / max(1, len(set(ref_words)))
sheet = [(t, 'PROBLEM', f'{out}/p_{int(t * 10):06d}.jpg') for t, _, _ in problems] + [(t, 'note', f'{out}/n_{int(t * 10):06d}.jpg') for t, _, _ in notes]
if sheet:
    rows = []
    for t, kind, path in sheet[:20]:
        im = cv2.imread(path)
        cv2.putText(im, f'{stamp(t)} {kind}', (8, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 255) if kind == 'note' else (0, 0, 255), 2)
        rows.append(im)
    cv2.imwrite(f'{out}/flags.jpg', np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 55])
print(f'{n / FPS:.0f} s read from {t0:.0f} s; {share:.0%} of the transcript\'s different words were seen in a caption; '
      f'longest stretch with no caption on screen: {worst_empty / FPS:.1f} s from {stamp(worst_at)}')
whole = t1 is None and t0 == 0
if share < 0.85 and whole:
    print('PROBLEM  under 85 % of the transcript was seen: captions are missing for part of the video, or this is the wrong export')
    problems.append((0, [], ''))
print(f'{len(problems)} PROBLEM line(s), {len(notes)} NOTE line(s); look at {out}/flags.jpg' if sheet or problems
      else 'no PROBLEM and no NOTE: every caption word read is a word of the transcript')
sys.exit(1 if problems else 0)
