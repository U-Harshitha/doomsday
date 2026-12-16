"""The Doomsday Handbook: 15 square (1080x1080) Instagram carousel slides, clean light editorial theme.
python handbook.py [n,n,...]  -> ../handbook/slide_01.jpg ... slide_15.jpg + ../handbook/contact.jpg
Movie stills are shown whole (scaled, never cropped). Comic covers come from Doom/comics (Marvel Database scans)."""
import os, io, subprocess, shutil, sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter

S, M = 1080, 72                      # canvas, side margin
FF = os.environ.get("FFMPEG") or shutil.which("ffmpeg")
ROOT = os.path.abspath("../..")
TRAILER = f"{ROOT}/avengers-doomsday-final-trailer-in-theaters-december-18-804-ytshorts.savetube.me.mp4"
COMICS = f"{ROOT}/Doom/comics"
OUT = f"{ROOT}/Episode 17/handbook"
N = 15

# light theme (series colours where they apply)
BG = (250, 250, 247)                 # paper white
CARD = (255, 255, 255)
INK = (11, 14, 20)                   # Snap Black
GREY = (92, 98, 114)
LINE = (226, 228, 232)
ACC = (47, 122, 87)                  # Ep 17 accent (Doom green)
HL = (92, 194, 143)                  # accent bright, used as a soft highlighter
RED = (215, 38, 49)                  # countdown only
CONF, REP, RUM = (61, 190, 122), (167, 176, 192), (242, 197, 49)
XB, SB, MONO = "fonts/RTD-InterXB.ttf", "fonts/RTD-InterSB.ttf", "fonts/RTD-MonoM.ttf"
TR = "Avengers: Doomsday final trailer"

def F(p, s): return ImageFont.truetype(p, s)
_D = ImageDraw.Draw(Image.new("RGB", (1, 1)))
def tl(t, f): return _D.textlength(t, font=f)

# ---------- pictures ----------
def still(path, t, w=S - 2 * M, max_h=392, gamma=1.0):
    r = subprocess.run([FF, "-v", "error", "-ss", f"{t:.3f}", "-i", path, "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"],
                       capture_output=True, check=True)
    im = Image.open(io.BytesIO(r.stdout)).convert("RGB")
    k = min(w / im.width, max_h / im.height)
    im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    return ImageEnhance.Brightness(im).enhance(gamma) if gamma != 1.0 else im

def cover(name, box, w, h):
    """a comic cover cut to w x h (cover art may be cropped; movie stills never are)"""
    im = Image.open(f"{COMICS}/{name}").convert("RGB").crop(box)
    k = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * k) + 1, int(im.height * k) + 1), Image.LANCZOS)
    l, t = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((l, t, l + w, t + h))

def rounded(im, r=22):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], r, fill=255)
    out = Image.new("RGBA", im.size, (0, 0, 0, 0)); out.paste(im, (0, 0), m)
    return out

def place(page, im, xy, r=22, shadow=True):
    ri = rounded(im, r)
    if shadow:
        P = 70
        sh = Image.new("RGBA", (ri.width + 2 * P, ri.height + 2 * P), (0, 0, 0, 0))
        sm = Image.new("L", sh.size, 0); ImageDraw.Draw(sm).rounded_rectangle([P, P + 8, P + ri.width, P + 8 + ri.height], r, fill=40)
        sh.putalpha(sm.filter(ImageFilter.GaussianBlur(14)))
        page.alpha_composite(sh, (xy[0] - P, xy[1] - P))
    page.alpha_composite(ri, xy)
    return xy[1] + im.height

