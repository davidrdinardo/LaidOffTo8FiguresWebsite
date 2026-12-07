"""Room-echo strength of a stretch of a recording, before a clip is cut from it.

usage: python3 echocheck.py <file.mp4|wav> <start s> [<end s>]      (end defaults to start + 40)
Prints one line per 8-second window: the lag of the strongest reflection (30-90 ms) and its strength.
Clean speech is under 0.15; over 0.3 is audible room echo and no filter fixes it: cut from another stretch.
The same measure runs inside finish.sh on every finished cut.
"""
import sys, subprocess, numpy as np
src = sys.argv[1]; t0 = float(sys.argv[2]); t1 = float(sys.argv[3]) if len(sys.argv) > 3 else t0 + 40
sr = 16000
raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t0), '-t', str(t1 - t0), '-i', src, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True).stdout
x = np.frombuffer(raw, np.float32); worst = 0.0
if len(x) < sr * 4: sys.exit(f'no audio read from {src} between {t0} and {t1} s (wrong path, or the stretch is past the end): nothing was measured')
for s in range(0, max(1, int(len(x) / sr) - 3), 8):
    seg = x[s * sr:(s + 8) * sr]
    if len(seg) < sr * 4: continue
    seg = seg - seg.mean(); n = len(seg); ml = int(sr * 0.12)
    ac = np.correlate(seg, seg[:n - ml], mode='valid'); ac = ac / ac[0]; lags = np.arange(len(ac)) / sr * 1000; m = (lags > 30) & (lags < 90); i = np.argmax(ac[m])
    worst = max(worst, float(ac[m][i]))
    print('t=%7.1f s  lag %.1f ms  strength %.3f' % (t0 + s, lags[m][i], ac[m][i]))
print('worst %.3f: %s' % (worst, 'ECHO, do not cut here' if worst > 0.3 else 'borderline, listen' if worst > 0.15 else 'clean'))
