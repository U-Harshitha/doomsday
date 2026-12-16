"""Timed frame strip: python strip.py <video> <out.jpg> <start> <end> <step> [crop] [gamma]
Grabs one frame every <step> s between <start> and <end>, labels it with its time, tiles 6 across."""
import sys, subprocess, os, shutil
from PIL import Image, ImageDraw, ImageFont
_WIN_FF = os.path.expandvars("%LOCALAPPDATA%").replace("\\", "/") + "/Microsoft/WinGet/Packages/Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-9.1-full_build/bin/ffmpeg.exe"
FF = os.environ.get("FFMPEG") or shutil.which("ffmpeg") or _WIN_FF
vid, out, a, b, step = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
crop = sys.argv[6] if len(sys.argv) > 6 and sys.argv[6] != "-" else ""
gamma = sys.argv[7] if len(sys.argv) > 7 else ""
vf = ",".join(x for x in [crop, f"eq=gamma={gamma}" if gamma else "", "scale=256:-2"] if x)
font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf" if os.path.exists("C:/Windows/Fonts/arialbd.ttf") else "fonts/RTD-MonoM.ttf", 16)
ims, t = [], a
while t < b:
    r = subprocess.run([FF, "-v", "error", "-ss", f"{t:.2f}", "-i", vid, "-frames:v", "1", "-vf", vf, "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True)
    if r.stdout:
        import io
        im = Image.open(io.BytesIO(r.stdout)).convert("RGB"); d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 64, 20], fill=(0, 0, 0)); d.text((3, 1), f"{t:.1f}", fill=(255, 255, 0), font=font)
        ims.append(im)
    t += step
w, h = ims[0].size; cols = 6; rows = (len(ims) + cols - 1) // cols
sheet = Image.new("RGB", (cols * w, rows * h))
for i, im in enumerate(ims): sheet.paste(im.resize((w, h)), ((i % cols) * w, (i // cols) * h))
sheet.save(out, quality=82); print(out, len(ims))
