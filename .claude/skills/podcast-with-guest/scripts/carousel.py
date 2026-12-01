"""The LinkedIn and Instagram carousel for a guest episode: ten slides in the approved editorial look.

usage: python3 carousel.py <spec.json> <outdir>
needs: Pillow, img2pdf (pip install img2pdf), the Liberation and DejaVu fonts (preinstalled in cloud sessions).

Rebuilt on Dec 1 2026 from references/carousel.md after the first generator was lost. The look: near-black #0e0e0e,
white text, true red #e0241b, a mono letterspaced header and footer on every slide. Cover: a soft black-and-white band of
the photo, the first name in serif italic, the SURNAME in red serif bold, a four-line lead (two red, two white).
Slides 01-08: red bold headline (56 px), upright white body (38 px), odd slides over a faded close-up of the guest,
even slides solid with a large faint numeral.
Slide 10: one white quote and the call to action. Everything is drawn at twice the size (2160x2700) because 1080 px
slides read as blurry on LinkedIn, and the PDF is built by img2pdf from JPEGs (LinkedIn rejected Pillow's own PDF).

spec.json (keep it OUTSIDE the repo until the episode is public):
{ "ep": 68, "first": "First", "surname": "SURNAME", "footer": "FIRST SURNAME × DAVID DINARDO",
  "band": "selfie_band.jpg",            two faces, about 2:1 wide; cropped to the cover band
  "closeup": "guest_closeup.jpg",       4:5 portrait of the guest for the odd slides
  "lead_red": ["line 1", "line 2"], "lead_white": ["line 3", "line 4"],     about 44 characters a line
  "lessons": [{"head": "Headline", "body": "Paragraph. Blank line = new paragraph."}, ... 8 of them],
  "quote": "The closing quote.", "quote_by": "FIRST SURNAME", "cta": ["line", "line"] }
Writes <outdir>/slide-01.jpg .. slide-10.jpg (2160x2700), <outdir>/instagram/slide-NN.jpg (1080x1080, the slide on a
matching near-black square), <outdir>/carousel.pdf and <outdir>/sheet.jpg (all ten, small, to look at).
"""
import sys, os, json
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance, ImageFilter

spec = json.load(open(sys.argv[1])); out = sys.argv[2]; base = os.path.dirname(os.path.abspath(sys.argv[1]))
os.makedirs(out + '/instagram', exist_ok=True)
S = 2; W, H = 1080 * S, 1350 * S; M = 84 * S
BG, WHITE, RED, GREY = (14, 14, 14), (255, 255, 255), (224, 36, 27), (150, 150, 150)
F = '/usr/share/fonts/truetype/'
def font(name, px): return ImageFont.truetype(F + name, px * S)
SERIF_B = 'liberation/LiberationSerif-Bold.ttf'; SERIF_I = 'liberation/LiberationSerif-Italic.ttf'
SANS = 'liberation/LiberationSans-Regular.ttf'; SANS_B = 'liberation/LiberationSans-Bold.ttf'; MONO = 'liberation/LiberationMono-Regular.ttf'
COVER = 'dejavu/DejaVuSerif-Bold.ttf'

def tracked(d, xy, text, f, fill, track, anchor='l'):
    """mono text with letterspacing; anchor 'l' or 'r'."""
    widths = [d.textlength(c, font=f) for c in text]; total = sum(widths) + track * S * (len(text) - 1)
    x = xy[0] - (total if anchor == 'r' else 0)
    for c, w in zip(text, widths):
        d.text((x, xy[1]), c, font=f, fill=fill); x += w + track * S

def wrap(d, text, f, width):
    lines = []
    for para in text.split('\n'):
        cur = ''
        for word in para.split(' '):
            t = (cur + ' ' + word).strip()
            if d.textlength(t, font=f) <= width or not cur: cur = t
            else: lines.append(cur); cur = word
        lines.append(cur)
    return lines

def frame(n, total=10):
    im = Image.new('RGB', (W, H), BG); return im

def chrome(im, n):
    d = ImageDraw.Draw(im); f = font(MONO, 20)
    tracked(d, (M, 58 * S), 'LAID OFF TO 8 FIGURES', f, GREY, 4)
    tracked(d, (W - M, 58 * S), f'EP {spec["ep"]}', f, GREY, 4, 'r')
    d.line([(M, H - 104 * S), (W - M, H - 104 * S)], fill=(52, 52, 52), width=S)
    tracked(d, (M, H - 84 * S), spec['footer'], f, GREY, 3)
    tracked(d, (W - M, H - 84 * S), f'{n:02d} / 10' if n < 10 else 'LINK IN THE COMMENTS', f, GREY, 3, 'r')

def faded(path, box, strength, top_fade=0.18, bottom_fade=0.45):
    """black-and-white photo, cover-cropped to box (w, h), dimmed, with soft top and bottom edges into the background."""
    w, h = box
    ph = ImageOps.fit(ImageOps.grayscale(Image.open(os.path.join(base, path))), (w, h), Image.LANCZOS, centering=(0.5, 0.35))
    ph = ImageEnhance.Contrast(ph).enhance(1.08).convert('RGB')
    layer = Image.new('RGB', (w, h), BG)
    mask = Image.new('L', (1, h))
    for y in range(h):
        a = strength
        if y < h * top_fade: a *= y / (h * top_fade)
        if y > h * (1 - bottom_fade): a *= max(0.0, (h - y) / (h * bottom_fade))
        mask.putpixel((0, y), int(255 * a))
    layer.paste(ph, (0, 0), mask.resize((w, h)))
    return layer

