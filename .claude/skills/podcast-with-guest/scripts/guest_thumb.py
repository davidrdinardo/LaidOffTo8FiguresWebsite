"""Guest-episode thumbnail in the look David approved on episodes 61 and 63 (the "Diary of a CEO" layout):
near-black background, the guest's head large at the LEFT edge, David's head large at the RIGHT edge, both cut out of real
frames of the recording, a three-line Title Case headline between them with ONE line on a red box, and the white "LO8F"
badge top-left. Nothing is generated: the faces are the real camera frames, so the likeness is always right.

usage:
  python3 guest_thumb.py <guest_frame> <david_frame> "Line 1|Line 2|Line 3" <red line number> <out.jpg> [options]

  <guest_frame>, <david_frame>  a still of each person from their close-up camera (1920x1080 frame grab, PNG or JPEG)
  "Line 1|Line 2|Line 3"        the headline, written exactly as it should read (Title Case). Two lines also work.
  <red line number>             which line sits on the red box (1, 2 or 3). Episodes 61 and 63 used the last line.
  <out.jpg>                     1920x1080 JPEG under 2 MB; <out>_preview.jpg (960x540) is written next to it.

options:
  --square <file.jpg>   also write the 3000x3000 cover (headline on top, both heads below, badge bottom-centre)
  --flip-guest / --flip-david   mirror a frame when that person is looking away from the middle of the picture
  --model <name>        rembg model for the cut-out (default u2net_human_seg; try isnet-general-use if hair is ragged)
  --hair <factor>       widen the oval kept around the GUEST's head (default 1.0; 1.3 for big hair or a hat)

Needs: rembg (pip install --target /home/user/pylib rembg, then PYTHONPATH=/home/user/pylib), opencv with the YuNet model
at /home/user/models/yunet.onnx (bootstrap.sh fetches it), and Montserrat ExtraBold (preinstalled in the Higgsfield sandbox).
Both are fetched here when missing. Look at the preview before using the file: read every word, check both faces.
"""
import argparse, os, subprocess, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BG = (20, 21, 23)        # the charcoal of the published episode 61/63 thumbnails (sampled: 19,20,22 to 22,22,22)
RED = (196, 60, 60)      # the box behind the red line, sampled from the published episode 63 thumbnail (194,60,61)
YUNET = '/home/user/models/yunet.onnx'
FONTS = ['/usr/share/fonts/truetype/higgsfield/Montserrat-ExtraBold.ttf', '/home/user/fonts/montserrat/Montserrat-ExtraBold.ttf']

# Where things sit, as fractions of the canvas. Measured on the published episode 63 thumbnail (wide) and its square cover.
LAYOUTS = {
    # face_h is the height of the face-detector box for (guest, David); guest/david are (face centre x, eye line y)
    'wide':   dict(size=(1920, 1080), face_h=(0.578, 0.534), guest=(0.092, 0.467), david=(0.916, 0.388), text_cy=0.505, font=0.109,
                   fit_gap=True, badge=(0.025, 0.039, 0.134, 0.122), min_font=0.078),
    'square': dict(size=(3000, 3000), face_h=(0.43, 0.43), guest=(0.20, 0.675), david=(0.88, 0.645), text_cy=0.24, font=0.102,
                   fit_gap=False, badge=(0.415, 0.908, 0.585, 0.978), min_font=0.070),
}


def font(px):
    for f in FONTS:
        if os.path.exists(f):
            return ImageFont.truetype(f, int(px))
    os.makedirs(os.path.dirname(FONTS[1]), exist_ok=True)   # not in this sandbox: take the variable font and set weight 800
    var = FONTS[1].replace('-ExtraBold', '-Var')
    if not os.path.exists(var):
        subprocess.run(['curl', '-fsSL', '-o', var, 'https://github.com/google/fonts/raw/main/ofl/montserrat/Montserrat%5Bwght%5D.ttf'], check=True)
    f = ImageFont.truetype(var, int(px)); f.set_variation_by_axes([800]); return f


