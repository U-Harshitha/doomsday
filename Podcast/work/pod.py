"""Doomsday rant: one long-form 16:9 video + two vertical Reels (Part 1 / Part 2) from one 22-minute two-person take.

python pod.py cut            -> tmp/cuts_<name>.json (kept source pieces per output, pauses tightened by audio level)
python pod.py spine <name>   -> tmp/spine_<name>.mp4 (1920x1080 hard-cut talk, audio with 5 ms edge fades)
python pod.py long           -> ../Doomsday_Rant_Long_16x9.mp4
python pod.py reel 1|2       -> ../Doomsday_Rant_Part1_9x16.mp4 / Part2
names: long, p1, p2.  Footage: ../raw/friend_talk.mp4 (git-ignored; copy it in before re-rendering).
Overlays and clips are listed in SOURCE time of the take, so changing a cut never shifts them."""
import os, sys, json, math, re, shutil, subprocess, io
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FF = os.environ.get("FFMPEG") or shutil.which("ffmpeg")
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
ROOT = os.path.abspath("../..")
SRC = "../raw/friend_talk.mp4"
WAV = "tmp/friend_talk.wav"
FPS, SR = 30, 48000
TRAILER = f"{ROOT}/avengers-doomsday-final-trailer-in-theaters-december-18-804-ytshorts.savetube.me.mp4"
HV, MV, CA = f"{ROOT}/Doom/harvest", f"{ROOT}/The Marvels", f"{ROOT}/Captain America"
COMICS, PICS = f"{ROOT}/Doom/comics", f"{ROOT}/Episode 17/handbook/pics"

# brand
INK, BONE, GOLD, RED = (11, 14, 20), (242, 244, 247), (242, 181, 58), (215, 38, 49)
ACC, ACC2 = (47, 122, 87), (92, 194, 143)          # Doom green (Ep 17 accent)
BEBAS, XB, SB, MONO = "fonts/BebasNeue-Regular.ttf", "fonts/RTD-InterXB.ttf", "fonts/RTD-InterSB.ttf", "fonts/RTD-MonoM.ttf"
def F(p, s): return ImageFont.truetype(p, s)

def ff(args, **kw):
    r = subprocess.run([FF, "-v", "error", "-y"] + args, **kw)
    if r.returncode: raise SystemExit(f"ffmpeg failed: {args[:6]}")
    return r

def snap(t): return round(t * FPS) / FPS

# ---------------- 1. what to keep (source seconds of the take) ----------------
# long form: everything except the first "Hello", the repeated "if he had the pin particles", a muddled aside,
# the witch tangent and the closing "see you in part 2"; pauses over 0.6 s are tightened
# long form (max ~15 min): regrouped so each topic sits in one block, a chapter card between blocks
LONG_BLOCKS = [
    ("", [(3.40, 25.00)]),
    ("WHO'S COMING BACK", [(100.25, 126.65), (134.66, 144.50), (161.50, 185.50), (993.40, 1005.15), (1028.75, 1043.60)]),
    ("THE RUSSOS SAID WHAT?", [(197.05, 221.70), (231.40, 247.30), (1055.40, 1078.50)]),
    ("LOKI DESERVED BETTER", [(25.60, 54.65), (259.40, 274.45), (295.30, 308.80), (1144.50, 1176.00)]),
    ("THE FANTASTIC FOUR PROBLEM", [(309.80, 312.10), (320.90, 351.70), (379.20, 393.45), (403.32, 423.05), (1201.30, 1223.80)]),
    ("OUR (VERY DUMB) THEORIES", [(439.60, 455.30), (461.20, 464.00), (468.85, 500.10), (551.00, 581.30)]),
    ("DOOM'S COLLECTION", [(581.30, 638.60), (501.80, 513.25), (836.60, 868.00), (900.90, 916.30), (938.20, 957.70),
                           (963.78, 969.45), (978.55, 989.55), (1176.70, 1199.00)]),
    ("THE OFF-SCREEN SAGA", [(682.10, 733.00), (750.65, 836.00)]),
    ("THAT ENDING", [(1241.70, 1263.80), (1303.95, 1326.99)]),
]
LONG = [r for _, rs in LONG_BLOCKS for r in rs]
CARD = 1.6   # seconds of chapter card between blocks
# Reels: the funniest, clearest runs, in story order
P1 = [(331.25, 333.75), (324.95, 326.10),   # HOOK (fast, full sentences): Reed is the dumbest ... The three are useless.
      (616.28, 617.85), (631.28, 632.95),     #   I blame Sentry ... Go Shang-Chi. Shang-Chi is goated.
      (206.05, 208.40), (240.50, 242.14),     #   No, this movie was made for 10-year-olds. ... This is the director's cut.
      (3.30, 3.95), (8.10, 10.00),            # Hello. We're here to hate about Doomsday.
      (18.30, 24.98),                         # It ruined my Christmas. It ruined me making a series about Doomsday.
      (197.05, 199.98), (200.56, 221.62),     # the Russos: 10-year-olds ("the fuck" cut out), 50 movies, the ticket
      (231.35, 247.30),                       # let a 10-year-old direct it ... director's cut ... we don't deserve it
      (259.40, 267.40),                       # the black cloud ... people died
      (548.25, 585.40),                       # Earth into Earth: the mirror theory ... where are they? They are collected.
      (25.60, 44.40), (268.00, 274.50),       # Loki = Pillama Raju; his magic went gold so Doom's could be green
      (309.80, 312.10), (320.90, 340.40),     # what else is stupid: Sue Storm is 99 %, Reed is the dumbest
      (616.28, 639.70),                       # I blame Sentry ... Shang-Chi is goated ... where are those rings?
      (100.25, 112.40),                       # who's coming back
      (175.08, 183.58),                       # the Stark Solutions guy
      (1326.95, 1328.60)]                     # See you in part 2.
P1_HOOK = 6                                   # the first 6 ranges are the hook
HOOKN = {"p1": P1_HOOK, "p2": 5}
SWEAR_JOINS = {"p1": [(199.98, 200.56)], "p2": [(341.96, 342.56)]}      # (end of the piece before, start of the piece after) a removed swear
P2 = [(778.55, 780.20), (763.00, 764.30),   # HOOK: Because Thor is Pokemon. ... Go for the neck, Thor.
      (1183.05, 1186.05),                     #   They're like, oh, he's our friend from MIT second year.
      (832.48, 835.60), (1315.05, 1318.85),   #   I was like, bro, my childhood died. ... the biggest prank the Russo brothers played on me.
      (439.90, 455.30), (461.20, 464.00),     # the Ant-Man theory: make the Earth small ... the physics department
      (468.85, 476.60),                       #   ... why did Ant-Man have to die
      (750.65, 787.75),                       # Thor dies: go for the head ... go for the neck ... Pokemon stop at three
      (690.20, 695.75),                       # Steve Rogers is Matt Donovan, he just doesn't die
      (802.70, 836.00),                       # Secret Wars runtime ... Tobey died ... my childhood died
      (341.00, 341.96), (342.56, 353.98),     # and what (the f*ck) is a red Hulk doing on a dinosaur ... Brand New Day's was way better
      (1144.50, 1163.95), (1169.62, 1176.00), # how Doom killed Loki: off-screen ... at least show the fight. Please. | it can't always be green magic
      (1181.45, 1194.75),                     # "our friend from MIT second year" ... Peace out. That's it.
      (1305.40, 1326.99)]                     # a wisp of smoke ... the biggest prank ... this is our rant about Doomsday
OUTS = {"long": (LONG, 0.38, 0.10, 0.16), "p1": (P1, 0.32, 0.08, 0.13), "p2": (P2, 0.22, 0.06, 0.10)}   # p2: tighter pauses to fit 3:00

_EN = None
def energy():
    global _EN
    if _EN is None:
        import wave
        w = wave.open(WAV); x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        hop = int(SR * 0.01); n = len(x) // hop
        db = 20 * np.log10(np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(1) + 1e-10))
        db = np.convolve(db, np.ones(3) / 3, mode="same")
        thr = max(np.percentile(db, 92) - 26, np.percentile(db, 8) + 9)
        sp = db > thr
        for w in words():   # the quieter voice can sit under the level gate: a transcribed word is never a pause
            sp[int((w["s"] + 0.02) / 0.01): int((min(w["e"], w["s"] + 0.45) - 0.02) / 0.01) + 1] = True   # core only: Whisper stretches words over pauses
        _EN = (np.where(sp, 0.0, -99.0), 0.01, -50.0, x)
    return _EN

def build_cuts(name):
    ranges, SIL, HEAD, TAIL = OUTS[name]
    db, hop, thr, _ = energy()
    out, ks = [], []
    for k, (a, b) in enumerate(ranges):
        i0, i1 = int(a / hop), int(b / hop)
        idx = np.where(db[i0:i1] > thr)[0]
        if not len(idx): continue
        pieces, s0, last = [], idx[0], idx[0]
        for j in idx[1:]:
            if (j - last) * hop > SIL: pieces.append((s0, last)); s0 = j
            last = j
        pieces.append((s0, last))
        for p0, p1 in pieces:
            if (p1 - p0) * hop < 0.06: continue                   # a click, not speech
            pa = max(a, a + p0 * hop - HEAD); pb = min(b, a + (p1 + 1) * hop + TAIL)
            pa, pb = snap(pa), snap(pb)
            if out and pa - out[-1][1] < 0.05 and pa >= out[-1][0]: out[-1][1] = max(out[-1][1], pb); ks[-1].append(k)
            elif pb - pa >= 2 / FPS: out.append([pa, pb]); ks.append([k])
    t = 0
    for c in out: c.append(round(t, 4)); t += c[1] - c[0]
    json.dump(out, open(f"tmp/cuts_{name}.json", "w")); json.dump(ks, open(f"tmp/cutsk_{name}.json", "w"))
    return out, t

def cuts(name):
    return json.load(open(f"tmp/cuts_{name}.json"))

def out_time(name, t, lead=0.0, rng=None, last=False):
    """source second -> output second (the next kept moment, in source order, if t was cut).
    rng: only pieces cut from that range of the cut list; last: the latest piece holding t (a hook can
    repeat a line that the body plays again)"""
    C = cuts(name)
    if rng is not None:
        K = json.load(open(f"tmp/cutsk_{name}.json")); C = [c for c, k in zip(C, K) if rng in k]
        for a, b, o in C:
            if a - 0.02 <= t <= b: return lead + o + (t - a)
        nxt = [c for c in C if c[0] > t]
        return lead + (nxt[0][2] if nxt else C[-1][2] + C[-1][1] - C[-1][0])
    if last:
        for a, b, o in reversed(C):
            if a - 0.02 <= t <= b: return lead + o + (t - a)
    best = None
    for a, b, o in C:
        if a - 0.02 <= t <= b: return lead + o + (t - a)
        if a > t and (best is None or a < best[0]): best = (a, o)
    return lead + (best[1] if best else sum(b - a for a, b, _ in cuts(name)))

def block_starts():
    """output (spine) second where each long-form block begins"""
    return [out_time("long", rs[0][0]) for _, rs in LONG_BLOCKS]

def shift(t):
    """spine second -> final long-form second (a chapter card is inserted before every block but the first)"""
    return t + CARD * sum(1 for b in block_starts()[1:] if b <= t + 1e-3)

def length(name): return sum(b - a for a, b, _ in cuts(name))

# ---------------- 2. the cut talk (16:9, hard cuts) ----------------
# the take is iPhone HDR (HLG, BT.2020, 10-bit): convert to normal SDR BT.709 or it plays pale and washed out
HDR2SDR = ("zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:desat=0,"
           "zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=saturation=1.06")
