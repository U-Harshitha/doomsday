"""Lip-sync check: for pieces spread over the cut, find which source frame best matches the talk-track frame
at the middle of the piece. Offset 0 = picture is where the sound is.   python sync.py p1 [n]"""
import sys, subprocess, numpy as np, an
def grab(path, t, n, tm=False):
    vf = ("zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:desat=0,zscale=t=bt709:m=bt709:r=tv," if tm else "") + "scale=160:90,format=gray"
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, t):.4f}", "-i", path, "-frames:v", str(n), "-vf", vf, "-f", "rawvideo", "-"],
                       capture_output=True).stdout
    a = np.frombuffer(r, np.uint8).reshape(-1, 90, 160).astype(np.float32)
    return [(f - f.mean()) / (f.std() + 1e-6) for f in a]
nm = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 20
C = an.cuts(nm); pick = [C[i] for i in np.linspace(0, len(C) - 1, N).astype(int)]
worst = 0
for a, b, o in pick:
    if b - a < 0.6: continue
    m = (a + b) / 2; T = o + (m - a)
    S = grab(f"tmp/spine_{nm}_v.mp4", T, 1)[0]
    R = grab(an.SRC, m - 6 / 30, 13, tm=True)
    e = [float(np.abs(S - r).mean()) for r in R]; k = int(np.argmin(e)) - 6
    worst = max(worst, abs(k)); print(f"out {T:7.2f}  src {m:7.2f}  offset {k:+d} frames")
print("worst offset:", worst, "frames")
