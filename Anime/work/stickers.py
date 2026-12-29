"""Character stickers that pop onto the footage (over the two of them): background removed with the
isnet-anime model (rembg), thick white die-cut border, soft shadow, then a pop-in / hold / pop-out animation
rendered as a short clip with alpha.   python stickers.py luffy -> tmp/stickers/luffy.png (+ a test clip)"""
import os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageFont

FPS = 30
SRC = {"luffy": "tmp/chars/luffy.png", "naruto": "tmp/chars/naruto.png", "eren": "tmp/chars/eren.png", "levi": "tmp/chars/levi.png",
       "lelouch": "tmp/chars/lelouch.jpg", "hancock": "tmp/chars/hancock.png", "chouchou": "../pics/chouchou_bw.jpg",
       "boodle": "tmp/chars/boodle.png", "hachi": "../pics/hachi.jpg", "nami": "tmp/chars/nami.png", "armin": "tmp/chars/armin.png",
       "gandalf": "tmp/chars/gandalf_still.jpg", "zoro": "tmp/chars/zoro.png", "marguerite": "tmp/chars/marguerite.png"}
_S = None

def cutout(name):
    global _S
    out = f"tmp/stickers/{name}.png"
    if os.path.exists(out): return Image.open(out)
    from rembg import remove, new_session
    if _S is None: _S = new_session("isnet-anime")
    im = Image.open(SRC[name]).convert("RGB")
    if max(im.size) > 1400: im.thumbnail((1400, 1400))
    rgba = remove(im, session=_S)
    a = np.array(rgba.split()[3]); a[a < 40] = 0
    # keep the biggest blob only (drops stray bits of background)
    from scipy import ndimage
    lab, n = ndimage.label(a > 0)
    if n > 1:
        sizes = ndimage.sum(np.ones_like(a), lab, range(1, n + 1)); keep = 1 + int(np.argmax(sizes)); a[lab != keep] = 0
    rgba.putalpha(Image.fromarray(a)); rgba = rgba.crop(rgba.getbbox())
    # die-cut: white border (dilated alpha) + shadow
    pad = 40; W, H = rgba.width + 2 * pad, rgba.height + 2 * pad
    al = Image.new("L", (W, H), 0); al.paste(rgba.split()[3], (pad, pad))
    border = al.filter(ImageFilter.MaxFilter(23)).filter(ImageFilter.GaussianBlur(1.2)).point(lambda v: 255 if v > 60 else 0)
    st = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.putalpha(border.filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * 0.55)))
    st.alpha_composite(sh, (8, 12)) if False else None
    base = Image.new("RGBA", (W + 20, H + 20), (0, 0, 0, 0)); base.alpha_composite(sh, (10, 16))
    wh = Image.new("RGBA", (W, H), (255, 255, 255, 255)); wh.putalpha(border); base.alpha_composite(wh, (0, 0))
    base.alpha_composite(rgba, (pad, pad))
    os.makedirs("tmp/stickers", exist_ok=True); base.save(out); return base

def render(name, dur, out, height=430, angle=-6):
    """pop in (0.25 s, overshoot), gentle bob, pop out (0.18 s) -> mov with alpha"""
    st = cutout(name); s0 = height / st.height
    img = st.resize((int(st.width * s0), height), Image.LANCZOS).rotate(angle, expand=True, resample=Image.BICUBIC)
    Wc, Hc = int(img.width * 1.2) // 2 * 2, int(img.height * 1.2) // 2 * 2
    n = round(dur * FPS); cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{Wc}x{Hc}", "-r", str(FPS),
                                 "-i", "-", "-c:v", "qtrle", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        t = i / FPS
        if t < 0.25: q = t / 0.25; sc = 0.2 + 1.0 * (1 - (1 - q) ** 3) + 0.12 * math.sin(math.pi * q)
        elif t > dur - 0.18: q = (dur - t) / 0.18; sc = max(0.05, q)
        else: sc = 1.0 + 0.015 * math.sin((t - 0.25) * 5)
        fr = Image.new("RGBA", (Wc, Hc), (0, 0, 0, 0))
        im = img.resize((max(2, int(img.width * sc)), max(2, int(img.height * sc))), Image.BILINEAR)
        fr.alpha_composite(im, ((Wc - im.width) // 2, (Hc - im.height) // 2))
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()
    return out, Wc, Hc

if __name__ == "__main__":
    for nm in sys.argv[1:]:
        cutout(nm); print(nm, render(nm, 2.0, f"tmp/stickers/{nm}_test.mov"))
