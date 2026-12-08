"""Cut a vertical clip straight from the full recording (used when Descript will not render a composition).
usage: python3 cutlocal.py <src.mp4> <out.mp4> <spec.json>
spec.json: {"pieces": [{"start": s, "end": s, "ex": eye x px, "ey": eye y px, "zoom": z}, ...]}   times and pixels in the SOURCE (1920x1080)
Each piece is cropped to 9:16 with the eyes at 50 % across and 22 % down, zoom z over a full-height crop, scaled to 1080x1920 at 30 fps;
pieces are joined with hard cuts, and the audio gets an 8 ms fade at every join so nothing clicks."""
import sys, json, subprocess
src, out, spec = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3]))
W, H = 1920, 1080
args, flt, n = [], [], len(spec['pieces'])
for i, p in enumerate(spec['pieces']):
    d = p['end'] - p['start']; hc = H / p.get('zoom', 1.0); wc = hc * 9 / 16
    x0 = min(max(p['ex'] - wc / 2, 0), W - wc); y0 = min(max(p['ey'] - p.get('eye_y', 0.22) * hc, 0), H - hc)
    args += ['-ss', f'{p["start"]:.3f}', '-t', f'{d:.3f}', '-i', src]
    flt.append(f'[{i}:v]crop={wc:.0f}:{hc:.0f}:{x0:.0f}:{y0:.0f},scale=1080:1920:flags=lanczos,fps=30,setsar=1,setpts=PTS-STARTPTS[v{i}]')
    flt.append(f'[{i}:a]aresample=48000,afade=t=in:d=0.008,afade=t=out:st={max(d - 0.008, 0):.3f}:d=0.008,asetpts=PTS-STARTPTS[a{i}]')
    print(f'piece {i}: {p["start"]:.2f}-{p["end"]:.2f} ({d:.2f}s) crop {wc:.0f}x{hc:.0f} at {x0:.0f},{y0:.0f}')
flt.append(''.join(f'[v{i}][a{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=1[v][a]')
subprocess.run(['ffmpeg', '-v', 'error', '-y'] + args + ['-filter_complex', ';'.join(flt), '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'fast', '-crf', '14', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', out], check=True)
print(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', out], capture_output=True, text=True).stdout.strip(), 's ->', out)
