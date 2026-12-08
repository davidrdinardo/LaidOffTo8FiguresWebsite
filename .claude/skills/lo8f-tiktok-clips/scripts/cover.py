"""cover.py: a designed 9:16 cover image for a Short (JPG, 2160x3840), the way big podcast channels do it:
a tight still of the speaker in the upper half, a dark fade below it, the hook title large in the lower middle.
The bottom fifth stays empty: YouTube writes the Short's title and view count over it in the Shorts tab.

usage: python3 cover.py <out.jpg> <recording.mp4> <time s> <eye x> <eye y> <crop width> 'Line 1|Line 2|Line 3' '<red word(s)>' '<Speaker Name>' [word|bar]
  eye x / eye y: the speaker's eye line in the recording's own pixels at that time (the clip's spec has them).
  crop width: how much of the recording's width the cover shows (1920 wide recording: 470 suits a face whose eyes and mouth are about 110 px apart, 430 a smaller one).
  word = the red word(s) in red on the fade (the approved Shorts title look); bar = the line holding the red word sits on a red bar.
SINGLE quotes around the title: "$3" inside double quotes is read by the shell as a variable.
"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
INTER = os.environ.get('INTER_PREFIX', '/home/user/fonts/inter/extras/ttf/Inter-')
S = 2; W, H = 1080 * S, 1920 * S
RED = (232, 35, 35)
EYE_X, EYE_Y = 0.50, 0.265            # where the eyes land on the cover
FADE_FROM, FADE_TO = 0.40, 0.64       # the dark fade starts and is complete (fractions of the height)
TITLE_Y, TITLE_MAX = 0.655, 880       # title centre; widest line allowed, in 1080-wide pixels (the red bar adds about 30 px a side)
TOP_FADE = 0.15                       # a light shade over the top of the still, so the white tag reads on a bright background

def still(rec, t, ex, ey, cw, tmp):
    ch = cw * 16 / 9
    x = max(0, round(ex - EYE_X * cw)); y = max(0, round(ey - EYE_Y * ch))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', rec, '-frames:v', '1',
                    '-vf', f'crop={round(cw)}:{round(ch)}:{x}:{y}', tmp], check=True)
    im = Image.open(tmp).convert('RGB').resize((W, H), Image.LANCZOS)
    return im.filter(ImageFilter.UnsharpMask(radius=2 * S, percent=70, threshold=2))

def fade(im):
    col = Image.new('L', (1, H))
    for y in range(H):
        t = min(1.0, max(0.0, (y / H - FADE_FROM) / (FADE_TO - FADE_FROM))); a = t * t * (3 - 2 * t)
        top = max(0.0, 1 - (y / H) / TOP_FADE) * 0.42
        col.putpixel((0, y), int(255 * max(0.95 * a, top)))
    return Image.composite(Image.new('RGB', (W, H), (9, 9, 11)), im, col.resize((W, H)))

def title(im, lines, reds, style):
    d = ImageDraw.Draw(im); size = 136
    while True:
        f = ImageFont.truetype(INTER + 'Bold.ttf', size * S)
        widest = max(d.textlength(ln, font=f) for ln in lines) / S
        if widest <= TITLE_MAX or size <= 96: break
        size -= 2
    if widest > TITLE_MAX: raise SystemExit(f'title line too wide even at {size}px ({widest:.0f}px, limit {TITLE_MAX}): split it')
    lh = int(size * 1.20 * S); y = int(H * TITLE_Y - lh * len(lines) / 2)
    reds = {w.strip(',.!?:') for r in reds for w in r.split()}
    for ln in lines:
        words = ln.split(' '); wd = [d.textlength(w + ' ', font=f) for w in words]
        tw = sum(wd) - d.textlength(' ', font=f); x = (W - tw) / 2
        hot = any(w.strip(',.!?:') in reds for w in words)
        if style == 'bar' and hot:
            px, top, bot = int(size * 0.26 * S), y - int(size * 0.02 * S), y + int(size * 1.20 * S)
            d.rounded_rectangle([x - px, top, x + tw + px, bot], radius=int(size * 0.14 * S), fill=RED)
        for w, wdt in zip(words, wd):
            red = style == 'word' and w.strip(',.!?:') in reds
            d.text((x, y), w, font=f, fill=RED if red else (255, 255, 255))
            x += wdt
        y += lh
    return size, widest

def tag(im, name):
    d = ImageDraw.Draw(im, 'RGBA'); lx, ly = 60 * S, 110 * S
    f1 = ImageFont.truetype(INTER + 'ExtraBold.ttf', 34 * S); f2 = ImageFont.truetype(INTER + 'SemiBold.ttf', 24 * S)
    tw = d.textlength('LO8F', font=f1)
    d.rounded_rectangle([lx, ly, lx + tw + 28 * S, ly + 52 * S], radius=8 * S, fill=(255, 255, 255, 235))
    d.text((lx + 14 * S, ly + 6 * S), 'LO8F', font=f1, fill=(10, 10, 10, 255))
    d.text((lx + 2 * S + 2, ly + 62 * S + 2), name, font=f2, fill=(0, 0, 0, 160))
    d.text((lx + 2 * S, ly + 62 * S), name, font=f2, fill=(255, 255, 255, 240))

if __name__ == '__main__':
    out, rec, t, ex, ey, cw, lines, red, name = sys.argv[1:10]; style = sys.argv[10] if len(sys.argv) > 10 else 'word'
    im = fade(still(rec, float(t), float(ex), float(ey), float(cw), out + '.still.png'))
    size, widest = title(im, lines.split('|'), red.split('|'), style); tag(im, name)
    im.save(out, quality=92); os.remove(out + '.still.png')
    print(f'wrote {out} {im.size} style {style}, title {size}px, widest line {widest:.0f}px, {os.path.getsize(out) // 1024} KiB')
