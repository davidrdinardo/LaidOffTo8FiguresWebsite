"""The LinkedIn and Instagram carousel for a guest episode: ten slides in the approved editorial look.

usage: python3 carousel.py <spec.json> <outdir>
needs: Pillow, img2pdf (pip install img2pdf), the Liberation and DejaVu fonts (preinstalled in cloud sessions).

Rebuilt on Dec 1 2026 from references/carousel.md after the first generator was lost. The look: near-black #0e0e0e,
white text, true red #e0241b, a mono letterspaced header and footer on every slide. Cover: a soft black-and-white band of
the photo, the first name in serif italic, the SURNAME in red serif bold, a four-line lead (two red, two white).
Slides 01-08: red bold headline (56 px), upright white body (38 px), odd slides over a faded close-up of the guest,
even slides solid with a large faint numeral. Slide 10: one white quote and the call to action.

Two sets are laid out separately, not scaled from one another:
  LinkedIn   4:5, drawn at twice the size (2160x2700) because 1080 px slides read as blurry there; the PDF is built by
             img2pdf from the JPEGs (LinkedIn rejected Pillow's own PDF).
  Instagram  square, laid out for 1080x1080 (drawn at 2x and reduced), with its own footer ("COMMENT EPISODE") and its own
             closing lines (spec "cta_instagram"), because a link in the comments means nothing on Instagram.

spec.json (keep it OUTSIDE the repo until the episode is public):
{ "ep": 68, "first": "First", "surname": "SURNAME", "footer": "FIRST SURNAME × DAVID DINARDO",
  "band": "selfie_band.jpg",            two faces, about 2:1 wide; cropped to the cover band
  "band_instagram": "band_square.jpg",  optional: a 2.5:1 photo for the square cover only, heads in its top 60 % (the square
                                        cover shows a shallower strip, and the name covers its lower third)
  "closeup": "guest_closeup.jpg",       4:5 portrait of the guest for the odd slides
  "lead_red": ["line 1", "line 2"], "lead_white": ["line 3", "line 4"],     about 44 characters a line
  "lessons": [{"head": "Headline", "body": "Paragraph.\\n\\nNext paragraph."}, ... 8 of them],
  "quote": "The closing quote.", "quote_by": "FIRST SURNAME",
  "cta": ["line", "line"], "cta_instagram": ["line", "line"] }
Writes <outdir>/slide-01.jpg .. slide-10.jpg (2160x2700), <outdir>/carousel.pdf, <outdir>/sheet.jpg,
<outdir>/instagram/slide-NN.jpg (1080x1080) and <outdir>/instagram/sheet.jpg. Look at both sheets before sending.
It stops when there are not exactly eight lessons, when a cover line or the footer is too wide, when the cover text reaches
the footer, or when a lesson or the closing quote is too long for a slide. Lesson N is slide N+1 (the cover is slide 1).
"""
import sys, os, json
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance

spec = json.load(open(sys.argv[1])); out = sys.argv[2]; base = os.path.dirname(os.path.abspath(sys.argv[1]))
if len(spec['lessons']) != 8: sys.exit(f'{len(spec["lessons"])} lessons: the carousel is ten slides, so exactly eight')
os.makedirs(out + '/instagram', exist_ok=True)
for d_ in (out, out + '/instagram'):
    for f_ in os.listdir(d_):
        if f_.startswith('slide-') and f_.endswith('.jpg'): os.remove(os.path.join(d_, f_))   # no slides left over from an earlier run
S = 2; W = 1080 * S; M = 84 * S
BG, WHITE, RED, GREY = (14, 14, 14), (255, 255, 255), (224, 36, 27), (150, 150, 150)
F = '/usr/share/fonts/truetype/'
def font(name, px): return ImageFont.truetype(F + name, int(px * S))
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