def find_face(rgb):
    """largest face in the frame -> (x, y, w, h, eye_y, centre_x) in pixels"""
    if not os.path.exists(YUNET):
        os.makedirs(os.path.dirname(YUNET), exist_ok=True)
        subprocess.run(['curl', '-fsSL', '-o', YUNET, 'https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx'], check=True)
    h, w = rgb.shape[:2]
    det = cv2.FaceDetectorYN.create(YUNET, '', (w, h), 0.6, 0.3, 50)
    _, faces = det.detect(cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR))
    if faces is None or len(faces) == 0:
        raise SystemExit('no face found in a frame: pick a frame where the person faces the camera')
    f = max(faces, key=lambda r: r[2] * r[3])
    return f[0], f[1], f[2], f[3], (f[5] + f[7]) / 2, f[0] + f[2] / 2


def cut_out(path, flip, session, hair=1.0):
    from rembg import remove
    im = Image.open(path).convert('RGB')
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    rgba = remove(im, session=session, post_process_mask=True)
    face = find_face(np.asarray(im))
    a = np.asarray(rgba.getchannel('A')).copy()
    # Keep only the person. The matting model also keeps things that touch the head (a plant on the shelf behind the guest
    # came through on the first test), so: keep only an oval around the head above the eyes (--hair widens it), break thin bridges, keep the blob with the face.
    x, y, w, h = [int(v) for v in face[:4]]
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    head = ((xx - (x + w / 2)) / (0.80 * w * hair)) ** 2 + ((yy - (y + 0.45 * h)) / (0.67 * h * hair)) ** 2 <= 1
    a[(yy < y + 0.2 * h) & ~head] = 0          # above the eyes, nothing outside an oval around the head survives
    solid = cv2.morphologyEx((a > 100).astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (max(9, w // 6),) * 2))
    n, lab = cv2.connectedComponents(solid)
    keep = lab[min(a.shape[0] - 1, y + h // 2), min(a.shape[1] - 1, x + w // 2)]
    if keep:
        person = cv2.dilate((lab == keep).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (max(9, w // 6) + 6,) * 2))
        a[person == 0] = 0
    alpha = Image.fromarray(a).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))   # no light halo
    rgba.putalpha(alpha)
    return rgba, face


def place(canvas, mask, rgba, face, spot, face_h):
    """scale the cut-out so the face is face_h tall and put the eyes at spot; returns nothing, draws on canvas and mask"""
    W, H = canvas.size
    x, y, w, h, eye_y, cx = face
    s = face_h * H / h
    big = rgba.resize((round(rgba.width * s), round(rgba.height * s)), Image.LANCZOS)
    if s > 1.3:
        big = big.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    ox, oy = round(spot[0] * W - cx * s), round(spot[1] * H - eye_y * s)
    canvas.paste(big, (ox, oy), big)
    mask.paste(big.getchannel('A'), (ox, oy), big.getchannel('A'))
    if oy + big.height < H:
        print(f'WARNING: a cut-out ends {H - oy - big.height}px above the bottom edge; choose a frame that shows more of the body')
    return s


def headline(canvas, mask, lines, red, L):
    W, H = canvas.size
    d = ImageDraw.Draw(canvas)
    m = np.asarray(mask) > 40

    def rows(px):   # y of each line's centre, with a little extra air around the red box
        gaps = [1.085 * px + (0.11 * px if (i + 1 == red or i + 2 == red) else 0) for i in range(len(lines) - 1)]
        ys = [0.0]
        for g in gaps:
            ys.append(ys[-1] + g)
        top = L['text_cy'] * H - ys[-1] / 2
        return [top + v for v in ys]

    px = L['font'] * H
    while True:
        f = font(px); pad = 0.19 * px; ys = rows(px)
        if L['fit_gap']:   # wide: the clear space between the two people on the rows the text uses
            cols = m[max(0, int(ys[0] - 0.7 * px)):int(ys[-1] + 0.7 * px)].any(axis=0)
            left = int(np.max(np.where(cols[:W // 2])[0])) if cols[:W // 2].any() else 0
            right = int(W // 2 + np.min(np.where(cols[W // 2:])[0])) if cols[W // 2:].any() else W
        else:
            left, right = int(0.06 * W), int(0.94 * W)
        room = right - left - int(0.02 * W)
        widest = max(d.textlength(t, font=f) for t in lines) + 2 * pad
        if widest <= room or px <= L['min_font'] * H:
            break
        px -= 2
    if widest > room:
        print(f'WARNING: the headline is {widest:.0f}px wide and the gap is {room}px: shorten a line or pick tighter frames')
    cx = (left + right) / 2
    cap = 0.70 * px
    for i, t in enumerate(lines):
        tw = d.textlength(t, font=f)
        if i + 1 == red:
            d.rectangle([cx - tw / 2 - pad, ys[i] - 0.615 * px, cx + tw / 2 + pad, ys[i] + 0.615 * px], fill=RED)
        d.text((cx, ys[i] + cap / 2), t, font=f, fill=(255, 255, 255), anchor='ms')
    return int(px), left, right


def badge(canvas, L):
    W, H = canvas.size
    x0, y0, x1, y1 = L['badge'][0] * W, L['badge'][1] * H, L['badge'][2] * W, L['badge'][3] * H
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle([x0, y0, x1, y1], radius=(y1 - y0) * 0.22, fill=(255, 255, 255))
    px = (y1 - y0) * 0.56
    d.text(((x0 + x1) / 2, (y0 + y1) / 2 + 0.35 * px), 'LO8F', font=font(px), fill=(0, 0, 0), anchor='ms')


def build(kind, guest, david, lines, red, out):
    L = LAYOUTS[kind]
    canvas = Image.new('RGB', L['size'], BG); mask = Image.new('L', L['size'], 0)
    for (rgba, face), spot, fh in ((guest, L['guest'], L['face_h'][0]), (david, L['david'], L['face_h'][1])):
        s = place(canvas, mask, rgba, face, spot, fh)
        soft = 2.6 * L['size'][1] / 1080 * (0.555 / fh) ** -1   # the same source sharpness the wide layout tolerates
        print(f'{kind}: face scaled x{s:.2f}' + ('  (large enlargement: it will look soft, use a closer frame)' if s > soft else ''))
    px, left, right = headline(canvas, mask, lines, red, L)
    badge(canvas, L)
    for q in (92, 88, 84, 80, 75, 70):
        canvas.save(out, 'JPEG', quality=q, optimize=True)
        if os.path.getsize(out) < 2_000_000:
            break
    pv = os.path.splitext(out)[0] + '_preview.jpg'
    canvas.resize((960, 960 * L['size'][1] // L['size'][0]), Image.LANCZOS).save(pv, 'JPEG', quality=80)
    print(f'{out} {canvas.size} {os.path.getsize(out)} bytes q{q}, headline {px}px between x={left} and x={right}; preview {pv}')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('guest'); ap.add_argument('david'); ap.add_argument('lines'); ap.add_argument('red', type=int); ap.add_argument('out')
    ap.add_argument('--square'); ap.add_argument('--flip-guest', action='store_true'); ap.add_argument('--flip-david', action='store_true')
    ap.add_argument('--model', default='u2net_human_seg')
    ap.add_argument('--hair', type=float, default=1.0, help='widen the head oval for big hair or a hat, e.g. 1.3')
    a = ap.parse_args()
    lines = [t.strip() for t in a.lines.split('|') if t.strip()]
    if not 2 <= len(lines) <= 3 or not 1 <= a.red <= len(lines):
        raise SystemExit('give two or three lines separated by | and a red line number that exists')
    try:
        from rembg import new_session
    except ImportError:
        raise SystemExit('rembg is missing: pip install --target /home/user/pylib rembg, then run with PYTHONPATH=/home/user/pylib')
    session = new_session(a.model)
    guest = cut_out(a.guest, a.flip_guest, session, a.hair); david = cut_out(a.david, a.flip_david, session)
    build('wide', guest, david, lines, a.red, a.out)
    if a.square:
        build('square', guest, david, lines, a.red, a.square)
