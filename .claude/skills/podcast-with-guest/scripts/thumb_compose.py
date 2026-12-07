"""Composite two real-footage cutouts onto bg.png + text.png (DOAC-style guest thumbnail).

Usage (in the Higgsfield sandbox, cwd = the thumb folder, after thumb_layers.py):
    python3 thumb_compose.py guest.png david.png lo8f-epNN-thumbnail-A.jpg 1 1 0.27 0.11 0.89
Args: guest cutout (RGBA, from remove_background on the 4k upscale), David cutout,
output JPEG, mirror-guest (0/1), mirror-David (0/1), head width as a fraction of
the frame width (0.27), guest head-centre x (0.11 W), David head-centre x (0.89 W).
Guest goes LEFT (head top 3% H), David RIGHT (head top 10% H); at 0.11/0.89 about
2.5% of each head runs off the frame edge. David's cutout gets clean(degreen=True):
the studio plant behind his head survives background removal, so anything green in
the top 45% of his silhouette is deleted, a robust parabola is fitted to the hairline
and everything above it (40 px margin at 4k) is cut, the hairline is softened and
only the largest connected component is kept.
Writes the JPEG (q92), a 960x540 _prev.jpg and a _zoom.jpg of David's hairline --
inspect both via image_paths -- and prints the gap between every text line (from
text_boxes.json) and each face. Spec: every gap >= 60 px; the type never touches a
face. If a gap is smaller, re-run thumb_layers.py with 0.40 or push the faces out.

Added Nov 30 - Dec 1 2026 (environment variables; the positional defaults above are the OLDER Oct 23 layout):
  THUMB_MATCH_EP63=1     place each face on the face boxes measured on the episode 63 thumbnail (the approved layout).
                         The size and x arguments are then ignored. Stops if no face is found in a cut-out.
  THUMB_DEGREEN_GUEST=1  run the plant/hairline cleanup on the guest too (only when green shows behind the guest's hair).
  THUMB_DEGREEN_DAVID=0  skip it on David (a clean cut-out: the cleanup nibbles dark hair).
The _zoom.jpg always shows the right-hand (David's) hairline, whichever side was cleaned.
"""
import sys, json, os
from PIL import Image, ImageEnhance
import numpy as np
from scipy import ndimage

W, H = 1920, 1080
jpath, dpath, out = sys.argv[1], sys.argv[2], sys.argv[3]
jflip, dflip = int(sys.argv[4]), int(sys.argv[5])
TARGET = float(sys.argv[6]) if len(sys.argv) > 6 else 0.27
GCX = float(sys.argv[7]) if len(sys.argv) > 7 else 0.11
DCX = float(sys.argv[8]) if len(sys.argv) > 8 else 0.89
MIN_GAP = 60

def green_mask(rgb, sat_min, val_min, hue_lo=40, hue_hi=160):
    hsv = np.array(Image.fromarray(rgb).convert('HSV')).astype(np.int16)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    return (h >= hue_lo) & (h <= hue_hi) & (s > sat_min) & (v > val_min)

def robust_dome(xs, ys):
    x = xs.astype(float); y = ys.astype(float)
    keep = np.ones(len(x), bool); coef = np.polyfit(x, y, 2)
    for i in range(12):
        fit = np.polyval(coef, x); r = y - fit
        thr = max(50.0, 2.0 * np.median(np.abs(r[keep])))
        newkeep = r > -thr          # reject points far ABOVE the dome (plant)
        if newkeep.sum() < 20 or (newkeep == keep).all():
            keep = newkeep; break
        keep = newkeep; coef = np.polyfit(x[keep], y[keep], 2)
    return coef, int((~keep).sum())

