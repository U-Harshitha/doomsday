"""Comic-book animated cards for Road to Doomsday (brand palette, Bebas/Inter/Mono).
render_card(name, nframes, out_mp4, ff_exe)  -> streams frames to ffmpeg.
"""
import math, subprocess, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
INK, INK2, INK3 = (11, 14, 20), (20, 25, 36), (34, 41, 56)
STEEL, BONE, GOLD = (167, 176, 192), (241, 243, 247), (242, 181, 58)
ACC, ACC_HI = (43, 95, 184), (110, 155, 234)
LOKI = (108, 200, 137)
BLACK = (0, 0, 0)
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

# ---------------- cards ----------------
def scene(name):
    E, extra = [], []
    cx = W // 2
    if name == "title":
        E += [El(caption_box("EP 01 / 17", 44), (250, 360), 0.0, "pop"),
              El(shield(420), (cx, 640), 0.05, "burst", rot=-8),
              El(lettering("CAPTAIN", 230, BONE, ACC), (cx, 960), 0.18, "slam"),
              El(lettering("AMERICA", 230, BONE, ACC), (cx, 1160), 0.28, "slam"),
              ]
    elif name == "1943":
        E += [El(caption_box("BROOKLYN, NEW YORK", 40), (cx, 380), 0.0, "pop"),
              El(burst("1943", 300, 860, 560, GOLD, INK, seed=4), (cx, 700), 0.08, "burst", bob=0.012),
              El(bubble(["A skinny kid who keeps", "getting rejected."], 50, 820, tail="br"), (cx, 1170), 0.45, "pop"),
              El(stamp("REJECTED", 110, BONE, -14), (800, 905), 0.95, "slam")]
    elif name == "heart":
        E += [El(caption_box("WHY ERSKINE PICKED HIM", 38), (cx, 370), 0.0, "pop"),
              El(bubble(["Not for his", "strength..."], 74, 720, font=F_XB, tail="bl"), (420, 640), 0.12, "pop"),
              El(caption_box("...BUT FOR HIS", 44, BONE), (cx, 880), 0.6, "pop"),
              El(burst("HEART", 240, 820, 480, GOLD, INK, seed=9), (cx, 1120), 0.85, "burst", bob=0.012)]
    elif name == "infinity":
        E += [El(caption_box("INFINITY WAR (2018)", 40), (cx, 360), 0.0, "pop"),
              El(comic_box("STEVE", 420, 120, ACC_HI, size=64, font=F_BEBAS), (cx, 520), 0.08, "pop"),
              El(comic_box("WAKANDA", 300, 110, STEEL, size=54, font=F_BEBAS), (220, 720), 0.35, "pop", rot=3),
              El(comic_box("HULK", 300, 110, STEEL, size=54, font=F_BEBAS), (cx, 760), 0.55, "pop", rot=-2),
              El(comic_box("THOR", 300, 110, STEEL, size=54, font=F_BEBAS), (860, 720), 0.75, "pop", rot=3),
              El(caption_box("+ MANY MORE", 34, BONE), (cx, 900), 1.0, "pop"),
              El(lettering("VS", 150, GOLD, None, stroke=8), (cx, 1020), 1.4, "slam"),
              El(burst("THANOS", 170, 760, 330, GOLD, INK, seed=3), (cx, 1200), 1.6, "burst", bob=0.01)]
    elif name == "half":
        E += [El(burst("SNAP!", 260, 900, 520, GOLD, INK, seed=11), (cx, 620), 0.0, "burst"),
              El(caption_box("HALF OF ALL LIFE. GONE.", 40, BONE), (cx, 1200), 0.35, "pop")]
        def dots(frame, t):
            d = ImageDraw.Draw(frame)
            for i in range(10):
                x = cx - 405 + i * 90; y = 1010
                gone = i >= 5 and t > 0.4 + (i - 5) * 0.08
                if not gone:
                    d.ellipse([x - 28, y - 28, x + 28, y + 28], fill=BLACK); d.ellipse([x - 22, y - 22, x + 22, y + 22], fill=BONE)
                else:
                    k = min(1, (t - 0.4 - (i - 5) * 0.08) / 0.35)
                    rnd = random.Random(i)
                    for _ in range(14):
                        ang = rnd.uniform(0, 6.28); dist = 10 + 70 * k * rnd.uniform(0.5, 1.2)
                        px, py = x + dist * math.cos(ang) + 40 * k, y + dist * math.sin(ang) - 30 * k
                        rr = 6 * (1 - k)
                        if rr > 0.5: d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=STEEL)
                    d.ellipse([x - 22, y - 22, x + 22, y + 22], outline=INK3, width=4)
        extra.append(dots)
    elif name == "loki":
        E += [El(caption_box("THE NEW ENDGAME SCENE", 38), (cx, 370), 0.0, "pop"),
              El(burst("KNOCK", 150, 560, 300, BONE, INK, seed=5), (300, 560), 0.1, "burst", rot=8),
              El(burst("KNOCK", 150, 560, 300, BONE, INK, seed=6), (770, 640), 0.35, "burst", rot=-6),
              El(lettering("LOKI", 300, LOKI, ACC), (cx, 900), 0.75, "slam"),
              El(bubble(["In his TVA outfit,", "offering her help."], 48, 760, tail="bl"), (cx, 1190), 1.05, "pop")]
    elif name in ("branch1", "branch2"):
        b2 = name == "branch2"
        E += [El(caption_box("THE TIMELINES", 40), (cx, 360), 0.0, "pop"),
              El(comic_box("LOKI", 300, 110, LOKI, size=70, font=F_BEBAS), (330, 500), 0.0 if b2 else 0.1, "pop" if not b2 else "none")]
        if not b2:
            E.append(El(bubble(["holds them", "together"], 44, 420, tail="bl"), (760, 640), 0.5, "pop"))
        def line(frame, t, b2=b2):
            d = ImageDraw.Draw(frame)
            x0 = 330; top, bot = 575, 1330
            k = 1 if b2 else min(1, t / 0.9)
            y1 = top + (bot - top) * k
            d.rectangle([x0 - 12, top, x0 + 12, y1], fill=BLACK); d.rectangle([x0 - 6, top, x0 + 6, y1], fill=ACC_HI)
            for yy, lab in ((760, "1945"), (980, "2012"), (1200, "2023")):
                if y1 >= yy:
                    d.ellipse([x0 - 24, yy - 24, x0 + 24, yy + 24], fill=BLACK); d.ellipse([x0 - 16, yy - 16, x0 + 16, yy + 16], fill=GOLD if (b2 and yy == 1200) else BONE)
                    d.text((x0 - 44, yy), lab, font=F(F_MONO, 34), fill=BONE, anchor="rm", stroke_width=4, stroke_fill=BLACK)
            if b2:
                kk = min(1, t / 0.8)
                pts = [(x0, 1200), (520, 1080), (680, 940), (760, 830), (790, 770)]
                segs = list(zip(pts, pts[1:])); L = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in segs)
                drawn = L * kk; acc = 0
                for a, b in segs:
                    l = math.hypot(b[0] - a[0], b[1] - a[1])
                    if acc >= drawn: break
                    f = min(1, (drawn - acc) / l)
                    n = int(l / 22)
                    for j in range(0, int(n * f), 2):
                        p = (a[0] + (b[0] - a[0]) * j / n, a[1] + (b[1] - a[1]) * j / n); q = (a[0] + (b[0] - a[0]) * (j + 1) / n, a[1] + (b[1] - a[1]) * (j + 1) / n)
                        d.line([p, q], fill=BLACK, width=16); d.line([p, q], fill=GOLD, width=9)
                    acc += l
        extra.append(line)
        if b2:
            E.append(El(burst("STEVE + PEGGY", 64, 520, 230, GOLD, INK, seed=8, font=F_BEBAS, sub="a timeline of its own"), (790, 690), 0.75, "burst", bob=0.01))
    elif name == "russo":
        E += [El(caption_box("ANTHONY RUSSO, DIRECTOR", 38), (cx, 370), 0.0, "pop"),
              El(bubble(["“This moment", "is where", ("DOOMSDAY", ACC), "was born.”"], 92, 880, font=F_BEBAS, tail="bl", line_gap=1.02), (cx, 820), 0.12, "pop", bob=0.006)]
    elif name == "end":
        E += [El(caption_box("TOMORROW  ·  EP 02 / 17", 40), (cx, 370), 0.0, "pop"),
              El(lettering("SAM", 300, BONE, ACC), (cx, 620), 0.12, "slam"),
              El(burst("& BUCKY", 170, 720, 330, GOLD, INK, seed=12), (cx, 880), 0.35, "burst", bob=0.01),
              El(bubble(["Follow so you don't", "miss a day!"], 50, 720, tail="br"), (cx, 1180), 0.7, "pop")]
    return E, extra

def render_card(name, nframes, out, ff_exe):
    E, extra = scene(name)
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
        # impact shake for 4 frames after each slam/burst
        sh = 0
        for ti in impacts:
            if 0.1 <= t - ti < 0.1 + 4 / FPS: sh = 10
        if sh:
            rnd = random.Random(fi)
            fr = Image.fromarray(np.roll(np.asarray(fr), (rnd.randint(-sh, sh), rnd.randint(-sh, sh)), axis=(0, 1)))
        proc.stdin.write(fr.convert("RGB").tobytes())
    proc.stdin.close(); proc.wait()
    if proc.returncode: raise SystemExit(f"card {name} failed")
