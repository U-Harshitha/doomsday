"""Animated character cards for the top half of the Reels (1080x960, 30 fps).

The character art slams in (scale + 4-frame impact shake) in a white-bordered panel, the name in
Bebas slides in with a drop shadow, a gold mono caption pops, and an optional starburst lands
last. Speed lines turn slowly behind it all on a halftone field in the character's colour.

    python cards.py thor "POKÉMON?!" 3.0     -> tmp/cards/thor_test.mp4 (preview)
"""
import math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FPS, W, H = 30, 1080, 960
INK, BONE, GOLD = (11, 14, 20), (242, 244, 247), (242, 181, 58)
BEBAS, XB, MONO = "fonts/BebasNeue-Regular.ttf", "fonts/RTD-InterXB.ttf", "fonts/RTD-MonoM.ttf"
F = lambda p, s: ImageFont.truetype(p, s)

# name, subtitle, accent (base, bright), picture, source label
OP, AOT, CG = "ONE PIECE · TOEI ANIMATION", "ATTACK ON TITAN · MAPPA / WIT", "CODE GEASS · SUNRISE"
CHARS = {
    "luffy":     ("LUFFY", "MONKEY D. LUFFY", (196, 32, 40), (240, 96, 90), "tmp/chars/luffy.png", OP),
    "hancock":   ("BOA HANCOCK", "PIRATE EMPRESS", (176, 30, 90), (240, 110, 160), "tmp/chars/hancock.png", OP),
    "marguerite": ("MARGUERITE", "KUJA WARRIOR", (60, 140, 70), (130, 210, 120), "tmp/chars/marguerite.png", OP),
    "nami":      ("NAMI", "THE NAVIGATOR", (214, 110, 30), (250, 170, 80), "tmp/chars/nami.png", OP),
    "boodle":    ("BOODLE", "MAYOR OF ORANGE TOWN", (200, 140, 30), (245, 200, 90), "tmp/chars/boodle.png", OP),
    "chouchou":  ("CHOUCHOU", "THE LOYAL DOG", (120, 120, 130), (210, 210, 220), "tmp/chars/chouchou.png", OP),
    "hachi":     ("HACHI", "THE FISHMAN", (180, 70, 110), (240, 130, 170), "../pics/hachi.jpg", OP),
    "charlos":   ("ST. CHARLOS", "CELESTIAL DRAGON", (90, 120, 60), (170, 200, 120), "tmp/chars/charlos.png", OP),
    "naruto":    ("NARUTO", "NARUTO UZUMAKI", (230, 120, 20), (255, 180, 70), "tmp/chars/naruto.png", "NARUTO · STUDIO PIERROT"),
    "eren":      ("EREN YEAGER", "THE ATTACK TITAN", (70, 110, 70), (140, 190, 130), "tmp/chars/eren.png", AOT),
    "armin":     ("ARMIN", "ARMIN ARLERT", (60, 100, 170), (130, 170, 240), "tmp/chars/armin.png", AOT),
    "levi":      ("LEVI", "CAPTAIN LEVI ACKERMAN", (60, 70, 90), (150, 165, 190), "tmp/chars/levi.png", AOT),
    "lelouch":   ("LELOUCH", "LELOUCH VI BRITANNIA", (110, 50, 160), (180, 130, 240), "tmp/chars/lelouch.jpg", CG),
    "zero":      ("ZERO", "ZERO REQUIEM", (110, 50, 160), (180, 130, 240), "tmp/chars/zero_requiem.jpg", CG),
    "gandalf":   ("GANDALF", "THE GREY", (120, 120, 120), (200, 200, 200), "tmp/chars/gandalf_still.jpg", "THE HOBBIT (2012) · WARNER BROS."),
}

def ease_out(p): p = min(max(p, 0), 1); return 1 - (1 - p) ** 3
def ease_back(p, s=1.9):
    p = min(max(p, 0), 1) - 1; return p * p * ((s + 1) * p + s) + 1

def halftone(acc):
    im = Image.new("RGB", (W, H), INK); d = ImageDraw.Draw(im)
    dark = tuple(int(c * 0.28) for c in acc)
    for y in range(0, H + 24, 24):
        for x in range(0, W + 24, 24):
            r = 2 + 7 * (1 - min(1, math.hypot(x - 760, y - 430) / 760))
            ox = 12 if (y // 24) % 2 else 0
            d.ellipse([x + ox - r, y - r, x + ox + r, y + r], fill=dark)
    return im

def speedlines(acc, angle):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx, cy = 760, 430
    for k in range(36):
        a = math.radians(angle + k * 10); a2 = a + math.radians(2.2)
        far = 1500
        d.polygon([(cx + 120 * math.cos(a), cy + 120 * math.sin(a)), (cx + far * math.cos(a), cy + far * math.sin(a)),
                   (cx + far * math.cos(a2), cy + far * math.sin(a2))], fill=acc + (38 if k % 2 else 18,))
    return im

def art_panel(path, box_w=500, box_h=760, border=12):
    im = Image.open(path).convert("RGB")
    s = min(box_w / im.width, box_h / im.height); im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    p = Image.new("RGBA", (im.width + 2 * border, im.height + 2 * border), BONE + (255,)); p.paste(im, (border, border))
    return p.rotate(3, expand=True, resample=Image.BICUBIC)

def shadowed(im, off=(14, 14), blur=10, alpha=170):
    out = Image.new("RGBA", (im.width + 60, im.height + 60), (0, 0, 0, 0))
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, alpha), (20 + off[0], 20 + off[1]), im.split()[3])
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur))); out.alpha_composite(im, (20, 20)); return out

