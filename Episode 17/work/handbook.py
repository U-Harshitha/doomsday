"""The Doomsday Handbook: 15 square (1080x1080) Instagram carousel slides in the series' comic-panel style.
python handbook.py            -> ../handbook/slide_01.jpg ... slide_15.jpg + ../handbook/contact.jpg
Stills come from the trailer and local footage (never cropped: horizontal stills are shown whole);
covers from Doom/comics (Marvel Database scans)."""
import os, io, re, subprocess, shutil
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
import comic
from comic import (caption_box, lettering, burst, bubble, stamp, framed, labelled, art, _shadowed,
                   INK, INK2, INK3, STEEL, BONE, GOLD, ACC, ACC_HI, BLACK, RED_STAMP, F_BEBAS, F_XB, F_SB, F_MONO)

S = 1080
FF = os.environ.get("FFMPEG") or shutil.which("ffmpeg")
ROOT = os.path.abspath("../..")
TRAILER = f"{ROOT}/avengers-doomsday-final-trailer-in-theaters-december-18-804-ytshorts.savetube.me.mp4"
OUT = f"{ROOT}/Episode 17/handbook"
RED, CONF, RUM = (215, 38, 49), (61, 190, 122), (242, 197, 49)
F_MONOM = "fonts/RTD-MonoM.ttf"
TR = "AVENGERS: DOOMSDAY — FINAL TRAILER"
N = 15

def F(p, s): return ImageFont.truetype(p, s)

def still(path, t, w=1032, max_h=440, gamma=1.0):
    """one frame, scaled whole (never cropped) to fit w x max_h"""
    r = subprocess.run([FF, "-v", "error", "-ss", f"{t:.3f}", "-i", path, "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"],
                       capture_output=True, check=True)
    im = Image.open(io.BytesIO(r.stdout)).convert("RGB")
    k = min(w / im.width, max_h / im.height)
    im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    if gamma != 1.0: im = ImageEnhance.Brightness(im).enhance(gamma)
    return im

# ---------- page furniture ----------
def background():
    im = Image.new("RGBA", (S, S), INK + (255,)); d = ImageDraw.Draw(im)
    for x in range(0, S + 1, 72): d.line([(x, 0), (x, S)], fill=INK3 + (255,), width=1)
    for y in range(0, S + 1, 72): d.line([(0, y), (S, y)], fill=INK3 + (255,), width=1)
    # accent halftone in the top-right and bottom-left corners (classic comic shading)
    import math
    step = 20
    for j, y in enumerate(range(0, S + step, step)):
        for x in range(-step, S + step, step):
            xx = x + (step // 2 if j % 2 else 0)
            k = max(0.0, 1 - min(math.hypot(xx - S, y), math.hypot(xx, y - S)) / 620)
            r = 1.0 + 6.5 * k ** 1.7
            if r > 1.3: d.ellipse([xx - r, y - r, xx + r, y + r], fill=ACC + (150,))
    return im

def border(im):
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, S - 1, S - 1], outline=BLACK, width=16)
    d.rectangle([16, 16, S - 17, S - 17], outline=BONE, width=4)

