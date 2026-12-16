"""Contact sheets of shots: python sheets.py <video> <scenes.txt> <out_prefix> <duration>"""
import sys, subprocess, os
from PIL import Image, ImageDraw, ImageFont
import shutil
_WIN_FF = "" + os.path.expandvars("%LOCALAPPDATA%").replace("\\","/") + r"/Microsoft/WinGet/Packages/Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-9.1-full_build/bin/ffmpeg.exe"
FF = os.environ.get("FFMPEG") or shutil.which("ffmpeg") or _WIN_FF   # set FFMPEG=... on another machine if ffmpeg is not on PATH
vid, sc, pre, dur = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
cuts = [0.0]
for l in open(sc):
    t = float(l)
    if t - cuts[-1] > 0.3: cuts.append(t)
cuts.append(dur)
shots = [(cuts[i], cuts[i + 1]) for i in range(len(cuts) - 1)]
os.makedirs("frames", exist_ok=True)
font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf" if os.path.exists("C:/Windows/Fonts/arialbd.ttf") else "fonts/RTD-MonoM.ttf", 18)
thumbs = []
for i, (a, b) in enumerate(shots):
    t = (a + b) / 2
    p = f"frames/{os.path.basename(pre)}_{i:03d}.jpg"
    if not os.path.exists(p):
        subprocess.run([FF, "-v", "error", "-y", "-ss", f"{min(t, b - 0.2):.3f}", "-i", vid, "-frames:v", "1", "-vf", "scale=320:-2,format=yuvj420p", "-strict", "unofficial", p])
    if not os.path.exists(p): Image.new("RGB", (320, 180)).save(p)
    im = Image.open(p).convert("RGB")
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 200, 24], fill=(0, 0, 0))
    d.text((4, 2), f"#{i} {a:.1f}-{b:.1f}", fill=(255, 255, 0), font=font)
    thumbs.append(im)
cols, per = 5, 30
for s in range(0, len(thumbs), per):
    grp = thumbs[s:s + per]
    w, h = grp[0].size
    rows = (len(grp) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * w, rows * h))
    for j, im in enumerate(grp):
        sheet.paste(im.resize((w, h)), ((j % cols) * w, (j // cols) * h))
    sheet.save(f"{pre}_{s // per}.jpg", quality=80)
with open(pre + "_shots.txt", "w") as f:
    for i, (a, b) in enumerate(shots): f.write(f"{i} {a:.3f} {b:.3f}\n")
print(len(shots), "shots")
