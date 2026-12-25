"""python3 check.py out.mp4: looks at every picture for scrambled, black or jumping frames"""
import subprocess, sys
import numpy as np
w, h = 108, 192; raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', sys.argv[1], '-vf', f'scale={w}:{h}', '-pix_fmt', 'gray', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout; F = np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(float); bad = []
for i, a in enumerate(F):
    if min(abs(a[:-p] - a[p:]).mean() for p in range(20, 64)) < 3 or a.max() < 40: bad.append((i, 'scrambled or black'))
    elif 0 < i < len(F) - 1 and min(abs(a - F[i - 1]).mean(), abs(a - F[i + 1]).mean()) > 1.6 * abs(F[i - 1] - F[i + 1]).mean() + 5: bad.append((i, 'jumps'))
print(len(F), 'pictures,', 'all fine' if not bad else bad[:30]); sys.exit(bool(bad))