SDR_TAGS = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]

def stage_spine(names):
    """one decode of the take -> the cut talk video of each output (frame-exact: the take is VFR, so it is
    first normalised to 30 fps and pieces are picked by frame number), plus the cut audio"""
    _, _, _, x = energy()
    g, maps = [f"[0:v]fps={FPS},split={len(names)}" + "".join(f"[i{k}]" for k in range(len(names)))], []
    for k, name in enumerate(names):
        C = cuts(name)
        terms = "+".join(f"between(n,{round(a * FPS)},{round(b * FPS) - 1})" for a, b, _ in C)
        g.append(f"[i{k}]select='{terms}',setpts=N/{FPS}/TB,{HDR2SDR}[v{k}]")   # tone-map only the kept frames
        maps += ["-map", f"[v{k}]", "-an", "-r", str(FPS), "-c:v", "libx264", "-preset", "fast", "-crf", "14",
                 "-pix_fmt", "yuv420p"] + SDR_TAGS + [f"tmp/spine_{name}_v.mp4"]
        f = int(0.005 * SR); ramp = np.linspace(0, 1, f, dtype=np.float32); parts = []
        g2 = int(0.018 * SR); soft = np.linspace(0, 1, g2, dtype=np.float32); J = SWEAR_JOINS.get(name, [])
        for a, b, _ in C:
            q = x[int(round(a * SR)): int(round(b * SR))].copy()
            if len(q) > 2 * f: q[:f] *= ramp; q[-f:] *= ramp[::-1]
            if any(abs(a - j) < 0.05 for _, j in J) and len(q) > 2 * g2: q[:g2] *= soft      # word after a removed swear
            if any(abs(b - j) < 0.05 for j, _ in J) and len(q) > 2 * g2: q[-g2:] *= soft[::-1]
            parts.append(q)
        save_wav(f"tmp/spine_{name}.wav", np.concatenate(parts))
    open("tmp/sel_all.txt", "w").write(";".join(g))
    ff(["-i", SRC, "-filter_complex_script", "tmp/sel_all.txt"] + maps)
    for name in names: reorder(name)
    for name in names:
        n = int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets",
                                "-of", "csv=p=0", f"tmp/spine_{name}_v.mp4"], capture_output=True, text=True).stdout.strip())
        print(name, "frames", n, "expected", sum(round(b * FPS) - round(a * FPS) for a, b, _ in cuts(name)))

def reorder(name):
    """select keeps frames in recording order, but the cut list (and the audio) can jump back and forth
    (topic blocks, hooks). Rebuild the talk video in cut-list order from the recording-order file."""
    C = cuts(name)
    frames = sorted(set().union(*[range(round(a * FPS), round(b * FPS)) for a, b, _ in C]))
    pos = {f: i for i, f in enumerate(frames)}; runs = []
    for a, b, _ in C:
        ka, kb = round(a * FPS), round(b * FPS); p0, n = pos[ka], kb - ka
        if runs and runs[-1][0] + runs[-1][1] == p0: runs[-1][1] += n
        else: runs.append([p0, n])
    src = f"tmp/spine_{name}_v.mp4"
    if len(runs) == 1 and runs[0][0] == 0: return
    src0 = f"tmp/spine_{name}_srcorder.mp4"
    if not os.path.exists(src0) or os.path.getmtime(src) > os.path.getmtime(src0): os.replace(src, src0)
    inputs, g = [], []
    for i, (p0, n) in enumerate(runs):
        inputs += ["-ss", f"{max(0, (p0 - 0.5) / FPS):.5f}", "-i", src0]
        g.append(f"[{i}:v]trim=end_frame={n},setpts=PTS-STARTPTS[r{i}]")
    g.append("".join(f"[r{i}]" for i in range(len(runs))) + f"concat=n={len(runs)}:v=1:a=0,setpts=N/{FPS}/TB[out]")
    open(f"tmp/reorder_{name}.txt", "w").write(";".join(g))
    ff(inputs + ["-filter_complex_script", f"tmp/reorder_{name}.txt", "-map", "[out]", "-r", str(FPS), "-c:v", "libx264",
                 "-preset", "fast", "-crf", "14", "-pix_fmt", "yuv420p"] + SDR_TAGS + [src])
    print(name, "reordered", len(runs), "runs")

def save_wav(p, a):
    import wave
    a = np.clip(a, -1, 1); st = np.stack([a, a], 1) if a.ndim == 1 else a
    w = wave.open(p, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype(np.int16).tobytes()); w.close()

def load_wav(p):
    import wave
    w = wave.open(p); ch = w.getnchannels()
    a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    return a.reshape(-1, ch).mean(axis=1)


# ---------------- 3. words (from the full-take transcript, mapped onto each cut) ----------------
_W = None
def words():
    global _W
    if _W is None: _W = json.load(open("tmp/friend_talk.words.json"))
    return _W

def norm(s): return re.sub(r"[^\w%]", "", s.lower())

def at(phrase, after=0.0):
    """source start time of the first word of `phrase` (searching from `after`)"""
    toks = [norm(t) for t in phrase.split()]; W = words(); ws = [norm(w["w"]) for w in W]
    for i in range(len(W)):
        if W[i]["s"] >= after - 0.01 and ws[i:i + len(toks)] == toks: return W[i]["s"]
    raise SystemExit(f"phrase not found: {phrase!r} after {after}")

FIXP = [("Sustorm", "Sue Storm"), ("Doom's day", "Doomsday"), ("John Johnny", "Johnny"), ("pin particles", "Pym particles"),
        ("Ant -Man", "Ant-Man"), ("Shang -Chi", "Shang-Chi"), ("secret wars", "Secret Wars"), ("secret words", "Secret Wars"),
        ("Secret words", "Secret Wars"), ("stock solutions", "Stark Solutions"), ("Stark solution", "Stark Solutions"),
        ("Ferro Rocha", "Ferrero Rocher"), ("chocolate add", "chocolate ad"), ("marble add", "Marvel ad"), ("Toby", "Tobey"),
        ("Tobi's", "Tobey's"), ("power -ups", "power-ups"), ("Zintar Mantar", "jantar mantar"), ("latvarian", "Latverian"),
        ("Kliya", "Clea"), ("doomsday", "Doomsday"), ("doom", "Doom"), ("one piece", "One Piece"), ("Sentry C,", "Sentry, see,"),
        ("sentry", "Sentry"), ("Shanki", "Shang-Chi"), ("iron heart", "Ironheart"), ("Iron heart", "Ironheart"),
        ("Mjolnir", "Mjolnir"), ("Anthony", "and Anthony"), ("Joe Russo and Anthony", "Joe and Anthony Russo"),
        ("3 ,000 -4 ,000", "3,000-4,000"), ("10 -year -old", "10-year-old"), ("fuck", "f*ck"), ("bitch", "b*tch"),
        ("holo holo", "Holo Holo"), ("loki", "Loki"), ("thor", "Thor"), ("Groot.", "Groot."), ("He is an AI boy", "He is an AI boy"),
        ("Su ", "Sue "), ("re -watched", "rewatched"), ("from no one", "from now on"), ("Johnny by", "Johnny"),
        ("Doom Story", "Doom's story"), ("brand new days", "Brand New Day's"), ("brand new day", "Brand New Day"), ("battle world", "Battleworld"),
        ("post credit", "post-credit"), ("red hulk", "Red Hulk"), ("Avengers Z", "Avengers Z"), ("an AI boy", "an AI boy"), ("Vorna", "Wanda"), ("Mad Wanda", "mad Wanda")]

def out_words(name):
    """transcript words of each kept range, retimed onto the output (a word whose timing fell in a removed pause
    snaps to the next kept moment, so no word is lost from the captions)"""
    out = []
    for k, (a, b) in enumerate(OUTS[name][0]):
        for w in words():
            if a - 0.05 <= w["s"] and (w["s"] + w["e"]) / 2 <= b + 0.02:
                s0 = out_time(name, max(a, w["s"]), rng=k); e0 = out_time(name, min(b, w["e"]), rng=k)
                if out and s0 < out[-1]["e"] - 0.3 and s0 < out[-1]["s"]: continue
                out.append(dict(w=w["w"], s=round(s0, 3), e=round(max(e0, s0 + 0.08), 3)))
    return out

def fix_text(t):
    t = " " + t + " "
    for a, b in FIXP:
        t = re.sub(r"(?<![\w*])" + re.escape(a) + r"(?![\w])", b, t)
    return t.strip()

