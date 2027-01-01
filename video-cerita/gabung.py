"""Gabung video asal + kad ayat + muzik. Guna: python3 gabung.py <video> <out.mp4>"""
import json, subprocess, sys
src, out = sys.argv[1:3]
AF = sys.argv[3] if len(sys.argv) > 3 else 'ayat.json'; PRE = sys.argv[4] if len(sys.argv) > 4 else 'kad'
MUS = sys.argv[5] if len(sys.argv) > 5 else 'muzik.wav'; BADGE = len(sys.argv) > 6
A = json.load(open(AF)); D = A[-1][1]
cmd = ['ffmpeg', '-v', 'error', '-y', '-i', src, '-i', MUS]
for i in range(len(A)): cmd += ['-loop', '1', '-t', str(D), '-framerate', '25', '-i', f'{PRE}-{i+1}.png']
fc = []; prev = '0:v'
for i, (a, b, _) in enumerate(A):
    fc.append(f"[{i+2}:v]format=rgba,fade=in:st={a+.15:.2f}:d={0.6 if i else 0.3:.2f}:alpha=1,fade=out:st={b-.55:.2f}:d=0.50:alpha=1[k{i}]")
    fc.append(f"[{prev}][k{i}]overlay=0:0:format=auto[v{i}]"); prev = f'v{i}'
if BADGE:
    cmd += ['-loop', '1', '-t', str(D), '-framerate', '25', '-i', 'lencana.png']
    fc.append(f"[{len(A)+2}:v]format=rgba,fade=in:st=0.40:d=0.50:alpha=1[bd]"); fc.append(f"[{prev}][bd]overlay=0:0:format=auto[vb]"); prev = 'vb'
fc += [f"[{prev}]format=yuv420p[v]", "[1:a]loudnorm=I=-16:TP=-1.5[a]"]
cmd += ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '19', '-preset', 'medium',
        '-c:a', 'aac', '-b:a', '192k', '-t', str(D), '-movflags', '+faststart', out]
subprocess.run(cmd, check=True); print('ok', out)