def clean(im, degreen=False, tag=''):
    arr = np.array(im.convert('RGBA')); rgb = arr[..., :3]; a = arr[..., 3].astype(np.float32)
    if degreen:
        op = a > 8; rows = np.where(op.any(1))[0]; top, bot = rows[0], rows[-1]; Hh = bot - top
        band_end = top + int(0.45 * Hh)
        gm = green_mask(rgb, 18, 12); gm[band_end:, :] = False
        gm = ndimage.binary_dilation(gm, iterations=4)
        a[gm] = 0
        op = a > 8; rows = np.where(op.any(1))[0]; top2 = rows[0]
        sub = op[:band_end, :]; has = sub.any(0); tvals = np.argmax(sub, axis=0)
        cols = np.where(has & (tvals < top2 + 0.22 * Hh))[0]
        coef, nrej = robust_dome(cols, tvals[cols])
        xs = np.arange(a.shape[1]); fit = np.polyval(coef, xs)
        margin = 40
        yy = np.arange(a.shape[0])[:, None]
        a[yy < (fit[None, :] - margin)] = 0
        soft = ndimage.gaussian_filter(a, 2.5)          # soften the hairline zone only
        zone = yy < (fit[None, :] + 90)
        a = np.where(zone, soft, a)
        print(f'{tag}: green px removed={int(gm.sum())}, dome cols={len(cols)} rejected={nrej}, dome top row={int(fit.min())}, old top={top}')
    lab, n = ndimage.label(a > 8)
    if n > 1:
        sizes = ndimage.sum(np.ones(lab.shape), lab, range(1, n + 1)); keepid = 1 + int(np.argmax(sizes))
        a[lab != keepid] = 0
    arr[..., 3] = np.clip(a, 0, 255).astype(np.uint8)
    return Image.fromarray(arr)

def head_metrics(im):
    a = np.array(im)[:, :, 3]; op = a > 8
    rows = np.where(op.any(1))[0]; top, bot = rows[0], rows[-1]; Hh = bot - top
    b1, b2 = top + int(0.06 * Hh), top + int(0.26 * Hh)
    cols = np.where(op[b1:b2, :].any(0))[0]
    return top, cols[-1] - cols[0]

def prep(path, flip, degreen, tag):
    im = clean(Image.open(path), degreen, tag)
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    rgb = im.convert('RGB'); rgb = ImageEnhance.Contrast(rgb).enhance(1.07); rgb = ImageEnhance.Color(rgb).enhance(0.94)
    rgb.putalpha(im.getchannel('A')); return rgb

bg = Image.open('bg.png').convert('RGBA'); text = Image.open('text.png').convert('RGBA')
canvas = bg.copy(); masks = {}
# added Nov 30 2026: THUMB_DEGREEN_GUEST=1 runs the plant/hairline cleanup on the guest too (on episode 63 the plant sat behind the guest)
GUEST_DEGREEN = os.environ.get('THUMB_DEGREEN_GUEST') == '1'
# added Nov 30 2026: THUMB_DEGREEN_DAVID=0 skips the cleanup on David when his cut-out came back clean; run on a clean
# cut-out it nibbles the dark hair at the edge and leaves it ragged (seen on the episode 68 build).
DAVID_DEGREEN = os.environ.get('THUMB_DEGREEN_DAVID', '1') == '1'
# added Nov 30 2026: THUMB_MATCH_EP63=1 places each face by the face itself instead of by the head silhouette, onto the boxes
# measured (YuNet) on the published episode 63 thumbnail, the layout David pointed to as the one he likes. Use it whenever the
# two source photos are not the usual studio close-ups (a selfie, a tilted head, big hair): the silhouette rule then drifts.
MATCH = os.environ.get('THUMB_MATCH_EP63') == '1'
EP63 = {'guest': (0.578, 0.092, 0.467), 'david': (0.534, 0.916, 0.388)}   # face-box height / H, face centre x / W, eye line y / H
def face_box(im):
    import cv2
    rgb = np.array(Image.alpha_composite(Image.new('RGBA', im.size, (23, 24, 25, 255)), im).convert('RGB'))
    k = 1000 / max(rgb.shape[:2]); small = cv2.resize(rgb, None, fx=k, fy=k)
    det = cv2.FaceDetectorYN.create('/home/user/models/yunet.onnx', '', (small.shape[1], small.shape[0]), 0.6, 0.3, 50)
    _, f = det.detect(cv2.cvtColor(small, cv2.COLOR_RGB2BGR))
    if f is None: sys.exit('THUMB_MATCH_EP63=1: no face found in a cut-out (profile, hand over the face, or too small). Build without it and pass the size and positions by hand.')
    f = max(f, key=lambda r: r[2] * r[3]) / k
    return f[3], f[0] + f[2] / 2, (f[5] + f[7]) / 2   # face height, face centre x, eye line y, in cut-out pixels
