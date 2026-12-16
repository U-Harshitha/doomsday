"""The Doomsday Handbook: 20 square (1080x1080) Instagram carousel slides, clean light editorial theme.
python handbook.py [n,n,...]  -> ../handbook/slide_01.jpg ... slide_20.jpg + ../handbook/contact.jpg
Movie stills are shown whole (scaled, never cropped). Comic covers come from Doom/comics (Marvel Database scans)."""
import os, io, subprocess, shutil, sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter

S, M = 1080, 72                      # canvas, side margin
FF = os.environ.get("FFMPEG") or shutil.which("ffmpeg")
ROOT = os.path.abspath("../..")
TRAILER = f"{ROOT}/avengers-doomsday-final-trailer-in-theaters-december-18-804-ytshorts.savetube.me.mp4"
COMICS = f"{ROOT}/Doom/comics"
OUT = f"{ROOT}/Episode 17/handbook"
N = 20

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
PICS = f"{OUT}/pics"
TB = "Thunderbolts* (2025)"

def pic(name, w=S - 2 * M, max_h=392, box=None, gamma=1.0):
    """a picture file scaled whole (box crops posters only, never movie stills)"""
    im = Image.open(f"{PICS}/{name}").convert("RGB")
    if box: im = im.crop(box)
    k = min(w / im.width, max_h / im.height)
    im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    return ImageEnhance.Brightness(im).enhance(gamma) if gamma != 1.0 else im

