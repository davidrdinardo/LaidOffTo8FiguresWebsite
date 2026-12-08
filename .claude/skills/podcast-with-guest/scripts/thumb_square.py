"""Square 3000x3000 cover in the guest-thumbnail style, for the Spotify upload.

Usage (in the Higgsfield sandbox, cwd = the thumb folder, AFTER thumb_compose.py):
    python3 thumb_square.py 'Every Rule' 'You Follow' 'Is Optional' 2 lo8f-epNN-spotify-cover.jpg     (single quotes, as for thumb_layers.py)
Arguments: the same three lines and 0-based index of the red-bar line given to thumb_layers.py, then the output JPEG.
Reads guest_prep.png and david_prep.png, the cleaned, mirrored and graded cut-outs thumb_compose.py leaves behind, so the
faces are exactly the ones on the 16:9 thumbnail. THUMB_WEIGHT is honoured the same way as in thumb_layers.py.

Layout, measured off the episode 63 cover David was given on Oct 29 2026 (the script that made that one was lost; this one
was written on Nov 30 2026 to match it): headline on top (block centred at 24 % H, widest line at most 76 % W), guest
lower-left (head centre 21 % W, head top 42 % H), David lower-right (86 % W, 47 % H), head width 34 % W, "LO8F" badge
bottom-centre. THUMB_SQUARE_RIGHT='0.79,0.45' (and THUMB_SQUARE_LEFT) move a head: a face looking straight at the
camera is cut through at 86 % W, so episode 69's two frontal faces used 0.79,0.45 on the right. Writes the JPEG (under Spotify's 3 MB limit) and <out>_prev.jpg (750x750) to look at through image_paths.
"""
import sys, os, subprocess
from PIL import Image, ImageDraw, ImageFont
import numpy as np

S = 3000
lines, boxed, out = sys.argv[1:4], int(sys.argv[4]), sys.argv[5]
FONT = '/usr/share/fonts/truetype/higgsfield/Montserrat-ExtraBold.ttf'
WEIGHT = int(os.environ.get('THUMB_WEIGHT', '800'))
VAR = '/home/user/fonts/montserrat/Montserrat-Var.ttf'
def load(sz):
    if WEIGHT == 800 and os.path.exists(FONT): return ImageFont.truetype(FONT, sz)
    if not os.path.exists(VAR):
        os.makedirs(os.path.dirname(VAR), exist_ok=True)
        subprocess.run(['curl', '-fsSL', '-o', VAR, 'https://github.com/google/fonts/raw/main/ofl/montserrat/Montserrat%5Bwght%5D.ttf'], check=True)
    f = ImageFont.truetype(VAR, sz); f.set_variation_by_axes([WEIGHT]); return f

# background: the same near-black with a radial falloff as the 16:9 thumbnail
bg = Image.new('RGB', (S, S), (23, 24, 25))
grad = Image.radial_gradient('L').resize((int(S * 1.6), int(S * 1.6)))
o = (grad.width - S) // 2; grad = grad.crop((o, o, o + S, o + S))
canvas = Image.composite(Image.new('RGB', (S, S), (10, 10, 11)), bg, grad.point(lambda v: int(v * 0.75))).convert('RGBA')

def head(im):   # top row and width of the head band, as thumb_compose.py measures them
    op = np.array(im)[:, :, 3] > 8
    rows = np.where(op.any(1))[0]; top, hh = rows[0], rows[-1] - rows[0]
    cols = np.where(op[top + int(0.06 * hh):top + int(0.26 * hh), :].any(0))[0]
    return top, cols[0], cols[-1]

def spot(name, default):   # THUMB_SQUARE_LEFT / THUMB_SQUARE_RIGHT = 'centre x,head top' as fractions of the cover
    v = os.environ.get(name); return tuple(float(t) for t in v.split(',')) if v else default
for path, (cx, toph) in (('guest_prep.png', spot('THUMB_SQUARE_LEFT', (0.21, 0.42))), ('david_prep.png', spot('THUMB_SQUARE_RIGHT', (0.86, 0.47)))):
    im = Image.open(path).convert('RGBA')
    top, c0, c1 = head(im)
    s = S * 0.34 / (c1 - c0)
    im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    top, c0, c1 = head(im)
    x, y = int(cx * S - (c0 + c1) / 2), int(toph * S - top)
    crop = im.crop((max(0, -x), max(0, -y), im.width, im.height))
    canvas.alpha_composite(crop, (max(0, x), max(0, y)))
    print(f'{path}: scale {s:.3f}, placed at ({x},{y})' + ('' if y + im.height >= S else f'  WARNING: ends {S - y - im.height}px above the bottom edge'))

d = ImageDraw.Draw(canvas)
size = int(S * 0.112)
while True:
    f = load(size); bbs = [d.textbbox((0, 0), t, font=f) for t in lines]
    if max(b[2] - b[0] for b in bbs) <= int(S * 0.76): break
    if size < 150: print('WARNING: a headline line is still wider than the cover at', size, 'px: shorten it'); break
    size -= 6
lh = int(size * 1.12); top = int(S * 0.24 - lh * len(lines) / 2) + int(size * 0.05)
for i, t in enumerate(lines):
    bb = d.textbbox((0, 0), t, font=f); tw = bb[2] - bb[0]
    x = S // 2 - tw // 2 - bb[0]; y = top + i * lh - bb[1]
    if i == boxed:
        px, py = int(size * 0.14), int(size * 0.08)
        d.rectangle([x + bb[0] - px, y + bb[1] - py, x + bb[2] + px, y + bb[3] + py], fill=(210, 72, 59, 255))
    d.text((x, y), t, font=f, fill=(255, 255, 255, 255))
bf = load(int(S * 0.040)); bb = d.textbbox((0, 0), 'LO8F', font=bf)
bw, bh = bb[2] - bb[0] + int(S * 0.045), int(S * 0.066); bx, by = S // 2 - bw // 2, int(S * 0.910)
d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=int(bh * 0.18), fill=(255, 255, 255, 255))
d.text((bx + bw // 2 - (bb[2] - bb[0]) // 2 - bb[0], by + bh // 2 - (bb[3] - bb[1]) // 2 - bb[1]), 'LO8F', font=bf, fill=(17, 17, 17, 255))

final = canvas.convert('RGB')
for q in (92, 88, 84, 80):
    final.save(out, quality=q, subsampling=0)
    if os.path.getsize(out) < 2_900_000: break
if os.path.getsize(out) >= 2_900_000: print('WARNING: still', os.path.getsize(out), 'bytes at quality 80: over Spotify\'s 3 MB limit, reduce it by hand')
final.resize((750, 750), Image.LANCZOS).save(os.path.splitext(out)[0] + '_prev.jpg', quality=74)
print(out, final.size, os.path.getsize(out), 'bytes, quality', q, 'weight', WEIGHT, 'font', size)
