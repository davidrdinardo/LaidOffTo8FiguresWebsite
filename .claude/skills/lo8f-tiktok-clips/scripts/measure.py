"""Where one person's eyes sit over a stretch of the source, to set the 9:16 crop of a piece.
usage: python3 measure.py <src.mp4> <start s> <end s> <L|R|C>   (L = the face left of centre, R = right of centre, C = nearest the centre)
prints median / min / max of eye x, eye y and eye-to-mouth in SOURCE pixels, sampled twice a second."""
import sys, subprocess, numpy as np, cv2
src, a, b, side = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
W, H = 960, 540
raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-t', str(b - a), '-i', src, '-vf', f'fps=2,scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
det = cv2.FaceDetectorYN.create('/home/user/models/yunet.onnx', '', (W, H), 0.6, 0.3, 20)
xs, ys, ems, miss = [], [], [], 0
for im in fr:
    _, fc = det.detect(im)
    c = [r for r in (fc if fc is not None else []) if r[3] > 80]
    if side == 'L': c = [r for r in c if r[0] + r[2] / 2 < W / 2]
    if side == 'R': c = [r for r in c if r[0] + r[2] / 2 > W / 2]
    if not c: miss += 1; continue
    r = min(c, key=lambda r: abs(r[0] + r[2] / 2 - W / 2)) if side == 'C' else max(c, key=lambda r: r[3])
    xs.append((r[4] + r[6]) / 2 * 2); ys.append((r[5] + r[7]) / 2 * 2); ems.append(((r[11] + r[13]) / 2 - (r[5] + r[7]) / 2) * 2)
f = lambda v: f'{np.median(v):.0f} ({min(v):.0f}-{max(v):.0f})'
print(f'{a:.2f}-{b:.2f} {side}: frames {len(fr)} missed {miss}  eye x {f(xs)}  eye y {f(ys)}  eye-mouth {f(ems)}')
