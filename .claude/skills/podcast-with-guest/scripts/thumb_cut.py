"""thumb_cut.py: build the RGBA cut-out for thumb_compose.py from an upscaled frame and the alpha of the RAW crop's cut-out.
usage: thumb_cut.py <raw crop.png> <upscale.png> <raw cut-out.png (alpha)> <out.png> <blend of raw kept, 0..1> [edge pull-in px at 3200 wide]

Why (episode 69 redo, Dec 8 2026): Higgsfield's upscaler queue took 16 minutes for one frame and never returned the other.
remove_background on the raw 800x760 crop comes back in seconds, so cut the raw crop out straight away and reuse that alpha
for whichever upscale arrives (Higgsfield's, or thumb_upscale_local.py's): no second cut-out, no waiting.
- RGB = (1-blend) * upscale + blend * Lanczos(raw): keeps a little of the camera's own texture so skin is not waxy.
  0 for a Higgsfield upscale, 0.25 for the local one.
- alpha = the raw cut-out's alpha, Lanczos to the upscale's size; on dark clothing only, the edge is rebuilt from a blurred
  copy so a dark hoodie cut against a dark studio does not leave notches or a light fringe (hair and beard edges stay as they are).
- edge pull-in (6 was used on David): erodes the whole outline by that many px and re-softens it. It removed a thin light
  rim of the room behind the back of the head that only showed on the square cover. Leave it out when the outline is clean.
"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage
raw, x4, cut, out, blend = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], float(sys.argv[5])
u = Image.open(x4).convert('RGB'); r = Image.open(raw).convert('RGB').resize(u.size, Image.LANCZOS)
rgb = np.asarray(u, np.float32) * (1 - blend) + np.asarray(r, np.float32) * blend
a = np.asarray(Image.open(cut).getchannel('A').resize(u.size, Image.LANCZOS), np.float32) / 255
lum = ndimage.gaussian_filter(rgb.mean(2), 24)
dark = ndimage.gaussian_filter((lum < 62).astype(np.float32), 30)          # 1 on dark clothing, 0 on skin, beard, hair highlights
dark[: int(0.42 * a.shape[0])] = 0                                          # never the top of the head (dark hair)
dark = ndimage.gaussian_filter(dark, 20)
sm = ndimage.gaussian_filter((a > 0.5).astype(np.float32), 16)
sm = np.clip((sm - 0.50) / 0.22, 0, 1); sm = sm * sm * (3 - 2 * sm)         # smooth contour, pulled ~4 px inward
a2 = a * (1 - dark) + sm * dark
pull = int(round(float(sys.argv[6]) * a.shape[1] / 3200)) if len(sys.argv) > 6 else 0   # px to pull the whole edge in (a light rim from the room behind the hair)
if pull > 0:
    a2 = ndimage.gaussian_filter(ndimage.grey_erosion(a2, size=(2 * pull + 1, 2 * pull + 1)), 1.6)
im = Image.fromarray(np.clip(rgb + 0.5, 0, 255).astype(np.uint8)); im.putalpha(Image.fromarray((np.clip(a2, 0, 1) * 255 + 0.5).astype(np.uint8)))
im.save(out); print(out, im.size, 'blend', blend, 'dark-zone px', int((dark > 0.5).sum()))