slides = []
# ---- cover
im = frame(1); band_h = 600 * S
im.paste(faded(spec['band'], (W, band_h), 0.78, 0.10, 0.42), (0, 118 * S))
d = ImageDraw.Draw(im)
y = 118 * S + band_h - 118 * S
d.text((M, y), spec['first'], font=font(SERIF_I, 70), fill=WHITE); y += 84 * S
size = 210
while d.textlength(spec['surname'], font=font(COVER, size)) > W - 2 * M: size -= 4
d.text((M - 6 * S, y), spec['surname'], font=font(COVER, size), fill=RED); y += int(size * 1.22) * S + 26 * S
f = font(SANS_B, 40)
for ln, col in [(l, RED) for l in spec['lead_red']] + [(l, WHITE) for l in spec['lead_white']]:
    if d.textlength(ln, font=f) > W - 2 * M: sys.exit(f'cover line too wide: {ln!r}')
    d.text((M, y), ln, font=f, fill=col); y += 56 * S
if y > H - 120 * S: sys.exit('cover text runs into the footer: shorten the surname block or the lead')
chrome(im, 1); slides.append(im)
# ---- lessons
for i, les in enumerate(spec['lessons'], 1):
    im = frame(i + 1)
    if i % 2 == 1: im.paste(faded(spec['closeup'], (W, int(H * 0.62)), 0.42, 0.12, 0.55), (0, 96 * S))
    d = ImageDraw.Draw(im); fh, fb = font(SERIF_B, 56), font(SANS, 38)
    if i % 2 == 0: d.text((M - 14 * S, 150 * S), f'{i:02d}', font=font(COVER, 380), fill=(30, 30, 30))   # solid slides: a large faint numeral fills the top
    head = wrap(d, les['head'], fh, W - 2 * M); body = []
    for para in les['body'].split('\n\n'): body += wrap(d, para, fb, W - 2 * M) + ['']
    body = body[:-1]
    hh, bh, gap = 68 * S, 54 * S, 20 * S
    block = 60 * S + len(head) * hh + 26 * S + sum(bh if b else gap for b in body)
    y = H - 150 * S - block
    if y < 300 * S: sys.exit(f'lesson {i} is too long for the slide ({block // S}px): trim the body')
    tracked(d, (M, y), f'{i:02d}', font(MONO, 30), RED, 4); d.line([(M + 70 * S, y + 19 * S), (M + 190 * S, y + 19 * S)], fill=RED, width=2 * S); y += 60 * S
    for ln in head: d.text((M, y), ln, font=fh, fill=RED); y += hh
    y += 26 * S
    for ln in body:
        if ln: d.text((M, y), ln, font=fb, fill=WHITE); y += bh
        else: y += gap
    chrome(im, i + 1); slides.append(im)
# ---- closing
im = frame(10); im.paste(faded(spec['closeup'], (W, int(H * 0.62)), 0.30, 0.12, 0.6), (0, 96 * S)); d = ImageDraw.Draw(im)
fq = font(SERIF_B, 76); q = wrap(d, '“' + spec['quote'] + '”', fq, W - 2 * M); fc = font(SANS, 38)
block = len(q) * 92 * S + 70 * S + 60 * S + len(spec['cta']) * 54 * S
y = H - 150 * S - block
for ln in q: d.text((M, y), ln, font=fq, fill=WHITE); y += 92 * S
y += 26 * S; tracked(d, (M, y), spec['quote_by'], font(MONO, 26), RED, 4); y += 44 * S + 60 * S
for ln in spec['cta']: d.text((M, y), ln, font=fc, fill=WHITE); y += 54 * S
chrome(im, 10); slides.append(im)
# ---- write
paths = []
for n, im in enumerate(slides, 1):
    p = f'{out}/slide-{n:02d}.jpg'; im.save(p, quality=95, subsampling=0); paths.append(p)
    sq = Image.new('RGB', (1080, 1080), BG); small = im.resize((864, 1080), Image.LANCZOS); sq.paste(small, (108, 0))
    sq.save(f'{out}/instagram/slide-{n:02d}.jpg', quality=93, subsampling=0)
import img2pdf
open(f'{out}/carousel.pdf', 'wb').write(img2pdf.convert(paths, layout_fun=img2pdf.get_fixed_dpi_layout_fun((192, 192))))
sheet = Image.new('RGB', (5 * 432, 2 * 540), BG)
for n, im in enumerate(slides): sheet.paste(im.resize((432, 540), Image.LANCZOS), ((n % 5) * 432, (n // 5) * 540))
sheet.save(f'{out}/sheet.jpg', quality=82)
print('wrote', len(paths), 'slides,', os.path.getsize(f'{out}/carousel.pdf') // 1024, 'KB pdf')