def box(text, bg, fg, size=26, outline=None):
    f = F(F_MONOM, size); tw = ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(text, font=f)
    im = Image.new("RGBA", (int(tw) + 32, size + 22), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if bg: d.rectangle([0, 0, im.width - 1, im.height - 1], fill=bg)
    if outline: d.rectangle([1, 1, im.width - 2, im.height - 2], outline=outline, width=3)
    d.text((16, im.height // 2), text, font=f, fill=fg, anchor="lm")
    return im

def chrome(im, page, tag=None):
    """countdown top-right, fact tag or series bug top-left, page number + swipe at the bottom"""
    cd = box("1 DAY TO DOOMSDAY", RED, BONE, 26)
    im.alpha_composite(cd, (S - 44 - cd.width, 44))
    if tag:
        bg, fg, ol = {"CONFIRMED": (CONF, INK, None), "REPORTED": (STEEL, INK, None), "RUMOUR": (RUM, INK, None),
                      "MY THEORY": (None, BONE, BONE)}[tag]
        im.alpha_composite(box(tag, bg, fg, 26, ol), (44, 44))
    else:
        f = F(F_BEBAS, 40); d = ImageDraw.Draw(im)
        w1 = d.textlength("ROAD TO ", font=f); w2 = d.textlength("DOOMSDAY", font=f)
        d.rectangle([44, 44, 44 + w1 + w2 + 28, 92], fill=(11, 14, 20, 230))
        d.text((58, 69), "ROAD TO ", font=f, fill=BONE, anchor="lm"); d.text((58 + w1, 69), "DOOMSDAY", font=f, fill=ACC_HI, anchor="lm")
    d = ImageDraw.Draw(im); f = F(F_MONOM, 24)
    pn = box(f"{page:02d} / {N}", (11, 14, 20, 235), STEEL, 22); im.alpha_composite(pn, (40, S - 52 - pn.height // 2))
    if page < N: d.text((S - 48, S - 52), "SWIPE  →", font=f, fill=GOLD, anchor="rm")

def src_tag(label):
    f = F(F_MONOM, 22); tw = ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(label, font=f)
    im = Image.new("RGBA", (int(tw) + 36, 40), (11, 14, 20, 215)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 6, 39], fill=ACC_HI); d.text((20, 20), label, font=f, fill=BONE, anchor="lm")
    return im

def put(im, el, c):
    im.alpha_composite(el, (int(c[0] - el.width / 2), int(c[1] - el.height / 2)))

def head(im, section, title, y=150, size=118, col=BONE, shadow=ACC):
    if section: put(im, caption_box(section, 30), (S // 2, y))
    t = lettering(title, size, col, shadow)
    if t.width > S - 90:
        t = t.resize((S - 90, int(t.height * (S - 90) / t.width)), Image.LANCZOS)
    put(im, t, (S // 2, y + 98))

def picture(im, img, top, tag):
    """a whole movie still as a framed comic panel, source tag under it; returns the y below the tag"""
    fr = framed(img.convert("RGB"), border=8)
    x = (S - fr.width) // 2 + 8
    im.alpha_composite(fr, (x - 8, top))
    y = top + img.height + 16
    if tag:
        t = src_tag(tag); im.alpha_composite(t, (x + 4, y + 6)); y += 46
    return y

def body(im, text, top, width=990, size=34, x=None, line=1.34, center=True):
    """Inter ExtraBold body copy; *word* is the gold keyword"""
    d = ImageDraw.Draw(im); f = F(F_XB, size)
    words = text.split(); lines, cur = [], []
    plain = lambda ws: " ".join(w.replace("*", "") for w in ws)
    for w in words:
        if cur and d.textlength(plain(cur + [w]), font=f) > width: lines.append(cur); cur = [w]
        else: cur.append(w)
    if cur: lines.append(cur)
    y = top
    for ln in lines:
        tw = d.textlength(plain(ln), font=f)
        xx = (S - tw) / 2 if center else x
        for i, w in enumerate(ln):
            gold = w.startswith("*") or w.endswith("*") or w.rstrip(".,:?!").endswith("*")
            ww = w.replace("*", "") + (" " if i < len(ln) - 1 else "")
            d.text((xx + 3, y + 3), ww, font=f, fill=BLACK)
            d.text((xx, y), ww, font=f, fill=GOLD if gold else BONE)
            xx += d.textlength(ww, font=f)
        y += int(size * line)
    return y

# ---------- the slides ----------
def slide(n):
    im = background()
    tag = None
    if n == 1:   # cover
        put(im, caption_box("ROAD TO DOOMSDAY  ·  THE FINALE", 30), (S // 2, 150))
        put(im, lettering("THE DOOMSDAY", 120, BONE, ACC), (S // 2, 240))
        put(im, lettering("HANDBOOK", 170, ACC_HI, BLACK), (S // 2, 370))
        y = picture(im, still(TRAILER, 138.9, max_h=400), 470, TR)
        put(im, burst("SAVE THIS!", 60, 320, 140, GOLD, INK, seed=8), (900, 500))
        body(im, "The multiverse, the heroes and *Doom*, before Avengers: Doomsday hits theaters.", y + 10, width=900, size=34)
    elif n == 2:
        head(im, "PART 1  ·  THE MULTIVERSE", "THE MULTIVERSE")
        y = picture(im, still(TRAILER, 93.0, gamma=1.35), 318, TR)
        body(im, "Parallel *universes* existing side by side in one timeline. Every choice a person makes can *branch* into a new one.", y + 12)
    elif n == 3:
        head(im, "PART 1  ·  THE MULTIVERSE", "THE SACRED TIMELINE")
        y = picture(im, still(f"{ROOT}/Doom/harvest/loki_hands.mp4", 1.8, gamma=1.15), 318, "LOKI — S2 FINALE (2023)")
        body(im, "The *TVA* cut every branch to keep one sacred timeline. Then Loki broke it free. Now he holds every *timeline* together.", y + 12)
    elif n == 4:
        head(im, "PART 1  ·  THE MULTIVERSE", "INCURSIONS")
        y = picture(im, still(f"{ROOT}/The Marvels/monica-closes-the-tear.mp4", 15.5), 318, "THE MARVELS (2023)")
        put(im, burst("8 HOURS", 70, 300, 150, GOLD, INK, seed=19), (900, 330))
        body(im, "Two universes *collide* like bubbles. In New Avengers (2013) two Earths get *8 hours*: destroy one, or both die.", y + 12)
    elif n == 5:
        tag = "CONFIRMED"
        head(im, "PART 1  ·  THE MULTIVERSE", "THE TIME HEIST LINK")
        y = picture(im, still(TRAILER, 55.6, gamma=1.1), 318, TR)
        body(im, "Strange was told one of his variants *caused* an incursion. The final trailer links it all to the *Endgame* time heist.", y + 12)
    elif n == 6:
        tag = "CONFIRMED"
        head(im, "PART 2  ·  THE CHARACTERS", "THE OLD AVENGERS")
        y = picture(im, still(TRAILER, 159.4, gamma=1.2), 318, TR)
        body(im, "*Steve*, Thor, Sam and Bucky are back, standing together against Doom.", y + 12, width=900)
    elif n == 7:
        tag = "CONFIRMED"
        head(im, "PART 2  ·  THE CHARACTERS", "STEVE ROGERS")
        y = picture(im, still(TRAILER, 15.6, gamma=1.15), 318, TR)
        put(im, bubble(["Steven Grant Rogers?"], 40, 470, tail="bl"), (790, 450))
        body(im, "Steve stayed in the past with *Peggy*, and they had a son. Doom calls it a *stolen* life.", y + 12)
    elif n == 8:
        tag = "CONFIRMED"
        head(im, "PART 2  ·  THE CHARACTERS", "THOR")
        y = picture(im, still(TRAILER, 125.3, gamma=1.1), 318, TR)
        body(im, "Thor is back, and so is his daughter *Love*: the life he built after Endgame.", y + 12, width=900)
    elif n == 9:
        tag = "CONFIRMED"
        head(im, "PART 2  ·  THE CHARACTERS", "THE THUNDERBOLTS")
        y = picture(im, still(TRAILER, 123.6, gamma=1.15), 318, TR)
        body(im, "The *new* Avengers, led by Yelena. A second team ready to stand up to *Doom*.", y + 12, width=900)
    elif n == 10:
        tag = "CONFIRMED"
        head(im, "PART 2  ·  THE CHARACTERS", "X-MEN + FANTASTIC FOUR")
        a = framed(still(TRAILER, 142.0, w=690, max_h=300, gamma=1.1), border=8)
        b = framed(still(TRAILER, 64.9, w=690, max_h=300, gamma=1.1), border=8)
        im.alpha_composite(a.rotate(-1.5, expand=True, resample=Image.BICUBIC), (36, 300))
        im.alpha_composite(b.rotate(1.5, expand=True, resample=Image.BICUBIC), (S - b.width - 40, 520))
        put(im, caption_box("THE ORIGINAL X-MEN", 28), (850, 420))
        put(im, caption_box("THE FANTASTIC FOUR", 28, BONE), (230, 700))
        t = src_tag(TR); im.alpha_composite(t, (S - t.width - 52, 852))
        body(im, "The original *X-Men* join the fight, and so do the Fantastic Four. Doom kneels by their *son*.", 912, size=34)
    elif n == 11:
        tag = "REPORTED"
        head(im, "PART 2  ·  THE CHARACTERS", "ON DOOM'S SIDE")
        P = [("Immortal_Hulk_Vol_1_1.jpg", (60, 520, 1296, 1750), "HULK  ·  REPORTED", (290, 455), ACC_HI, -2),
             ("Scarlet_Witch_Vol_3_1.jpg", (200, 640, 1600, 2040), "WANDA  ·  RUMOUR", (790, 455), (232, 80, 90), 2),
             ("Doctor_Strange_Vol_1_169.jpg", (280, 760, 1100, 1580), "STRANGE  ·  RUMOUR", (290, 735), GOLD, 1.5),
             ("Captain_Marvel_Vol_8_1.jpg", (150, 420, 850, 1120), "CAPTAIN MARVEL  ·  RUMOUR", (790, 735), (110, 160, 240), -1.5)]
        for name, bx, lab, c, col, r in P:
            a = art(name, bx, 360); sq = a.crop((0, 0, a.width, min(a.height, 200)))
            put(im, labelled(sq, lab, col, 28).rotate(r, expand=True, resample=Image.BICUBIC), c)
        body(im, "Hulk, *reportedly* collected by Doom. Rumoured: Wanda back from the dead, Strange and Captain Marvel.", 916, size=32)
    elif n == 12:
        head(im, "PART 3  ·  DOCTOR DOOM", "VICTOR VON DOOM")
        a = framed(art("Fantastic_Four_Vol_1_5.jpg", (0, 0, 1980, 2400), 380))
        b = framed(art("Books_of_Doom_Vol_1_1.jpg", (0, 650, 2063, 3131), 380))
        k = min(1, 470 / a.height); a = a.resize((int(a.width * k), int(a.height * k)), Image.LANCZOS)
        k = min(1, 470 / b.height); b = b.resize((int(b.width * k), int(b.height * k)), Image.LANCZOS)
        put(im, a.rotate(-2.5, expand=True, resample=Image.BICUBIC), (300, 560))
        put(im, b.rotate(2, expand=True, resample=Image.BICUBIC), (780, 560))
        put(im, burst("LATVERIA", 64, 330, 140, GOLD, INK, seed=8), (540, 790))
        body(im, "Raised in *Latveria*. Mephisto took his mother, a witch, so he mastered *science* and magic to bring her back.", 860, size=34)
    elif n == 13:
        tag = "REPORTED"
        head(im, "PART 3  ·  DOCTOR DOOM", "DOOM'S LINE")
        y = picture(im, still(TRAILER, 99.2, gamma=1.25), 318, TR)
        put(im, bubble(["The Avengers are living stolen lives.", "They must be returned."], 38, 700, tail="bl"), (600, 470))
        put(im, box("MY THEORY", None, BONE, 24, BONE), (S // 2, y + 26))
        body(im, "Doom lost his own *family* in an incursion, and he blames the Avengers.", y + 62, width=900, size=34)
    elif n == 14:
        head(im, "PART 3  ·  DOCTOR DOOM", "TOMORROW WE FIND OUT")
        y = picture(im, still(TRAILER, 95.6, gamma=1.1), 318, TR)
        Q = [("WHO WINS?", GOLD), ("WHO DOESN'T SURVIVE?", BONE), ("LOKI'S ROLE?", ACC_HI), ("THE VOID?", BONE), ("BABY FRANKLIN?", GOLD)]
        rows = [Q[:3], Q[3:]]
        for r, row in enumerate(rows):
            els = [caption_box(t, 27, c) for t, c in row]
            tot = sum(e.width for e in els) + 18 * (len(els) - 1); x = (S - tot) // 2
            for e in els:
                im.alpha_composite(e, (x, y + 18 + r * 80)); x += e.width + 18
    elif n == 15:
        ph = still(f"{ROOT}/Doom/doom-raw.mp4", 135.6, w=420, max_h=740, gamma=1.03)
        fr = framed(ph, border=10)
        im.alpha_composite(fr.rotate(-2, expand=True, resample=Image.BICUBIC), (34, 150))
        cx = 760
        put(im, caption_box("17 EPISODES  ·  17 DAYS", 28), (cx, 190))
        put(im, lettering("THANK", 160, BONE, ACC), (cx, 315))
        put(im, lettering("YOU!", 160, ACC_HI, BLACK), (cx, 470))
        put(im, bubble(["For watching every", "episode with me."], 36, 440, tail="bl"), (cx, 690))
        put(im, caption_box("IN THEATERS  ·  DEC 18", 30, BONE), (cx, 835))
        put(im, burst("NO SPOILERS!", 60, 440, 160, GOLD, INK, seed=12, sub="comment what you thought"), (cx, 950))
    border(im)
    chrome(im, n, tag)
    return im.convert("RGB")

if __name__ == "__main__":
    import sys
    os.makedirs(OUT, exist_ok=True)
    only = [int(x) for x in sys.argv[1].split(",")] if len(sys.argv) > 1 else range(1, N + 1)
    for n in only:
        slide(n).save(f"{OUT}/slide_{n:02d}.jpg", quality=95, subsampling=0); print("slide", n)
    th = [Image.open(f"{OUT}/slide_{n:02d}.jpg").resize((360, 360)) for n in range(1, N + 1) if os.path.exists(f"{OUT}/slide_{n:02d}.jpg")]
    sheet = Image.new("RGB", (360 * 5, 360 * ((len(th) + 4) // 5)), INK)
    for i, t in enumerate(th): sheet.paste(t, ((i % 5) * 360, (i // 5) * 360))
    sheet.save(f"{OUT}/contact.jpg", quality=88)
