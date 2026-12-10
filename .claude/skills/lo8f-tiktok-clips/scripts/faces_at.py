"""Faces in the source at given times.  usage: python3 faces_at.py <src.mp4> <out_sheet.jpg> <t1> <t2> ...
prints per time: every face as  x y w h  eyes(x,y)  eye-to-mouth px ; writes a sheet of the frames (480 px wide each, time stamped, boxes drawn)"""
import os
import sys, subprocess, numpy as np, cv2
src, out, times = sys.argv[1], sys.argv[2], [float(t) for t in sys.argv[3:]]
tiles = []
for t in times:
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', src, '-frames:v', '1', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
    im = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
    if im is None: print(t, 'no frame'); continue
    h, w = im.shape[:2]
    det = cv2.FaceDetectorYN.create('/home/user/models/yunet.onnx', '', (w, h), 0.6, 0.3, 20)
    _, fc = det.detect(im); fc = [] if fc is None else sorted(fc, key=lambda r: r[0])
    desc = []
    for r in fc:
        x, y, fw, fh = r[:4]; ex, ey = (r[4] + r[6]) / 2, (r[5] + r[7]) / 2; mx, my = (r[10] + r[12]) / 2, (r[11] + r[13]) / 2
        desc.append(f'[box {x:.0f},{y:.0f} {fw:.0f}x{fh:.0f} eyes {ex:.0f},{ey:.0f} em {my - ey:.0f}]')
        cv2.rectangle(im, (int(x), int(y)), (int(x + fw), int(y + fh)), (0, 255, 0), 3)
    print(f'{t:8.2f}s {w}x{h} faces {len(fc)}: ' + ' '.join(desc))
    tile = cv2.resize(im, (480, 270)); cv2.putText(tile, f'{int(t // 60)}:{t % 60:05.2f}', (8, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2); tiles.append(tile)
if tiles:
    cols = 4; rows = [np.hstack(tiles[i:i + cols] + [np.zeros_like(tiles[0])] * (cols - len(tiles[i:i + cols]))) for i in range(0, len(tiles), cols)]
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)  # imwrite fails without a word when the folder is missing
    cv2.imwrite(out, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 72])
