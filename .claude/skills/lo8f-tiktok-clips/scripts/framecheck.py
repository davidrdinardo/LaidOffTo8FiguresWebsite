"""Fail when a vertical render has letterboxed frames or a flash of another camera.

usage: python3 framecheck.py <file.mp4> [sheet.jpg]

1. Bars: every frame at 5 fps is checked. A bar is a band at the top AND the bottom tenth of the frame that is uniformly
   black (mean under 8, almost no variation). Underlord has reported a crop as applied while the render came out
   letterboxed, and on episode 68 it was one three-second piece in the middle of a clip: five samples missed it.
2. Flashes: two picture cuts less than 1.0 s apart mean a few frames of another camera (the switched recording cut to the
   listener for a reaction, or a piece starts or ends a few frames early). Episode 68 had a 7-frame and a 2-frame flash of
   the host inside guest clips; a contact sheet every half second does not show them.
   A cut inside the first or last second counts too: on the second batch of episode 68 a clip opened on the host's camera
   for 0.8 s, which is one cut, not two, and passed.
3. Every cut is printed, and with a second argument a sheet is written with the frame before and after each cut plus the
   first and last frame, so each camera change can be looked at. The sheet has eight frames to a row and as many rows as
   the cuts need (it used to stop at 16 frames, which hid the later cuts of a clip with eight or more).
Run it on the cut WITHOUT overlays (the Descript render or a repaired copy): on a finished TikTok file the white title
boxes disappearing at 3.0 s read as a picture cut and give a false flash.
Exits 1 on bars, a flash or a cut near either end. FRAMECHECK_OK=1 turns a flash or an end cut into a printed note, for use
only after the sheet has been looked at and every cut shows the right speaker on both sides. Bars are never waived: a
letterboxed stretch has to be repaired.
"""
import sys, os, subprocess, re, numpy as np
p = sys.argv[1]; sheet = sys.argv[2] if len(sys.argv) > 2 else None
W, H, FPS = 108, 192, 5
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-vf', f'fps={FPS},scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(float); n = H // 10
barred = [i / FPS for i, g in enumerate(fr) if g[:n].mean() < 8 and g[-n:].mean() < 8 and g[:n].std() < 2 and g[-n:].std() < 2]
out = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-vf', "select='gt(scene,0.12)',showinfo", '-an', '-f', 'null', '-'], capture_output=True, text=True).stderr
cuts = [float(x) for x in re.findall(r'pts_time:([0-9.]+)', out)]
flashes = [(a, b) for a, b in zip(cuts, cuts[1:]) if b - a < 1.0]
print(f'{p}: {dur:.2f} s, {len(fr)} frames checked for bars, picture cuts at {[round(c, 2) for c in cuts]}')
if sheet:
    ts = [0.0] + [max(0.0, c + d) for c in cuts for d in (-0.07, 0.04)] + [max(0.0, dur - 0.07)]
    files = []
    for i, t in enumerate(ts):
        f = f'/tmp/_fc{os.getpid()}_{i:03d}.jpg'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', p, '-frames:v', '1', '-vf', 'scale=216:384', '-q:v', '6', f]); files.append(f)
    cmd = ['convert']
    for r in range(0, len(files), 8): cmd += ['('] + files[r:r + 8] + ['+append', ')']
    subprocess.run(cmd + ['-background', 'black', '-append', '-quality', '70', sheet])
    for f in files: os.remove(f)
    print(f'  wrote {sheet}: {len(ts)} frames, eight to a row, at {[round(t, 2) for t in ts]}')
if barred:
    sys.exit(f'{p}: letterboxed from {barred[0]:.1f} s to {barred[-1] + 1 / FPS:.1f} s ({len(barred)} samples). Repair the cut (SKILL.md, "Repairing a cut without Underlord"); FRAMECHECK_OK=1 does not waive bars.')
bad = []
for a, b in flashes:
    bad.append(f'flash: cuts at {a:.2f} s and {b:.2f} s are {round((b - a) * 30)} frames apart (another camera?)')
for c in cuts:
    if c < 1.0: bad.append(f'the picture cuts {c:.2f} s after the start: the clip may OPEN on another camera (frame 0 is the cover)')
    if dur - c < 1.0: bad.append(f'the picture cuts {dur - c:.2f} s before the end: the clip may CLOSE on another camera')
if bad and os.environ.get('FRAMECHECK_OK') == '1':
    print(f'{p}: accepted by FRAMECHECK_OK=1 after a look: ' + '; '.join(bad))
elif bad:
    sys.exit(f'{p}: ' + '; '.join(bad) + '. Look at the frames, fix the cut, then caption. If the frames show the right speaker on both sides of every cut, run again with FRAMECHECK_OK=1.')
print(f'{p}: fills the frame' + ('' if bad else ', no flashes, no cut near either end'))
