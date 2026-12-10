"""Background + type block + LO8F badge for the DOAC-style guest thumbnail.

Usage (in the Higgsfield sandbox, cwd = the thumb folder):
    python3 thumb_layers.py '$25 Million' 'Raised With' 'No VCs' 2 0.42     (single quotes: in double quotes the shell eats $25)
Arguments: three lines, 0-based index of the line on the red bar, max text width
as a fraction of the frame width (start at 0.40 with THUMB_WEIGHT=900; the rule for longer lines is in references/thumbnail.md).
Writes bg.png (1920x1080 near-black with radial falloff), text.png (RGBA type
layer with badge), text_boxes.json (per-line boxes for the gap check in
thumb_compose.py) and prev_text.jpg; prints the font size and block bounds.
Spec: Montserrat ExtraBold, Title Case, pure white, line height 1.08 em, block
vertically centred; red bar rgb(210,72,59) with 0.14 em / 0.08 em padding;
badge at (2.5% W, 4% H), 8.5% H tall.
"""
from PIL import Image, ImageDraw, ImageFont
import sys, json
W, H = 1920, 1080
FONT = '/usr/share/fonts/truetype/higgsfield/Montserrat-ExtraBold.ttf'
# Added Nov 30 2026 (rebuild): THUMB_WEIGHT=900 gives Montserrat Black, the "bigger and bolder" title David asked for on
# episode 63. The sandbox ships only ExtraBold, so any other weight comes from the variable font, fetched once.
import os, subprocess
WEIGHT = int(os.environ.get('THUMB_WEIGHT', '800'))
DX = int(os.environ.get('THUMB_TEXT_DX', '0'))   # added Nov 30 2026: shift the headline sideways, in px (episode 63 sat about 100 px right of centre)
VAR = '/home/user/fonts/montserrat/Montserrat-Var.ttf'
def load(sz):
    if WEIGHT == 800 and os.path.exists(FONT): return ImageFont.truetype(FONT, sz)
    if not os.path.exists(VAR):
        os.makedirs(os.path.dirname(VAR), exist_ok=True)
        subprocess.run(['curl', '-fsSL', '-o', VAR, 'https://github.com/google/fonts/raw/main/ofl/montserrat/Montserrat%5Bwght%5D.ttf'], check=True)
    f = ImageFont.truetype(VAR, sz); f.set_variation_by_axes([WEIGHT]); return f
# --- background: near-black with subtle radial falloff
bg = Image.new('RGB', (W, H), (23, 24, 25))
grad = Image.radial_gradient('L').resize((int(W * 1.6), int(H * 1.6)))  # 0 centre -> 255 edge
grad = grad.crop(((grad.width - W) // 2, (grad.height - H) // 2, (grad.width - W) // 2 + W, (grad.height - H) // 2 + H))
dark = Image.new('RGB', (W, H), (10, 10, 11))
bg = Image.composite(dark, bg, grad.point(lambda v: int(v * 0.75)))
bg.save('bg.png')
# --- text layer
lines = sys.argv[1:4] if len(sys.argv) >= 4 else ['$25 Million', 'Raised With', 'No VCs']
boxed = int(sys.argv[4]) if len(sys.argv) >= 5 else 2        # index of boxed line
maxw = float(sys.argv[5]) if len(sys.argv) >= 6 else 0.42    # text block width as a fraction of W
layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
size = 150
def widths(sz):
    f = load(sz); return [d.textbbox((0, 0), t, font=f) for t in lines], f
while True:
    bbs, f = widths(size)
    if max(b[2] - b[0] for b in bbs) <= int(W * maxw): break
    if size < 80: print('WARNING: a headline line is still wider than the text block at', size, 'px: shorten it'); break
    size -= 4
lh = int(size * 1.08)
total = lh * len(lines)
top = int(H * 0.5 - total / 2) + int(size * 0.05)
boxes = []
for i, t in enumerate(lines):
    bb = d.textbbox((0, 0), t, font=f); tw = bb[2] - bb[0]
    x = W // 2 + DX - tw // 2 - bb[0]; y = top + i * lh - bb[1]
    box = [x + bb[0], y + bb[1], x + bb[2], y + bb[3]]
    if i == boxed:
        pad_x, pad_y = int(size * 0.14), int(size * 0.08)
        box = [box[0] - pad_x, box[1] - pad_y, box[2] + pad_x, box[3] + pad_y]
        d.rectangle(box, fill=(210, 72, 59, 255))
    d.text((x, y), t, font=f, fill=(255, 255, 255, 255))
    boxes.append({'line': t, 'box': box})
# --- badge
bf = load(int(H * 0.052)); btxt = 'LO8F'
bb = d.textbbox((0, 0), btxt, font=bf); bw = bb[2] - bb[0] + int(H * 0.05); bh = int(H * 0.085)
bx, by = int(W * 0.025), int(H * 0.04)
d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=int(bh * 0.18), fill=(255, 255, 255, 255))
d.text((bx + bw // 2 - (bb[2] - bb[0]) // 2 - bb[0], by + bh // 2 - (bb[3] - bb[1]) // 2 - bb[1]), btxt, font=bf, fill=(17, 17, 17, 255))
layer.save('text.png')
json.dump(boxes, open('text_boxes.json', 'w'))
print('weight', WEIGHT, 'font size', size, 'line h', lh, 'block top', top, 'bottom', top + total, 'width', f'{(max(b["box"][2] for b in boxes) - min(b["box"][0] for b in boxes)) / W:.0%}')
prev = bg.copy(); prev.paste(layer, (0, 0), layer); prev.resize((960, 540)).save('prev_text.jpg', quality=80)