# ---------------- 4. overlays, placed by the words they sit on ----------------
TR = "AVENGERS: DOOMSDAY — FINAL TRAILER"
SRCV = {   # kind -> (path, tag)
    "tr": (TRAILER, TR),
    "pack": (f"{CA}/captain-america-scenepack.mp4", "AVENGERS: ENDGAME (2019)"),
    "packaou": (f"{CA}/captain-america-scenepack.mp4", "AVENGERS: AGE OF ULTRON (2015)"),
    "marvtear": (f"{MV}/monica-closes-the-tear.mp4", "THE MARVELS (2023)"),
    "sacred": (f"{HV}/sacred.mp4", "LOKI — SEASON 1 (2021)"), "tva": (f"{HV}/tva.mp4", "LOKI — SEASON 1 (2021)"),
    "loki_hands": (f"{HV}/loki_hands.mp4", "LOKI — S2 FINALE (2023)"), "godbreak": (f"{HV}/godbreak.mp4", "LOKI — S2 FINALE (2023)"),
    "born": (f"{HV}/born.mp4", "LOKI — S2 FINALE (2023)"), "loom": (f"{HV}/loom.mp4", "LOKI — S2 E4 (2023)"),
    "heist": (f"{HV}/heist.mp4", "AVENGERS: ENDGAME (2019)"),
    "doomcomic": (f"{COMICS}/Books_of_Doom_Vol_1_1.jpg", "BOOKS OF DOOM #1 (2005)"),
    "wandacomic": (f"{COMICS}/Scarlet_Witch_Vol_3_1.jpg", "SCARLET WITCH #1 (2023)"),
    "swcomic": (f"{COMICS}/Secret_Wars_Vol_1_1.jpg", "SECRET WARS #1 (2015)"),
    "swcomic8": (f"{COMICS}/Secret_Wars_Vol_1_8.jpg", "SECRET WARS #8 (2015)"),
    "avcomic5": (f"{COMICS}/Avengers_Vol_5_1.jpg", "AVENGERS #1 (2012) — HICKMAN"),
    "avcomic44": (f"{COMICS}/Avengers_Vol_5_44.jpg", "AVENGERS #44 (2015) — TIME RUNS OUT"),
    "ff5": (f"{COMICS}/Fantastic_Four_Vol_1_5.jpg", "FANTASTIC FOUR #5 (1962) — DOOM'S DEBUT"),
    "incursion": (f"{COMICS}/New_Avengers_Vol_3_1.jpg", "NEW AVENGERS #1 (2013) — INCURSIONS"),
    "infinity": (f"{COMICS}/Infinity_Vol_1_1.jpg", "INFINITY #1 (2013)"),
    "bookdoom2": (f"{COMICS}/Books_of_Doom_Vol_1_2.jpg", "BOOKS OF DOOM #2 (2006)"),
    "strange": (f"{COMICS}/Doctor_Strange_Vol_4_1.jpg", "DOCTOR STRANGE #1 (2015)"),
    "avcomic": (f"{COMICS}/Avengers_Vol_1_1.jpg", "THE AVENGERS #1 (1963) — STAN LEE & JACK KIRBY"),
    "dying": (f"{HV}/dying.mp4", "LOKI — S2 FINALE (2023)"), "council": (f"{HV}/council.mp4", "QUANTUMANIA — MID-CREDITS SCENE (2023)"),
    "ffcomic": (f"{COMICS}/Fantastic_Four_Vol_1_5.jpg", "FANTASTIC FOUR #5 (1962)"),
    "sentry": (f"{PICS}/Sentry_appears.png", "THUNDERBOLTS* (2025)"),
    "cast": (f"{PICS}/doomsday_cast_art.jpg", "AVENGERS: DOOMSDAY — CAST ART"),
    "postcredit": ("tmp/yt/postcredit.webm", "AVENGERS: DOOMSDAY — POST-CREDIT SCENE (FILMED IN CINEMA)"),
}
# (phrase it starts on, search-from second, kind, source in-point, seconds on screen, playback speed)
CLIPS = {
 "p1": [("No, this movie was made", 205, "tr", 158.00, 2.4, 1), ("50 movies", 213, "avcomic", 0, 2.2, 1),
        ("director's cut", 236, "tr", 83.85, 2.0, 1), ("I remember the black", 259, "tr", 135.95, 1.4, 0.6),
        ("universes were colliding", 548, "born", 0.0, 1.9, 0.8), ("Mars is colliding", 560, "marvtear", 5.9, 1.6, 1),
        ("if you destroy Earth", 566, "incursion", 0, 2.2, 1),
        ("Recapping people", 25, "sacred", 0.0, 2.5, 1), ("for him to be", 30, "loki_hands", 0.0, 2.4, 1),
        ("they made Loki's magic gold", 266, "godbreak", 1.0, 3.0, 1),
        ("Sustorm is", 318, "ffcomic", 0, 2.4, 1), ("Reed Richards is", 330, "tr", 43.30, 2.0, 1),
        ("I blame sentry", 615, "sentry", 0, 2.4, 1), ("Go Shang", 630, "tr", 151.00, 2.0, 1),
        ("Everyone", 105, "tr", 154.30, 3.6, 1), ("not superior Tony", 175, "pack", 0.05, 1.9, 1)],
 "p2": [("so Ant -Man has", 441, "tr", 154.30, 2.2, 1), ("make the earth small", 447, "incursion", 0, 2.2, 1),
        ("why did Ant -Man have", 474, "pack", 0.05, 1.9, 1), ("And then Thor dies", 749, "tr", 110.20, 1.9, 1),
        ("Go for the head", 755, "tr", 95.12, 1.6, 0.7), ("Valhalla", 770, "dying", 0.0, 2.0, 0.6),
        ("imagine if Secret Wars", 802, "swcomic", 0, 2.4, 1), ("Fantastic Four comes", 830, "ffcomic", 0, 2.0, 1),
        ("How did Doom kill", 1148, "godbreak", 1.0, 2.6, 1), ("the Darkhold", 1166, "strange", 0, 2.2, 1),
        ("fascist dictator", 1186, "doomcomic", 0, 2.2, 1), ("wisp of smoke", 1312, "tr", 135.90, 1.4, 0.6)],
 "long": [("Recapping people", 25, "tr", 158.00, 3.0, 1), ("Everyone", 105, "tr", 154.30, 6.0, 1), ("the Loki season", 25, "sacred", 0.0, 2.5, 1),
        ("for him to be", 30, "loki_hands", 0.0, 2.4, 1), ("magic working in", 44, "tva", 0.0, 1.8, 0.6),
        ("Because Doom", 48, "tr", 83.85, 2.0, 1), ("Become god of trees", 83, "dying", 0.0, 2.0, 0.6),
        ("The world heart", 95, "loom", 0.0, 2.5, 1), ("I remember the black", 259, "tr", 135.95, 1.4, 0.6),
        ("they made Loki's magic gold", 266, "godbreak", 1.0, 3.0, 1), ("Steve lift", 295, "packaou", 8.2, 2.6, 1),
        ("How did Doom kill", 1148, "sacred", 0.0, 2.5, 1),
        ("tell us it was", 136, "tr", 138.25, 2.1, 1), ("dragging Tony's", 161, "pack", 0.05, 1.9, 1),
        ("So Stark will find Captain", 990, "tr", 129.10, 1.4, 1), ("a lot of possibilities", 1019, "tr", 158.00, 3.0, 1),
        ("Which doom took", 1036, "council", 0.0, 2.0, 1),
        ("Reed Richards is", 330, "tr", 43.30, 2.0, 1), ("on a dinosaur", 342, "tr", 160.50, 1.0, 1),
        ("couldn't room just", 379, "tr", 138.25, 2.1, 1), ("Then he puts on the mask", 1218, "tr", 98.93, 1.0, 0.5),
        ("make the earth small", 440, "marvtear", 9.0, 2.2, 1), ("why did Ant", 470, "heist", 0.0, 1.9, 0.6),
        ("universes were colliding", 548, "born", 0.0, 1.9, 0.8), ("Mars is colliding", 560, "marvtear", 5.9, 1.6, 1),
        ("Go Shang", 630, "tr", 151.00, 2.0, 1), ("enough power without Odin", 838, "tr", 95.12, 1.6, 0.7),
        ("He only uses the shadows", 864, "tr", 135.95, 1.4, 0.6), ("He will sit in throne", 978, "tr", 83.85, 2.0, 1),
        ("you know how they introduced", 1180, "tr", 138.25, 2.1, 1), ("When universes are destroyed", 965, "council", 0.0, 2.0, 1),
        ("The offscreen saga", 680, "tr", 98.93, 1.0, 0.5), ("Steve Rogers is Matt", 690, "tr", 129.10, 1.4, 1),
        ("then Thor dies", 749, "tr", 110.20, 1.9, 1), ("Go for the head", 755, "tr", 95.12, 1.6, 0.7),
        ("Rune King", 790, "tr", 134.00, 1.3, 0.6), ("Fantastic Four comes", 829, "tr", 153.60, 1.6, 1),
        ("where the Peggy", 1241, "tr", 70.00, 3.0, 1), ("wisp of smoke", 1312, "tr", 135.95, 1.4, 0.6)],
}
# long form: picture cards that slide in on the right (phrase, after, kind, seconds)
PICS_LONG = [("I see Ant Man", 113, "cast", 4.5), ("Doom Story actually has", 121, "doomcomic", 4.0), ("Stark Supreme", 182, "avcomic5", 3.0),
             ("Sustorm is 99", 320, "ffcomic", 4.0), ("in Doom's court", 400, "ff5", 4.0),
             ("Wanda was the", 505, "wandacomic", 4.0), ("if you destroy Earth", 566, "incursion", 4.0), ("I blame sentry", 610, "sentry", 4.5),
             ("Thanos had respect", 1146, "infinity", 4.0), ("Vision is also", 900, "avcomic44", 4.0),
             ("tell each other secrets", 945, "swcomic", 4.5), ("He's a fascist dictator", 1186, "bookdoom2", 4.0),
             ("with beyonders power", 1033, "swcomic8", 4.0), ("Stanley would have", 1074, "avcomic", 4.0),
             ("Multiverse of Madness was", 1255, "strange", 4.0)]
# long form: chapter titles (phrase, after, title)
CHAPTERS = [("And also, how the hell", 44, "THE TVA & THE BIFROST"), ("The heart of the multiverse", 98, "WHO'S BACK FOR SECRET WARS"),
            ("See is MCU", 161, "TONY'S LEGACY"), ("We have to address", 196, "MADE FOR 10-YEAR-OLDS?"),
            ("What else is stupid", 309, "THE FANTASTIC FOUR PROBLEM"), ("I have a very dumb", 439, "THE ANT-MAN THEORY"),
            ("We have a mirror theory", 548, "THE MIRROR THEORY"), ("Guardians of Galaxy", 578, "THE COLLECTION"),
            ("The offscreen saga", 680, "THE OFF-SCREEN SAGA"), ("and then Thor dies", 749, "THOR"),
            ("what's with Avengers", 812, "TOBEY"), ("so Thor has enough power", 836, "HOW STRONG IS DOOM?"),
            ("So Stark will find Captain", 990, "STARK MEETS CAPTAIN"), ("Nah, I like Thanos", 1143, "THANOS VS DOOM"),
            ("No, Su was smart", 1200, "VICTOR & SUE"), ("I give up on this movie", 1240, "THAT ENDING")]
# reels: punchline stickers (phrase, after, text, seconds)
STICK = {
 "p1": [("3 ,000 -4 ,000", 218, "₹4,000 A TICKET", 1.8),
        ("we don't deserve it", 244, "WE DON'T DESERVE IT", 1.6), ("Earth should survive", 575, "EARTH ALWAYS SURVIVES", 1.6),
        ("If you don't know", 36, "LOKI = PILLAMA RAJU", 1.8), ("99 %", 318, "99% OF THE FANTASTIC FOUR", 2.0),
        ("the dumbest person on the planet", 333, "DUMBEST MAN IN THE MULTIVERSE", 2.0),
        ("Why will he faint", 622, "SENTRY... FAINTED?", 1.6), ("Shang -Chi is goated", 631, "GOATED", 1.3),
        ("Why did we cry", 110, "WHY DID WE CRY?!", 1.4), ("Stark solution guy", 177, "STARK SOLUTIONS?", 1.6)],
 "p2": [("a very dumb theory", 440, "A VERY DUMB THEORY", 1.6), ("consult the physics", 452, "PHYSICS DEPT, HELP", 1.6),
        ("why did Ant -Man have to die", 474, "RIP ANT-MAN?", 1.4), ("Go for the neck", 763, "GO FOR THE NECK, THOR", 1.8),
        ("Thor is Pokemon", 778, "THOR = POKÉMON", 1.5), ("I'll just not watch", 803, "NOT WATCHING", 1.4),
        ("my childhood died", 833, "MY CHILDHOOD DIED", 1.8), ("Offscreen. Claws", 1151, "KILLED OFF-SCREEN", 1.6),
        ("green versus green", 1172, "GREEN VS GREEN", 1.5), ("from MIT second year", 1184, "MIT, SECOND YEAR", 1.6),
        ("biggest prank", 1314, "BIGGEST PRANK", 1.5), ("he just doesn't die", 693, "HE JUST DOESN'T DIE", 1.6),
        ("on a dinosaur", 344, "RED HULK. ON A DINOSAUR.", 1.8), ("worst post credit", 346, "WORST POST-CREDIT EVER", 1.6)]
}
HOOK = {"p1": ("MADE FOR", "10-YEAR-OLDS?!"), "p2": ("PART 2", "GO FOR THE NECK")}

def place(name, specs):
    """resolve (phrase, after, ...) specs to output times, keep only those the cut kept"""
    res = []
    for sp in specs:
        t = at(sp[0], sp[1])
        if not any(a - 0.05 <= t <= b for a, b, _ in cuts(name)): continue
        res.append((round(out_time(name, t, last=True) * FPS) / FPS,) + tuple(sp[2:]))
    return res

# ---------------- 5. drawing helpers ----------------
def grid_bg(w, h, step=60):
    im = Image.new("RGB", (w, h), INK); d = ImageDraw.Draw(im)
    for x in range(0, w, step): d.line([(x, 0), (x, h)], fill=(22, 27, 36), width=1)
    for y in range(0, h, step): d.line([(0, y), (w, y)], fill=(22, 27, 36), width=1)
    return im

def tag_img(label, size=24):
    f = F(MONO, size); w = int(f.getlength(label)) + 28
    im = Image.new("RGBA", (w, size + 18), (11, 14, 20, 210)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 4, size + 18], fill=ACC2 + (255,))
    d.text((16, 8), label, font=f, fill=BONE + (235,))
    return im

