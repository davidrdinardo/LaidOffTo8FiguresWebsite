"""Measure where the two faces sit on a finished guest thumbnail, next to the approved episode 63 layout.

Usage (in the Higgsfield sandbox):  python3 thumb_measure.py lo8f-epNN-thumbnail-A.jpg
Prints, for the left (guest) and right (David) face: face-box height, face centre x and eye line y as fractions of the frame,
with the episode 63 values beside them. Within about 0.03 of each is a match. The episode 63 values were measured with the
same detector on https://i.ytimg.com/vi/7wCXH1C-47A/maxresdefault.jpg.
"""
import sys, cv2
EP63 = {'guest': (0.578, 0.092, 0.467), 'david': (0.534, 0.916, 0.388)}
im = cv2.imread(sys.argv[1]); h, w = im.shape[:2]
det = cv2.FaceDetectorYN.create('/home/user/models/yunet.onnx', '', (w, h), 0.5, 0.3, 50)
_, f = det.detect(im)
f = sorted([r for r in (f if f is not None else []) if r[3] > 0.25 * h], key=lambda r: r[0])
if len(f) < 2: sys.exit(f'found {len(f)} large face(s), need two: cannot compare with episode 63')
for r, tag in zip((f[0], f[-1]), ('guest', 'david')):
    got = (r[3] / h, (r[0] + r[2] / 2) / w, (r[5] + r[7]) / 2 / h); ref = EP63[tag]
    print(f'{tag:5s} face h {got[0]:.3f} (ep63 {ref[0]:.3f})   centre x {got[1]:.3f} (ep63 {ref[1]:.3f})   eye y {got[2]:.3f} (ep63 {ref[2]:.3f})')