def lettering(text, size, acc):
    f = F(BEBAS, size); w = int(f.getlength(text)) + 60; h = size + 50
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((22, 22), text, font=f, fill=acc + (255,), stroke_width=10, stroke_fill=acc + (255,))
    d.text((12, 12), text, font=f, fill=BONE + (255,), stroke_width=10, stroke_fill=INK + (255,))
    return im.rotate(-4, expand=True, resample=Image.BICUBIC)

def caption_box(text, size=34):
    f = F(MONO, size); w = int(f.getlength(text)) + 44
    im = Image.new("RGBA", (w, size + 30), GOLD + (255,)); ImageDraw.Draw(im).text((22, 12), text, font=f, fill=INK + (255,))
    return im.rotate(-4, expand=True, resample=Image.BICUBIC)

def burst(text, acc, size=74):
    f = F(BEBAS, size); tw = f.getlength(text); R = max(150, tw / 2 + 95); r = R * 0.74
    im = Image.new("RGBA", (int(2 * R + 20), int(2 * R * 0.72 + 20)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx, cy = im.width / 2, im.height / 2; pts = []
    for k in range(32):
        a = math.pi * k / 16; rr = R if k % 2 == 0 else r
        pts.append((cx + rr * math.cos(a), cy + rr * 0.62 * math.sin(a)))
    d.polygon([(x + 8, y + 8) for x, y in pts], fill=INK + (255,)); d.polygon(pts, fill=GOLD + (255,), outline=INK + (255,))
    d.text((cx, cy), text, font=f, fill=INK + (255,), anchor="mm")
    return im.rotate(6, expand=True, resample=Image.BICUBIC)

def tag(text):
    f = F(MONO, 22); w = int(f.getlength(text)) + 28
    im = Image.new("RGBA", (w, 40), (11, 14, 20, 215)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 4, 40], fill=GOLD + (255,)); d.text((16, 9), text, font=f, fill=BONE + (235,)); return im

def frames(char, burst_text, n):
    name, sub, acc, acc_hi, path, src = CHARS[char]
    bg = halftone(acc).convert("RGBA"); art = shadowed(art_panel(path))
    nm = lettering(name, 150 if len(name) <= 8 else 116, acc); cb = caption_box(sub)
    bs = burst(burst_text, acc) if burst_text else None; tg = tag(src)
    ax, ay = 300, 470
    for i in range(n):
        im = bg.copy(); im.alpha_composite(speedlines(acc_hi, i * 0.8))
        # art: slam in over 7 frames, shake for 4, then a slow push and float
        p = ease_out(i / 7); sc = 1.35 - 0.35 * p if i < 7 else 1.0 + 0.04 * (i - 7) / max(1, n - 7)
        shake = (10 * (1 - (i - 7) / 4) * (1 if i % 2 else -1)) if 7 <= i < 11 else 0
        a = art.resize((int(art.width * sc), int(art.height * sc)), Image.BICUBIC)
        if i < 7: a.putalpha(a.split()[3].point(lambda v: int(v * min(1, p * 1.6))))
        im.alpha_composite(a, (int(ax - a.width / 2 + shake), int(ay - a.height / 2 + shake * 0.6 - 4 * math.sin(i / 18))))
        # name: slides in from the right with a little overshoot
        q = ease_back((i - 5) / 9)
        if i >= 5: im.alpha_composite(nm, (int(1080 - (1080 - 560) * q), 210))
        if i >= 12:
            s2 = min(1, ease_back((i - 12) / 6)); c2 = cb.resize((max(1, int(cb.width * s2)), max(1, int(cb.height * s2))))
            im.alpha_composite(c2, (585, 410))
        if bs is not None and i >= 18:
            s3 = max(0.01, ease_back((i - 18) / 7, 2.4)); b2 = bs.resize((max(1, int(bs.width * s3)), max(1, int(bs.height * s3))))
            im.alpha_composite(b2, (int(815 - b2.width / 2), int(650 - b2.height / 2)))
        im.alpha_composite(tg, (36, H - 70))
        yield im.convert("RGB")

def render(char, burst_text, dur_frames, out):
    os.makedirs(os.path.dirname(out), exist_ok=True)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for fr in frames(char, burst_text, dur_frames): p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()
    return out

if __name__ == "__main__":
    c, b, d = sys.argv[1], (sys.argv[2] or None), float(sys.argv[3])
    print(render(c, b, round(d * FPS), f"tmp/cards/{c}_test.mp4"))