# ---------- type ----------
def pill(d, xy, text, bg, fg, size=22, outline=None, anchor="l"):
    f = F(MONO, size); w = tl(text, f) + 30; h = size + 20
    x = xy[0] - w if anchor == "r" else (xy[0] - w / 2 if anchor == "m" else xy[0])
    d.rounded_rectangle([x, xy[1], x + w, xy[1] + h], h // 2, fill=bg, outline=outline, width=2 if outline else 0)
    d.text((x + w / 2, xy[1] + h / 2 + 1), text, font=f, fill=fg, anchor="mm")
    return x + w

def wrap(text, f, width):
    words, lines, cur = text.split(), [], []
    for w in words:
        if cur and tl(" ".join(cur + [w]).replace("*", ""), f) > width: lines.append(cur); cur = [w]
        else: cur.append(w)
    if cur: lines.append(cur)
    while len(lines) > 1 and len(lines[-1]) < 3 and len(lines[-2]) > 3:   # no one- or two-word last line
        lines[-1].insert(0, lines[-2].pop())
    return lines

def rich(d, text, xy, size=38, width=S - 2 * M, font=SB, col=INK, lh=1.42, center=False):
    """body copy; *word* gets a soft green highlighter behind it and turns extra bold"""
    f, fb = F(font, size), F(XB, size)
    x0, y = xy
    for ln in wrap(text, f, width):
        parts = [(w.replace("*", ""), "*" in w) for w in ln]
        lw = sum(tl(p + " ", fb if b else f) for p, b in parts) - tl(" ", f)
        x = (S - lw) / 2 if center else x0
        for i, (w, b) in enumerate(parts):
            ff_ = fb if b else f
            core = w.rstrip(".,:;?!")
            if b:
                cw = tl(core, ff_)
                d.rectangle([x - 3, y + size * 0.66, x + cw + 3, y + size * 1.14], fill=HL + (78,))
            d.text((x, y), w, font=ff_, fill=col)
            x += tl(w + (" " if i < len(parts) - 1 else ""), ff_)
        y += int(size * lh)
    return y

def title(d, text, y, size=76, width=S - 2 * M):
    f = F(XB, size)
    for ln in wrap(text, f, width):
        d.text((M, y), " ".join(ln), font=f, fill=INK); y += int(size * 1.12)
    return y

def frame(n, part=None, tag=None):
    """page furniture: handbook name + countdown on top, section label + fact tag, footer"""
    page = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(page, "RGBA")
    if part:
        d.text((M, 140), part, font=F(MONO, 22), fill=ACC, anchor="lm")
    if tag:
        bg, fg, ol = {"CONFIRMED": (CONF, INK, None), "REPORTED": (REP, INK, None), "RUMOUR": (RUM, INK, None),
                      "MY THEORY": (BG, INK, INK)}[tag]
        pill(d, (S - M, 126), tag, bg, fg, 18, ol, anchor="r")
    return page, d

def finish(content, n):
    """paper page + header/footer, with the content block centred between the two rules"""
    page = Image.new("RGBA", (S, S), BG + (255,)); d = ImageDraw.Draw(page, "RGBA")
    d.text((M, 64), "THE DOOMSDAY HANDBOOK", font=F(MONO, 20), fill=GREY, anchor="lm")
    pill(d, (S - M, 50), "1 DAY TO DOOMSDAY", RED, (255, 255, 255), 18, anchor="r")
    d.line([(M, 98), (S - M, 98)], fill=LINE, width=2)
    d.line([(M, S - 86), (S - M, S - 86)], fill=LINE, width=2)
    f = F(MONO, 20)
    d.text((M, S - 52), "ROAD TO DOOMSDAY", font=f, fill=INK, anchor="lm")
    d.text((M + tl("ROAD TO DOOMSDAY  ", f), S - 52), f"{n:02d} / {N}", font=f, fill=GREY, anchor="lm")
    if n < N: d.text((S - M, S - 52), "Swipe  →", font=F(SB, 24), fill=ACC, anchor="rm")
    bb = content.split()[3].point(lambda v: 255 if v > 24 else 0).getbbox()
    top, bot = 100, S - 86
    dy = int(top + (bot - top - (bb[3] - bb[1])) / 2 - bb[1]) if bb else 0
    page.alpha_composite(content, (0, dy))
    return page

def credit(d, y, text=TR, x=M):
    d.text((x, y + 10), "Still: " + text, font=F(MONO, 17), fill=GREY, anchor="lt")
    return y + 40

def std(n, part, head, src, t, text, tag=None, label=TR, gamma=1.0, max_h=392):
    """the standard page: section, headline, one whole still, credit, two or three lines of copy"""
    page, d = frame(n, part, tag)
    y = title(d, head, 172)
    im = still(src, t, max_h=max_h, gamma=gamma)
    y = place(page, im, ((S - im.width) // 2, y + 22))
    y = credit(d, y, label, (S - im.width) // 2)
    rich(d, text, (M, y + 14))
    return page

# ---------- the slides ----------
def slide(n):
    return finish(_slide(n), n)

def _slide(n):
    P1, P2, P3 = "PART 1  ·  THE MULTIVERSE", "PART 2  ·  THE CHARACTERS", "PART 3  ·  DOCTOR DOOM"
    if n == 1:
        page, d = frame(n)
        d.text((M, 150), "ROAD TO DOOMSDAY  ·  THE FINALE", font=F(MONO, 22), fill=ACC, anchor="lm")
        y = title(d, "The Doomsday", 186, size=104)
        f = F(XB, 104); d.text((M, y), "Handbook", font=f, fill=ACC); y += 122
        rich(d, "Everything to know before *Avengers: Doomsday* hits theaters.", (M, y + 4), size=32, col=GREY)
        im = still(TRAILER, 138.9, max_h=360)
        yy = place(page, im, ((S - im.width) // 2, y + 70))
        x = M
        for t in ("01  The multiverse", "02  The characters", "03  Doctor Doom"):
            x = pill(d, (x, yy + 24), t, CARD, INK, 20, LINE) + 14
        return page
    if n == 2:
        return std(n, P1, "What is the multiverse?", TRAILER, 93.0,
                   "Parallel *universes* existing side by side in one timeline. Every choice a person makes can *branch* into a new one.", gamma=1.45)
    if n == 3:
        return std(n, P1, "The sacred timeline", f"{ROOT}/Doom/harvest/loki_hands.mp4", 1.8,
                   "The *TVA* cut every branch to keep one sacred timeline. Then Loki broke it free. Now he holds every *timeline* together.",
                   label="Loki, season 2 finale (2023)", gamma=1.2, max_h=380)
    if n == 4:
        return std(n, P1, "Incursions", f"{ROOT}/The Marvels/monica-closes-the-tear.mp4", 15.5,
                   "Two universes *collide* like bubbles. In New Avengers (2013) two Earths get *8 hours*: destroy one, or both die.",
                   label="The Marvels (2023)")
    if n == 5:
        return std(n, P1, "The time heist link", TRAILER, 55.6,
                   "Strange was told one of his variants *caused* an incursion. The final trailer links it all to the *Endgame* time heist.",
                   tag="CONFIRMED", gamma=1.1)
    if n == 6:
        return std(n, P2, "The old Avengers", TRAILER, 159.4,
                   "Steve, Thor, Sam and Bucky are *back*, standing together against Doom.", tag="CONFIRMED", gamma=1.2)
    if n == 7:
        return std(n, P2, "Steve Rogers", TRAILER, 15.6,
                   "Steve stayed in the past with *Peggy*, and they had a son. Doom calls it a *stolen* life.", tag="CONFIRMED", gamma=1.1)
    if n == 8:
        return std(n, P2, "Thor", TRAILER, 125.3,
                   "Thor is back, and so is his daughter *Love*: the life he built after Endgame.", tag="CONFIRMED", gamma=1.1)
    if n == 9:
        return std(n, P2, "The Thunderbolts", TRAILER, 123.6,
                   "The *new* Avengers, led by Yelena. A second team ready to stand up to Doom.", tag="CONFIRMED", gamma=1.15)
    if n == 10:
        page, d = frame(n, P2, "CONFIRMED")
        y = title(d, "X-Men and the Fantastic Four", 172)
        w = (S - 2 * M - 24) // 2
        a, b = still(TRAILER, 142.0, w=w, gamma=1.1), still(TRAILER, 64.9, w=w, gamma=1.1)
        yy = place(page, a, (M, y + 22)); place(page, b, (M + w + 24, y + 22))
        f = F(XB, 26)
        d.text((M, yy + 16), "The original X-Men", font=f, fill=INK); d.text((M + w + 24, yy + 16), "The Fantastic Four", font=f, fill=INK)
        y = credit(d, yy + 50)
        rich(d, "Both teams join the fight, and in the trailer Doom kneels next to the Fantastic Four's *son*.", (M, y + 12))
        return page
    if n == 11:
        page, d = frame(n, P2, "REPORTED")
        y = title(d, "On Doom's side", 172)
        w, h = (S - 2 * M - 24) // 2, 236
        P = [("Immortal_Hulk_Vol_1_1.jpg", (60, 520, 1296, 1750), "Hulk", "REPORTED", REP),
             ("Scarlet_Witch_Vol_3_1.jpg", (200, 600, 1600, 2000), "Wanda", "RUMOUR", RUM),
             ("Doctor_Strange_Vol_1_169.jpg", (250, 700, 1150, 1560), "Doctor Strange", "RUMOUR", RUM),
             ("Captain_Marvel_Vol_8_1.jpg", (100, 330, 880, 1100), "Captain Marvel", "RUMOUR", RUM)]
        for i, (nm, bx, lab, st, col) in enumerate(P):
            x = M + (i % 2) * (w + 24); yy = y + 18 + (i // 2) * (h + 84)
            place(page, cover(nm, bx, w, h), (x, yy), r=18)
            d.text((x, yy + h + 14), lab, font=F(XB, 28), fill=INK)
            pill(d, (x + w, yy + h + 14), st, col, INK, 16, anchor="r")
        d.text((M, S - 120), "Comic covers: Marvel", font=F(MONO, 17), fill=GREY, anchor="lm")
        return page
    if n == 12:
        page, d = frame(n, P3)
        y = title(d, "Who is Victor Von Doom?", 172)
        w, h = (S - 2 * M - 24) // 2, 330
        place(page, cover("Fantastic_Four_Vol_1_5.jpg", (0, 300, 1980, 2400), w, h), (M, y + 22), r=18)
        place(page, cover("Books_of_Doom_Vol_1_1.jpg", (0, 700, 2063, 3131), w, h), (M + w + 24, y + 22), r=18)
        yy = y + 22 + h
        d.text((M, yy + 12), "Fantastic Four #5 (1962)", font=F(MONO, 17), fill=GREY, anchor="lt")
        d.text((M + w + 24, yy + 12), "Books of Doom #1 (2005)", font=F(MONO, 17), fill=GREY, anchor="lt")
        rich(d, "Raised in *Latveria*. Mephisto took his mother, a witch, so he mastered *science* and magic to bring her back.", (M, yy + 56))
        return page
    if n == 13:
        page, d = frame(n, P3, "REPORTED")
        y = title(d, "Doom's line", 172)
        im = still(TRAILER, 99.2, max_h=300, gamma=1.3)
        yy = place(page, im, ((S - im.width) // 2, y + 22))
        yy = credit(d, yy, TR, (S - im.width) // 2)
        d.rectangle([M, yy + 14, M + 8, yy + 150], fill=ACC)
        f = F(XB, 40); qy = yy + 14
        for ln in ("“The Avengers are living stolen", "lives. They must be returned.”"):
            d.text((M + 32, qy), ln, font=f, fill=INK); qy += 54
        pill(d, (M + 32, qy + 14), "MY THEORY", BG, INK, 16, INK)
        rich(d, "Doom lost his own *family* in an incursion.", (M + 210, qy + 10), size=30, width=S - 2 * M - 210)
        return page
    if n == 14:
        page, d = frame(n, P3)
        y = title(d, "Tomorrow we find out", 172)
        im = still(TRAILER, 95.6, max_h=330, gamma=1.1)
        yy = place(page, im, ((S - im.width) // 2, y + 22))
        yy = credit(d, yy, TR, (S - im.width) // 2)
        Q = ["Who wins?", "Who doesn't survive?", "What is Loki's role?", "Is The Void in it?", "Is Baby Franklin?"]
        f, fn = F(SB, 30), F(XB, 30)
        for i, q in enumerate(Q):
            x = M; qy = yy + 8 + i * 48
            d.text((x, qy), f"{i + 1:02d}", font=fn, fill=ACC); d.text((x + 56, qy), q, font=f, fill=INK)
        return page
    if n == 15:
        page, d = frame(n)
        ph = still(f"{ROOT}/Doom/doom-raw.mp4", 135.6, w=420, max_h=746, gamma=1.03)
        place(page, ph, (M, 150), r=26)
        x = M + ph.width + 56; w = S - M - x
        d.text((x, 176), "17 EPISODES  ·  17 DAYS", font=F(MONO, 20), fill=ACC, anchor="lm")
        f = F(XB, 92); d.text((x, 214), "Thank", font=f, fill=INK); d.text((x, 314), "you.", font=f, fill=ACC)
        y = rich(d, "For watching every episode of *Road to Doomsday* with me.", (x, 450), size=30, width=w, col=INK)
        d.line([(x, y + 26), (S - M, y + 26)], fill=LINE, width=2)
        d.text((x, y + 56), "Avengers: Doomsday", font=F(XB, 30), fill=INK)
        d.text((x, y + 98), "In theaters December 18", font=F(SB, 28), fill=GREY)
        pill(d, (x, y + 158), "NO SPOILERS, PLEASE", INK, (255, 255, 255), 18)
        rich(d, "Comment what you think after you watch.", (x, y + 222), size=26, width=w, col=GREY)
        return page

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    only = [int(x) for x in sys.argv[1].split(",")] if len(sys.argv) > 1 else range(1, N + 1)
    for n in only:
        slide(n).convert("RGB").save(f"{OUT}/slide_{n:02d}.jpg", quality=95, subsampling=0); print("slide", n)
    th = [Image.open(f"{OUT}/slide_{n:02d}.jpg").resize((360, 360)) for n in range(1, N + 1) if os.path.exists(f"{OUT}/slide_{n:02d}.jpg")]
    sheet = Image.new("RGB", (360 * 5 + 24, 360 * ((len(th) + 4) // 5) + 24), (210, 212, 216))
    for i, t in enumerate(th): sheet.paste(t, (12 + (i % 5) * 360, 12 + (i // 5) * 360))
    sheet.save(f"{OUT}/contact.jpg", quality=88)
