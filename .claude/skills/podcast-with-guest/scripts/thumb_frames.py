"""Frames for the thumbnail and the carousel, straight from the full recording (one mp4 in the sandbox).

usage:
  python3 thumb_frames.py sheet    <full.mp4> <start s> <end s> <step s> <sheet.jpg>
        A time-stamped contact sheet of a stretch, to choose moments by eye (guest mid-sentence, David listening with a
        hand at his temple). Keep it to about 40 frames; the sheet is written under 240 KB, so two fit one image_paths call.
  python3 thumb_frames.py crop     <full.mp4> <t s> <out.png> [exact]
        The sharpest frame within 0.4 s of t (sharpness measured inside the face, found with the face model), cropped
        800x760 around head and shoulders: the input the thumbnail recipe expects for upscale_image. Prints the time it
        took, the face box and the face width (a face under about 350 px wide needs the upscaler).
        LOOK AT THE CROP: the sharpest frame can be a blink or a half-closed eye (it was, on the first test). Then run
        it again with another time, or with `exact` as a fifth argument to take the frame at exactly t.
  python3 thumb_frames.py closeup  <full.mp4> <t s> <out.jpg>
        A 4:5 portrait (864x1080) of whoever is on camera at t, centred on the face: the carousel's "closeup".
  python3 thumb_frames.py band     <left.png> <right.png> <band.jpg>
        Two crops side by side with a soft seam, about 2:1: the carousel's cover "band" when there is no selfie. Give them
        in the order the two people sat (on episode 68 David was on the left), so both look toward the middle.

Needs the face model that the clips bootstrap.sh fetches (/home/user/models/yunet.onnx). A frame with no face stops with
an error: the camera was on the wide shot or on the other person, so choose another time from the sheet.
"""
import sys, os, subprocess, tempfile
import numpy as np, cv2

MODEL = os.environ.get('YUNET', '/home/user/models/yunet.onnx')


def grab(src, t):
    """One frame of src at t seconds, as a BGR array (None when t is past the end)."""
    with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as fh: tmp = fh.name
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{max(0.0, t):.3f}', '-i', src, '-frames:v', '1', tmp])
    im = cv2.imread(tmp) if os.path.getsize(tmp) else None
    os.remove(tmp)
    return im


def face(im):
    """The biggest face in the frame as (x, y, w, h), or None."""
    h, w = im.shape[:2]
    det = cv2.FaceDetectorYN.create(MODEL, '', (w, h), 0.6, 0.3, 5)
    _, fc = det.detect(im)
    if fc is None: return None
    r = max(fc, key=lambda r: r[2] * r[3])
    return [int(v) for v in r[:4]]


def sharpest(src, t, exact=False):
    """(time, frame, face box) of the sharpest frame within 0.4 s of t; sharpness is the Laplacian variance inside the face."""
    best = None
    for dt in ([0.0] if exact else np.arange(-0.4, 0.41, 0.1)):
        im = grab(src, t + dt)
        if im is None: continue
        b = face(im)
        if b is None: continue
        x, y, w, h = b
        roi = cv2.cvtColor(im[max(0, y):y + h, max(0, x):x + w], cv2.COLOR_BGR2GRAY)
        v = cv2.Laplacian(roi, cv2.CV_64F).var()
        if best is None or v > best[0]: best = (v, t + dt, im, b)
    if best is None: sys.exit(f'no face within 0.4 s of {t} s: the camera is on the wide shot or cut away. Choose another time from the sheet.')
    return best[1], best[2], best[3]


def window(im, cx, top, w, h):
    """A w x h window with its top edge at `top` and centred on cx, pushed back inside the frame."""
    H, W = im.shape[:2]
    x0 = int(min(max(0, cx - w / 2), W - w)); y0 = int(min(max(0, top), H - h))
    return im[y0:y0 + h, x0:x0 + w], (x0, y0)


def save(path, im, params=None):
    """cv2.imwrite returns False instead of raising (a missing folder, a bad extension): make the folder and stop on failure."""
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    if not cv2.imwrite(path, im, params or []): sys.exit(f'could not write {path}')