def media_dims(path):
    if path.lower().endswith((".jpg", ".jpeg", ".png")): return Image.open(path).size
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", path],
                       capture_output=True, text=True).stdout.strip().split(",")
    return int(r[0]), int(r[1])

def render_panel(out, kind, src_in, dur, speed, W, H, cy, maxw, maxh):
    """clip or picture shown WHOLE on the grid, source tag under it -> mp4 (no audio)"""
    path, label = SRCV[kind]; w, h = media_dims(path)
    still = path.lower().endswith((".jpg", ".jpeg", ".png"))
    s = min(maxw / w, maxh / h); cw, ch = int(w * s) // 2 * 2, int(h * s) // 2 * 2
    x0, y0 = (W - cw) // 2, int(cy - ch / 2)
    bg = grid_bg(W, H); tg = tag_img(label, 24 if W < 1500 else 28)
    ty = min(H - tg.size[1] - 12, y0 + ch + 18)
    bg.paste(tg, (x0 if cw < W else 40, ty), tg)   # under the clip (a full-frame clip gets it drawn on top, below)
    bgp = f"tmp/panels/bg_{os.path.basename(out)}.png"; bg.save(bgp)
    tgp = f"tmp/panels/tag_{os.path.basename(out)}.png"; tg.save(tgp)
    n = round(dur * FPS)
    if still:
        src = ["-loop", "1", "-framerate", str(FPS), "-t", f"{dur + 0.2:.3f}", "-i", path]; sp = "setpts=PTS-STARTPTS"
    else:
        src = ["-ss", f"{src_in:.3f}", "-t", f"{dur * speed + 0.3:.3f}", "-i", path]; sp = f"setpts=(PTS-STARTPTS)/{speed}"
    full = cw >= W and ch >= H
    fg = (f"[1:v]{sp},fps={FPS},scale={cw}:{ch}:flags=lanczos,setsar=1[c];[0:v][c]overlay={x0}:{y0}[b];"
          + (f"[b][2:v]overlay=40:{H - tg.size[1] - 40}[o]" if full else "[b]null[o]"))
    ff(["-loop", "1", "-framerate", str(FPS), "-i", bgp] + src + (["-i", tgp] if full else []) +
       ["-filter_complex", fg, "-map", "[o]", "-frames:v", str(n), "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast",
        "-crf", "14", "-pix_fmt", "yuv420p", out])

def pic_card(kind, maxw=380, maxh=520):
    """long form: a white-bordered picture card with its source tag, RGBA png"""
    path, label = SRCV[kind]; im = Image.open(path).convert("RGB")
    s = min(maxw / im.width, maxh / im.height); im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    tg = tag_img(label, 20); pad = 8
    W = max(im.width + 2 * pad, tg.size[0]) + 30; H = im.height + 2 * pad + tg.size[1] + 40
    card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([18, 18, 18 + im.width + 2 * pad, 18 + im.height + 2 * pad], fill=(0, 0, 0, 150))
    sh = sh.filter(ImageFilter.GaussianBlur(10)); card.alpha_composite(sh)
    ImageDraw.Draw(card).rectangle([10, 10, 10 + im.width + 2 * pad - 1, 10 + im.height + 2 * pad - 1], fill=BONE + (255,))
    card.paste(im, (10 + pad, 10 + pad)); card.alpha_composite(tg, (10, 10 + im.height + 2 * pad + 12))
    return card

# ---------------- 6. subtitles / titles (ASS) ----------------
def ac(rgb, a=0): return f"&H{a:02X}{rgb[2]:02X}{rgb[1]:02X}{rgb[0]:02X}"
def ts(t):
    t = max(0, t); return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"

STOP = set("the a an of to in on and but or for with his her he she it its is was are be been by from at as that this they them their we you i my me our so then when where who not just one all no yes yeah okay ok like what why how did does do don't can can't will would should could have has had there here also even".split())
KEY = ["Doomsday", "Christmas", "Loki", "TVA", "Doom", "Mephisto", "RDJ", "Tony", "Stark", "Mjolnir", "Sue", "Reed", "dumbest", "Hulk",
       "dinosaur", "Ant-Man", "Johnny", "Wanda", "Oda", "mirror", "Earth", "Sentry", "Shang-Chi", "Thor", "neck", "Pokémon", "Pokemon",
       "Tobey", "childhood", "Vision", "Thanos", "MIT", "Latvia", "smoke", "prank", "Groot", "Thanos.", "Nat", "AI", "Claude", "rupees"]

def chunks_of(Wd, maxc):
    out, cur = [], []
    L = lambda ws: len(" ".join(x["w"] for x in ws))
    for i, w in enumerate(Wd):
        if cur and (L(cur + [w]) > maxc or w["s"] - cur[-1]["e"] > 0.45): out.append(cur); cur = []
        cur.append(w)
        if w["w"][-1:] in ".?!" and L(cur) >= 6: out.append(cur); cur = []
    if cur: out.append(cur)
    return out

def keyword(text):
    ws = text.split(); plain = [re.sub(r"[^\w\-]", "", x) for x in ws]
    for k in KEY:
        for j, p in enumerate(plain):
            if p.lower() == k.lower().strip("."): return j
    c = [(len(p), j) for j, p in enumerate(plain) if p.lower() not in STOP and len(p) >= 6]
    return max(c)[1] if c else None

def caption_events(name, y, size_style, maxc, skip_until=0.0, x=540):
    Wd = out_words(name); E = []
    for ch in chunks_of(Wd, maxc):
        a, b = ch[0]["s"], ch[-1]["e"]
        if b <= skip_until: continue
        txt = fix_text(" ".join(w["w"] for w in ch)).replace("{", "(").replace("}", ")")
        k = keyword(txt); ws = txt.split()
        if k is not None: ws[k] = "{\\c" + ac(GOLD) + "&}" + ws[k] + "{\\c" + ac(BONE) + "&}"
        E.append([max(a, skip_until), b + 0.12, " ".join(ws)])
    for i in range(len(E) - 1): E[i][1] = min(E[i][1], E[i + 1][0])   # never two captions at once
    return [f"Dialogue: 2,{ts(a)},{ts(b)},{size_style},,0,0,0,,{{\\an5\\pos({x},{y})\\fad(70,50)}}{t}" for a, b, t in E if b - a > 0.08]

