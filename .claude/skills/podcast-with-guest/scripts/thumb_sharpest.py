"""Pick the sharpest frame among candidate PNG/JPEG grabs.

Usage (in the Higgsfield sandbox):
    python3 thumb_sharpest.py 'pick/p_0040_*.png' [x1 y1 x2 y2]

Scores each frame by the variance of a FIND_EDGES filter inside the face
region (default box 640,60,1280,520 on a 1920x1080 frame) and prints the
winning path. Use it per person / per segment, then crop that frame 800x760
around head and shoulders for the thumbnail pipeline.
"""
import sys, glob
from PIL import Image, ImageFilter
import numpy as np

box = tuple(int(v) for v in sys.argv[2:6]) if len(sys.argv) >= 6 else (640, 60, 1280, 520)
best = None
for f in sorted(glob.glob(sys.argv[1])):
    im = Image.open(f).convert('L').crop(box)
    v = np.array(im.filter(ImageFilter.FIND_EDGES), dtype=float).var()
    if best is None or v > best[0]:
        best = (v, f)
print(best[1] if best else '')
