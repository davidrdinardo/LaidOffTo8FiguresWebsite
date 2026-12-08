"""RMS envelope of the source around a time, 10 ms steps, to pick a cut point between words.
usage: python3 env.py <src.mp4> <start s> <end s>   prints time:dB below the stretch's peak, one entry per 10 ms"""
import sys, subprocess, numpy as np
src, a, b = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-t', str(b - a), '-i', src, '-vn', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
n = 160; r = np.array([np.sqrt(np.mean(x[i:i + n] ** 2) + 1e-12) for i in range(0, len(x) - n, n)])
db = 20 * np.log10(r / r.max())
print(' '.join(f'{a + i * 0.01:.2f}:{int(round(d)):d}' for i, d in enumerate(db)))
