"""Hook-frame and label overlays for LO8F vertical clips (1080x1920 RGBA PNGs).

tt_overlay   -> TikTok / DOAC look: white rounded boxes, black UPPERCASE Inter Bold 92 px, lower third (y_center 0.70).
                A box may be at most 840 px wide (x 120..960): wider runs under TikTok's right-hand buttons. Split the line.
yt_overlay   -> YouTube Shorts look: white Inter Bold up to 118 px, one key word red (232,35,35), soft shadow, y_center 0.72.
                The text is kept within 820 px by shrinking (never below 86 px: split the line instead).
ig overlay   -> the YouTube look raised to y_center 0.665 so it clears Instagram's username and caption block.
label_overlay-> "LO8F" white pill + speaker name, top-left (60,110); composited for the WHOLE clip. The Instagram label sits
                190 px lower (60,300) so it survives the 4:5 feed crop (y 285..1635).
Four-line titles sit slightly higher (TikTok 0.685, YouTube 0.69, Instagram 0.645).

Fonts: Inter TTFs (extras/ttf from the Inter release zip, fetched by bootstrap.sh). Set INTER_PREFIX to the "Inter-" prefix path.
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os, sys
INTER = os.environ.get('INTER_PREFIX', '/home/user/fonts/inter/extras/ttf/Inter-')
W, H = 1080, 1920

YT_MAX, TT_MAX = 820, 840

def yt_overlay(lines, red_word, out, size=118, y_center=None):
    """white bold lines, one (or several) words red, centred, soft shadow. lines: list of str.
    A line wider than 820 px shrinks the whole title until it fits (never below 86 px: split the line instead)."""
    if y_center is None: y_center = 0.72 if len(lines) <= 3 else 0.69
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    while True:
        f = ImageFont.truetype(INTER + 'Bold.ttf', size)
        widest = max(d.textlength(ln, font=f) for ln in lines)
        if widest <= YT_MAX or size <= 86: break
        size -= 2
    if widest > YT_MAX: raise SystemExit(f'YouTube line too wide even at {size}px ({widest:.0f}px, the limit is {YT_MAX}): split it onto another line')
    lh = int(size * 1.12)
    total = lh * len(lines); y = int(H * y_center - total / 2)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    reds = red_word if isinstance(red_word, (list, tuple, set)) else [red_word]
    reds = {w.strip(',.!?:') for r in reds for w in r.split()}       # a phrase ('$1 Billion') colours each of its words
    if not any(w.strip(',.!?:') in reds for ln in lines for w in ln.split(' ')): print(f'WARNING: no word of the title matches the red word(s) {sorted(reds)}: the title will be all white')
    for ln in lines:
        words = ln.split(' '); widths = [d.textlength(w + ' ', font=f) for w in words]
        tw = sum(widths) - d.textlength(' ', font=f); x = (W - tw) / 2
        for w, wd in zip(words, widths):
            col = (232, 35, 35, 255) if w.strip(',.!?:') in reds else (255, 255, 255, 255)
            sd.text((x + 2, y + 8), w, font=f, fill=(0, 0, 0, 200))
            d.text((x, y), w, font=f, fill=col)
            x += wd
        y += lh
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    Image.alpha_composite(sh, im).save(out)
    return size, widest

def tt_overlay(lines, out, size=92, y_center=None, label=None):
    """DOAC style: one white rounded box per line, black uppercase bold text. A box holds about 13 characters (840 px); a wider line stops with an error."""
    if y_center is None: y_center = 0.70 if len(lines) <= 3 else 0.685
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(INTER + 'Bold.ttf', size); lh = int(size * 1.28); pad = int(size * 0.32)
    total = lh * len(lines); y = int(H * y_center - total / 2)
    for ln in lines:
        t = ln.upper(); tw = d.textlength(t, font=f); x = (W - tw) / 2
        if tw + 2 * pad > TT_MAX: raise SystemExit(f'TikTok line is {tw + 2 * pad:.0f}px wide, over {TT_MAX} (it would run under the right-hand buttons): {t!r} -- split it')
        d.rounded_rectangle([x - pad, y - int(size * 0.14), x + tw + pad, y + int(size * 1.14)], radius=int(size * 0.22), fill=(255, 255, 255, 255))
        d.text((x, y), t, font=f, fill=(10, 10, 10, 255)); y += lh
    if label: draw_label(d, label)
    im.save(out)

def draw_label(d, label, ly=110):
    lf = ImageFont.truetype(INTER + 'ExtraBold.ttf', 34); lf2 = ImageFont.truetype(INTER + 'SemiBold.ttf', 24)
    lx = 60
    tw = d.textlength(label[0], font=lf)
    d.rounded_rectangle([lx, ly, lx + tw + 28, ly + 52], radius=8, fill=(255, 255, 255, 235))
    d.text((lx + 14, ly + 6), label[0], font=lf, fill=(10, 10, 10, 255))
    d.text((lx + 2, ly + 62), label[1], font=lf2, fill=(255, 255, 255, 235))

def label_overlay(label, out, ly=110):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); draw_label(d, label, ly); im.save(out)

if __name__ == '__main__':
    # usage: python3 hookstyle.py <key> '<TT line 1>|<TT line 2>[|line 3][|line 4]' '<YT line 1>|<YT line 2>|<YT line 3>' '<red word>[|<red word>]' '<Speaker Name>' [outdir]
    # SINGLE quotes, always: inside double quotes the shell reads "$30,000" as the variable $3 followed by "0,000" and the amount is lost.
    key, tt, yt, red, name = sys.argv[1:6]; outdir = sys.argv[6] if len(sys.argv) > 6 else '.'
    tt_overlay(tt.split('|'), f'{outdir}/hook_{key}_tt.png')
    yl = yt.split('|')
    size, widest = yt_overlay(yl, red.split('|'), f'{outdir}/hook_{key}_yt.png')
    yt_overlay(yl, red.split('|'), f'{outdir}/hook_{key}_ig.png', y_center=0.665 if len(yl) <= 3 else 0.645)
    label_overlay(('LO8F', name), f'{outdir}/label_{key}.png'); label_overlay(('LO8F', name), f'{outdir}/label_{key}_ig.png', ly=300)
    print('wrote', f'hook_{key}_tt.png hook_{key}_yt.png hook_{key}_ig.png (size {size}, widest line {widest:.0f}px) label_{key}.png label_{key}_ig.png')