def faded(path, box, strength, top_fade, bottom_fade, centre=(0.5, 0.35)):
    """black-and-white photo, cover-cropped to box (w, h), dimmed, with soft top and bottom edges into the background."""
    w, h = box
    ph = ImageOps.fit(ImageOps.grayscale(Image.open(os.path.join(base, path))), (w, h), Image.LANCZOS, centering=centre)
    ph = ImageEnhance.Contrast(ph).enhance(1.08).convert('RGB')
    layer = Image.new('RGB', (w, h), BG); mask = Image.new('L', (1, h))
    for y in range(h):
        a = strength
        if y < h * top_fade: a *= y / (h * top_fade)
        if y > h * (1 - bottom_fade): a *= max(0.0, (h - y) / (h * bottom_fade))
        mask.putpixel((0, y), int(255 * a))
    layer.paste(ph, (0, 0), mask.resize((w, h)))
    return layer

def render(square):
    """All ten slides for one shape. square=False: 4:5 for LinkedIn. square=True: 1:1 for Instagram."""
    H = (1080 if square else 1350) * S
    # the numbers that differ between the two shapes
    band_h = (430 if square else 600) * S; cover_max = 176 if square else 210; lead_px, lead_lh = (36, 50) if square else (40, 56)
    photo_h = int(H * (0.70 if square else 0.62)); numeral = 236 if square else 380; top_limit = (215 if square else 300) * S
    quote_px, quote_lh = (66, 80) if square else (76, 92)
    foot_right = 'COMMENT EPISODE' if square else 'LINK IN THE COMMENTS'; cta = spec.get('cta_instagram', spec['cta']) if square else spec['cta']

    def chrome(im, n):
        d = ImageDraw.Draw(im); f = font(MONO, 20)
        tracked(d, (M, 58 * S), 'LAID OFF TO 8 FIGURES', f, GREY, 4)
        tracked(d, (W - M, 58 * S), f'EP {spec["ep"]}', f, GREY, 4, 'r')
        d.line([(M, H - 104 * S), (W - M, H - 104 * S)], fill=(52, 52, 52), width=S)
        if d.textlength(spec['footer'], font=f) + 3 * S * len(spec['footer']) > W - 2 * M - 420 * S: sys.exit('footer text is too long for the slide: shorten it')
        tracked(d, (M, H - 84 * S), spec['footer'], f, GREY, 3)
        tracked(d, (W - M, H - 84 * S), f'{n:02d} / 10' if n < 10 else foot_right, f, GREY, 3, 'r')

    slides = []
    # ---- cover
    im = Image.new('RGB', (W, H), BG)
    band = spec.get('band_instagram', spec['band']) if square else spec['band']
    im.paste(faded(band, (W, band_h), 0.78, 0.10, 0.42, (0.5, 0.12 if square else 0.30)), (0, 104 * S))   # square crops the band's height: keep the tops of the heads
    d = ImageDraw.Draw(im); y = 104 * S + band_h - 112 * S
    d.text((M, y), spec['first'], font=font(SERIF_I, 70), fill=WHITE); y += 84 * S
    size = cover_max
    while d.textlength(spec['surname'], font=font(COVER, size)) > W - 2 * M: size -= 4
    d.text((M - 6 * S, y), spec['surname'], font=font(COVER, size), fill=RED); y += int(size * 1.22) * S + 22 * S
    f = font(SANS_B, lead_px)
    for ln, col in [(l, RED) for l in spec['lead_red']] + [(l, WHITE) for l in spec['lead_white']]:
        if d.textlength(ln, font=f) > W - 2 * M: sys.exit(f'cover line too wide: {ln!r}')
        d.text((M, y), ln, font=f, fill=col); y += lead_lh * S
    if y > H - 112 * S: sys.exit(f'cover text runs into the footer ({"square" if square else "4:5"}): shorten the lead')
    chrome(im, 1); slides.append(im)
    # ---- lessons
    for i, les in enumerate(spec['lessons'], 1):
        im = Image.new('RGB', (W, H), BG)
        if i % 2 == 1: im.paste(faded(spec['closeup'], (W, photo_h), 0.42, 0.12, 0.55), (0, 96 * S))
        d = ImageDraw.Draw(im); fh, fb = font(SERIF_B, 56), font(SANS, 38)
        if i % 2 == 0: d.text((M - 14 * S, (118 if square else 150) * S), f'{i:02d}', font=font(COVER, numeral), fill=(30, 30, 30))
        head = wrap(d, les['head'], fh, W - 2 * M); body = []
        for para in les['body'].split('\n\n'): body += wrap(d, para, fb, W - 2 * M) + ['']
        body = body[:-1]
        hh, bh, gap = 68 * S, 54 * S, 20 * S
        block = 60 * S + len(head) * hh + 26 * S + sum(bh if b else gap for b in body)
        y = H - 150 * S - block
        if y < top_limit: sys.exit(f'lesson {i} is too long for the {"square" if square else "4:5"} slide: trim the body')
        tracked(d, (M, y), f'{i:02d}', font(MONO, 30), RED, 4); d.line([(M + 70 * S, y + 19 * S), (M + 190 * S, y + 19 * S)], fill=RED, width=2 * S); y += 60 * S
        for ln in head: d.text((M, y), ln, font=fh, fill=RED); y += hh
        y += 26 * S
        for ln in body:
            if ln: d.text((M, y), ln, font=fb, fill=WHITE); y += bh
            else: y += gap
        chrome(im, i + 1); slides.append(im)
    # ---- closing
    im = Image.new('RGB', (W, H), BG); im.paste(faded(spec['closeup'], (W, photo_h), 0.30, 0.12, 0.6), (0, 96 * S)); d = ImageDraw.Draw(im)
    fq = font(SERIF_B, quote_px); q = wrap(d, '“' + spec['quote'] + '”', fq, W - 2 * M); fc = font(SANS, 38)
    block = len(q) * quote_lh * S + 70 * S + 60 * S + len(cta) * 54 * S
    y = H - 150 * S - block
    if y < top_limit: sys.exit(f'the closing quote is too long for the {"square" if square else "4:5"} slide: shorten it')
    for ln in q: d.text((M, y), ln, font=fq, fill=WHITE); y += quote_lh * S
    y += 26 * S; tracked(d, (M, y), spec['quote_by'], font(MONO, 26), RED, 4); y += 44 * S + 60 * S
    for ln in cta: d.text((M, y), ln, font=fc, fill=WHITE); y += 54 * S
    chrome(im, 10); slides.append(im)
    return slides

def sheet(slides, path, cell):
    sh = Image.new('RGB', (5 * cell[0], 2 * cell[1]), BG)
    for n, im in enumerate(slides): sh.paste(im.resize(cell, Image.LANCZOS), ((n % 5) * cell[0], (n // 5) * cell[1]))
    sh.save(path, quality=82)

tall = render(False); paths = []
for n, im in enumerate(tall, 1):
    p = f'{out}/slide-{n:02d}.jpg'; im.save(p, quality=95, subsampling=0); paths.append(p)
import img2pdf
open(f'{out}/carousel.pdf', 'wb').write(img2pdf.convert(paths, layout_fun=img2pdf.get_fixed_dpi_layout_fun((192, 192))))
sheet(tall, f'{out}/sheet.jpg', (432, 540))
sq = render(True)
for n, im in enumerate(sq, 1): im.resize((1080, 1080), Image.LANCZOS).save(f'{out}/instagram/slide-{n:02d}.jpg', quality=95, subsampling=0)
sheet(sq, f'{out}/instagram/sheet.jpg', (432, 432))
print('wrote', len(paths), 'LinkedIn slides,', os.path.getsize(f'{out}/carousel.pdf') // 1024, 'KB pdf, and', len(sq), 'Instagram squares')
