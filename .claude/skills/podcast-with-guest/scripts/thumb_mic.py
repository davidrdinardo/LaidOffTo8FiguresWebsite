"""thumb_mic.py: paint out the lettering on the microphone. Once a frame is mirrored so the person faces the middle, the
brand name on the mic reads backwards, and on the square cover the whole microphone is in view.
usage: thumb_mic.py in.png out.png 'x0,y0,x1,y1[,min brightness]' ...   boxes in the pixels of the 800 px wide frame crop
Works on the crop itself and on any upscale of it (the boxes are scaled by width / 800). Run it BEFORE thumb_cut.py, and
when thumb_cut.py blends some of the raw crop back in, run it on the raw crop too, or the lettering comes back faintly.
Inside each box, pixels clearly brighter than the box's dark body are masked and filled from their surroundings (cv2 Telea).
Give a minimum brightness (90 worked) for a box that also holds something grey that must stay, such as the foam above the ring.
To find the boxes: crop the area out of the frame, enlarge it, draw a grid with the pixel numbers on it and look at it.
Episode 69 (David's frame at 2900.0 s): ring '316,517,404,549,90', plate name '376,623,417,638', model '376,646,415,663'.
"""
import sys, numpy as np, cv2
from PIL import Image
src, dst, boxes = sys.argv[1], sys.argv[2], [tuple(float(v) for v in b.split(',')) for b in sys.argv[3:]]
im = np.array(Image.open(src).convert('RGB')); k = im.shape[1] / 800.0
mask = np.zeros(im.shape[:2], np.uint8)
for bx in boxes:
    x0, y0, x1, y1 = bx[:4]; floor = bx[4] if len(bx) > 4 else 0
    X0, Y0, X1, Y1 = (int(round(v * k)) for v in (x0, y0, x1, y1))
    lum = im[Y0:Y1, X0:X1].astype(np.float32).mean(2)
    body = np.percentile(lum, 35)
    m = (lum > max(body + 14, floor)).astype(np.uint8)
    m = cv2.dilate(m, np.ones((3, 3), np.uint8), iterations=max(1, int(round(1.2 * k))))
    mask[Y0:Y1, X0:X1] |= m
    print('box', (x0, y0, x1, y1), 'body lum %.0f' % body, 'masked px', int(m.sum()))
out = cv2.inpaint(cv2.cvtColor(im, cv2.COLOR_RGB2BGR), mask * 255, int(round(2.5 * k)), cv2.INPAINT_TELEA)
Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB)).save(dst)
