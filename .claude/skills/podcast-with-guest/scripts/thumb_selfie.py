"""Thumbnail whose two faces both come from ONE phone photo (frontal faces, warm indoor light). Written for episode 69
(Dec 7 2026: two guests, no frames from the recording). thumb_compose.py places faces on the episode 63 face boxes, which were
measured on studio close-ups turned toward each other; two frontal faces from a selfie need their own size and position, and a
phone photo needs its colour levelled. Same layers as thumb_compose.py, plus: size and position given per side, the phone's
warm cast pulled to neutral, the upscaled skin blended with the photo's own pixels, uneven light evened out, each face
levelled to the brightness and colour of the approved thumbnails, the cut-out edge pulled in (phone photos leave a light
fringe), the cut-out faded where it runs into the straight side of its crop, and a light grain.

Run in the thumb folder AFTER thumb_layers.py and one run of thumb_compose.py with the left-hand crop as the guest and the
right-hand crop as "david" (that run writes bg.png, text.png, text_boxes.json and the cleaned cut-outs guest_prep.png and
david_prep.png; its own JPEG is thrown away). Also needs g_left.png and g_right.png, the two crops of the photo that went
into the upscaler, in the same folder.
usage: python3 thumb_selfie.py <out.jpg> <blend 0..1 of the photo's own pixels> <Lh Lcx Ley> <Rh Rcx Rey>
       Lh/Rh = face-box height as a fraction of the 1080 height, cx = face centre as a fraction of the width, ey = eye line
       as a fraction of the height. Episode 69: 0.22  0.52 0.125 0.467  0.50 0.885 0.40
env: FACE_V (target brightness of the face, default 126), FACE_S (target saturation, default 104), EDGE (px pulled in at
     full size, default 6), SHARP (default 0.5), CHROMA (how much the colour is evened out, default 0.55), OPEN (default 41)
Writes <out>.jpg, <out>_prev.jpg, <out>_zoom.jpg and overwrites guest_prep.png / david_prep.png with the toned cut-outs, which
thumb_square.py then reads (the untouched ones are kept as *_prep_orig.png, so the script can be run again)."""
import sys, json, os, shutil
import numpy as np, cv2
from PIL import Image, ImageEnhance, ImageFilter
W, H = 1920, 1080
out = sys.argv[1]; BLEND = float(sys.argv[2]); L = [float(v) for v in sys.argv[3:6]]; R = [float(v) for v in sys.argv[6:9]]
FACE_V = float(os.environ.get('FACE_V', 126)); FACE_S = float(os.environ.get('FACE_S', 104))
EDGE = int(os.environ.get('EDGE', 6)); SHARP = float(os.environ.get('SHARP', 0.5))
CHROMA = float(os.environ.get('CHROMA', 0.55)); OPEN = int(os.environ.get('OPEN', 41))
rng = np.random.default_rng(7)

def face_rect(im):
    rgb = np.array(Image.alpha_composite(Image.new('RGBA', im.size, (23, 24, 25, 255)), im).convert('RGB'))
    k = 1000 / max(rgb.shape[:2]); small = cv2.resize(rgb, None, fx=k, fy=k)
    det = cv2.FaceDetectorYN.create('/home/user/models/yunet.onnx', '', (small.shape[1], small.shape[0]), 0.6, 0.3, 50)
    _, f = det.detect(cv2.cvtColor(small, cv2.COLOR_RGB2BGR)); return max(f, key=lambda r: r[2] * r[3]) / k

def face_box(im):
    f = face_rect(im); return f[3], f[0] + f[2] / 2, (f[5] + f[7]) / 2

