"""Comic-book animated cards for Road to Doomsday (brand palette, Bebas/Inter/Mono).
render_card(name, nframes, out_mp4, ff_exe)  -> streams frames to ffmpeg.
"""
import math, subprocess, random
import numpy as np
import os, io, shutil
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance

W, H, FPS = 1080, 1920, 30
INK, INK2, INK3 = (11, 14, 20), (20, 25, 36), (34, 41, 56)
STEEL, BONE, GOLD = (167, 176, 192), (241, 243, 247), (242, 181, 58)
ACC, ACC_HI = (168, 50, 47), (233, 127, 110)   # Ep 08 Ant-Man (red)
ANTMAN = (233, 127, 110)
KANG = (150, 110, 235)
HULK = (155, 211, 106)
PAPER = (236, 230, 214)
BLACK = (0, 0, 0)
RED_STAMP = (215, 38, 49)
F_BEBAS, F_XB, F_SB, F_MONO = "fonts/BebasNeue-Regular.ttf", "fonts/RTD-InterXB.ttf", "fonts/RTD-InterSB.ttf", "fonts/RTD-Mono.ttf"
def F(p, s): return ImageFont.truetype(p, s)

# ---------------- static layers ----------------
_CACHE = {}
def halftone():
    if "ht" in _CACHE: return _CACHE["ht"]
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    step = 22
    for j, y in enumerate(range(0, H + step, step)):
        for x in range(-step, W + step, step):
            xx = x + (step // 2 if j % 2 else 0)
            # dots grow toward the top-right and bottom-left corners (classic comic shading)
            r1 = math.hypot(xx - W, y) / 1400; r2 = math.hypot(xx, y - H) / 1400
            k = max(0.0, 1 - min(r1, r2))
            r = 1.2 + 7.5 * k ** 1.6
            if r > 1.4: d.ellipse([xx - r, y - r, xx + r, y + r], fill=ACC + (120,))
    _CACHE["ht"] = im
    return im

def speedlines():
    if "sl" in _CACHE: return _CACHE["sl"]
    S = 2600
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = S / 2; n = 48
    for i in range(n):
        if i % 2: continue
        a0 = 2 * math.pi * i / n; a1 = 2 * math.pi * (i + 1) / n
        d.polygon([(c, c), (c + S * math.cos(a0), c + S * math.sin(a0)), (c + S * math.cos(a1), c + S * math.sin(a1))], fill=INK2 + (255,))
    # dark centre so text sits on calm
    m = Image.new("L", (S, S), 0); md = ImageDraw.Draw(m)
    for r in range(0, 900, 6):
        md.ellipse([c - (900 - r), c - (900 - r), c + (900 - r), c + (900 - r)], fill=int(255 * min(1, r / 500)))
    im.putalpha(Image.fromarray(np.minimum(np.asarray(im.split()[3]), 255 - np.asarray(m)).astype(np.uint8)))
    _CACHE["sl"] = im
    return im

def outside():
    """plain dark outside the comic panel, so captions and the countdown stay clean"""
    if "os" in _CACHE: return _CACHE["os"]
    im = Image.new("RGBA", (W, H), INK + (255,)); d = ImageDraw.Draw(im)
    d.rectangle([28, 250, W - 28, 1380], fill=(0, 0, 0, 0))
    _CACHE["os"] = im
    return im

def panel_frame():
    if "pf" in _CACHE: return _CACHE["pf"]
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([28, 250, W - 28, 1380], outline=BLACK + (255,), width=26)
    d.rectangle([40, 262, W - 40, 1368], outline=BONE + (255,), width=10)
    _CACHE["pf"] = im
    return im

# ---------------- sprites ----------------
def _shadowed(im, off=(12, 12), col=BLACK):
    """add a hard comic drop shadow"""
    a = im.split()[3]
    out = Image.new("RGBA", (im.width + abs(off[0]), im.height + abs(off[1])), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, col + (255,)); sh.putalpha(a)
    out.alpha_composite(sh, (max(0, off[0]), max(0, off[1])))
    out.alpha_composite(im, (max(0, -off[0]), max(0, -off[1])))
    return out

def lettering(text, size, fill=BONE, shadow=ACC, stroke=10, font=F_BEBAS, tracking=4):
    f = F(font, size)
    tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    w = int(sum(tmp.textlength(c, font=f) for c in text) + tracking * (len(text) - 1)) + stroke * 2 + 20
    asc, desc = f.getmetrics(); h = asc + desc + stroke * 2 + 10
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x = stroke + 10
    for c in text:
        d.text((x, stroke + 5), c, font=f, fill=fill, stroke_width=stroke, stroke_fill=BLACK); x += tmp.textlength(c, font=f) + tracking
    return _shadowed(im, (14, 14), shadow) if shadow else im

def caption_box(text, size=40, fill=GOLD, col=INK, font=F_MONO, pad=(26, 16), tracking=3):
    f = F(font, size); tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    tw = int(sum(tmp.textlength(c, font=f) for c in text) + tracking * (len(text) - 1))
    asc, desc = f.getmetrics()
    w, h = tw + pad[0] * 2, asc + desc + pad[1] * 2
    im = Image.new("RGBA", (w + 12, h + 12), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([6, 6, w + 5, h + 5], fill=fill, outline=BLACK, width=6)
    x = 6 + pad[0]
    for c in text:
        d.text((x, 6 + pad[1]), c, font=f, fill=col); x += tmp.textlength(c, font=f) + tracking
    return _shadowed(im, (10, 10))

def burst(text, size, w, h, fill=GOLD, txt=INK, points=16, seed=1, font=F_BEBAS, stroke=0, sub=None):
    rnd = random.Random(seed)
    im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx, cy = (w + 40) / 2, (h + 40) / 2
    pts = []
    for i in range(points * 2):
        a = math.pi * i / points - math.pi / 2
        r = 1.0 if i % 2 == 0 else 0.72 + rnd.uniform(-0.04, 0.05)
        pts.append((cx + (w / 2) * r * math.cos(a), cy + (h / 2) * r * math.sin(a)))
    d.polygon(pts, fill=BLACK)
    inner = [(cx + (x - cx) * 0.94, cy + (y - cy) * 0.93) for x, y in pts]
    d.polygon(inner, fill=fill)
    f = F(font, size)
    oy = -size * 0.08 if sub else 0
    d.text((cx, cy + oy), text, font=f, fill=txt, anchor="mm", stroke_width=stroke, stroke_fill=BLACK)
    if sub:
        d.text((cx, cy + size * 0.48), sub, font=F(F_XB, int(size * 0.2)), fill=txt, anchor="mm")
    return _shadowed(im, (16, 16))

def bubble(lines, size=52, w=760, font=F_XB, fill=BONE, col=INK, tail="bl", tracking=0, line_gap=1.18):
    f = F(font, size)
    lh = int(size * line_gap); th = lh * len(lines)
    h = th + 120
    im = Image.new("RGBA", (w + 40, h + 140), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    box = [20, 20, w + 20, h + 20]
    # tail
    if tail == "bl": tp = [(140, h - 10), (250, h - 10), (90, h + 120)]
    elif tail == "br": tp = [(w - 230, h - 10), (w - 120, h - 10), (w - 40, h + 120)]
    else: tp = None
    if tp:
        d.polygon([(x, y) for x, y in tp], fill=BLACK)
    d.ellipse([box[0] - 8, box[1] - 8, box[2] + 8, box[3] + 8], fill=BLACK)
    if tp:
        d.polygon([(tp[0][0] + 12, tp[0][1] - 8), (tp[1][0] - 12, tp[1][1] - 8), (tp[2][0] + (6 if tail == "bl" else -6), tp[2][1] - 22)], fill=fill)
    d.ellipse(box, fill=fill)
    cy = 20 + h / 2 - th / 2 + lh / 2
    for i, ln in enumerate(lines):
        if isinstance(ln, tuple): ln, c = ln
        else: c = col
        d.text(((w + 40) / 2, cy + i * lh), ln, font=f, fill=c, anchor="mm")
    return _shadowed(im, (12, 12))

def comic_box(text, w, h, border=ACC_HI, fill=INK2, txt=BONE, size=46, font=F_XB):
    im = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([4, 4, w + 4, h + 4], fill=BLACK)
    d.rectangle([12, 12, w - 4, h - 4], fill=fill, outline=border, width=8)
    d.text(((w + 8) / 2, (h + 8) / 2), text, font=F(font, size), fill=txt, anchor="mm")
    return _shadowed(im, (10, 10))

def shield(d_=360):
    im = Image.new("RGBA", (d_ + 20, d_ + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = (d_ + 20) / 2
    rings = [(1.0, BLACK), (0.96, ACC), (0.80, BONE), (0.64, ACC), (0.48, BONE), (0.40, ACC)]
    for r, col in rings:
        d.ellipse([c - d_ / 2 * r, c - d_ / 2 * r, c + d_ / 2 * r, c + d_ / 2 * r], fill=col)
    R = d_ / 2 * 0.36; pts = []
    for i in range(10):
        a = -math.pi / 2 + math.pi * i / 5; rr = R if i % 2 == 0 else R * 0.42
        pts.append((c + rr * math.cos(a), c + rr * math.sin(a)))
    d.polygon(pts, fill=BONE, outline=BLACK)
    return _shadowed(im, (14, 14))

def stamp(text, size=120, col=GOLD, angle=-12):
    f = F(F_BEBAS, size); tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    tw = int(tmp.textlength(text, font=f)) + 80; th = int(size * 1.15)
    im = Image.new("RGBA", (tw, th), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([6, 6, tw - 6, th - 6], outline=col, width=12)
    d.text((tw / 2, th / 2 + 4), text, font=f, fill=col, anchor="mm")
    return im.rotate(angle, expand=True, resample=Image.BICUBIC)

# ---------------- animation ----------------
def ease_back(p, s=1.9):
    p = min(1, max(0, p)); p -= 1
    return p * p * ((s + 1) * p + s) + 1

class El:
    def __init__(self, im, center, t0, anim="pop", rot=0.0, bob=0.0, dur=0.3):
        self.im, self.c, self.t0, self.anim, self.rot, self.bob, self.dur = im, center, t0, anim, rot, bob, dur
        self.shake = anim in ("slam", "burst")
    def draw(self, frame, t):
        if t < self.t0: return
        p = (t - self.t0) / self.dur
        a = min(1, p * 2.5)
        if self.anim == "pop": s = 0.55 + 0.45 * ease_back(p)
        elif self.anim == "burst": s = 0.3 + 0.7 * ease_back(p, 2.6)
        elif self.anim == "slam": s = 1.0 + 0.6 * (1 - min(1, p)) ** 3
        elif self.anim == "rise": s = 1.0
        else: s = 1.0
        s *= 1 + self.bob * math.sin((t - self.t0) * 2 * math.pi * 0.7)
        im = self.im
        if s != 1.0 or self.rot:
            im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
            if self.rot: im = im.rotate(self.rot, expand=True, resample=Image.BICUBIC)
        if a < 1:
            al = np.asarray(im.split()[3]).astype(np.float32) * a
            im = im.copy(); im.putalpha(Image.fromarray(al.astype(np.uint8)))
        dy = 30 * (1 - min(1, p * 1.6)) ** 2 if self.anim == "rise" else 0
        frame.alpha_composite(im, (int(self.c[0] - im.width / 2), int(self.c[1] - im.height / 2 + dy)))

def background(t):
    bg = Image.new("RGBA", (W, H), INK + (255,))
    sl = speedlines().rotate(t * 5, resample=Image.BILINEAR)
    S = sl.width
    bg.alpha_composite(sl.crop((S // 2 - W // 2, S // 2 - 820, S // 2 + W // 2, S // 2 - 820 + H)))
    bg.alpha_composite(halftone())
    return bg

# ---------------- comic-style character art (Ep 08) ----------------
ROOT = os.path.abspath("../..")
_WIN_FF = os.path.expandvars("%LOCALAPPDATA%").replace("\\", "/") + "/Microsoft/WinGet/Packages/Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-9.1-full_build/bin/ffmpeg.exe"
FFX = os.environ.get("FFMPEG") or shutil.which("ffmpeg") or _WIN_FF
AM = f"{ROOT}/Ant-Man"
YT = f"{AM}/yt"
COMICS = f"{AM}/comics"     # real Kang / Doom comic art (Marvel Database scans)
NEWS = f"{AM}/news"         # real news headlines (NBC News, PBS/AP, Euronews), cut as clippings
# name -> (video, time, crop, brighten)
STILLS = {
    "antman":  (f"{YT}/W86hhvgAPNQ.mp4", 80.6, "crop=1920:1036:0:22", 1.15),    # Ant-Man (2015): the helmet, ant-sized
}
def grab(name):
    key = "still_" + name
    if key in _CACHE: return _CACHE[key]
    path, t, crop, br = STILLS[name]
    vf = ",".join(x for x in [crop, "scale=1600:-2:flags=lanczos"] if x)
    r = subprocess.run([FFX, "-v", "error", "-ss", f"{t:.3f}", "-i", path, "-frames:v", "1", "-vf", vf, "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True)
    im = Image.open(io.BytesIO(r.stdout)).convert("RGB")
    if br != 1.0: im = ImageEnhance.Brightness(im).enhance(br)
    _CACHE[key] = im
    return im

def comicify(im, size, mono=False):
    """movie still -> comic art: flat posterized colour, black ink lines, accent halftone in the shadows"""
    W_, H_ = size
    # cover-fit
    s = max(W_ / im.width, H_ / im.height)
    im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    l, t = (im.width - W_) // 2, (im.height - H_) // 2
    im = im.crop((l, t, l + W_, t + H_))
    im = ImageOps.autocontrast(im, cutoff=1)
    im = ImageEnhance.Color(im).enhance(0.0 if mono else 1.45)
    im = ImageEnhance.Contrast(im).enhance(1.15)
    sm = im.filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.MedianFilter(5))
    post = np.asarray(ImageOps.posterize(sm, 3)).astype(np.float32)
    g = np.asarray(im.convert("L")).astype(np.float32)
    gi = Image.fromarray(g.astype(np.uint8))
    g1 = np.asarray(gi.filter(ImageFilter.GaussianBlur(1.0))).astype(np.float32)
    g3 = np.asarray(gi.filter(ImageFilter.GaussianBlur(3.2))).astype(np.float32)
    ink = (g1 - g3) < -5.5
    ink = np.asarray(Image.fromarray((ink * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))) > 128
    # halftone dots in the mid-shadows (accent tinted)
    yy, xx = np.mgrid[0:H_, 0:W_]
    step = 9
    cxg = (xx % step) - step / 2; cyg = ((yy + (xx // step % 2) * step // 2) % step) - step / 2
    dist = np.sqrt(cxg ** 2 + cyg ** 2)
    lum = g / 255
    rad = np.clip((0.62 - lum) * 9, 0, step * 0.55)
    dots = (dist < rad) & (lum < 0.62)
    out = post.copy()
    if mono:
        base = (out.mean(2, keepdims=True) / 255)
        out = (np.array(BONE) * base * 0.85 + np.array(ACC) * (1 - base) * 0.5)
    tint = np.array(ACC, dtype=np.float32)
    out[dots] = out[dots] * 0.35 + tint * 0.35
    out[ink] = 0
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

def framed(art, border=12):
    """comic panel: black outer border + thin white inner rule + hard shadow"""
    w, h = art.size
    im = Image.new("RGBA", (w + border * 2, h + border * 2), BLACK + (255,))
    im.paste(art, (border, border))
    d = ImageDraw.Draw(im); d.rectangle([border - 1, border - 1, w + border, h + border], outline=BONE, width=4)
    return _shadowed(im, (16, 16))

class Panel(El):
    """comicified still with a slow Ken Burns push-in"""
    def __init__(self, name, size, center, t0, anim="rise", rot=0.0, mono=False, zoom=0.07, total=3.0, art=None):
        self.full = art if art is not None else comicify(grab(name), (int(size[0] * (1 + zoom)), int(size[1] * (1 + zoom))), mono)
        self.size, self.zoom, self.total = size, zoom, total
        super().__init__(None, center, t0, anim, rot)
        self.shake = False
    def draw(self, frame, t):
        if t < self.t0: return
        k = min(1, (t - self.t0) / max(0.5, self.total))
        z = 1 + self.zoom * (1 - k)            # starts zoomed in, eases out = slow camera move
        fw, fh = self.full.size
        cw, ch = int(self.size[0] * z * fw / (self.size[0] * (1 + self.zoom))), int(self.size[1] * z * fh / (self.size[1] * (1 + self.zoom)))
        l, tt = (fw - cw) // 2, (fh - ch) // 2
        self.im = framed(self.full.crop((l, tt, l + cw, tt + ch)).resize(self.size, Image.BILINEAR))
        El.draw(self, frame, t)

def page_panel(box, width=980, path=None):
    """one panel of the creator's comic image, scaled to width"""
    path = path or COMIC_PAGE
    key = ("page", box, width, path)
    if key not in _CACHE:
        pg = Image.open(path).convert("RGB")
        p = pg.crop(box)
        h = int(p.height * width / p.width)
        p = p.resize((width, h), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 80, 2))
        _CACHE[key] = p
    return _CACHE[key]

def heart_herb(size=520):
    """the heart-shaped herb, drawn as a glowing comic flower"""
    S = size; im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    pts = []
    for i in range(200):
        a = 2 * math.pi * i / 200
        x = 16 * math.sin(a) ** 3
        y = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
        pts.append((S / 2 + x * S / 40, S / 2 - y * S / 40 - S * 0.03))
    glow = Image.new("RGBA", (S, S), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    gd.polygon(pts, fill=ACC_HI + (255,)); glow = glow.filter(ImageFilter.GaussianBlur(28))
    im.alpha_composite(glow); im.alpha_composite(glow)
    d = ImageDraw.Draw(im)
    d.polygon(pts, fill=BLACK)
    inner = [(S / 2 + (x - S / 2) * 0.9, S / 2 + (y - S / 2) * 0.9) for x, y in pts]
    d.polygon(inner, fill=ACC)
    inner2 = [(S / 2 + (x - S / 2) * 0.55 - S * 0.04, S / 2 + (y - S / 2) * 0.55 - S * 0.05) for x, y in pts]
    d.polygon(inner2, fill=ACC_HI)
    # veins
    for k in (-0.18, 0, 0.18):
        d.line([(S / 2, S * 0.78), (S / 2 + k * S, S * 0.35)], fill=BLACK, width=6)
    # stem + leaves
    d.line([(S / 2, S * 0.78), (S / 2, S * 0.98)], fill=BLACK, width=16); d.line([(S / 2, S * 0.78), (S / 2, S * 0.98)], fill=(61, 150, 90), width=8)
    return _shadowed(im, (12, 12))

# ---------------- cards ----------------
def art(name, box=None, width=900, sharpen=True):
    """a real comic image (or news clipping) from disk, optionally cropped, scaled to width"""
    key = ("art", name, box, width)
    if key not in _CACHE:
        path = name if os.path.isabs(name) else f"{COMICS}/{name}"
        im = Image.open(path)
        im = im.convert("RGBA") if im.mode in ("RGBA", "LA", "P") else im.convert("RGB")
        if box: im = im.crop(box)
        im = im.resize((width, int(im.height * width / im.width)), Image.LANCZOS)
        if sharpen and im.mode == "RGB": im = im.filter(ImageFilter.UnsharpMask(2, 70, 2))
        _CACHE[key] = im
    return _CACHE[key]

def clipping(name, width, rot=0.0):
    """a newspaper cutting: the real headline on its torn paper, with a hard shadow, slightly tilted"""
    im = art(f"{NEWS}/{name}", None, width, sharpen=False)
    out = _shadowed(im, (14, 14))
    return out.rotate(rot, expand=True, resample=Image.BICUBIC) if rot else out

def labelled(im, label, col=GOLD, size=34):
    """a framed comic panel with a caption box hanging off its bottom edge"""
    f = framed(im)
    cb = caption_box(label, size, col)
    out = Image.new("RGBA", (max(f.width, cb.width), f.height + cb.height // 2 + 6), (0, 0, 0, 0))
    out.alpha_composite(f, ((out.width - f.width) // 2, 0))
    out.alpha_composite(cb, ((out.width - cb.width) // 2, f.height - cb.height // 2 + 6))
    return out

def scene(name, dur=3.0):
    E, extra = [], []
    cx = W // 2
    late = lambda f, cap=None: min(cap or 99, dur * f)
    at = lambda t: min(t, max(0.0, dur - 0.5))     # a spoken-word cue, kept inside the card
    if name == "title":
        E += [El(caption_box("EP 08 / 17", 44), (250, 360), 0.0, "pop"),
              Panel("antman", (700, 520), (cx, 640), 0.02, "burst", rot=-3, total=dur),
              El(lettering("ANT-MAN", 230, ANTMAN, BLACK), (cx, 1010), 0.2, "slam"),
              El(burst("& KANG", 110, 520, 220, KANG, BONE, seed=21, stroke=3), (cx, 1235), 0.42, "burst", bob=0.01)]
    elif name == "news":
        # "Then actor Jonathan Majors was convicted for assault and harassment in December 2023, and Marvel fired him. Kang's story stopped."
        E += [El(caption_box("THE REAL HEADLINES", 40), (cx, 345), 0.0, "pop"),
              El(clipping("clip_nbc_arrest.png", 860, 1.5), (cx, 545), 0.05, "rise"),
              El(clipping("clip_pbs_guilty.png", 420, -2.5), (290, 945), at(1.35), "slam"),
              El(clipping("clip_euronews.png", 560, 2), (760, 930), at(3.2), "slam"),
              El(stamp("FIRED", 140, RED_STAMP, angle=-12), (770, 1160), at(4.85), "slam"),
              El(caption_box("KANG'S STORY: STOPPED", 38, BONE), (cx, 1300), at(5.95), "pop")]
    elif name == "century":
        E += [El(caption_box("IN THE COMICS", 40), (cx, 345), 0.0, "pop"),
              El(framed(art("timeless_kang.jpg", (0, 150, 1778, 1500), 860)), (cx, 760), 0.05, "rise", rot=-1.5),
              El(lettering("31ST CENTURY", 150, BONE, KANG), (cx, 1230), at(1.85), "slam")]
    elif name == "ages":
        # "as a teenager he is Iron Lad, then Rama-Tut, then Kang the Conqueror, and finally when he is old he becomes Immortus, the guardian of time"
        P = [(art("ironlad_kang.jpg", (0, 60, 520, 780), 400), "IRON LAD", (290, 585), 0.95, -2),
             (art("ramatut_ffannual2.jpg", (0, 0, 972, 1434), 400), "RAMA-TUT", (790, 585), 1.8, 2),
             (art("immortus.jpg", (0, 0, 1280, 1981), 400), "KANG", (290, 1050), 2.8, 1.5),
             (art("immortus_real.jpg", (150, 0, 1700, 2400), 400), "IMMORTUS", (790, 1050), 5.85, -1.5)]
        E += [El(caption_box("ONE MAN, FOUR AGES", 40), (cx, 345), 0.0, "pop")]
        for im, lab, c, t, r in P:
            sq = im.crop((0, 0, im.width, min(im.height, 370)))
            E.append(El(labelled(sq, lab, GOLD if lab != "KANG" else BONE), c, at(t), "pop", rot=r))
        E.append(El(burst("GUARDIAN OF TIME", 58, 500, 160, GOLD, INK, seed=31), (cx, 1300), at(6.5), "burst", bob=0.01))
    elif name == "annual":
        # "In Fantastic Four Annual 2, in 1964, Doom meets Kang's earlier self, Rama-Tut"
        E += [El(caption_box("A TWIST FROM 1964", 40), (cx, 345), 0.0, "pop"),
              El(framed(art("ffannual2_cover.jpg", None, 450)), (300, 800), 0.05, "rise", rot=-2.5),
              El(burst("1964", 110, 330, 200, GOLD, INK, seed=8), (300, 470), at(2.15), "burst", bob=0.01),
              El(framed(art("ramatut_ffannual2.jpg", (0, 0, 972, 1110), 470)), (775, 860), at(3.4), "rise", rot=2),
              El(lettering("DOOM MEETS RAMA-TUT", 104, BONE, ACC), (cx, 1290), at(4.7), "slam")]
    elif name == "descendant":
        # "and then they wonder if Kang is Doom's descendant."  (the 1964 page says it outright)
        E += [El(framed(art("ramatut_ffannual2.jpg", (500, 160, 972, 1040), 430)), (cx, 720), 0.0, "rise", rot=-1.5),
              El(lettering("DOOM'S DESCENDANT?", 120, BONE, KANG), (cx, 1275), 0.25, "slam")]
    elif name == "connect":
        # "So do you think they'll connect the story, or are we erasing the storyline completely?"
        E += [El(caption_box("KANG  +  DOOM", 40), (cx, 345), 0.0, "pop"),
              El(framed(art("kang_doom_infinitywar.jpg", (0, 120, 1201, 2700), 400)), (cx, 720), 0.05, "rise", rot=-1.5),
              El(lettering("CONNECT IT?", 130, BONE, ACC), (cx, 1185), at(1.0), "slam"),
              El(burst("OR ERASE IT?", 90, 600, 200, GOLD, INK, seed=19), (cx, 1310), at(2.05), "burst", bob=0.01)]
    elif name == "end":
        E += [El(caption_box("TOMORROW  \u00B7  EP 09 / 17", 40), (cx, 370), 0.0, "pop"),
              El(lettering("HULK", 260, HULK, BLACK), (cx, 640), 0.12, "slam"),
              El(bubble(["& Shang-Chi"], 60, 560, tail="br"), (cx, 920), 0.45, "pop"),
              El(burst("FOLLOW!", 120, 560, 250, GOLD, INK, seed=12, sub="so you don't miss a day"), (cx, 1200), 0.8, "burst", bob=0.01)]
    top = [e for e in E if e.c[1] <= 370 and not isinstance(e, Panel)]
    E = [e for e in E if e not in top] + top
    for e in top: e.c = (e.c[0], 318)
    return E, extra

def render_card(name, nframes, out, ff_exe, dur=None):
    E, extra = scene(name, dur or nframes / FPS)
    pf = panel_frame()
    proc = subprocess.Popen([ff_exe, "-hide_banner", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                             "-i", "-", "-frames:v", str(nframes), "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-pix_fmt", "yuv420p", out],
                            stdin=subprocess.PIPE)
    impacts = [e.t0 for e in E if e.shake]
    for fi in range(nframes):
        t = fi / FPS
        fr = background(t)
        for fx in extra: fx(fr, t)
        for e in E: e.draw(fr, t)
        fr.alpha_composite(outside())
        fr.alpha_composite(pf)
        sh = 0
        for ti in impacts:
            if 0.1 <= t - ti < 0.1 + 4 / FPS: sh = 10
        if sh:
            rnd = random.Random(fi)
            fr = Image.fromarray(np.roll(np.asarray(fr), (rnd.randint(-sh, sh), rnd.randint(-sh, sh)), axis=(0, 1)))
        proc.stdin.write(fr.convert("RGB").tobytes())
    proc.stdin.close(); proc.wait()
    if proc.returncode: raise SystemExit(f"card {name} failed")

if __name__ == "__main__":
    # preview: python comic.py <card> [t]  -> tmp/preview_<card>.png
    import sys
    nm = sys.argv[1]; t = float(sys.argv[2]) if len(sys.argv) > 2 else 2.5
    E, extra = scene(nm, 3.0)
    fr = background(t)
    for fx in extra: fx(fr, t)
    for e in E: e.draw(fr, t)
    fr.alpha_composite(outside()); fr.alpha_composite(panel_frame())
    fr.convert("RGB").save(f"tmp/preview_{nm}.png"); print("ok")
