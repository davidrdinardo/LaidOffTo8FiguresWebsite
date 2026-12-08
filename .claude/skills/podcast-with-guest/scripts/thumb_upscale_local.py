"""thumb_upscale_local.py: 4x upscale of a frame crop inside the sandbox, no credits. The STAND-IN for Higgsfield's
upscale_image when its queue does not come back (episode 69 redo, Dec 8 2026: one job took 16 minutes, the other was still
queued after 40). usage: thumb_upscale_local.py in.png out.png        (about 20 s for an 800x760 crop on the one CPU)

Model: realesr-general-x4v3 (Real-ESRGAN's small general model, BSD 3-Clause), as an ONNX file from Hugging Face
(CoderViking/realesr-general-x4v3-onnx, 4.9 MB); fetched once into /home/user/models/sr. It needs onnxruntime, which the
sandbox has. Side by side on the same face, Higgsfield's result is clearly better (real skin and beard detail); this one
is sharper than the raw frame but smoother, so blend a quarter of the raw crop back in (thumb_cut.py ... 0.25) and use
Higgsfield's whenever it arrives.
"""
import os, subprocess, sys, time, numpy as np, onnxruntime as ort
from PIL import Image
MODEL = os.environ.get('SR_MODEL', '/home/user/models/sr/realesr-general-x4v3.onnx')
URL = 'https://huggingface.co/CoderViking/realesr-general-x4v3-onnx/resolve/main/realesr-general-x4v3.onnx'
if not os.path.exists(MODEL):
    os.makedirs(os.path.dirname(MODEL), exist_ok=True)
    subprocess.run(['curl', '-fsSL', '--max-time', '60', '-o', MODEL, URL], check=True)
src, dst = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGB')
x = (np.asarray(im, dtype=np.float32) / 255.0).transpose(2, 0, 1)[None]
so = ort.SessionOptions(); so.intra_op_num_threads = 1
s = ort.InferenceSession(MODEL, so, providers=['CPUExecutionProvider'])
t = time.time()
y = s.run(None, {'input': x})[0][0]
y = (np.clip(y, 0, 1).transpose(1, 2, 0) * 255.0 + 0.5).astype(np.uint8)
Image.fromarray(y).save(dst)
print(src, '->', dst, y.shape, 'in %.1f s' % (time.time() - t), flush=True)
