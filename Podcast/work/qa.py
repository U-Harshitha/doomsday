"""QA for the rant videos: contact sheet, stills at every clip, loudness, black frames.
python qa.py <video> <sheet.jpg>"""
import sys, subprocess, json, re
from PIL import Image
v, out = sys.argv[1], sys.argv[2]
d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", v], capture_output=True, text=True).stdout)
w, h = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", v],
                               capture_output=True, text=True).stdout.strip().split(","))
n = 24 if d < 300 else 40
cols = 8 if h > w else 5
tw = 240 if h > w else 384; th = int(tw * h / w)
ims = []
for i in range(n):
    t = d * (i + 0.5) / n
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", v, "-frames:v", "1", "-vf", f"scale={tw}:{th}", "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True)
    import io; ims.append(Image.open(io.BytesIO(r.stdout)).convert("RGB"))
rows = (n + cols - 1) // cols; S = Image.new("RGB", (cols * tw, rows * th))
for i, im in enumerate(ims): S.paste(im, ((i % cols) * tw, (i // cols) * th))
S.save(out, quality=88)
e = subprocess.run(["ffmpeg", "-hide_banner", "-i", v, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
I = re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]; tp = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)[-1]
b = subprocess.run(["ffmpeg", "-hide_banner", "-i", v, "-vf", "blackdetect=d=0.2:pix_th=0.06", "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
print(f"{v}: {w}x{h} {d:.2f} s  loudness {I} LUFS  true peak {tp} dBTP  black runs {len(re.findall('black_start', b))}")