ASS_HEAD = """[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,RTD Inter XB,66,{bone},{bone},&H00000000,&H90000000,0,0,0,0,100,100,0,0,1,5,3,5,50,50,0,1
Style: Stk,Bebas Neue,104,{ink},{ink},{gold},{gold},0,0,0,0,100,100,2,0,3,18,0,5,0,0,0,1
Style: Hook,Bebas Neue,150,{bone},{bone},&H00000000,&H64000000,0,0,0,0,100,100,3,0,1,7,5,5,0,0,0,1
Style: Bug,Bebas Neue,44,{bone},{bone},&H30140E0B,&H30140E0B,0,0,0,0,100,100,2,0,3,10,0,7,0,0,0,1
Style: Red,RTD Mono,28,{bone},{bone},{red},{red},0,0,0,0,100,100,2,0,3,10,0,9,0,0,0,1
Style: Chap,Bebas Neue,76,{bone},{bone},&H20140E0B,&H20140E0B,0,0,0,0,100,100,2,0,3,18,0,1,0,0,0,1
Style: Small,RTD Mono,30,{ink},{ink},{acc},{acc},0,0,0,0,100,100,2,0,3,8,0,1,0,0,0,1
Style: Title,Bebas Neue,150,{bone},{bone},&H00000000,&H64000000,0,0,0,0,100,100,3,0,1,8,6,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
def ass_head(W, H):
    return ASS_HEAD.format(W=W, H=H, bone=ac(BONE), ink=ac(INK), gold=ac(GOLD), red=ac(RED), acc=ac(ACC2))

# ---------------- 7. sound ----------------
def sfx(kind):
    rng = np.random.default_rng(len(kind) * 7 + 3)
    def lp(x, cut):
        a = 1 - np.exp(-2 * np.pi * np.asarray(cut) / SR) * np.ones(len(x)); y = np.zeros_like(x); v = 0.0
        for i in range(len(x)): v += a[i] * (x[i] - v); y[i] = v
        return y
    if kind == "whoosh":
        d = 0.45; t = np.arange(int(d * SR)) / SR; p = t / d
        x = lp(rng.standard_normal(len(t)), 250 + 3800 * np.sin(np.pi * p) ** 2) * np.sin(np.pi * p) ** 2
    elif kind == "pop":
        d = 0.16; t = np.arange(int(d * SR)) / SR; f = 900 * np.exp(-t * 18) + 380
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 26)
    elif kind == "hit":
        d = 0.6; t = np.arange(int(d * SR)) / SR
        x = np.sin(2 * np.pi * (48 + 40 * np.exp(-t * 18)) * t) * np.exp(-t * 7) + lp(rng.standard_normal(len(t)), 2500) * np.exp(-t * 55) * 0.6
    f = int(0.003 * SR); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
    return x / (np.max(np.abs(x)) + 1e-9)

def bed(total, seed=3):
    """quiet, slow pad (Dm - Bb - F - C) with a soft low pulse"""
    t = np.arange(int(total * SR)) / SR; out = np.zeros_like(t); per = 8.0; rng = np.random.default_rng(seed)
    chords = [[38, 50, 53, 57], [34, 46, 50, 53], [41, 48, 53, 57], [36, 48, 52, 55]]
    for ci in range(int(total / per) + 2):
        st = ci * per - 1.0; m = (t >= st) & (t < st + per + 2.0); tt = t[m] - st
        env = np.clip(tt / 1.8, 0, 1) * np.clip((per + 2.0 - tt) / 2.0, 0, 1); sig = np.zeros_like(tt)
        for n in chords[ci % 4]:
            f = 440 * 2 ** ((n - 69) / 12)
            for det in (-0.12, 0.0, 0.13):
                ph = rng.uniform(0, 6.28); sig += np.sin(2 * np.pi * f * (1 + det / 100) * tt + ph) * 0.18
        out[m] += sig * env
    beat = 60 / 96; ph = (t % beat) / beat; out += np.sin(2 * np.pi * 41.2 * t) * np.exp(-ph * 9) * 0.35
    return out / (np.max(np.abs(out)) + 1e-9)

VOICE_LAG = 1438   # samples of delay the afftdn denoiser adds (measured)
VOICE_EQ = ("highpass=f=80,afftdn=nf=-32:nr=5,equalizer=f=280:t=q:w=1.1:g=-2,equalizer=f=3200:t=q:w=1.0:g=2.5,"
            "acompressor=threshold=-22dB:ratio=2.5:attack=8:release=120:makeup=1.5,alimiter=limit=0.95")

def mix(name, total, events, bed_db=None):
    """voice + sfx (+ bed) -> tmp/mix_<name>.wav at -14 LUFS / -1.5 dBTP"""
    ff(["-i", f"tmp/spine_{name}.wav", "-af", VOICE_EQ, "-ac", "1", "-ar", str(SR), "-c:a", "pcm_s16le", f"tmp/voice_{name}.wav"])
    v = load_wav(f"tmp/voice_{name}.wav")[VOICE_LAG:]   # the afftdn denoiser delays the voice ~30 ms
    n = int(round(total * SR)); out = np.zeros(n, np.float32); out[:min(n, len(v))] = v[:n]
    act = v[np.abs(v) > 0.02]; vr = np.sqrt((act ** 2).mean()) if len(act) else 0.1
    cache = {}
    for t, kind, lvl in events:
        if kind not in cache: cache[kind] = sfx(kind)
        s = cache[kind] * vr * lvl * 4; i = int(t * SR); j = min(n, i + len(s))
        if 0 <= i < n: out[i:j] += s[: j - i]
    if bed_db is not None:
        b = bed(total) * vr * 10 ** (bed_db / 20) * 1.4
        fl = int(1.5 * SR); b[:fl] *= np.linspace(0, 1, fl); b[-fl:] *= np.linspace(1, 0, fl); m = min(n, len(b)); out[:m] += b[:m]
    save_wav(f"tmp/premix_{name}.wav", out)
    r = subprocess.run([FF, "-hide_banner", "-i", f"tmp/premix_{name}.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True).stderr
    m = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
          f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    ff(["-i", f"tmp/premix_{name}.wav", "-af", ln + ",aresample=48000", "-ar", "48000", "-c:a", "pcm_s16le", f"tmp/mix_{name}.wav"])

# ---------------- 8. the Reels (1080x1920) ----------------
HER = "crop=800:711:230:296,scale=1080:960:flags=lanczos"   # top panel
HIM = "crop=800:711:900:256,scale=1080:960:flags=lanczos"   # bottom panel
TWO = "crop=1215:1080:358:0,scale=1080:960:flags=lanczos"   # both, under a movie clip

# solo close-ups (9:16 out of the 16:9 take) and the comic strips that fill the top in side-by-side shots
HER_SOLO = "crop=608:1080:290:0,scale=1080:1920:flags=lanczos"
HIM_SOLO = "crop=608:1080:900:0,scale=1080:1920:flags=lanczos"
STRIPS = [  # (first source second of the content, covers) -> covers shown above a side-by-side shot
    (0, ("doomcomic", "swcomic")), (197, ("avcomic", "avcomic5")), (259, ("doomcomic", "bookdoom2")),
    (548, ("incursion", "swcomic")), (25, ("infinity", "swcomic8")), (268, ("infinity", "swcomic8")),
    (309, ("ff5", "ffcomic")), (616, ("avcomic44", "incursion")), (100, ("swcomic", "swcomic8")), (175, ("avcomic5", "doomcomic")),
    (439, ("incursion", "avcomic5")), (461, ("infinity", "avcomic44")), (468, ("avcomic", "avcomic5")), (750, ("avcomic44", "swcomic8")),
    (802, ("swcomic", "swcomic8")), (1144, ("doomcomic", "bookdoom2")), (1176, ("strange", "doomcomic")), (1303, ("bookdoom2", "swcomic"))]

def speaker_of_words(name):
    """output words with a speaker label from the voice pitch: H (higher voice, her), M (him), None"""
    W = words()
    if os.path.exists("tmp/word_spk.json"): lab = {id(w): l for w, l in zip(W, json.load(open("tmp/word_spk.json"))["who"])}   # speakers.py
    else: lab = {id(w): (None if p is None else ("H" if p > 185 else "M")) for w, p in zip(W, json.load(open("tmp/word_f0.json")))}
    out = []
    for k, (a, b) in enumerate(OUTS[name][0]):
        for w in W:
            if a - 0.05 <= w["s"] and (w["s"] + w["e"]) / 2 <= b + 0.02:
                out.append(dict(w=w["w"], s=out_time(name, max(a, w["s"]), rng=k), e=out_time(name, min(b, w["e"]), rng=k), who=lab[id(w)], k=k))
    return out

def reel_modes(name, total, clip_iv, force_cuts, hook_lock, split_solo=True):
    """timeline of layouts: H / M (one person talking: close-up), STACK or SIDE (conversation, alternating),
    C (a movie clip or comic on top, both of them below)"""
    Wd = speaker_of_words(name); sent, cur = [], []
    for i, w in enumerate(Wd):
        cur.append(w)
        nxt = Wd[i + 1] if i + 1 < len(Wd) else None
        ahead = [x["who"] for x in Wd[i + 1:i + 8] if x["who"]][:3]
        turn = w["who"] and len(ahead) == 3 and len(set(ahead)) == 1 and ahead[0] != w["who"] and len(cur) >= 3   # the other person takes over
        if w["w"][-1:] in ".?!" or nxt is None or nxt["s"] - w["e"] > 0.6 or nxt["k"] != w["k"] or turn: sent.append(cur); cur = []
    iv = []
    for sn in sent:
        L = [w["who"] for w in sn if w["who"]]; h, m = L.count("H"), L.count("M")
        lab = "H" if h >= 2 and h >= 0.7 * len(L) else "M" if m >= 2 and m >= 0.7 * len(L) else "B"
        iv.append([sn[0]["s"], sn[-1]["e"], lab])
    # boundaries halfway between sentences, on frames
    for i in range(len(iv) - 1):
        mid = snap((iv[i][1] + iv[i + 1][0]) / 2); iv[i][1] = mid; iv[i + 1][0] = mid
    iv[0][0] = 0.0; iv[-1][1] = total
    def merge(v):
        o = []
        for a, b, l in v:
            if o and o[-1][2] == l: o[-1][1] = b
            else: o.append([a, b, l])
        return o
    iv = merge(iv)
    for x in iv:
        if x[2] in "HM" and x[1] - x[0] < 2.0: x[2] = "B"
    iv = merge(iv)
    for i in range(1, len(iv) - 1):   # a short "both" moment between two close-ups of the same person
        if iv[i][2] == "B" and iv[i][1] - iv[i][0] < 1.2 and iv[i - 1][2] == iv[i + 1][2]: iv[i][2] = iv[i - 1][2]
    iv = merge(iv)
    # long conversation stretches: split at sentence boundaries roughly every 6 s, so the layout keeps changing
    mids = sorted({x for sn in iv for x in (sn[0], sn[1])} | {snap((p_[-1]["e"] + q_[0]["s"]) / 2) for p_, q_ in zip(sent, sent[1:])}
                  | {snap((u["e"] + v["s"]) / 2) for u, v in zip(Wd, Wd[1:]) if v["s"] - u["e"] >= 0.15})
    out2 = []
    for a, b, l in iv:
        if l == "B" and b - a > 8:
            cuts_ = []; t = a
            while b - t > 8:
                cand = [m_ for m_ in mids if t + 3.5 <= m_ <= t + 8.0 and b - m_ >= 3]
                if not cand: cand = [snap((u["e"] + v["s"]) / 2) for u, v in zip(Wd, Wd[1:]) if t + 4.5 <= u["e"] <= t + 7.5 and b - u["e"] >= 3]
                if not cand: break
                t = min(cand, key=lambda m_: abs(m_ - (t + 6))); cuts_.append(t)
            edges = [a] + cuts_ + [b]
            out2 += [[edges[q], edges[q + 1], "B"] for q in range(len(edges) - 1)]
        else: out2.append([a, b, l])
    iv = out2
    # long close-ups: every ~7 s cut to both of them for a few seconds (reactions), then back
    out2 = []
    for a, b, l in iv:
        if split_solo and l in ("H", "M") and b - a > 12:
            t = a
            while b - t > 12:
                c1 = [m_ for m_ in mids if t + 5.5 <= m_ <= t + 8.5]
                if not c1: break
                c1 = min(c1, key=lambda m_: abs(m_ - (t + 7)))
                c2 = [m_ for m_ in mids if c1 + 2.5 <= m_ <= c1 + 4.5 and b - m_ >= 4]
                if not c2: break
                c2 = min(c2, key=lambda m_: abs(m_ - (c1 + 3.2)))
                out2 += [[t, c1, l], [c1, c2, "B"]]; t = c2
            out2.append([t, b, l])
        else: out2.append([a, b, l])
    iv = out2
    # hide a removed swear: change the shot exactly on the join
    for t in force_cuts:
        for x in list(iv):
            if x[0] + 0.3 < t < x[1] - 0.3 or (abs(x[0] - t) < 0.05 and x is not iv[0]):
                k = iv.index(x); a, b, l = x
                after = [w["who"] for w in Wd if t <= w["s"] < t + 3 and w["who"]]
                close = "H" if after.count("H") >= after.count("M") else "M"
                iv[k:k + 1] = [[a, t, l], [t, b, "STACK" if l in ("H", "M") else close]]
                break
    # conversation shots alternate between stacked and side-by-side
    n = 0
    for x in iv:
        if x[2] == "B": x[2] = "STACK" if n % 2 == 0 else "SIDE"; n += 1
    for i in range(1, len(iv)):   # never the same two-person layout twice in a row
        if iv[i][2] in ("STACK", "SIDE") and iv[i][2] == iv[i - 1][2]: iv[i][2] = "SIDE" if iv[i][2] == "STACK" else "STACK"
    # no flicker: a shot under 1 s joins the one before it (a swear join keeps its cut)
    i = 1
    while i < len(iv):
        a_, b_, l_ = iv[i]
        if b_ - a_ < 1.0 and not any(abs(a_ - t) < 0.05 for t in force_cuts): iv[i - 1][1] = b_; del iv[i]
        else: i += 1
    if len(iv) > 1 and iv[0][1] - iv[0][0] < 1.0: iv[1][0] = 0.0; del iv[0]
    o = []
    for x in iv:
        if o and o[-1][2] == x[2] and not any(abs(x[0] - t) < 0.05 for t in force_cuts): o[-1][1] = x[1]
        else: o.append(x)
    iv = o
    for i in range(1, len(iv)):
        if iv[i][2] in ("STACK", "SIDE") and iv[i][2] == iv[i - 1][2]: iv[i][2] = "SIDE" if iv[i][2] == "STACK" else "STACK"
    return iv

def strip_png(name, j, covers, label):
    """1080x960 comic strip: two covers side by side, slightly tilted, on the grid"""
    im = grid_bg(1080, 960).convert("RGBA"); x = 40
    for n, kind in enumerate(covers):
        path, tag = SRCV[kind]; c = Image.open(path).convert("RGB")
        sc = min(470 / c.width, 700 / c.height); c = c.resize((int(c.width * sc), int(c.height * sc)), Image.LANCZOS)
        fr = Image.new("RGBA", (c.width + 16, c.height + 16), (242, 240, 235, 255)); fr.paste(c, (8, 8))
        fr = fr.rotate(-3 if n == 0 else 3, expand=True, resample=Image.BICUBIC)
        cx = 270 + n * 540; im.alpha_composite(fr, (cx - fr.width // 2, 470 - fr.height // 2 - 20))
        tg = tag_img(tag, 20); im.alpha_composite(tg, (max(10, min(1070 - tg.width, cx - tg.width // 2)), 860))
    out = f"tmp/panels/{name}_strip_{j:02d}.png"; im.convert("RGB").save(out); return out

def stage_reel(name):
    total = length(name); os.makedirs("tmp/panels", exist_ok=True)
    K = json.load(open(f"tmp/cutsk_{name}.json")); C = cuts(name)
    nh = HOOKN.get(name, 0)
    hook_cut = max([c[2] + c[1] - c[0] for c, k in zip(C, K) if min(k) < nh], default=0.0)
    clips = sorted(place(name, CLIPS[name])); stick = sorted(place(name, STICK[name]))
    clips = [c for c in clips if c[0] >= hook_cut]; stick = [s_ for s_ in stick if s_[0] >= hook_cut]
    cl, last = [], -1
    for t, kind, si, d, sp in clips:
        if t < last + 0.3: t = last + 0.3
        d = min(d, total - t - 0.1)
        if d > 0.5: cl.append((round(t * FPS) / FPS, kind, si, d, sp)); last = t + d
    force = [out_time(name, b, rng=k) for k, (a, b) in enumerate(OUTS[name][0]) if any(abs(b - j0) < 0.01 for j0, _ in SWEAR_JOINS.get(name, []))]
    force = [snap(t) for t in force]
    modes = reel_modes(name, total, [(t, t + d) for t, _, _, d, _ in cl], force, 2.6)
    def during(lbls):
        return "+".join(f"between(t,{a:.3f},{b - 0.001:.3f})" for a, b, l in modes if l in lbls) or "0"
    clip_en = "+".join(f"between(t,{t:.3f},{t + d - 0.001:.3f})" for t, _, _, d, _ in cl) or "0"
    inputs, graph = ["-i", f"tmp/spine_{name}_v.mp4"], []
    graph.append(f"[0:v]split=5[a][b][c][d][e];[a]{HER}[her];[b]{HIM}[him];[her][him]vstack[st];[c]{TWO}[two];[d]{HER_SOLO}[hs];[e]{HIM_SOLO}[ms]")
    graph.append(f"[st][hs]overlay=0:0:enable='{during('H')}'[m1];[m1][ms]overlay=0:0:enable='{during('M')}'[m2]")
    graph.append(f"[m2][two]overlay=0:960:enable='({during('SIDE')})+({clip_en})'[s0]")
    cur, n_in = "[s0]", 1
    # comic strips over the top half of side-by-side shots, sliding in
    sides = [(a, b) for a, b, l in modes if l == "SIDE"]
    for j, (a, b) in enumerate(sides):
        src_t = next((OUTS[name][0][k][0] for c, kk in zip(C, K) for k in kk if c[2] <= a + 0.05 <= c[2] + c[1] - c[0]), 0)
        rng_start = src_t
        cov = next((cv for st, cv in sorted(STRIPS, key=lambda z: -z[0]) if any(abs(st - r0) < 1 for r0, _ in [(rng_start, 0)])), None)
        if cov is None: cov = min(STRIPS, key=lambda z: abs(z[0] - rng_start))[1]
        if a < hook_cut: cov = STRIPS[0][1]
        pth = strip_png(name, j, cov, ""); inputs += ["-i", pth]
        graph.append(f"{cur}[{n_in}:v]overlay=x='if(lt(t,{a:.3f}+0.25),1080-1080*pow((t-{a:.3f})/0.25,0.5),0)':y=0:eval=frame:"
                     f"enable='between(t,{a:.3f},{b - 0.001:.3f})'[q{j}]")
        cur = f"[q{j}]"; n_in += 1
    # movie clips and comics on top, sliding in from the left
    for i, (t, kind, si, d, sp) in enumerate(cl):
        pth = f"tmp/panels/{name}_{i:02d}.mp4"
        render_panel(pth, kind, si, d, sp, 1080, 960, 430, 1080, 800)
        inputs += ["-itsoffset", f"{t:.3f}", "-i", pth]
        graph.append(f"{cur}[{n_in}:v]overlay=x='if(lt(t,{t:.3f}+0.2),-1080+1080*pow((t-{t:.3f})/0.2,0.5),0)':y=0:eval=frame:"
                     f"eof_action=pass:enable='between(t,{t:.3f},{t + d - 0.001:.3f})'[c{i}]")
        cur = f"[c{i}]"; n_in += 1
    seam_en = f"({during('STACK')})+({during('SIDE')})+({clip_en})"
    graph.append(f"color=c=0x{'%02X%02X%02X' % ACC2}:s=1080x6:r={FPS}[seam];{cur}[seam]overlay=0:957:shortest=1:enable='{seam_en}'[sl]")
    graph.append(f"color=c=0x{'%02X%02X%02X' % GOLD}:s=1080x8:r={FPS}[pb];[sl][pb]overlay=x='-1080+1080*t/{total:.3f}':y=0:shortest=1[pg]")
    ass = f"tmp/{name}.ass"; graph.append(f"[pg]subtitles='{ass}':fontsdir='fonts'[out]")
    def mode_at(t): return next((l for a, b, l in modes if a <= t < b), "STACK")
    def in_clip(t): return any(c0 <= t < c0 + d for c0, _, _, d, _ in cl)
    hk = HOOK[name]; hook_end = 2.4
    E = [f"Dialogue: 5,{ts(0)},{ts(total)},Bug,,0,0,0,,{{\\pos(40,52)}}DOOMSDAY RANT · PART {name[-1]}",
         f"Dialogue: 5,{ts(0)},{ts(total)},Red,,0,0,0,,{{\\pos(1040,58)}}SPOILERS"]
    # hook titles, then SPOILERS AHEAD at the end of the fast cuts
    hy = (lambda t: (330, 480) if mode_at(t) in "HM" else (880, 1040))(0.0)
    E += [f"Dialogue: 6,{ts(0)},{ts(hook_end)},Hook,,0,0,0,,{{\\an5\\pos(540,{hy[0]})\\fad(0,120)\\fscx120\\fscy120\\t(0,160,\\fscx100\\fscy100)}}{hk[0]}",
          f"Dialogue: 6,{ts(0.25)},{ts(hook_end)},Hook,,0,0,0,,{{\\an5\\pos(540,{hy[1]})\\fad(0,120)\\c{ac(GOLD)}&\\fscx120\\fscy120\\t(0,160,\\fscx100\\fscy100)}}{hk[1]}"]
    sev = [(0.0, "hit", 0.32)]
    if hook_cut:
        sy = 380 if mode_at(hook_cut - 1.8) in "HM" else 820
        E.append(f"Dialogue: 7,{ts(hook_cut - 1.9)},{ts(hook_cut)},Stk,,0,0,0,,{{\\an5\\pos(540,{sy})\\fad(0,100)\\fscx140\\fscy140\\t(0,140,\\fscx100\\fscy100)}}SPOILERS AHEAD")
        sev.append((hook_cut - 1.9, "hit", 0.3))
        for a, b, o in C:   # a whoosh on every fast cut of the hook
            if 0.2 < o < hook_cut - 0.2 and any(abs(o - (c[2])) < 1e-6 for c, k in zip(C, K) if min(k) < nh and k[0] != K[C.index(c) - 1][0]): sev.append((o - 0.05, "whoosh", 0.12))
    # captions: on the seam for two-person shots, low on a close-up
    for ev in caption_events(name, 960, "Cap", 24, skip_until=hook_end):
        a_ = ev.split(",")[1]; hh, mm, ss_ = a_.split(":"); t0 = int(hh) * 3600 + int(mm) * 60 + float(ss_)
        if mode_at(t0 + 0.05) in "HM" and not in_clip(t0 + 0.05): ev = ev.replace("\\pos(540,960)", "\\pos(540,1560)")
        E.append(ev)
    for t, txt, d in stick:
        sy = 380 if (mode_at(t) in "HM" and not in_clip(t)) else 820
        E.append(f"Dialogue: 7,{ts(t)},{ts(t + d)},Stk,,0,0,0,,{{\\an5\\pos(540,{sy})\\fad(0,100)\\fscx135\\fscy135\\t(0,130,\\fscx100\\fscy100)}}{txt}")
        sev.append((t, "pop", 0.22))
    for t, *_ in cl: sev.append((max(0, t - 0.12), "whoosh", 0.16))
    for a, b, l in modes[1:]: sev.append((a, "whoosh", 0.05))
    if name == "p1":
        t0 = out_time(name, at("See you in part", 1326), last=True)
        E.append(f"Dialogue: 8,{ts(t0)},{ts(total)},Hook,,0,0,0,,{{\\an5\\pos(540,700)\\fad(100,0)\\c{ac(GOLD)}&\\fscx125\\fscy125\\t(0,160,\\fscx100\\fscy100)}}PART 2 →")
        E.append(f"Dialogue: 8,{ts(t0)},{ts(total)},Stk,,0,0,0,,{{\\an5\\pos(540,840)\\fad(100,0)}}FOLLOW SO YOU DON'T MISS IT")
        sev.append((t0, "hit", 0.28))
    else:
        t0 = out_time(name, at("This is our rant", 1320))
        E.append(f"Dialogue: 8,{ts(t0)},{ts(total)},Hook,,0,0,0,,{{\\an5\\pos(540,700)\\fad(100,0)\\c{ac(GOLD)}&\\fscx125\\fscy125\\t(0,160,\\fscx100\\fscy100)}}THAT'S THE RANT")
        E.append(f"Dialogue: 8,{ts(t0)},{ts(total)},Stk,,0,0,0,,{{\\an5\\pos(540,840)\\fad(100,0)}}FOLLOW FOR MORE")
        sev.append((t0, "hit", 0.28))
    open(ass, "w", encoding="utf-8").write(ass_head(1080, 1920) + "\n".join(E) + "\n")
    open(f"tmp/graph_{name}.txt", "w").write(";".join(graph))
    json.dump(modes, open(f"tmp/modes_{name}.json", "w"))
    mix(name, total, sev, bed_db=-27)
    out = f"../Doomsday_Rant_Part{name[-1]}_9x16.mp4"
    ff(inputs + ["-i", f"tmp/mix_{name}.wav", "-filter_complex_script", f"tmp/graph_{name}.txt", "-map", "[out]", "-map", f"{n_in}:a",
                 "-t", f"{total:.3f}", "-r", str(FPS), "-c:v", "libx264", "-profile:v", "high", "-preset", "slow", "-crf", "17",
                 "-pix_fmt", "yuv420p"] + SDR_TAGS + ["-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", out])
    print(out, f"{total:.1f} s, {len(cl)} clips, {len(stick)} stickers, {len(sides)} strips, layouts:",
          {l: round(sum(b - a for a, b, l2 in modes if l2 == l), 1) for l in ("H", "M", "STACK", "SIDE")})

# ---------------- 8b. Reel, pan layout: media on top all the way through, both of them below ----------------
# top half: (phrase, after, kind, args...) -> "card" char burst | "clip" srcv_kind src_in speed | "pic" srcv_kind | "strip" cover cover
TOP_HOOK = {"p2": [("card", "thor", "POKÉMON?!"), ("clip", "tr", 95.12, 1), ("card", "doom", "MIT, 2ND YEAR?"),
                   ("card", "tobey", "RIP CHILDHOOD"), ("clip", "tr", 135.90, 0.6)]}
TOP = {"p2": [("a very dumb theory", 439, "card", "antman", "DUMB THEORY"), ("make the earth small", 447, "pic", "incursion"),
              ("consult the physics", 452, "strip", "incursion", "swcomic"), ("give it to John", 469, "card", "torch", "FIREPROOF"),
              ("why did Ant -Man have", 473, "card", "antman", "WHY DIE?!"), ("And then Thor dies", 748, "clip", "tr", 110.20, 0.8),
              ("Go for the head", 752, "clip", "tr", 95.12, 0.7), ("a thousand years old", 755, "card", "thor", "1000 YEARS OLD"),
              ("Go for the neck", 762, "clip", "tr", 134.00, 0.6), ("like you did with Thanos", 764, "card", "thanos", "HEAD. OFF."),
              ("Valhalla", 768, "card", "odin", "GO BACK!"), ("Because Thor is Pokemon", 777, "card", "thor", "+1 POWER-UP"),
              ("Steve Rogers is Matt", 690, "card", "cap", "NEVER DIES"), ("he just doesn't die", 693, "clip", "tr", 129.60, 0.6),
              ("imagine if Secret Wars", 802, "pic", "swcomic"), ("based on the runtime", 803, "strip", "swcomic", "swcomic8"),
              ("what's with", 810, "clip", "tr", 154.30, 0.8), ("the Toby scene", 805, "card", "tobey", "MY CHILDHOOD"),
              ("you can't cry", 820, "clip", "pack", 0.05, 1), ("Fantastic Four comes", 825, "pic", "ffcomic"),
              ("is a red hulk doing", 342, "card", "redhulk", "ON A DINO?!"), ("on a dinosaur", 344, "clip", "postcredit", 12.0, 1),
              ("worst post credit", 346, "clip", "postcredit", 19.0, 1),
              ("I like Thanos", 1144, "card", "thanos", "RESPECT"), ("How did Doom kill", 1146, "clip", "godbreak", 1.0, 1),
              ("And Loki didn't see", 1150, "card", "loki", "OFF-SCREEN?!"), ("at least show the fight", 1158, "clip", "loki_hands", 0.0, 1),
              ("could design it", 1160, "clip", "born", 0.0, 1), ("green versus green", 1170, "card", "doom", "GREEN VS GREEN"),
              ("he found the Darkhold", 1174, "pic", "strange"), ("you know how they introduced", 1178, "clip", "tr", 83.85, 1),
              ("friend from MIT", 1182, "card", "doom", "MIT, 2ND YEAR?"), ("fascist dictator", 1184, "pic", "doomcomic"),
              ("his people go", 1188, "strip", "bookdoom2", "doomcomic"), ("it was dreamwalking", 1303, "strip", "strange", "swcomic8"),
              ("wisp of smoke", 1310, "clip", "tr", 135.90, 0.6), ("biggest prank", 1314, "card", "doom", "BIGGEST PRANK"), ("It was just a wisp", 1318, "clip", "tr", 135.90, 0.6),
              ("This is our rant", 1320, "pic", "cast")]}
PAN_W, PAN_H, PAN_Y = 1180, 1049, 15            # bottom half: a slightly zoomed two-shot ...
PAN_X = {"H": 890, "M": 970, "B": 930}
CLOSE_SHARE = 0.30                              # share of the Reel shown as a full-screen close-up of whoever talks         # ... whose centre drifts toward whoever is talking

def src_len(path):
    if path.lower().endswith((".jpg", ".jpeg", ".png")): return 1e9
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                                capture_output=True, text=True).stdout.strip())

def top_segment(name, j, item, dur, out):
    """render one top-half item of exactly round(dur*FPS) frames, 1080x960"""
    import cards
    n = round(dur * FPS); typ = item[0]
    if typ == "card": return cards.render(item[1], item[2], n, out)
    if typ == "strip":
        png = strip_png(name, j, (item[1], item[2]), "")
        ff(["-loop", "1", "-framerate", str(FPS), "-i", png, "-vf",
            f"scale=w='trunc(1080*(1+0.05*t/{dur:.3f})/2)*2':h=-2:eval=frame,crop=1080:960,setsar=1",
            "-frames:v", str(n), "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", out]); return out
    kind = item[1]; src_in = item[2] if typ == "clip" else 0.0; speed = item[3] if typ == "clip" else 1.0
    room = src_len(SRCV[kind][0]) - src_in - 0.15
    if room < dur * speed: speed = max(0.5, room / dur)
    render_panel(out, kind, src_in, dur, speed, 1080, 960, 430, 1080, 800)
    got = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries", "stream=nb_read_frames",
                              "-of", "csv=p=0", out], capture_output=True, text=True).stdout.strip() or 0)
    if got < n:   # the clip ran out: hold its last frame
        tmp_ = out[:-4] + "_short.mp4"; os.replace(out, tmp_)
        ff(["-i", tmp_, "-vf", f"tpad=stop_mode=clone:stop={n - got + 2}", "-frames:v", str(n), "-c:v", "libx264", "-preset", "veryfast",
            "-crf", "14", "-pix_fmt", "yuv420p", out])
    return out

def stage_reel_pan(name):
    total = length(name); os.makedirs("tmp/panels", exist_ok=True); os.makedirs("tmp/top", exist_ok=True)
    K = json.load(open(f"tmp/cutsk_{name}.json")); C = cuts(name); nh = HOOKN.get(name, 0)
    hook_cut = max([c[2] + c[1] - c[0] for c, k in zip(C, K) if min(k) < nh], default=0.0)
    # top half timeline: the hook items on each hook line, then the table, each item until the next one
    items = []
    for r, it in enumerate(TOP_HOOK.get(name, [])):
        st = min(c[2] for c, k in zip(C, K) if r in k); items.append((0.0 if r == 0 else snap(st), it))
    for sp in TOP[name]:
        t = at(sp[0], sp[1])
        if not any(a - 0.05 <= t <= b for a, b, _ in C): print("skipped (cut):", sp[0]); continue
        items.append((max(hook_cut, snap(out_time(name, t, last=True) - 0.1)), sp[2:]))
    items.sort(key=lambda x: x[0]); tl = []
    for i, (t, it) in enumerate(items):
        e = items[i + 1][0] if i + 1 < len(items) else total
        if e - t >= 0.5: tl.append((t, e, it))
    segs = []
    for j, (a, b, it) in enumerate(tl):
        segs.append(top_segment(name, j, it, round(b * FPS) / FPS - round(a * FPS) / FPS, f"tmp/top/{name}_{j:02d}.mp4"))
    open(f"tmp/top/{name}_list.txt", "w").write("".join(f"file '{os.path.basename(p_)}'\n" for p_ in segs))
    ff(["-f", "concat", "-safe", "0", "-i", f"tmp/top/{name}_list.txt", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14",
        "-pix_fmt", "yuv420p", "-r", str(FPS), f"tmp/top_{name}.mp4"])
    # bottom half: pan toward the speaker, eased over 0.6 s
    modes = reel_modes(name, total, [], [], 0, split_solo=False)
    tgt = [(a, b, PAN_X["H" if l == "H" else "M" if l == "M" else "B"] - PAN_W // 2) for a, b, l in modes]
    terms, prev = [], tgt[0][2]
    for a, b, x in tgt:
        pp = f"min(1,(t-{a:.3f})/0.6)"; ease = f"({pp})*({pp})*(3-2*({pp}))"
        terms.append(f"gte(t,{a:.3f})*lt(t,{b:.3f})*({prev}+({x - prev})*{ease})"); prev = x
    xexpr = "+".join(terms)
    # ~30 % of the time: a full-screen close-up when one person talks on their own, where it hides the fewest top items
    Wd = speaker_of_words(name); gaps = [snap((u["e"] + v["s"]) / 2) for u, v in zip(Wd, Wd[1:]) if v["s"] - u["e"] >= 0.12]
    weight = {"card": 3, "clip": 2, "pic": 1, "strip": 1}; cand = []
    for a, b, l in modes:
        if l not in ("H", "M") or a < hook_cut or b - a < 2.5: continue
        e = max([g for g in gaps if a + 2.5 <= g <= min(b, a + 8.0)], default=min(b, a + 8.0))
        hidden = sum(weight[it[0]] for t0, t1, it in tl if a + 0.3 < t0 < e - 0.3)
        cand.append((hidden, -(e - a), a, e, l))
    close, got = [], 0.0
    for hidden, neg, a, e, l in sorted(cand):
        if got >= CLOSE_SHARE * total: break
        close.append((a, e, l)); got += e - a
    close.sort()
    def in_close(t): return next((l for a, e, l in close if a <= t < e), None)
    cl_en = lambda who: "+".join(f"between(t,{a:.3f},{e - 0.001:.3f})" for a, e, l in close if l in who) or "0"
    graph = [f"[0:v]split=3[p][hh][mm];[p]crop={PAN_W}:{PAN_H}:'{xexpr}':{PAN_Y},scale=1080:960:flags=lanczos,setsar=1[bot]",
             "[1:v]setsar=1[top];[top][bot]vstack[v0]",
             f"[hh]{HER_SOLO},setsar=1[hs];[mm]{HIM_SOLO},setsar=1[ms]",
             f"[v0][hs]overlay=0:0:enable='{cl_en('H')}'[v1];[v1][ms]overlay=0:0:enable='{cl_en('M')}'[v2]",
             f"color=c=0x{'%02X%02X%02X' % ACC2}:s=1080x6:r={FPS}[seam];[v2][seam]overlay=0:957:shortest=1:enable='not({cl_en('HM')})'[sl]",
             f"color=c=0x{'%02X%02X%02X' % GOLD}:s=1080x8:r={FPS}[pb];[sl][pb]overlay=x='-1080+1080*t/{total:.3f}':y=0:shortest=1[pg]",
             f"[pg]subtitles='tmp/{name}.ass':fontsdir='fonts'[out]"]
    # titles, captions on the seam, stickers low in the top half
    hk = HOOK[name]; hook_end = 2.4
    E = [f"Dialogue: 5,{ts(0)},{ts(total)},Bug,,0,0,0,,{{\\pos(40,52)}}DOOMSDAY RANT · PART {name[-1]}",
         f"Dialogue: 5,{ts(0)},{ts(total)},Red,,0,0,0,,{{\\pos(1040,58)}}SPOILERS",
         f"Dialogue: 6,{ts(0)},{ts(hook_end)},Hook,,0,0,0,,{{\\an5\\pos(540,880)\\fad(0,120)\\fscx120\\fscy120\\t(0,160,\\fscx100\\fscy100)}}{hk[0]}",
         f"Dialogue: 6,{ts(0.25)},{ts(hook_end)},Hook,,0,0,0,,{{\\an5\\pos(540,1040)\\fad(0,120)\\c{ac(GOLD)}&\\fscx120\\fscy120\\t(0,160,\\fscx100\\fscy100)}}{hk[1]}"]
    sev = [(0.0, "hit", 0.32)]
    if hook_cut:
        E.append(f"Dialogue: 7,{ts(hook_cut - 1.9)},{ts(hook_cut)},Stk,,0,0,0,,{{\\an5\\pos(540,820)\\fad(0,100)\\fscx140\\fscy140\\t(0,140,\\fscx100\\fscy100)}}SPOILERS AHEAD")
        sev.append((hook_cut - 1.9, "hit", 0.3))
    for ev in caption_events(name, 960, "Cap", 24, skip_until=hook_end):
        a_ = ev.split(",")[1]; hh, mm, ss_ = a_.split(":")
        if in_close(int(hh) * 3600 + int(mm) * 60 + float(ss_) + 0.05): ev = ev.replace("\\pos(540,960)", "\\pos(540,1560)")
        E.append(ev)
    stick = [s_ for s_ in sorted(place(name, STICK[name])) if s_[0] >= hook_cut]
    for t, txt, d in stick:
        E.append(f"Dialogue: 7,{ts(t)},{ts(t + d)},Stk,,0,0,0,,{{\\an5\\pos(540,{380 if in_close(t) else 820})\\fad(0,100)\\fscx135\\fscy135\\t(0,130,\\fscx100\\fscy100)}}{txt}")
        sev.append((t, "pop", 0.22))
    for a, b, it in tl[1:]:
        if not in_close(a): sev.append((max(0, a - 0.12), "whoosh", 0.14 if it[0] != "card" else 0.2))
    for a, e, l in close: sev += [(max(0, a - 0.08), "whoosh", 0.12), (max(0, e - 0.08), "whoosh", 0.12)]
    t0 = out_time(name, at("This is our rant", 1320)) if name == "p2" else out_time(name, at("See you in part", 1326), last=True)
    end1, end2 = ("THAT'S THE RANT", "FOLLOW FOR MORE") if name == "p2" else ("PART 2 →", "FOLLOW SO YOU DON'T MISS IT")
    E.append(f"Dialogue: 8,{ts(t0)},{ts(total)},Hook,,0,0,0,,{{\\an5\\pos(540,700)\\fad(100,0)\\c{ac(GOLD)}&\\fscx125\\fscy125\\t(0,160,\\fscx100\\fscy100)}}{end1}")
    E.append(f"Dialogue: 8,{ts(t0)},{ts(total)},Stk,,0,0,0,,{{\\an5\\pos(540,840)\\fad(100,0)}}{end2}")
    sev.append((t0, "hit", 0.28))
    open(f"tmp/{name}.ass", "w", encoding="utf-8").write(ass_head(1080, 1920) + "\n".join(E) + "\n")
    open(f"tmp/graph_{name}.txt", "w").write(";".join(graph)); json.dump(modes, open(f"tmp/modes_{name}.json", "w"))
    json.dump([(a, b, list(it)) for a, b, it in tl], open(f"tmp/top_{name}.json", "w"))
    mix(name, total, sev, bed_db=-27)
    out = f"../Doomsday_Rant_Part{name[-1]}_9x16.mp4"
    ff(["-i", f"tmp/spine_{name}_v.mp4", "-i", f"tmp/top_{name}.mp4", "-i", f"tmp/mix_{name}.wav", "-filter_complex_script", f"tmp/graph_{name}.txt",
        "-map", "[out]", "-map", "2:a", "-t", f"{total:.3f}", "-r", str(FPS), "-c:v", "libx264", "-profile:v", "high", "-preset", "slow", "-crf", "17",
        "-pix_fmt", "yuv420p"] + SDR_TAGS + ["-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", out])
    print(out, f"{total:.1f} s, top items {len(tl)} ({sum(1 for *_, it in tl if it[0] == 'card')} cards), stickers {len(stick)},",
          "pan:", {k: round(sum(b - a for a, b, l in modes if (l if l in 'HM' else 'B') == k), 1) for k in 'HMB'},
          f"close-ups {len(close)} = {got:.1f} s ({got / total:.0%})")
    json.dump(close, open(f"tmp/close_{name}.json", "w"))

# ---------------- 9. long form (1920x1080) ----------------
def stage_long():
    name = "long"; os.makedirs("tmp/panels", exist_ok=True)
    sp_len = length(name); B = block_starts(); nb = len(B); total = sp_len + CARD * (nb - 1)
    ends = B[1:] + [sp_len]
    def fit(t, d):   # keep an overlay inside its block and return final-timeline start
        e = next(x for x in ends if x > t + 0.01); return shift(t), min(d, e - t - 0.05)
    clips, last = [], -1
    for t, kind, si, d, spd in sorted(place(name, CLIPS[name])):
        T, d = fit(t, d)
        if T < last + 0.4 or d < 0.6: continue
        clips.append((round(T * FPS) / FPS, kind, si, d, spd)); last = T + d
    pics = []
    for t, kind, d in sorted(place(name, PICS_LONG)):
        T, d = fit(t, d)
        if d >= 1.5: pics.append((T, kind, d))
    # base picture: talk blocks with chapter cards between them, dipping through black
    bgp = "tmp/panels/card_bg.png"; grid_bg(1920, 1080).save(bgp)
    inputs = ["-i", f"tmp/spine_{name}_v.mp4", "-loop", "1", "-framerate", str(FPS), "-t", f"{CARD}", "-i", bgp]
    F_ = 0.25
    g = [f"[0:v]split={nb}" + "".join(f"[s{i}]" for i in range(nb)), f"[1:v]fps={FPS},format=yuv420p,fade=t=in:st=0:d={F_},fade=t=out:st={CARD - F_}:d={F_},split={nb - 1}" + "".join(f"[k{i}]" for i in range(1, nb))]
    seq = []
    for i in range(nb):
        ln = ends[i] - B[i]
        f = f"[s{i}]trim=start={B[i]:.4f}:end={ends[i]:.4f},setpts=PTS-STARTPTS"
        if i > 0: f += f",fade=t=in:st=0:d={F_}"
        if i < nb - 1: f += f",fade=t=out:st={ln - F_:.4f}:d={F_}"
        g.append(f + f"[b{i}]")
        if i > 0: seq.append(f"[k{i}]")
        seq.append(f"[b{i}]")
    g.append("".join(seq) + f"concat=n={len(seq)}:v=1:a=0[base]")
    cur, n_in = "[base]", 2
    for i, (t, kind, si, d, spd) in enumerate(clips):
        pth = f"tmp/panels/long_{i:02d}.mp4"
        big = kind in ("tr", "pack", "packaou")
        render_panel(pth, kind, si, d, spd, 1920, 1080, 540 if big else 520, 1920 if big else 1600, 1080 if big else 880)
        inputs += ["-itsoffset", f"{t:.3f}", "-i", pth]
        g.append(f"[{n_in}:v]format=yuva420p,fade=t=in:st={t:.3f}:d=0.2:alpha=1,fade=t=out:st={t + d - 0.2:.3f}:d=0.2:alpha=1[c{i}]")
        g.append(f"{cur}[c{i}]overlay=0:0:eof_action=pass:enable='between(t,{t:.3f},{t + d - 0.001:.3f})'[v{i}]")
        cur = f"[v{i}]"; n_in += 1
    for j, (t, kind, d) in enumerate(pics):
        cp = f"tmp/panels/card_{j:02d}.png"; card = pic_card(kind); card.save(cp)
        X, Y = 1920 - card.width - 30, 70
        inputs += ["-i", cp]
        g.append(f"{cur}[{n_in}:v]overlay=x='if(lt(t,{t:.3f}),W,{X}+(W-{X})*pow(max(0,1-(t-{t:.3f})/0.35),3))':y={Y}:"
                 f"enable='between(t,{t:.3f},{t + d:.3f})':eval=frame[p{j}]")
        cur = f"[p{j}]"; n_in += 1
    ass = "tmp/long.ass"; g.append(f"{cur}subtitles='{ass}':fontsdir='fonts'[out]")
    E = [f"Dialogue: 6,{ts(0.2)},{ts(6.2)},Title,,0,0,0,,{{\\an5\\move(960,60,960,180,0,350)\\fad(200,250)}}WE NEED TO TALK",
         f"Dialogue: 6,{ts(0.45)},{ts(6.2)},Title,,0,0,0,,{{\\an5\\move(960,200,960,330,0,350)\\fad(200,250)\\c{ac(GOLD)}&}}ABOUT DOOMSDAY",
         f"Dialogue: 6,{ts(0.9)},{ts(6.2)},Red,,0,0,0,,{{\\an8\\pos(960,430)\\fad(150,250)}}SPOILER RANT · WATCH THE MOVIE FIRST"]
    sev = [(0.2, "hit", 0.25)]
    for i in range(nb):
        t0 = shift(B[i]); t1 = shift(ends[i]) if i < nb - 1 else total
        label = "DOOMSDAY RANT" + (f"  ·  CH {i} · {LONG_BLOCKS[i][0]}" if i else "")
        E.append(f"Dialogue: 5,{ts(t0)},{ts(t1)},Bug,,0,0,0,,{{\\pos(44,40)\\alpha&H30&}}{label}")
        if i:
            c0 = t0 - CARD
            E.append(f"Dialogue: 7,{ts(c0 + 0.15)},{ts(t0 - 0.1)},Small,,0,0,0,,{{\\an5\\pos(960,410)\\fad(150,200)}}CHAPTER {i}")
            E.append(f"Dialogue: 7,{ts(c0 + 0.2)},{ts(t0 - 0.1)},Title,,0,0,0,,{{\\an5\\move(960,580,960,530,0,300)\\fad(150,200)}}{LONG_BLOCKS[i][0]}")
            wl = 26 * len(LONG_BLOCKS[i][0]); E.append(f"Dialogue: 7,{ts(c0 + 0.35)},{ts(t0 - 0.1)},Chap,,0,0,0,,{{\\an5\\pos(960,640)\\fad(150,200)\\bord0\\shad0\\1c{ac(GOLD)}&\\p1}}m 0 0 l {wl} 0 {wl} 8 0 8{{\\p0}}")
            sev += [(c0, "whoosh", 0.12), (c0 + 0.22, "hit", 0.16)]
    for t, *_ in clips: sev.append((max(0, t - 0.12), "whoosh", 0.08))
    for t, *_ in pics: sev.append((t, "pop", 0.12))
    t0 = shift(out_time(name, at("This is our rant", 1320)))
    E.append(f"Dialogue: 8,{ts(t0)},{ts(total)},Title,,0,0,0,,{{\\an5\\pos(960,470)\\fad(200,0)}}THAT'S OUR RANT")
    E.append(f"Dialogue: 8,{ts(t0 + 0.3)},{ts(total)},Chap,,0,0,0,,{{\\an5\\pos(960,640)\\fad(200,0)\\c{ac(GOLD)}&}}TELL US YOUR TAKE IN THE COMMENTS")
    open(ass, "w", encoding="utf-8").write(ass_head(1920, 1080) + "\n".join(E) + "\n")
    open("tmp/graph_long.txt", "w").write(";".join(g))
    # voice: the cut talk with short fades at block edges and silence under each card
    v = load_wav(f"tmp/spine_{name}.wav"); parts = []; fl = int(0.2 * SR)
    for i in range(nb):
        q = v[int(round(B[i] * SR)): int(round(ends[i] * SR))].copy()
        if i > 0: q[:fl] *= np.linspace(0, 1, fl)
        if i < nb - 1: q[-fl:] *= np.linspace(1, 0, fl)
        if i > 0: parts.append(np.zeros(int(round(CARD * SR)), np.float32))
        parts.append(q)
    save_wav("tmp/spine_longx.wav", np.concatenate(parts))
    mix("longx", total, sev, bed_db=None)
    out = "../Doomsday_Rant_Long_16x9.mp4"
    ff(inputs + ["-i", "tmp/mix_longx.wav", "-filter_complex_script", "tmp/graph_long.txt", "-map", "[out]", "-map", f"{n_in}:a",
                 "-t", f"{total:.3f}", "-r", str(FPS), "-c:v", "libx264", "-profile:v", "high", "-preset", "medium", "-crf", "18",
                 "-pix_fmt", "yuv420p"] + SDR_TAGS + ["-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", out])
    srt, Wd = [], out_words(name)
    f = lambda t: f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(t * 1000) % 1000:03d}"
    for i, ch in enumerate(chunks_of(Wd, 42)):
        srt.append(f"{i + 1}\n{f(shift(ch[0]['s']))} --> {f(shift(ch[-1]['e']) + 0.1)}\n{fix_text(' '.join(w['w'] for w in ch))}\n")
    open("../Doomsday_Rant_Long_16x9.srt", "w", encoding="utf-8").write("\n".join(srt))
    print(out, f"{total:.1f} s, {len(clips)} clips, {len(pics)} pictures, {nb - 1} chapter cards")

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "cut":
        for nm in OUTS:
            c, t = build_cuts(nm); print(f"{nm}: {len(c)} pieces, {t:.1f} s ({int(t // 60)}:{t % 60:04.1f})")
    elif cmd == "spine": stage_spine(sys.argv[2:])
    elif cmd == "audio":
        for nm in sys.argv[2:]:
            _, _, _, x = energy(); f = int(0.005 * SR); r = np.linspace(0, 1, f, dtype=np.float32); parts = []
            for a, b, _ in cuts(nm):
                q = x[int(round(a * SR)): int(round(b * SR))].copy()
                if len(q) > 2 * f: q[:f] *= r; q[-f:] *= r[::-1]
                parts.append(q)
            save_wav(f"tmp/spine_{nm}.wav", np.concatenate(parts)); print(nm, "audio written")
    elif cmd == "reel": stage_reel("p" + sys.argv[2])
    elif cmd == "pan": stage_reel_pan("p" + sys.argv[2])
    elif cmd == "long": stage_long()
    elif cmd == "text":
        for nm in sys.argv[2:]:
            print("=" * 20, nm); print(fix_text(" ".join(w["w"] for w in out_words(nm))))
