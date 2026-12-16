"""QA for the final cut: python qa.py <final.mp4>
-> ../contact_sheet.jpg (one frame every 3 s), tmp/qa_segments.jpg (middle of every segment), loudness + black-frame report."""
import sys, subprocess, io, re, os, json, shutil
from PIL import Image, ImageDraw, ImageFont
_WIN_FF = os.path.expandvars("%LOCALAPPDATA%").replace("\\", "/") + "/Microsoft/WinGet/Packages/Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-9.1-full_build/bin/ffmpeg.exe"
FF = os.environ.get("FFMPEG") or shutil.which("ffmpeg") or _WIN_FF
vid = sys.argv[1]
font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf" if os.path.exists("C:/Windows/Fonts/arialbd.ttf") else "fonts/RTD-MonoM.ttf", 20)

def frame(t, w=216):
    r = subprocess.run([FF, "-v", "error", "-ss", f"{t:.3f}", "-i", vid, "-frames:v", "1", "-vf", f"scale={w}:-2", "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True)
    return Image.open(io.BytesIO(r.stdout)).convert("RGB")

def sheet(times, out, cols=8):
    ims = []
    for t in times:
        im = frame(t); d = ImageDraw.Draw(im); d.rectangle([0, 0, 74, 26], fill=(0, 0, 0)); d.text((4, 2), f"{int(t//60)}:{t%60:04.1f}", fill=(255, 255, 0), font=font)
        ims.append(im)
    w, h = ims[0].size; rows = (len(ims) + cols - 1) // cols
    s = Image.new("RGB", (cols * w, rows * h))
    for i, im in enumerate(ims): s.paste(im, ((i % cols) * w, (i // cols) * h))
    s.save(out, quality=82)

dur = float(subprocess.run([FF.replace("ffmpeg.exe", "ffprobe.exe") if FF.endswith(".exe") else "ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", vid], capture_output=True, text=True).stdout)
sheet([t + 0.5 for t in range(0, int(dur), 3)], "../contact_sheet.jpg")
segs = [l.split() for l in open("tmp/concat.txt")]
# middle of every segment from the plan
sys.argv = ["build.py"]
import build
build.load_shots(); TL = build.timeline()
mids = [((s["f0"] + s["f1"]) / 2) / build.FPS for s in TL[0]]
sheet(mids, "tmp/qa_segments.jpg", cols=9)
r = subprocess.run([FF, "-hide_banner", "-i", vid, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
summ = r[r.rfind("Summary:"):]
print("duration", round(dur, 2))
print(re.sub(r"\n\s*\n", "\n", summ))
r = subprocess.run([FF, "-hide_banner", "-i", vid, "-vf", "blackdetect=d=0.08:pix_th=0.06", "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
print("black:", re.findall(r"black_start:[\d.]+ black_end:[\d.]+", r) or "none")
