#!/usr/bin/env python3
"""Reads the captions that are burned into a rendered episode and compares every word with the transcript.

usage, in the Higgsfield sandbox, as a BACKGROUND command (about 0.4 s per second of video on the standard sandbox):
  PYTHONPATH=/pkg/:/home/user/pylib python3 /home/user/skill/solo/caption_check.py <final.mp4> <export.txt> <outdir> [start s] [end s]

<export.txt> is the transcript export of the same composition (txt or srt), put into the sandbox with a quoted heredoc.
A video longer than about 30 minutes goes in two runs (start and end in seconds): a background job stops at 15 minutes.

It needs the text reader once per sandbox (the sandbox is wiped after a day idle):
  PYTHONPATH=/pkg/ python3 -m pip install -q --no-cache-dir --target /home/user/pylib rapidocr-onnxruntime
(the sandbox's own PYTHONPATH names a folder pip cannot read, hence the override).

What it does: one frame a second, the lower part of the picture where the captions sit, read as text. Only large
text counts (caption size), so an app screen or b-roll behind the caption is ignored. Every caption word that is not
a word of the transcript is printed with its time as a PROBLEM, and the frames are saved in <outdir>/flags.jpg:
look at that sheet through image_paths. A PROBLEM is either a real mistake in the caption or a misreading by the
text reader; the sheet tells which. It also prints how many of the transcript's words were seen in a caption
(under 85 % means captions are missing for part of the video) and the longest stretch with speech-size text absent.
Exit code 1 when there is a PROBLEM.

Why it exists: episode 67 (Nov 24 2026) went out with the caption T"Hey, at 0:16. Underlord's report, the frames
that were looked at and a read of one sentence all missed it. Run on that file this prints the word at 16 s and
17 s; run on the corrected file it prints nothing.
"""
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
SCALE = 0.5                     # read at half size: four times faster, and 52 px caption text is still 26 px tall
MIN_H = 19                      # at half size. Caption text is 26-34 px tall there; app and b-roll text is smaller


def norm(word):
    word = word.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    return re.sub(r'^[\s"\'(\[]+|[\s"\').,?!:;\]…]+$', '', word).lower()


def plain(word):
    return re.sub(r'[^a-z0-9]', '', word.lower())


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

ocr = RapidOCR()
cmd = ['ffmpeg', '-v', 'error', '-ss', str(t0)] + (['-to', str(t1)] if t1 else []) + [
    '-i', video, '-vf', f'fps=1,crop={W}:{BOT - TOP}:0:{TOP},scale={int(W * SCALE)}:{int((BOT - TOP) * SCALE)}',
    '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-']
dec = subprocess.Popen(cmd, stdout=subprocess.PIPE)
fw, fh = int(W * SCALE), int((BOT - TOP) * SCALE)
flags, seen, n, empty_run, worst_empty, worst_at = [], set(), 0, 0, 0, 0.0
while True:
    buf = dec.stdout.read(fw * fh * 3)
    if len(buf) < fw * fh * 3:
        break
    t = t0 + n
    n += 1
    img = np.frombuffer(buf, np.uint8).reshape(fh, fw, 3)
    res, _ = ocr(img)
    words = []
    for box, text, score in (res or []):
        ys = [p[1] for p in box]
        if max(ys) - min(ys) < MIN_H:
            continue
        words += text.split()
    if not words:
        empty_run += 1
        if empty_run > worst_empty:
            worst_empty, worst_at = empty_run, t - empty_run + 1
        continue
    empty_run = 0
    bad = []
    for w in words:
        k = norm(w)
        if not k:
            continue
        inner_symbol = re.search(r'[A-Za-z]["“”#@^*_=+<>|~`\\][A-Za-z]', w)
        if not inner_symbol and (k in vocab or plain(k) in joined):
            seen.add(k)
            seen.update(p for p in re.split(r'[-/]', k) if p)
            continue
        bad.append(w)
    if bad:
        cv2.imwrite(f'{out}/flag_{int(t):05d}.jpg', img, [cv2.IMWRITE_JPEG_QUALITY, 80])
        flags.append((t, bad, ' '.join(words)))
        print(f'PROBLEM  {int(t) // 60}:{int(t) % 60:02d}  not in the transcript: {" ".join(bad)}   (caption read as: {" ".join(words)})', flush=True)
    if n % 120 == 0:
        print(f'... {n} s read', flush=True)

have = sum(1 for w in set(ref_words) if w in seen or plain(w) in {plain(s) for s in seen})
share = have / max(1, len(set(ref_words)))
if flags:
    rows = []
    for t, bad, _ in flags[:24]:
        im = cv2.imread(f'{out}/flag_{int(t):05d}.jpg')
        cv2.putText(im, f'{int(t) // 60}:{int(t) % 60:02d}', (8, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 255), 2)
        rows.append(im)
    cv2.imwrite(f'{out}/flags.jpg', np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 60])
print(f'{n} frames read from {t0:.0f} s; {share:.0%} of the transcript\'s different words were seen in a caption; '
      f'longest stretch with no caption-size text: {worst_empty} s from {int(worst_at) // 60}:{int(worst_at) % 60:02d}')
if share < 0.85 and t1 is None and t0 == 0:
    print('PROBLEM  under 85 % of the transcript was seen: captions are missing for part of the video, or this is the wrong export')
    flags.append((0, [], ''))
print(f'{len(flags)} PROBLEM frame(s); look at {out}/flags.jpg' if flags else 'no PROBLEM: every caption word read is a word of the transcript')
sys.exit(1 if flags else 0)