def std_im(n, part, head, im, text, label, tag=None, size=38):
    page, d = frame(n, part, tag)
    y = title(d, head, 172)
    y = place(page, im, ((S - im.width) // 2, y + 22))
    y = credit(d, y, label, (S - im.width) // 2)
    rich(d, text, (M, y + 14), size=size)
    return page

def grid4(page, d, y, items, h=230):
    """2x2 grid of whole stills with a name and a small grey line under each"""
    w = (S - 2 * M - 24) // 2
    for i, (im, name, sub) in enumerate(items):
        x = M + (i % 2) * (w + 24); yy = y + (i // 2) * (h + 86)
        place(page, im, (x + (w - im.width) // 2, yy), r=18)
        d.text((x, yy + h + 12), name, font=F(XB, 27), fill=INK)
        d.text((x, yy + h + 48), sub, font=F(SB, 21), fill=GREY)
    return y + 2 * (h + 86)

def slide(n):
    return finish(_slide(n), n)

def _slide(n):
    P0, P1, P2, P3 = "THE SERIES", "PART 1  ·  THE MULTIVERSE", "PART 2  ·  THE CHARACTERS", "PART 3  ·  DOCTOR DOOM"
    if n == 1:
        page, d = frame(n)
        im = pic("doomsday_cast_art.jpg", max_h=560)
        yy = place(page, im, ((S - im.width) // 2, 118))
        d.text((M, yy + 40), "ROAD TO DOOMSDAY  ·  ALL 17 EPISODES", font=F(MONO, 22), fill=ACC, anchor="lm")
        f = F(XB, 84)
        d.text((M, yy + 64), "The Doomsday", font=f, fill=INK)
        d.text((M + tl("The Doomsday ", f), yy + 64), "Handbook", font=f, fill=ACC) if tl("The Doomsday Handbook", f) <= S - 2 * M else \
            d.text((M, yy + 158), "Handbook", font=f, fill=ACC)
        yb = yy + (64 + 96 if tl("The Doomsday Handbook", f) <= S - 2 * M else 158 + 96)
        x = M
        for t in ("01  The multiverse", "02  The characters", "03  Doctor Doom"):
            x = pill(d, (x, yb + 18), t, CARD, INK, 20, LINE) + 14
        return page
    if n == 2:
        page, d = frame(n, P0)
        y = title(d, "17 days, 17 episodes", 172)
        rich(d, "Every hero and story we covered on the road to Doomsday:", (M, y + 6), size=30, col=GREY)
        T = ["Iron Man", "Thor", "Captain America", "Sam & Bucky", "Black Widow family", "Black Panther & Namor",
             "Loki", "Ant-Man", "Hulk & Shang-Chi", "Doctor Strange", "Wanda & Vision", "Spider-Man",
             "Thunderbolts", "Fantastic Four", "X-Men, part 1", "X-Men, part 2", "Doom & the multiverse"]
        f = F(SB, 30); x, yy = M, y + 76
        for i, t in enumerate(T):
            last = i == len(T) - 1
            w = tl(t, f) + 40
            if x + w > S - M: x, yy = M, yy + 76
            d.rounded_rectangle([x, yy, x + w, yy + 60], 30, fill=ACC if last else CARD, outline=None if last else LINE, width=2)
            d.text((x + w / 2, yy + 31), t, font=f, fill=(255, 255, 255) if last else INK, anchor="mm")
            x += w + 12
        rich(d, "Swipe for the short version of *all* of it.", (M, yy + 110), size=32)
        return page
    if n == 3:
        return std(n, P1, "What is the multiverse?", TRAILER, 93.0,
                   "Endless *realities* side by side. Every big choice can split off a new *branch*: a world where things went differently.", gamma=1.45)
    if n == 4:
        return std(n, P1, "Who guards the timelines?", f"{ROOT}/Doom/harvest/loki_hands.mp4", 1.8,
                   "The *TVA* used to cut off every new branch. At the end of Loki season 2, Loki gives up everything to hold *all* of them together.",
                   label="Loki, season 2 finale (2023)", gamma=1.2, max_h=380)
    if n == 5:
        return std(n, P1, "When universes collide", f"{ROOT}/The Marvels/monica-closes-the-tear.mp4", 15.5,
                   "That collision is an *incursion*: two realities touch and one destroys the other. The Marvels showed a *tear* between worlds.",
                   label="The Marvels (2023)")
    if n == 6:
        return std(n, P1, "From Kang to Doom", f"{ROOT}/Doom/harvest/council.mp4", 0.4,
                   "The saga was built around *Kang* and his council of variants. In 2024 Marvel changed course: the big villain is now *Doctor Doom*.",
                   label="Ant-Man and the Wasp: Quantumania (2023)", gamma=1.5)
    if n == 7:
        return std(n, P2, "The originals", TRAILER, 159.4,
                   "Tony is gone, but *Steve Rogers* is back, and Thor is fighting to protect his daughter *Love*.", tag="CONFIRMED", gamma=1.2)
    if n == 8:
        return std(n, P2, "Captain America now", TRAILER, 114.6,
                   "Sam Wilson carries the *shield* and wants to rebuild the Avengers. Bucky left politics for the *Thunderbolts*.",
                   tag="CONFIRMED", gamma=1.4)
    if n == 9:
        return std(n, P2, "Wakanda and Talokan", TRAILER, 128.5,
                   "Shuri is *Black Panther* now. M'Baku and Namor, king of the underwater nation *Talokan*, are in the cast too.",
                   tag="CONFIRMED", gamma=1.1)
    if n == 10:
        page, d = frame(n, P2, "CONFIRMED")
        y = title(d, "Meet the Thunderbolts", 172)
        im = pic("thunderbolts_poster.jpg", max_h=380, box=(0, 610, 1500, 1330))
        yy = place(page, im, ((S - im.width) // 2, y + 22))
        yy = credit(d, yy, "Thunderbolts* poster (2025)", (S - im.width) // 2)
        P = [("Yelena Belova", "The leader, Natasha's sister"), ("Bucky Barnes", "The Winter Soldier"),
             ("Red Guardian", "Yelena's dad, Russia's super-soldier"), ("John Walker", "U.S. Agent"),
             ("Ghost", "Phases through walls"), ("Bob", "The Sentry")]
        w = (S - 2 * M) // 2
        for i, (a, b) in enumerate(P):
            x = M + (i % 2) * w; ty = yy + 10 + (i // 2) * 72
            d.text((x, ty), a, font=F(XB, 29), fill=INK)
            d.text((x, ty + 35), b, font=F(SB, 23), fill=GREY)
        return page
    if n == 11:
        return std_im(n, P2, "The New Avengers", pic("Valentina_with_the_Thunderbolts.jpg", max_h=372),
                      "Valentina sells the misfits to the world as the *New Avengers*. Sam is building his own team, so there are *two* Avengers now.",
                      TB, tag="CONFIRMED")
    if n == 12:
        page, d = frame(n, P2)
        y = title(d, "Bob: the Sentry and the Void", 172)
        w = (S - 2 * M - 24) // 2
        a, b = pic("Sentry_appears.png", w=w, max_h=300), pic("Void_levitating_in_NYC.png", w=w, max_h=300, gamma=1.1)
        yy = place(page, a, (M, y + 22)); place(page, b, (M + w + 24, y + 22))
        for x, lab, col, head, txt in ((M, "THE GOOD SIDE", CONF, "The Sentry", "Golden hero with super strength and flight. Earth's most powerful man."),
                                       (M + w + 24, "THE BAD SIDE", INK, "The Void", "His depression made real. It pulls people into shadow, trapped in their worst memories.")):
            pill(d, (x, yy + 18), lab, col, (255, 255, 255) if col == INK else INK, 16)
            d.text((x, yy + 66), head, font=F(XB, 30), fill=INK)
            ey = rich(d, txt, (x, yy + 110), size=25, width=w, col=GREY, lh=1.38)
        d.line([(M, ey + 24), (S - M, ey + 24)], fill=LINE, width=2)
        rich(d, "Lewis Pullman is in the Doomsday cast. Which side *shows up* is the big question.", (M, ey + 48), size=32)
        d.text((M, S - 120), "Stills: " + TB, font=F(MONO, 17), fill=GREY, anchor="lm")
        return page
    if n == 13:
        return std(n, P2, "The X-Men are back", TRAILER, 142.0,
                   "The *original* Fox cast returns: Patrick Stewart, Ian McKellen, James Marsden, Rebecca Romijn, Alan Cumming, Kelsey Grammer and Channing Tatum.",
                   tag="CONFIRMED", gamma=1.1, max_h=360)
    if n == 14:
        page, d = frame(n, P2, "CONFIRMED")
        y = title(d, "Meet the X-Men", 172)
        X = [("professor.png", "Professor X", "Patrick Stewart"), ("magneto.png", "Magneto", "Ian McKellen"),
             ("cyclops.png", "Cyclops", "James Marsden"), ("mystique.jpeg", "Mystique", "Rebecca Romijn"),
             ("nightcrawler.jpeg", "Nightcrawler", "Alan Cumming"), ("beast.png", "Beast", "Kelsey Grammer"),
             ("gambit.png", "Gambit", "Channing Tatum")]
        g = 16; w = (S - 2 * M - 3 * g) // 4; h = int(w * 1.1)
        for i in range(8):
            x = M + (i % 4) * (w + g); yy = y + 22 + (i // 4) * (h + 82)
            if i < len(X):
                f, nm, ac = X[i]
                im = Image.open(f"{PICS}/xmen_{f}").convert("RGB")
                k = max(w / im.width, h / im.height)
                im = im.resize((int(im.width * k) + 1, int(im.height * k) + 1), Image.LANCZOS)
                l = (im.width - w) // 2; t = int((im.height - h) * 0.15)
                place(page, im.crop((l, t, l + w, t + h)), (x, yy), r=16)
                d.text((x + 2, yy + h + 12), nm, font=F(XB, 24), fill=INK)
                d.text((x + 2, yy + h + 44), ac, font=F(SB, 19), fill=GREY)
            else:
                d.rounded_rectangle([x, yy, x + w, yy + h], 16, fill=CARD, outline=LINE, width=2)
                d.text((x + w / 2, yy + h / 2 - 34), "?", font=F(XB, 80), fill=LINE, anchor="mm")
                d.text((x + w / 2, yy + h / 2 + 40), "Wolverine", font=F(XB, 24), fill=INK, anchor="mm")
                d.text((x + 2, yy + h + 12), "Not confirmed", font=F(XB, 24), fill=GREY)
                d.text((x + 2, yy + h + 44), "Deadpool too", font=F(SB, 19), fill=GREY)
        d.text((M, y + 22 + 2 * (h + 82) + 6), "Art: Avengers: Doomsday character posters and promo stills", font=F(MONO, 17), fill=GREY, anchor="lt")
        return page
    if n == 15:
        page, d = frame(n, P2, "CONFIRMED")
        y = title(d, "The Fantastic Four", 172)
        w = (S - 2 * M - 24) // 2
        a, b = still(TRAILER, 65.5, w=w, gamma=1.3), still(TRAILER, 66.6, w=w, gamma=1.3)
        yy = place(page, a, (M, y + 22)); place(page, b, (M + w + 24, y + 22))
        f = F(XB, 26)
        d.text((M, yy + 16), "Reed and Sue", font=f, fill=INK); d.text((M + w + 24, yy + 16), "Johnny and Ben", font=f, fill=INK)
        y = credit(d, yy + 50)
        rich(d, "They come from *Earth-828*. In First Steps they stop Galactus and welcome baby *Franklin*, and Doom is already watching.", (M, y + 12))
        return page
    if n == 16:
        page, d = frame(n, P3)
        y = title(d, "Who is Doctor Doom?", 172)
        w, h = (S - 2 * M - 24) // 2, 330
        place(page, cover("Fantastic_Four_Vol_1_5.jpg", (0, 300, 1980, 2400), w, h), (M, y + 22), r=18)
        place(page, cover("Doctor_Doom_Vol_1_1.jpg", (0, 330, 1280, 1968), w, h), (M + w + 24, y + 22), r=18)
        yy = y + 22 + h
        d.text((M, yy + 12), "Fantastic Four #5 (1962)", font=F(MONO, 17), fill=GREY, anchor="lt")
        d.text((M + w + 24, yy + 12), "Doctor Doom #1 (2019)", font=F(MONO, 17), fill=GREY, anchor="lt")
        rich(d, "Created by Stan Lee and Jack Kirby in *1962*. Ruler of Latveria, genius inventor, *sorcerer*, and the Fantastic Four's greatest enemy.", (M, yy + 56))
        return page
    if n == 17:
        return std(n, P3, "Same face, other side", TRAILER, 85.5,
                   "Robert Downey Jr. played Tony Stark for 11 years. At Comic-Con 2024 he took off a mask and was revealed as *Doctor Doom*.",
                   tag="CONFIRMED", gamma=1.2)
    if n == 18:
        page, d = frame(n, P3)
        y = title(d, "What comes after", 172)
        h = 420; w = 290
        place(page, cover("Secret_Wars_Vol_1_1.jpg", (0, 0, 900, 1366), w, h), (M, y + 26), r=18)
        x = M + w + 44; tw = S - M - x
        d.text((x, y + 34), "Secret Wars (2015)", font=F(MONO, 18), fill=GREY, anchor="lt")
        yy = rich(d, "In the comic, the multiverse dies and Doom rebuilds what's left into *Battleworld*, with himself as God Emperor.", (x, y + 74), size=31, width=tw)
        d.line([(x, yy + 20), (S - M, yy + 20)], fill=LINE, width=2)
        d.text((x, yy + 44), "Avengers: Secret Wars", font=F(XB, 30), fill=INK)
        d.text((x, yy + 86), "Next, in December 2027", font=F(SB, 26), fill=GREY)
        return page
    if n == 19:
        page, d = frame(n, "BEFORE YOU GO")
        y = title(d, "Before December 18", 172)
        rich(d, "Short on time? Watch these six and you're ready:", (M, y + 6), size=30, col=GREY)
        L = [("Avengers: Endgame", "2019"), ("Loki, season 2", "2023"), ("Captain America: Brave New World", "2025"),
             ("Thunderbolts*", "2025"), ("The Fantastic Four: First Steps", "2025"), ("X-Men: Days of Future Past", "2014")]
        f, fn, fy = F(SB, 32), F(XB, 32), F(MONO, 20)
        yy = y + 72
        for i, (t, yr) in enumerate(L):
            d.text((M, yy), f"{i + 1:02d}", font=fn, fill=ACC); d.text((M + 64, yy), t, font=f, fill=INK)
            d.text((S - M, yy + 20), yr, font=fy, fill=GREY, anchor="rm")
            if i < len(L) - 1: d.line([(M, yy + 60), (S - M, yy + 60)], fill=LINE, width=2)
            yy += 76
        return page
    if n == 20:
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
        rich(d, "Save this and send it to your movie buddy.", (x, y + 222), size=26, width=w, col=GREY)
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