for path, flip, degreen, cx, toph, tag in [(jpath, jflip, GUEST_DEGREEN, GCX, 0.03, 'guest'), (dpath, dflip, DAVID_DEGREEN, DCX, 0.10, 'david')]:
    im = prep(path, flip, degreen, tag)
    im.save(f'{tag}_prep.png')   # added Nov 30 2026: thumb_square.py builds the square cover from these
    top, hw = head_metrics(im)
    s = W * TARGET / hw
    im2 = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    a = np.array(im2)[:, :, 3]; op = a > 8
    rows = np.where(op.any(1))[0]
    t = rows[0]; Hh = rows[-1] - t; b1, b2 = t + int(0.06 * Hh), t + int(0.26 * Hh)
    hc = np.where(op[b1:b2, :].any(0))[0]; headcx = (hc[0] + hc[-1]) / 2   # horizontal centre of the head band
    x = int(cx * W - headcx); y = int(toph * H - t)
    if MATCH:
        fh, fcx, fey = face_box(im); th, tcx, tey = EP63[tag]
        s = th * H / fh
        im2 = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
        x = int(tcx * W - fcx * s); y = int(tey * H - fey * s)
    crop = im2.crop((max(0, -x), max(0, -y), im2.width, im2.height)); px, py = max(0, x), max(0, y)
    canvas.alpha_composite(crop, (px, py))
    M = np.zeros((H, W), bool); ca = np.array(crop)[:, :, 3] > 8
    h = min(ca.shape[0], H - py); w = min(ca.shape[1], W - px); M[py:py + h, px:px + w] = ca[:h, :w]; masks[tag] = M
    print(f'{tag}: head_w={hw} scale={s:.3f} head centre x={cx * W:.0f} placed at ({x},{y}) size={im2.size}')
canvas.alpha_composite(text)
final = canvas.convert('RGB'); final.save(out, quality=92, subsampling=0)
stem = os.path.splitext(out)[0]   # not out.replace('.jpg', ...): a name without a lowercase .jpg would overwrite the thumbnail itself
final.resize((960, 540), Image.LANCZOS).save(stem + '_prev.jpg', quality=72)
final.crop((1180, 40, 1920, 460)).resize((740, 420), Image.LANCZOS).save(stem + '_zoom.jpg', quality=70)   # David's hairline
print(out, os.path.getsize(out), 'bytes')
# --- gap check: the type never touches a face
if os.path.exists('text_boxes.json'):
    worst = 9999
    for e in json.load(open('text_boxes.json')):
        b = e['box']
        cols = np.where(masks['guest'][b[1]:b[3] + 1, :].any(0))[0]; gl = b[0] - cols[-1] if len(cols) else 9999
        cols = np.where(masks['david'][b[1]:b[3] + 1, :].any(0))[0]; gr = cols[0] - b[2] if len(cols) else 9999
        worst = min(worst, gl, gr)
        print(f'gap "{e["line"]}": guest {gl}px, David {gr}px')
    print(f'min gap {worst}px -> ' + ('OK' if worst >= MIN_GAP else f'TOO CLOSE (spec >= {MIN_GAP}px): move the type with THUMB_TEXT_DX toward the side with more room, then shrink the text width (with THUMB_MATCH_EP63=1 the face positions are fixed)'))
else:
    print('text_boxes.json missing -- run thumb_layers.py first; gap check skipped')