cmd = sys.argv[1] if len(sys.argv) > 1 else ''
if cmd == 'sheet':
    src, t0, t1, step, out = sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), sys.argv[6]
    times = list(np.arange(t0, t1 + 1e-6, step))
    if len(times) > 64: sys.exit(f'{len(times)} frames is too many for one sheet: use a bigger step or a shorter stretch (about 40)')
    tiles = []
    for t in times:
        im = grab(src, t)
        if im is None: continue
        im = cv2.resize(im, (320, 180), interpolation=cv2.INTER_AREA)
        cv2.rectangle(im, (0, 0), (104, 24), (0, 0, 0), -1)
        cv2.putText(im, f'{t:.1f}s', (4, 17), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
        tiles.append(im)
    if not tiles: sys.exit('no frames in that stretch')
    cols = 6; blank = np.zeros_like(tiles[0])
    rows = [np.hstack((tiles[i:i + cols] + [blank] * cols)[:cols]) for i in range(0, len(tiles), cols)]
    sheet = np.vstack(rows)
    for q in (70, 60, 50, 42, 34, 28):                          # under 240 KB, so two sheets fit one image_paths call
        save(out, sheet, [cv2.IMWRITE_JPEG_QUALITY, q])
        if os.path.getsize(out) < 240_000: break
    print(f'wrote {out}: {len(tiles)} frames from {t0} to {t1} s every {step} s, {os.path.getsize(out) // 1024} KB')
elif cmd == 'crop':
    src, t, out = sys.argv[2], float(sys.argv[3]), sys.argv[4]
    tt, im, (x, y, w, h) = sharpest(src, t, exact=len(sys.argv) > 5 and sys.argv[5] == 'exact')
    if w < 150: print(f'WARNING: the face is only {w} px wide. This is the wide two-shot, not a close camera: choose another time.')
    # the face box runs from mid-forehead to chin: the hair starts about 0.45 of its height above it
    c, (x0, y0) = window(im, x + w / 2, y - 0.45 * h - 70, 800, 760)
    save(out, c)
    print(f'wrote {out}: frame at {tt:.1f} s, face box {w}x{h} at ({x},{y}), crop from ({x0},{y0}). '
          f'The face is {w} px wide: {"small, use upscale_image" if w < 350 else "large enough: keep these pixels and take only the edge of the cut-out from the upscaled copy"}.')
elif cmd == 'closeup':
    src, t, out = sys.argv[2], float(sys.argv[3]), sys.argv[4]
    tt, im, (x, y, w, h) = sharpest(src, t)
    H, W = im.shape[:2]; cw = int(H * 0.8)
    c, (x0, _) = window(im, x + w / 2, 0, cw, H)
    save(out, c, [cv2.IMWRITE_JPEG_QUALITY, 88])
    print(f'wrote {out}: {cw}x{H} from the frame at {tt:.1f} s (x from {x0}), {os.path.getsize(out) // 1024} KB')
elif cmd == 'band':
    a, b, out = cv2.imread(sys.argv[2]), cv2.imread(sys.argv[3]), sys.argv[4]
    if a is None or b is None: sys.exit('could not read one of the two crops: check both paths')
    hh = min(a.shape[0], b.shape[0])
    a = cv2.resize(a, (int(a.shape[1] * hh / a.shape[0]), hh)); b = cv2.resize(b, (int(b.shape[1] * hh / b.shape[0]), hh))
    ov = 60                                                    # the two pictures cross-fade over 60 px so there is no hard line
    wa, wb = a.shape[1], b.shape[1]
    band = np.zeros((hh, wa + wb - ov, 3), np.float32)
    band[:, :wa] = a; ramp = np.linspace(0, 1, ov, dtype=np.float32)[None, :, None]
    band[:, wa - ov:wa] = a[:, wa - ov:] * (1 - ramp) + b[:, :ov] * ramp
    band[:, wa:] = b[:, ov:]
    save(out, band.astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 86])
    print(f'wrote {out}: {band.shape[1]}x{hh} ({band.shape[1] / hh:.2f}:1), {os.path.getsize(out) // 1024} KB')
else:
    sys.exit(__doc__)