def skin(im):
    f = face_rect(im); x, y, w, h = [int(v) for v in f[:4]]
    roi = np.asarray(im.convert('RGB'))[y + h // 5:y + h * 4 // 5, x + w // 5:x + w * 4 // 5]
    hsv = cv2.cvtColor(roi, cv2.COLOR_RGB2HSV); return hsv[..., 2].mean(), hsv[..., 1].mean()

def tone(im, src):
    """im: prepared cut-out (RGBA, upscaled pixels); src: the photo crop it came from."""
    a = im.getchannel('A'); up = np.asarray(im.convert('RGB')).astype(np.float32)
    o = Image.open(src).convert('RGB').resize(im.size, Image.LANCZOS)
    rgb = up * (1 - BLEND) + np.asarray(o).astype(np.float32) * BLEND
    rgb[..., 0] *= 0.965; rgb[..., 2] *= 1.07                       # warm phone cast toward neutral
    if CHROMA:                                                        # even out the mixed light (orange patches) without touching detail
        lab = cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_RGB2LAB).astype(np.float32)
        m = (np.asarray(a).astype(np.float32) / 255); sg = im.height / 38
        den = cv2.GaussianBlur(m, (0, 0), sg) + 1e-3
        for ch in (1, 2):
            sm = cv2.GaussianBlur(lab[..., ch] * m, (0, 0), sg) / den
            lab[..., ch] = lab[..., ch] * (1 - CHROMA) + sm * CHROMA
        rgb = cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB).astype(np.float32)
    res = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)); res.putalpha(a)
    for _ in range(3):                                                # level the face to the approved thumbnails
        v, s = skin(res); a2 = res.getchannel('A'); c = res.convert('RGB')
        gv = float(np.clip(FACE_V / v, 0.75, 1.7)); x = np.asarray(c).astype(np.float32) / 255
        x = 1 - (1 - x) ** gv if gv > 1 else x * gv                   # lift without clipping the highlights
        c = Image.fromarray(np.clip(x * 255, 0, 255).astype(np.uint8))
        v2, s2 = skin(Image.merge('RGBA', (*c.split(), a2)))
        c = ImageEnhance.Color(c).enhance(float(np.clip(FACE_S / s2, 0.7, 1.5)))
        res = Image.merge('RGBA', (*c.split(), a2))
    c = ImageEnhance.Contrast(res.convert('RGB')).enhance(1.06)
    if SHARP: c = c.filter(ImageFilter.UnsharpMask(radius=3, percent=int(SHARP * 100), threshold=2))
    if EDGE:                                                          # pull the edge in and feather it
        al = cv2.morphologyEx(np.asarray(a), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (OPEN, OPEN)))   # drop thin spikes of hair
        al = cv2.erode(al, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * EDGE + 1, 2 * EDGE + 1)))
        a = Image.fromarray(cv2.GaussianBlur(al, (0, 0), EDGE / 2.5))
    al = np.asarray(a).astype(np.float32); h, w = al.shape           # where the cut-out runs into the straight side of the crop, fade it out
    ramp = np.clip(np.arange(w) / (0.16 * w), 0, 1); k = (0, int(h * 0.03) * 2 + 1)
    for touch, r in ((al[:, :3].max(1) > 128, ramp), (al[:, -3:].max(1) > 128, ramp[::-1])):
        t = touch.astype(np.float32); t[:int(h * 0.45)] = 0          # never above the chin
        t = cv2.GaussianBlur(t[:, None], (1, k[1]), 0)[:, 0]
        al = al * (1 - t[:, None] * (1 - r[None, :]))
    a = Image.fromarray(al.astype(np.uint8))
    res = Image.merge('RGBA', (*c.split(), a)); print('  levelled: V %.0f S %.0f' % skin(res)); return res

for tag in ('guest', 'david'):                                    # keep the untouched cut-outs, so a second run starts from them
    if not os.path.exists(f'{tag}_prep_orig.png'): shutil.copy(f'{tag}_prep.png', f'{tag}_prep_orig.png')
canvas = Image.open('bg.png').convert('RGBA'); text = Image.open('text.png').convert('RGBA'); masks = {}
for tag, src, (th, tcx, tey) in (('guest', 'g_left.png', L), ('david', 'g_right.png', R)):
    im = tone(Image.open(f'{tag}_prep_orig.png'), src); im.save(f'{tag}_prep.png')      # thumb_square.py reads these
    fh, fcx, fey = face_box(im); s = th * H / fh
    im2 = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    arr = np.asarray(im2).astype(np.float32)                                              # light grain so it reads as footage
    g = rng.normal(0, 4.0, (im2.height // 3 + 1, im2.width // 3 + 1)).astype(np.float32)
    g = cv2.resize(g, (im2.width, im2.height), interpolation=cv2.INTER_CUBIC)
    arr[..., :3] = np.clip(arr[..., :3] + g[..., None], 0, 255); im2 = Image.fromarray(arr.astype(np.uint8))
    x = int(tcx * W - fcx * s); y = int(tey * H - fey * s)
    crop = im2.crop((max(0, -x), max(0, -y), im2.width, im2.height)); px, py = max(0, x), max(0, y)
    canvas.alpha_composite(crop, (px, py))
    M = np.zeros((H, W), bool); ca = np.array(crop)[:, :, 3] > 8
    h = min(ca.shape[0], H - py); w = min(ca.shape[1], W - px); M[py:py + h, px:px + w] = ca[:h, :w]; masks[tag] = M
    print(f'{tag}: face {fh * s:.0f} px tall, box centre x {tcx * W:.0f}, eyes y {tey * H:.0f}, bottom of cut-out at y {y + im2.height} (must be >= {H})')
canvas.alpha_composite(text); final = canvas.convert('RGB'); final.save(out, quality=92, subsampling=0)
stem = os.path.splitext(out)[0]
final.resize((960, 540), Image.LANCZOS).save(stem + '_prev.jpg', quality=78)
z = Image.new('RGB', (1210, 600)); z.paste(final.crop((0, 150, 600, 750)), (0, 0)); z.paste(final.crop((1320, 100, 1920, 700)), (610, 0)); z.save(stem + '_zoom.jpg', quality=80)
worst = 9999
for e in json.load(open('text_boxes.json')):
    b = e['box']
    cols = np.where(masks['guest'][b[1]:b[3] + 1, :].any(0))[0]; gl = b[0] - cols[-1] if len(cols) else 9999
    cols = np.where(masks['david'][b[1]:b[3] + 1, :].any(0))[0]; gr = cols[0] - b[2] if len(cols) else 9999
    worst = min(worst, gl, gr); print(f'gap "{e["line"]}": left {gl}px, right {gr}px')
print(f'min gap {worst}px -> ' + ('OK' if worst >= 60 else 'TOO CLOSE'), '|', out, os.path.getsize(out), 'bytes')
