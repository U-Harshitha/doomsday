"""Anime talk: two vertical Reels (Part 1: anime philosophies, Part 2: One Piece and Luffy) from one 12-minute
two-person take. Same pipeline as Podcast/work/pod.py (frame-exact cuts in inter-word gaps, HDR->SDR, pan layout).

python an.py cut             -> tmp/cuts_<name>.json (kept source pieces per output, pauses tightened by audio level)
python an.py spine p1 p2     -> tmp/spine_<name>.mp4 (cut talk, frame-exact, in cut-list order) + audio
python an.py pan 1|2         -> ../Anime_Part1_9x16.mp4 / Part2
python an.py text p1         -> transcript of the cut
python an.py check p1        -> every range edge with the words either side (an edge inside a word is flagged)
Footage: ../raw/anime_talk.mp4 (git-ignored; copy it in before re-rendering). Clips: tmp/yt/ (yt-dlp), pictures: tmp/chars/, ../pics/.
Overlays are listed in SOURCE time of the take, so changing a cut never shifts them."""
import os, sys, json, math, re, shutil, subprocess, io
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FF = os.environ.get("FFMPEG") or shutil.which("ffmpeg")
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
ROOT = os.path.abspath("../..")
SRC = "../raw/anime_talk.mp4"
WAV = "tmp/anime_talk.wav"
FPS, SR = 30, 48000
YT, CH, UP = "tmp/yt", "tmp/chars", "../pics"

# brand
INK, BONE, GOLD, RED = (11, 14, 20), (242, 244, 247), (242, 181, 58), (215, 38, 49)
ACC, ACC2 = (196, 32, 40), (240, 96, 90)           # straw-hat red
BEBAS, XB, SB, MONO = "fonts/BebasNeue-Regular.ttf", "fonts/RTD-InterXB.ttf", "fonts/RTD-InterSB.ttf", "fonts/RTD-MonoM.ttf"
def F(p, s): return ImageFont.truetype(p, s)

def ff(args, **kw):
    r = subprocess.run([FF, "-v", "error", "-y"] + args, **kw)
    if r.returncode: raise SystemExit(f"ffmpeg failed: {args[:6]}")
    return r

def snap(t): return round(t * FPS) / FPS

# ---------------- 1. what to keep (source seconds of the take) ----------------
P1 = [(529.35, 532.33),                       # HOOK: How is your house becoming a haunted house mean that evil is at bay?
      (286.40, 291.08),                       #   Why kill and cry? Who asked you to kill?
      (321.00, 324.80),                       #   Levi would have done better, and he has no philosophy. Kill.
      (370.80, 374.40),                       #   We'll always blame our faults on someone else.
      (2.00, 4.02), (7.98, 15.20),                          # Hi, welcome to our episode ... we love anime
      (22.60, 26.86), (29.03, 38.30),         # the best character? Naruto. He never killed one person.
      (123.20, 129.30), (130.80, 131.95), (133.68, 134.86),   # Japanese animators deal with freedom ... because Japan is not free?
      (138.15, 143.50), (144.12, 149.00), (152.05, 154.70),   # freedom in three animes: Code Geass, AOT, then One Piece
      (155.20, 164.20), (165.05, 167.50),     # three protagonists love freedom: Lelouch, Luffy
      (169.84, 179.88), (181.60, 182.12), (183.20, 184.46),   # Eren: Armin's book ... I want to see the outer world
      (221.80, 231.75),                       # I can't see a future where the Eldians live freely ...
      (233.20, 244.42),                       # and he's the protagonist? ... not a hero
      (266.96, 276.40),                       # a slave to freedom ... giving freedom to no one
      (280.35, 285.30), (286.40, 291.08),     # (4:40) he cries for them ... why kill and cry?
      (309.60, 318.20), (321.00, 330.20), (331.30, 332.30),   # AOT is goated, Eren isn't; Levi: be clean. That's crazy.
      (332.99, 343.20), (350.45, 357.30), (360.20, 367.45), (370.80, 374.40),   # Code Geass: Zero Requiem
      (377.90, 396.95)]                       # discrimination ... Luffy wants everyone to live: Joyboy
P2 = [(709.90, 712.25),                       # HOOK: All One Piece haters have not watched One Piece.
      (643.66, 646.30),                       #   He punches him back into the manga.
      (704.54, 707.97),                       #   As a previous One Piece hater, really sorry sir.
      (392.20, 396.95),                       # But Luffy wants everyone to live ... Joyboy (end of Part 1)
      (397.00, 411.50), (411.85, 419.10),   # Amazon Lily: Marguerite, the statues
      (432.43, 437.90), (438.25, 445.0333), (445.3667, 447.40),   # the ship or the statues; so he (f*cking) needs the ship
      (450.20, 461.30),                       # he bows his head: thank you for rescuing them
      (468.90, 478.75), (479.15, 481.18),     # do good with good ... that is why Luffy is the goat
      (495.22, 508.74), (518.05, 526.90), (529.35, 532.33), (541.35, 544.10), (545.25, 548.90),   # Gandalf; the haunted house
      (551.80, 559.45), (566.95, 576.25),   # Wano: eat as much as they want ... smile max like Luffy
      (594.10, 599.30), (602.30, 604.20), (608.58, 614.72),   # Orange Town: the mayor and the dog vs Buggy
      (618.75, 623.04), (623.04, 627.00), (627.17, 632.00),   # ordinary people standing up for their own
      (632.35, 635.00), (636.60, 641.7667), (642.1333, 646.30), (647.09, 648.20),   # Hachi: Luffy hits a (damn) celestial dragon
      (650.95, 656.00), (676.20, 683.20),   # for the man who oppressed Nami; Camie; 200 million berries
      (685.60, 688.15), (690.25, 695.80), (709.90, 716.90)]   # Luffy is the goat
HOOKN = {"p1": 4, "p2": 3}
SWEAR_JOINS = {"p2": [(445.0333, 445.3667), (641.7667, 642.1333)]}   # (end of the piece before, start of the piece after) a removed swear
OUTS = {"p1": (P1, 0.34, 0.09, 0.14), "p2": (P2, 0.16, 0.05, 0.08)}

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
    if _W is None: _W = json.load(open("tmp/anime_talk.words.json"))
    return _W

def norm(s): return re.sub(r"[^\w%]", "", s.lower())

def at(phrase, after=0.0):
    """source start time of the first word of `phrase` (searching from `after`)"""
    toks = [norm(t) for t in phrase.split()]; W = words(); ws = [norm(w["w"]) for w in W]
    for i in range(len(W)):
        if W[i]["s"] >= after - 0.01 and ws[i:i + len(toks)] == toks: return W[i]["s"]
    raise SystemExit(f"phrase not found: {phrase!r} after {after}")

FIXP = [("core gears", "Code Geass"), ("Korgias", "Code Geass"), ("Lelouch Vibritania", "Lelouch vi Britannia"), ("Monkey the Luffy", "Monkey D. Luffy"),
        ("wants Ellie and still live", "wants Eldians to still live"), ("Aaron", "Eren"), ("Joyboy", "Joy Boy"), ("transponded", "transported"),
        ("Amazon Lily art", "Amazon Lily arc"), ("amazon lily", "Amazon Lily"), ("The haichi", "Hachi"), ("haichi", "Hachi"), ("one piece", "One Piece"),
        ("buggy", "Buggy"), ("the Buggy", "Buggy"), ("who has you to kill", "who asked you to kill"), ("focus their Focus on", "focus on"),
        ("world suppressor", "world oppressor"), ("via zero", "via Zero"), ("Everlasting lands", "everlasting lands"), ("Yeager", "Yeager"),
        ("simple answer", "simple answers"), ("smile max", "smile max"), ("he's the Joy Boy", "he's the Joy Boy"), ("sorry sir", "sorry, sir"),
        ("AOT", "AOT"), ("Making restrictive", "making restrictive"), ("berries", "berries"), ("fucking", ""), ("damn", ""),
        ("In animators, they are not.", "In animators, they are not."), ("Madhara", "Madara"), ("Hatchan", "Hachi"), ("will preach about", "will b*tch about")]

def out_words(name):
    """transcript words of each kept range, retimed onto the output (a word whose timing fell in a removed pause
    snaps to the next kept moment, so no word is lost from the captions)"""
    out = []
    for k, (a, b) in enumerate(OUTS[name][0]):
        for w in words():
            if a - 0.02 <= (w["s"] + w["e"]) / 2 <= b + 0.02:   # by the middle of the word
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
OP, AOT, CG = "ONE PIECE · TOEI ANIMATION", "ATTACK ON TITAN · MAPPA / WIT", "CODE GEASS · SUNRISE"
SRCV = {   # kind -> (path, tag)
    "kindness": (f"{YT}/kindness.webm", OP), "celestial": (f"{YT}/celestial.mp4", OP), "g5": (f"{YT}/luffy_g5b.mp4", OP),
    "wano": (f"{YT}/wano.mp4", OP), "chouclip": (f"{YT}/chouchou.mp4", OP), "userclip": (f"{YT}/user_clip.mov", OP),
    "gandalf": (f"{YT}/gandalf_crop.mp4", "THE HOBBIT (2012) · WARNER BROS."), "pirateking": (f"{YT}/pirateking.mp4", OP),
    "gear5_face": (f"{CH}/gear5_face.jpg", OP), "gear5": (f"{CH}/gear5.png", OP), "zoro_pk": (f"{UP}/zoro_pirate_king.png", OP),
    "amazonlily": (f"{CH}/amazonlily.png", "ONE PIECE · EIICHIRO ODA"), "sabaody": (f"{CH}/sabaody.png", "ONE PIECE · EIICHIRO ODA"),
    "orangetown": (f"{CH}/orangetown.png", "ONE PIECE · EIICHIRO ODA"), "gandalf_art": (f"{CH}/gandalf.png", "GANDALF · TOLKIEN ART"),
    **{f"vol{v}": (f"{CH}/vol{v}.png", f"ONE PIECE VOL. {v} · EIICHIRO ODA") for v in (1, 2, 51, 52, 53, 54, 100, 103)},
    "naruto": (f"{YT}/naruto2.mp4", "NARUTO · STUDIO PIERROT"), "narutokid": (f"{YT}/naruto1.mp4", "NARUTO · STUDIO PIERROT"),
    "levi": (f"{YT}/levi.mp4", AOT), "book": (f"{YT}/aot_book.mp4", AOT), "slave": (f"{YT}/aot_slave.mp4", AOT),
    "rumbling": (f"{YT}/aot_rumbling.mp4", AOT), "emperor": (f"{YT}/geass_emperor.mp4", CG), "requiem": (f"{YT}/geass_requiem.mp4", CG),
    "strawhats": (f"{UP}/strawhats.jpg", OP), "chou_anime": (f"{UP}/chouchou_anime.jpg", OP), "chou_page": (f"{UP}/chouchou_manga_page.jpg", "ONE PIECE · EIICHIRO ODA"),
    "chou_bw": (f"{UP}/chouchou_bw.jpg", "ONE PIECE · EIICHIRO ODA"), "punch_manga": (f"{UP}/luffy_punch_manga.jpg", "ONE PIECE · EIICHIRO ODA"),
    "geass_manga": (f"{UP}/geass_manga.jpg", CG), "geass_art": (f"{UP}/geass_requiem_art.jpg", CG),
    "ed_eren": (f"{YT}/ed_eren.mp4", "ATTACK ON TITAN · FAN EDIT"), "ed_erencry": (f"{YT}/ed_erencry.mp4", "ATTACK ON TITAN · FAN EDIT"),
    "ed_rumble": (f"{YT}/ed_rumble.mp4", "ATTACK ON TITAN · FAN EDIT"), "ed_lelouch": (f"{YT}/ed_lelouch.mp4", "CODE GEASS · FAN EDIT"),
    "ed_requiem": (f"{YT}/ed_requiem.mp4", "CODE GEASS · FAN EDIT"), "ed_naruto": (f"{YT}/ed_naruto.mp4", "NARUTO · FAN EDIT"),
    "ed_op": (f"{YT}/ed_op.mp4", "ONE PIECE · FAN EDIT"), "ed_luffy": (f"{YT}/ed_luffy.mp4", "ONE PIECE · FAN EDIT"),
    "ed_joyboy": (f"{YT}/ed_joyboy.mp4", "ONE PIECE · FAN EDIT"), "ed_g5": (f"{YT}/ed_g5.mp4", "ONE PIECE · FAN EDIT"),
    "kindness2": (f"{YT}/kindness2.mp4", OP), "gandalf2": (f"{YT}/gandalf_raw.mp4", "THE HOBBIT (2012) · WARNER BROS."),
    "eren_pic": (f"{CH}/eren.png", "ATTACK ON TITAN · HAJIME ISAYAMA"), "lelouch_pic": (f"{CH}/lelouch.jpg", CG), "luffy_pic": (f"{CH}/luffy.png", OP),
}
# reels: punchline stickers (phrase, after, text, seconds)
STICK = {
    "p1": [("He never killed one person", 33, "NEVER KILLED ANYONE", 1.8), ("he's a slave to freedom", 266, "SLAVE TO FREEDOM", 1.8),
           ("why kill and cry", 286, "WHY KILL & CRY?", 1.8), ("just be clean", 326, "JUST BE CLEAN", 1.6),
           ("Lelouch becomes the villain", 339, "VILLAIN OF THE WORLD", 1.8), ("They will need a new villain", 363, "NEW VILLAIN IN 100 YEARS?", 1.9),
           ("discrimination", 380, "DISCRIMINATION", 1.6)],
    "p2": [("it's either the ship", 432, "SHIP OR FRIENDS?", 1.8), ("he bows his head", 450, "HE BOWS HIS HEAD", 1.8),
           ("We'll do good with good", 475, "GOOD WITH GOOD", 1.6), ("haunted mansion", 545, "HAUNTED MANSION", 1.6),
           ("smile max", 570, "SMILE MAX", 1.4), ("fight oppression", 572, "FIGHT OPPRESSION", 1.6),
           ("I will protect my town", 612, "I WILL PROTECT MY TOWN", 1.9), ("200 million", 680, "200M BERRIES", 1.6)],
}
HOOK = {"p1": ("FREEDOM IN ANIME", "WHO GETS IT RIGHT?"), "p2": ("ONE PIECE HATERS", "WATCH THIS")}
# cut-out character stickers that pop over the two of us: (phrase, after, character, seconds)
CHARST = {
    "p1": [("Naruto, Naruto is nice", 29, "naruto", 2.4), ("Monkey the Luffy", 165, "luffy", 2.0), ("Eren Yeager first", 169, "eren", 2.4),
           ("Lelouch becomes the villain", 339, "lelouch", 2.4), ("But Luffy wants everyone", 390, "luffy", 2.6)],
    "p2": [("so that is why Luffy is the goat", 479, "luffy", 2.2), ("There is that guy with the dog", 596, "chouchou", 2.4),
           ("the mayor has no power", 608, "boodle", 2.4), ("And you remember The haichi", 632, "hachi", 2.4),
           ("Even Nami", 676, "nami", 2.4), ("Luffy deserves the title", 692, "luffy", 2.4)],
}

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
KEY = ["Luffy", "Naruto", "Eren", "Levi", "Lelouch", "Armin", "freedom", "Joy", "goat", "goated", "Geass", "AOT", "Piece", "Gandalf",
       "Nami", "Hachi", "Buggy", "Hancock", "Wano", "kill", "villain", "haunted", "slave", "evil", "ship", "dragon", "celestial", "Zero",
       "Eldians", "anime", "Grindelwald", "mayor", "dog", "statues", "oppression", "berries", "Japan", "discrimination", "Saruman"]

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
Style: MSub,RTD Inter XB,36,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,0,-1,0,0,100,100,0,0,1,3,1,2,70,70,0,1
Style: Cap2,RTD Inter XB,98,{bone},{bone},&H00000000,&H96000000,0,0,0,0,100,100,0,0,1,8,4,5,40,40,0,1
Style: Cnt,Bebas Neue,66,{ink},{ink},{gold},{gold},0,0,0,0,100,100,2,0,3,14,0,7,0,0,0,1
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
HER_SOLO = "crop=608:1080:100:0,scale=1080:1920:flags=lanczos"
HIM_SOLO = "crop=608:1080:1030:0,scale=1080:1920:flags=lanczos"
def speaker_of_words(name):
    """output words with a speaker label from the voice pitch: H (higher voice, her), M (him), None"""
    W = words()
    if os.path.exists("tmp/word_spk.json"): lab = {id(w): l for w, l in zip(W, json.load(open("tmp/word_spk.json"))["who"])}   # speakers.py
    else: lab = {id(w): (None if p is None else ("H" if p > 185 else "M")) for w, p in zip(W, json.load(open("tmp/word_f0.json")))}
    out = []
    for k, (a, b) in enumerate(OUTS[name][0]):
        for w in W:
            if a - 0.02 <= (w["s"] + w["e"]) / 2 <= b + 0.02:   # by the middle of the word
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

# ---------------- 8b. Reel, pan layout: media on top all the way through, both of them below ----------------
# top half: (phrase, after, kind, args...) -> "card" char burst | "clip" srcv_kind src_in speed | "pic" srcv_kind | "strip" cover cover
TOP_HOOK = {
    "p1": [("clip", "gandalf", 14.0, 1.0), ("clip", "ed_erencry", 40.0, 1.0), ("clip", "levi", 3.0, 1.0), ("clip", "requiem", 189.0, 1.0)],
    "p2": [("clip", "ed_op", 12.0, 1.0), ("clip", "userclip", 29.0, 1.0), ("card", "luffy", "SORRY, SIR")],
}
TOP = {
    "p1": [("Hi, welcome", 2, "clip", "ed_op", 4.5, 1.0), ("We love anime", 12, "clip", "g5", 26.0, 1.0),
           ("who do you believe", 22, "card", "naruto", "THE NICE ONE"), ("Naruto, Naruto is nice", 29, "clip", "naruto", 6.3, 1.0), ("Because he is just nice", 31, "clip", "ed_naruto", 1.3, 1.0),
           ("He never killed", 33, "clip", "narutokid", 0.0, 1.0),
           ("a lot of Japanese animators", 123, "clip", "slave", 53.5, 1.0), ("freedom as a concept is", 138, "strip", "lelouch_pic", "eren_pic"),
           ("then one piece", 152, "clip", "ed_op", 11.0, 1.0), ("Lelouch Vibritania", 160, "card", "lelouch", "THE EMPEROR"),
           ("Monkey the Luffy", 165, "card", "luffy", "THE GOAT"), ("So we'll discuss Eren", 169, "card", "eren", "FREEDOM?"),
           ("Armin showed him a book", 174, "clip", "book", 33.0, 1.0), ("I want to see the outer world", 183, "clip", "slave", 53.5, 1.0),
           ("basically like I can't see", 221, "clip", "ed_rumble", 0.3, 1.0), ("and he's the protagonist", 233, "clip", "ed_eren", 33.5, 1.0),
           ("he's not really free", 266, "clip", "slave", 27.0, 1.0), ("they are all dead", 280, "clip", "slave", 60.0, 1.0),
           ("why kill and cry", 286, "card", "eren", "WHY KILL?"), ("I mean AOT as an anime", 309, "clip", "ed_eren", 0.3, 1.0),
           ("maybe Armin would have", 315, "card", "armin", "ARMIN > EREN"), ("Levi would have done better", 321, "clip", "levi", 3.5, 1.0),
           ("Levi would be like", 325, "card", "levi", "BE CLEAN"), ("Korgias takes", 332, "clip", "emperor", 28.0, 1.0), ("So basically, spoilers", 336, "clip", "ed_lelouch", 0.3, 1.0),
           ("Lelouch becomes the villain", 339, "card", "lelouch", "THE VILLAIN"), ("They kill the world", 350, "clip", "requiem", 186.0, 1.0),
           ("It's like every other religious", 354, "pic", "geass_art"), ("So now the world", 360, "pic", "geass_manga"),
           ("Yeah, we'll always blame", 370.8, "clip", "requiem", 214.0, 1.0),
           ("and three of them", 377, "strip", "eren_pic", "lelouch_pic"), ("It's like humans inherently", 384, "clip", "ed_requiem", 37.5, 1.0),
           ("But Luffy wants everyone", 390, "clip", "g5", 37.5, 1.0), ("And that is why he's", 393, "clip", "ed_joyboy", 0.3, 1.0)],
    "p2": [("But Luffy wants everyone", 392, "clip", "ed_joyboy", 0.3, 1.0), ("Especially if you see", 397, "clip", "kindness", 20.5, 1.0),
           ("so she stitches clothes", 405, "card", "marguerite", "SHE HELPED HIM"),
           ("But when they were made", 411, "clip", "kindness", 7.0, 1.0), ("You remember those two", 415, "clip", "kindness", 27.5, 1.0),
           ("So she asked him", 432, "clip", "kindness", 54.0, 1.0), ("See, Luffy had no reason", 438, "clip", "kindness", 34.0, 1.0),
           ("But then he bows his head", 450, "clip", "kindness", 128.0, 1.0), ("He has decreed", 454.9, "clip", "kindness", 88.0, 1.0),
           ("But he did that because", 468, "card", "hancock", "PIRATE EMPRESS"), ("so that is why Luffy is", 479, "clip", "ed_luffy", 12.0, 1.0),
           ("You remember how Gandalf", 495, "card", "gandalf", "SMALL THINGS"), ("Saruman thinks", 498, "clip", "gandalf", 0.0, 1.0),
           ("it's the same thing with Luffy", 551, "clip", "wano", 72.0, 1.0), ("He simply wants everyone", 556, "clip", "wano", 3.0, 1.0),
           ("complex questions in life", 566, "clip", "g5", 0.3, 1.0), ("fight oppression", 572, "clip", "ed_luffy", 9.5, 1.0),
           ("you remember the third arc", 594, "card", "chouchou", "LOYAL DOG"), ("There is that guy", 596, "pic", "chou_anime"),
           ("buggy and the pirates", 602, "pic", "chou_page"), ("the mayor has no power", 608, "card", "boodle", "THE MAYOR"),
           ("ordinary tasks", 618, "clip", "chouclip", 59.0, 1.0), ("Just people standing up", 627, "pic", "chou_bw"),
           ("And you remember The haichi", 632, "card", "hachi", "THE FISHMAN"), ("Luffy hits a", 638, "clip", "userclip", 28.0, 1.0),
           ("It was big", 647, "pic", "punch_manga"), ("For the same person", 652, "clip", "ed_luffy", 1.3, 1.0), ("But you know who", 650, "clip", "celestial", 3.0, 1.0),
           ("Even Nami", 676, "card", "nami", "GREEDIEST"), ("that is why one piece", 685, "clip", "ed_op", 4.5, 1.0),
           ("and Luffy is the goat", 690, "clip", "ed_joyboy", 8.0, 1.0), ("and as a previous", 704, "clip", "kindness", 138.0, 1.0),
           ("All one piece haters", 709, "clip", "g5", 0.3, 1.0)],
}
PAN_W, PAN_H, PAN_Y = 1214, 1080, 0             # bottom half: a slightly zoomed two-shot ...
PAN_X = {"H": 860, "M": 925, "B": 892}
CLOSE_SHARE = 0.38                              # share of the Reel shown as a full-screen close-up of whoever talks         # ... whose centre drifts toward whoever is talking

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
        if l not in ("H", "M") or a < hook_cut or b - a < (4.0 if l == "H" else 2.5): continue
        e = max([g for g in gaps if a + 2.5 <= g <= min(b, a + 8.0)], default=min(b, a + 8.0))
        hidden = sum(weight[it[0]] for t0, t1, it in tl if a + 0.3 < t0 < e - 0.3)
        cand.append((hidden + (2 if l == "H" else 0), -(e - a), a, e, l))
    close, got, her = [], 0.0, 0.0
    for hidden, neg, a, e, l in sorted(cand):
        if got >= CLOSE_SHARE * total: break
        if l == "H" and her + (e - a) > 0.4 * CLOSE_SHARE * total: continue
        close.append((a, e, l)); got += e - a; her += (e - a) if l == "H" else 0
    close.sort()
    def in_close(t): return next((l for a, e, l in close if a <= t < e), None)
    cl_en = lambda who: "+".join(f"between(t,{a:.3f},{e - 0.001:.3f})" for a, e, l in close if l in who) or "0"
    graph = [f"[0:v]split=3[p][hh][mm];[p]crop={PAN_W}:{PAN_H}:'{xexpr}':{PAN_Y},scale=1080:960:flags=lanczos,setsar=1[bot]",
             "[1:v]setsar=1[top];[top][bot]vstack[v0]",
             f"[hh]{HER_SOLO},setsar=1[hs];[mm]{HIM_SOLO},setsar=1[ms]",
             f"[v0][hs]overlay=0:0:enable='{cl_en('H')}'[v1];[v1][ms]overlay=0:0:enable='{cl_en('M')}'[v2]",
             f"color=c=0x{'%02X%02X%02X' % ACC2}:s=1080x6:r={FPS}[seam];[v2][seam]overlay=0:957:shortest=1:enable='not({cl_en('HM')})'[sl]",
             f"color=c=0x{'%02X%02X%02X' % GOLD}:s=1080x8:r={FPS}[pb];[sl][pb]overlay=x='-1080+1080*t/{total:.3f}':y=0:shortest=1[pg]",
             f"[pg]subtitles='tmp/{name}.ass':fontsdir='fonts'[sub0]"]
    # titles, captions on the seam, stickers low in the top half
    hk = HOOK[name]; hook_end = 2.4; sev = [(0.0, "hit", 0.32)]
    E = [f"Dialogue: 5,{ts(0)},{ts(total)},Bug,,0,0,0,,{{\\pos(40,52)}}ANIME TALK · PART {name[-1]}",
         f"Dialogue: 5,{ts(0)},{ts(total)},Red,,0,0,0,,{{\\pos(1040,58)}}SPOILERS",
         f"Dialogue: 6,{ts(0)},{ts(hook_end)},Hook,,0,0,0,,{{\\an5\\pos(540,880)\\fad(0,120)\\fscx120\\fscy120\\t(0,160,\\fscx100\\fscy100)}}{hk[0]}",
         f"Dialogue: 6,{ts(0.25)},{ts(hook_end)},Hook,,0,0,0,,{{\\an5\\pos(540,1040)\\fad(0,120)\\c{ac(GOLD)}&\\fscx120\\fscy120\\t(0,160,\\fscx100\\fscy100)}}{hk[1]}"]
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
    t0 = out_time(name, at("that is all I will say", 712)) if name == "p2" else out_time(name, at("And that is why", 393), last=True)
    end1, end2 = ("LUFFY IS THE GOAT", "FOLLOW FOR MORE ANIME TALK") if name == "p2" else ("PART 2 →", "WHY LUFFY IS THE GOAT")
    E.append(f"Dialogue: 8,{ts(t0)},{ts(total)},Hook,,0,0,0,,{{\\an5\\pos(540,700)\\fad(100,0)\\c{ac(GOLD)}&\\fscx125\\fscy125\\t(0,160,\\fscx100\\fscy100)}}{end1}")
    E.append(f"Dialogue: 8,{ts(t0)},{ts(total)},Stk,,0,0,0,,{{\\an5\\pos(540,840)\\fad(100,0)}}{end2}")
    sev.append((t0, "hit", 0.28))
    import stickers
    os.makedirs("tmp/stickers", exist_ok=True); sk_inputs, last = [], "sub0"
    for n_, (t, ch, d) in enumerate(sorted(place(name, CHARST[name]))):
        cl = in_close(t + 0.1)
        hgt = 500 if cl else 560
        mov, w_, h_ = stickers.render(ch, d, f"tmp/stickers/{name}_{n_:02d}_{ch}.mov", height=hgt, angle=(-7 if n_ % 2 else 6))
        if cl: x_ = 1080 - w_ - 10 if cl == "H" else 10; y_ = 1530 - h_      # beside the face, above the captions
        else: x_ = 540 - w_ // 2; y_ = 1920 - h_ - 10                        # between the two of us, low in the frame
        k = 3 + len(sk_inputs); sk_inputs.append(mov)
        graph.append(f"[{k}:v]format=rgba,setpts=PTS-STARTPTS+{t:.3f}/TB[sk{n_}];[{last}][sk{n_}]overlay={x_}:{y_}:eof_action=pass[s{n_}]")
        last = f"s{n_}"; sev.append((t, "pop", 0.3))
    graph.append(f"[{last}]null[out]")
    open(f"tmp/{name}.ass", "w", encoding="utf-8").write(ass_head(1080, 1920) + "\n".join(E) + "\n")
    open(f"tmp/graph_{name}.txt", "w").write(";".join(graph)); json.dump(modes, open(f"tmp/modes_{name}.json", "w"))
    json.dump([(a, b, list(it)) for a, b, it in tl], open(f"tmp/top_{name}.json", "w"))
    mix(name, total, sev, bed_db=-27)
    out = f"../Anime_Part{name[-1]}_9x16.mp4"
    ff(["-i", f"tmp/spine_{name}_v.mp4", "-i", f"tmp/top_{name}.mp4", "-i", f"tmp/mix_{name}.wav"] + sum([["-i", m_] for m_ in sk_inputs], []) +
       ["-filter_complex_script", f"tmp/graph_{name}.txt",
        "-map", "[out]", "-map", "2:a", "-t", f"{total:.3f}", "-r", str(FPS), "-c:v", "libx264", "-profile:v", "high", "-preset", "slow", "-crf", "17",
        "-pix_fmt", "yuv420p"] + SDR_TAGS + ["-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", out])
    print(out, f"{total:.1f} s, top items {len(tl)} ({sum(1 for *_, it in tl if it[0] == 'card')} cards), stickers {len(stick)},",
          "pan:", {k: round(sum(b - a for a, b, l in modes if (l if l in 'HM' else 'B') == k), 1) for k in 'HMB'},
          f"close-ups {len(close)} = {got:.1f} s ({got / total:.0%})")
    json.dump(close, open(f"tmp/close_{name}.json", "w"))


# ---------------- 9. Reel v2 (Part 2 re-edit after notes): anime fills the top, tight crop on whoever talks,
# big 3-5 word captions, a visual change every 2-3 s, 1/5 counter, comment trigger, sped-up intro ----------------
TWO2 = "crop=1214:1080:285:0,scale=1080:960:flags=lanczos"            # both of them
TIGHT = {"H": "crop=860:764:0:150,scale=1080:960:flags=lanczos",         # her, tight
         "M": "crop=860:764:930:150,scale=1080:960:flags=lanczos"}       # him, tight
PRECROP = {"userclip": "crop=770:440:50:14,", "gandalf2": "crop=1920:800:0:140,"}                          # the phone recording: cut off the screen edge
FALLBACK = {"kindness": ["amazonlily", "vol53", "vol54", "vol52"], "gandalf": ["gandalf_art"], "wano": ["vol100"], "g5": ["gear5"],
            "ed_luffy": ["sabaody", "vol100"], "ed_joyboy": ["vol103", "gear5"], "celestial": ["vol51", "sabaody"], "chouclip": ["orangetown"],
            "ed_op": ["strawhats"], "pirateking": ["vol100"]}
_fb = {}
INTRO_FAST = {"p2": ((2.00, 7.70), 1.2)}                              # (source range, speed) played slightly fast
V2_HOOK = {"p2": ("ONE PIECE HATERS", "WATCH THIS")}
SECTIONS = {"p2": [("Especially if you see", 397, "1/5 · AMAZON LILY"), ("You remember how Gandalf", 495, "2/5 · SMALL THINGS"),
                   ("it's the same thing with Luffy", 551, "3/5 · WANO"), ("you remember the third arc", 594, "4/5 · ORANGE TOWN"),
                   ("And you remember The haichi", 632, "5/5 · HACHI"), ("that is why one piece", 685, None)]}
PUNCH = {"p2": [("hater", 704.5), ("needs the ship", 445), ("thank you for rescuing", 452), ("keeps evil at bay", 505),
                ("haunted mansion", 545), ("eat as much", 557), ("I will protect my town", 612), ("dragon", 642.5),
                ("200 million", 680), ("Luffy is the goat", 690)]}
END_Q = {"p2": ("that is all I will say", 712, "STILL A HATER?", "COMMENT YES / NO")}
TOP2_HOOK = {"p2": [("pic", "gear5_face"), ("clip", "userclip", 33.3, 1.0), ("card", "luffy", "SORRY, SIR")]}
# the celestial dragon scene (second upload): Hachi shot, Hachi crying, the dragon sneers, Luffy's look, the walk up the aisle
CELESTIAL = [(20.0, 1.7), (88.0, 1.5), (108.0, 1.3), (112.0, 1.0), (134.0, 1.3), (148.0, 1.0)]
TOP2 = {"p2": [
    ("Hi, welcome", 2, "clip", "ed_op", 0.0, 1.0),
    ("But Luffy wants everyone", 392, "clip", "ed_joyboy", 100.5, 1.0), ("And that is why he's the", 394, "clip", "ed_op", 13.0, 1.0),
    ("Especially if you see", 397, "clip", "kindness2", 50.0, 1.0), ("where only women live", 403, "clip", "kindness2", 12.0, 1.0),
    ("So he goes and he finds", 404.7, "card", "marguerite", "SHE HELPED HIM"), ("He doesn't really know her", 408.9, "clip", "kindness2", 18.3, 1.0),
    ("But when they were made", 411, "clip", "kindness2", 23.5, 1.0), ("You remember those two", 415, "card", "hancock", "STATUES!"),
    ("So she asked him", 432, "clip", "kindness2", 62.0, 1.0), ("See, Luffy had no reason", 438, "card", "luffy", "THE SHIP?"),
    ("And he wanted to become", 440, "clip", "pirateking", 54.0, 1.0), ("king of the pirates", 441, "pic", "zoro_pk"),
    ("needs the ship", 445, "clip", "kindness2", 84.0, 1.0),
    ("But then he bows his head", 450, "clip", "kindness2", 94.0, 1.0), ("He has decreed", 454.9, "clip", "kindness2", 124.0, 1.0),
    ("people whom he met", 459.7, "clip", "kindness2", 139.8, 1.0),
    ("But he did that because", 468, "clip", "ed_op", 9.0, 1.0), ("I will not do good", 474, "card", "luffy", "NO EVIL"),
    ("so that is why Luffy is", 479, "clip", "ed_g5", 0.0, 1.0),
    ("You remember how Gandalf", 495, "card", "gandalf", "SMALL THINGS"), ("Saruman thinks", 498, "clip", "gandalf2", 11.0, 1.0),
    ("It's the ordinary work", 503, "clip", "gandalf2", 19.5, 1.0), ("That's like, you know", 518, "clip", "gandalf2", 2.0, 1.0),
    ("In the same way", 523.9, "clip", "gandalf2", 29.0, 1.0), ("Oh, you mean ordinary", 541.3, "clip", "gandalf2", 43.0, 1.0),
    ("it's the same thing with Luffy", 551, "clip", "pirateking", 60.0, 1.0), ("what does he say in Wano", 555, "clip", "pirateking", 128.0, 1.0),
    ("He simply wants everyone", 556.9, "clip", "pirateking", 131.6, 1.0),
    ("complex questions in life", 566, "clip", "ed_g5", 19.6, 1.0),
    ("smile max", 569, "clip", "ed_g5", 20.8, 1.0), ("fight oppression", 572, "clip", "ed_g5", 23.4, 1.0),
    ("you remember the third arc", 594, "card", "chouchou", "LOYAL DOG"), ("There is that guy", 596, "clip", "chouclip", 46.0, 1.0),
    ("buggy and the pirates", 602, "clip", "chouclip", 60.0, 1.0), ("the mayor has no power", 608, "card", "boodle", "THE MAYOR"),
    ("I will protect my town", 612, "clip", "chouclip", 34.0, 1.0), ("ordinary tasks", 618, "clip", "chouclip", 66.0, 1.0),
    ("No seeing the future", 623, "clip", "chouclip", 84.0, 1.0), ("Just people standing up", 627, "clip", "chouclip", 72.0, 1.0),
    ("And you remember The haichi", 632, "seq", "celestial", CELESTIAL),
    ("Luffy hits a", 639.4, "clip", "celestial", 155.4, 1.0), ("He punches him back", 643.8, "pic", "punch_manga"),
    ("It was big", 647, "clip", "celestial", 160.6, 1.0),
    ("But you know who", 650, "card", "hachi", "THE FISHMAN"), ("For the same person", 652, "clip", "celestial", 80.0, 1.0),
    ("Even Nami", 676, "card", "nami", "GREEDIEST"), ("I will pay my", 679, "clip", "celestial", 86.0, 1.0),
    ("that is why one piece", 685, "clip", "ed_op", 4.5, 1.0), ("and Luffy is the goat", 690, "clip", "ed_g5", 17.0, 1.0),
    ("Luffy deserves the title", 692, "clip", "ed_joyboy", 262.5, 1.0), ("All one piece haters", 709, "pic", "gear5_face")]}

def _tagged(bg, label):
    tg = tag_img(label, 22); bg.paste(tg, (24, 960 - tg.size[1] - 22), tg); return bg

def still_png(kind, out):
    """a picture filling the top: blurred, darkened copy behind, the whole picture on top, small source tag"""
    path, label = SRCV[kind]; im = Image.open(path).convert("RGB")
    s = max(1080 / im.width, 960 / im.height); bg = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    bg = bg.crop(((bg.width - 1080) // 2, (bg.height - 960) // 2, (bg.width - 1080) // 2 + 1080, (bg.height - 960) // 2 + 960))
    bg = bg.filter(ImageFilter.GaussianBlur(26)).point(lambda v: int(v * 0.45))
    s = min(1060 / im.width, 930 / im.height); fg = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    bg.paste(fg, ((1080 - fg.width) // 2, (960 - fg.height) // 2)); _tagged(bg, label).save(out)

def top2_segment(name, j, item, dur, out):
    import cards
    n = round(dur * FPS); typ = item[0]; enc = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p"]
    if typ == "card": return cards.render(item[1], item[2], n, out)
    if typ in ("clip", "seq") and not os.path.exists(SRCV[item[1]][0]):          # clip not downloaded: a picture instead
        alts = FALLBACK[item[1]]; k = _fb.get(item[1], 0); _fb[item[1]] = k + 1; typ, item = "pic", ("pic", alts[k % len(alts)])
    if typ == "pic":
        png = f"tmp/panels/{name}_v2_{j:02d}.png"; still_png(item[1], png)
        ff(["-loop", "1", "-framerate", str(FPS), "-i", png, "-vf",        # slow push-in so a picture is never frozen
            f"scale=w='trunc(1080*(1+0.07*t/{dur:.3f})/2)*2':h=-2:eval=frame,crop=1080:960,setsar=1", "-frames:v", str(n)] + enc + [out]); return out
    path, label = SRCV[item[1]]
    pieces = [(item[2], dur * item[3], item[3])] if typ == "clip" else None
    if typ == "seq":
        tot = sum(d for _, d in item[2]); pieces = [(a, d * dur / tot, 1.0) for a, d in item[2]]
    tg = f"tmp/panels/tag_v2_{j:02d}.png"; tag_img(label, 22).save(tg)
    parts = []
    for q, (a, d, sp) in enumerate(pieces):
        m = round(d * FPS) if q < len(pieces) - 1 else n - sum(round(x[1] * FPS) for x in pieces[:-1])
        o = f"tmp/panels/{name}_v2_{j:02d}_{q}.mp4"; parts.append(o)
        ff(["-ss", f"{a:.3f}", "-t", f"{m / FPS * sp + 0.4:.3f}", "-i", path, "-i", tg, "-filter_complex",
            f"[0:v]{PRECROP.get(item[1], '')}setpts=(PTS-STARTPTS)/{sp},fps={FPS},scale=1080:960:force_original_aspect_ratio=increase:flags=lanczos,"
            f"crop=1080:960,setsar=1,tpad=stop_mode=clone:stop_duration=20[c];[c][1:v]overlay=24:960-h-22[o]",
            "-map", "[o]", "-an", "-frames:v", str(m)] + enc + [o])
    if len(parts) == 1: os.replace(parts[0], out); return out
    open(f"tmp/panels/{name}_v2_{j:02d}.txt", "w").write("".join(f"file '{os.path.basename(x)}'\n" for x in parts))
    ff(["-f", "concat", "-safe", "0", "-i", f"tmp/panels/{name}_v2_{j:02d}.txt"] + enc + [out]); return out

def out_at(name, phrase, after, last=True):
    t = at(phrase, after)
    if not any(a - 0.05 <= t <= b for a, b, _ in cuts(name)): return None
    return snap(out_time(name, t, last=last))

def stage_reel_v2(name):
    total = length(name); os.makedirs("tmp/panels", exist_ok=True); os.makedirs("tmp/top", exist_ok=True); _fb.clear()
    K = json.load(open(f"tmp/cutsk_{name}.json")); C = cuts(name); nh = HOOKN.get(name, 0)
    hook_cut = max([c[2] + c[1] - c[0] for c, k in zip(C, K) if min(k) < nh], default=0.0)
    # ---- top half: an item on every hook line, then the table; each until the next
    items = []
    for r, it in enumerate(TOP2_HOOK[name]):
        st = min(c[2] for c, k in zip(C, K) if r in k); items.append((0.0 if r == 0 else snap(st), it))
    for sp in TOP2[name]:
        t = out_at(name, sp[0], sp[1])
        if t is None: print("skipped (cut):", sp[0]); continue
        items.append((max(hook_cut, snap(t - 0.1)), sp[2:]))
    items.sort(key=lambda x: x[0]); tl = []
    for i, (t, it) in enumerate(items):
        e = items[i + 1][0] if i + 1 < len(items) else total
        if e - t >= 0.5: tl.append((t, e, it))
    segs = [top2_segment(name, j, it, round(b * FPS) / FPS - round(a * FPS) / FPS, f"tmp/top/{name}_v2_{j:02d}.mp4") for j, (a, b, it) in enumerate(tl)]
    open(f"tmp/top/{name}_v2_list.txt", "w").write("".join(f"file '{os.path.basename(p_)}'\n" for p_ in segs))
    ff(["-f", "concat", "-safe", "0", "-i", f"tmp/top/{name}_v2_list.txt", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14",
        "-pix_fmt", "yuv420p", "-r", str(FPS), f"tmp/top2_{name}.mp4"])
    # ---- bottom half: hard cuts between a tight crop of whoever talks and the two of them; reaction cuts in long stretches
    modes = reel_modes(name, total, [], [], 0, split_solo=False)
    t_end = out_at(name, *END_Q[name][:2])
    bot = []
    for a, b, l in modes:
        l = l if l in "HM" else "B"
        if a < 2.4: a2 = min(b, 2.4); bot.append((a, a2, "B")); a = a2          # opening: both of them, like the ending
        if a >= b: continue
        if l in "HM" and b - a > 5.0:                                           # a quick look at the one listening
            x = a + 2.6
            while x + 0.8 < b - 1.8:
                bot += [(a, x, l), (x, x + 0.8, "M" if l == "H" else "H")]; a = x + 0.8; x = a + 4.2
        bot.append((a, b, l))
    bot = [(a, min(b, t_end) if a < t_end else b, l if a < t_end else "B") for a, b, l in bot]   # ending: both, for the loop
    # full-screen close-ups (~30 %), mostly him, never in the hook or the ending
    Wd = speaker_of_words(name); gaps = [snap((u["e"] + v["s"]) / 2) for u, v in zip(Wd, Wd[1:]) if v["s"] - u["e"] >= 0.12]
    weight = {"card": 3, "clip": 5, "pic": 1, "seq": 9}; cand = []
    for a, b, l in modes:
        if l not in ("H", "M") or a < hook_cut or a > t_end - 3 or b - a < (4.0 if l == "H" else 2.5): continue
        e = min(max([g for g in gaps if a + 2.5 <= g <= min(b, a + 7.0)], default=min(b, a + 7.0)), t_end)
        hidden = sum(weight[it[0]] for t0, t1, it in tl if a + 0.3 < t0 < e - 0.3 or (it[0] == "seq" and t0 < e and t1 > a))
        cand.append((hidden + (2 if l == "H" else 0), -(e - a), a, e, l))
    close, got, her = [], 0.0, 0.0
    for hidden, neg, a, e, l in sorted(cand):
        if got >= 0.30 * total: break
        if l == "H" and her + (e - a) > 0.35 * 0.30 * total: continue
        close.append((a, e, l)); got += e - a; her += (e - a) if l == "H" else 0
    close.sort()
    def in_close(t): return next((l for a, e, l in close if a <= t < e), None)
    en = lambda iv: "+".join(f"between(t,{a:.3f},{b - 0.001:.3f})" for a, b in iv) or "0"
    # punch-in zooms on punchlines (bottom half and close-ups)
    stick = [s_ for s_ in sorted(place(name, STICK[name])) if s_[0] >= hook_cut]
    pts = sorted(set([t for t, *_ in stick] + [x for x in (out_at(name, ph, af) for ph, af in PUNCH[name]) if x is not None]))
    Z = "(1+0.13*(" + en([(p_, p_ + 0.75) for p_ in pts]) + "))"
    zoom = lambda W, H: f"scale=w='trunc({W}*{Z}/2)*2':h='trunc({H}*{Z}/2)*2':eval=frame:flags=bicubic,crop={W}:{H}"
    graph = [f"[0:v]split=5[p][th][tm][hh][mm]", f"[p]{TWO2}[two]", f"[th]{TIGHT['H']}[tH]", f"[tm]{TIGHT['M']}[tM]",
             f"[two][tH]overlay=0:0:enable='{en([(a, b) for a, b, l in bot if l == 'H'])}'[b1]",
             f"[b1][tM]overlay=0:0:enable='{en([(a, b) for a, b, l in bot if l == 'M'])}'[b2]",
             f"[b2]{zoom(1080, 960)},setsar=1[bot]", "[1:v]setsar=1[top];[top][bot]vstack[v0]",
             f"[hh]{HER_SOLO},{zoom(1080, 1920)},setsar=1[hs];[mm]{HIM_SOLO},{zoom(1080, 1920)},setsar=1[ms]",
             f"[v0][hs]overlay=0:0:enable='{en([(a, e) for a, e, l in close if l == 'H'])}'[v1]",
             f"[v1][ms]overlay=0:0:enable='{en([(a, e) for a, e, l in close if l == 'M'])}'[v2]",
             f"color=c=0x{'%02X%02X%02X' % ACC2}:s=1080x6:r={FPS}[seam];[v2][seam]overlay=0:957:shortest=1:enable='not({en([(a, e) for a, e, l in close])})'[sl]",
             f"[sl]subtitles='tmp/{name}_v2.ass':fontsdir='fonts'[sub0]"]
    # ---- text: hook title on screen from the first frame, big captions, counter, stickers, comment trigger
    hk = V2_HOOK[name]; hook_end = snap(min(c[2] + c[1] - c[0] for c, k in zip(C, K) if 0 in k))
    E = [f"Dialogue: 6,{ts(0)},{ts(hook_end)},Hook,,0,0,0,,{{\\an5\\pos(540,780)}}{hk[0]}",
         f"Dialogue: 6,{ts(0.35)},{ts(hook_end)},Hook,,0,0,0,,{{\\an5\\pos(540,920)\\c{ac(GOLD)}&\\fscx175\\fscy175\\t(0,110,\\fscx100\\fscy100)}}{hk[1]}"]
    sev = [(0.0, "hit", 0.25), (0.35, "hit", 0.34)]
    if hook_cut:
        E.append(f"Dialogue: 7,{ts(hook_cut - 1.6)},{ts(hook_cut)},Stk,,0,0,0,,{{\\an5\\pos(540,820)\\fscx140\\fscy140\\t(0,140,\\fscx100\\fscy100)}}SPOILERS AHEAD")
        sev.append((hook_cut - 1.6, "pop", 0.25))
    Wd2 = out_words(name); CH_ = []
    cur = []
    for w in Wd2:   # 3-5 words, <= 18 characters, break on sentence ends and pauses
        if cur and (len(cur) >= 5 or len(" ".join(x["w"] for x in cur + [w])) > 18 or w["s"] - cur[-1]["e"] > 0.4 or
                    cur[-1]["s"] < hook_cut - 0.02 <= w["s"] or
                    (cur[-1]["w"][-1:] in ".?!," and len(cur) >= 2)): CH_.append(cur); cur = []
        cur.append(w)
    if cur: CH_.append(cur)
    caps = []
    for ch in CH_:
        a, b = ch[0]["s"], ch[-1]["e"]
        if b <= hook_end: continue
        txt = fix_text(" ".join(w["w"] for w in ch)).replace("{", "(").replace("}", ")")
        if not txt.strip(): continue
        k = keyword(txt); ws = txt.split()
        if k is not None: ws[k] = "{\\c" + ac(GOLD) + "&}" + ws[k] + "{\\c" + ac(BONE) + "&}"
        caps.append([max(a, hook_end), b + 0.1, " ".join(ws)])
    for i in range(len(caps) - 1): caps[i][1] = min(caps[i][1], caps[i + 1][0])
    for a, b, t in caps:
        if b - a > 0.08: E.append(f"Dialogue: 2,{ts(a)},{ts(b)},Cap2,,0,0,0,,{{\\an5\\pos(540,{1580 if in_close(a + 0.05) else 962})\\fad(40,30)}}{t}")
    secs = [(out_at(name, ph, af), txt) for ph, af, txt in SECTIONS[name]]
    for (a, txt), (b, _) in zip(secs, secs[1:]):
        if txt and a is not None and b is not None:
            E.append(f"Dialogue: 8,{ts(a)},{ts(b)},Cnt,,0,0,0,,{{\\an7\\pos(30,34)\\fscx130\\fscy130\\t(0,140,\\fscx100\\fscy100)}}{txt}")
            sev.append((a, "pop", 0.22))
    for t, txt, d in stick:
        if t >= t_end: continue
        E.append(f"Dialogue: 7,{ts(t)},{ts(t + d)},Stk,,0,0,0,,{{\\an5\\pos(540,{430 if in_close(t) else 790})\\fscx140\\fscy140\\t(0,120,\\fscx100\\fscy100)}}{txt}")
        sev.append((t, "pop", 0.22))
    for a, b, it in tl[1:]:
        if not in_close(a): sev.append((max(0, a - 0.1), "whoosh", 0.12 if it[0] != "card" else 0.18))
    for a, e, l in close: sev += [(max(0, a - 0.08), "whoosh", 0.1)]
    q1, q2 = END_Q[name][2:]
    E.append(f"Dialogue: 9,{ts(t_end)},{ts(total)},Hook,,0,0,0,,{{\\an5\\pos(540,520)\\c{ac(GOLD)}&\\fscx190\\fscy190\\t(0,150,\\fscx120\\fscy120)}}{q1}")
    E.append(f"Dialogue: 9,{ts(t_end + 0.3)},{ts(total)},Stk,,0,0,0,,{{\\an5\\pos(540,700)\\fscx150\\fscy150\\t(0,120,\\fscx120\\fscy120)}}{q2}")
    sev += [(t_end, "hit", 0.32), (t_end + 0.3, "pop", 0.3)]
    # ---- cut-out character stickers
    import stickers
    os.makedirs("tmp/stickers", exist_ok=True); sk_inputs, last = [], "sub0"
    for n_, (t, ch, d) in enumerate(sorted(place(name, CHARST[name]))):
        cl = in_close(t + 0.1); hgt = 520 if cl else 560
        mov, w_, h_ = stickers.render(ch, d, f"tmp/stickers/{name}_{n_:02d}_{ch}.mov", height=hgt, angle=(-7 if n_ % 2 else 6))
        if cl: x_ = 1080 - w_ - 10 if cl == "H" else 10; y_ = 1520 - h_
        else: x_ = 1080 - w_ - 10 if n_ % 2 else 10; y_ = 1920 - h_ - 10
        k = 3 + len(sk_inputs); sk_inputs.append(mov)
        graph.append(f"[{k}:v]format=rgba,setpts=PTS-STARTPTS+{t:.3f}/TB[sk{n_}];[{last}][sk{n_}]overlay={x_}:{y_}:eof_action=pass[s{n_}]")
        last = f"s{n_}"; sev.append((t, "pop", 0.3))
    # ---- intro slightly fast (picture, voice, captions and all: lip sync holds)
    (ia, ib), spd = INTRO_FAST[name]
    t1 = next(o for a, b, o in C if abs(a - ia) < 0.3 or (a >= ia - 0.05 and b <= ib + 0.05))
    t2 = max(o + b - a for a, b, o in C if a >= ia - 0.05 and b <= ib + 0.05)
    t1, t2 = snap(t1), snap(t2)
    graph.append(f"[{last}]split=3[x0][x1][x2];[x0]trim=0:{t1:.4f},setpts=PTS-STARTPTS[y0];[x1]trim={t1:.4f}:{t2:.4f},setpts=(PTS-STARTPTS)/{spd}[y1];"
                 f"[x2]trim=start={t2:.4f},setpts=PTS-STARTPTS[y2];[y0][y1][y2]concat=n=3:v=1:a=0,fps={FPS}[out]")
    graph.append(f"[2:a]asplit=3[a0][a1][a2];[a0]atrim=0:{t1:.4f},asetpts=PTS-STARTPTS[z0];[a1]atrim={t1:.4f}:{t2:.4f},asetpts=PTS-STARTPTS,atempo={spd}[z1];"
                 f"[a2]atrim=start={t2:.4f},asetpts=PTS-STARTPTS[z2];[z0][z1][z2]concat=n=3:v=0:a=1[aout]")
    final = total - (t2 - t1) * (1 - 1 / spd)
    open(f"tmp/{name}_v2.ass", "w", encoding="utf-8").write(ass_head(1080, 1920) + "\n".join(E) + "\n")
    open(f"tmp/graph2_{name}.txt", "w").write(";".join(graph))
    json.dump({"close": close, "bot": bot, "top": [(a, b, list(it)) for a, b, it in tl], "intro": [t1, t2, spd]}, open(f"tmp/v2_{name}.json", "w"))
    mix(name, total, sev, bed_db=-27)
    out = f"../Anime_Part{name[-1]}_9x16.mp4"
    ff(["-i", f"tmp/spine_{name}_v.mp4", "-i", f"tmp/top2_{name}.mp4", "-i", f"tmp/mix_{name}.wav"] + sum([["-i", m_] for m_ in sk_inputs], []) +
       ["-filter_complex_script", f"tmp/graph2_{name}.txt", "-map", "[out]", "-map", "[aout]", "-t", f"{final:.3f}", "-r", str(FPS),
        "-c:v", "libx264", "-profile:v", "high", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p"] + SDR_TAGS +
       ["-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", out])
    print(out, f"{final:.1f} s (cut {total:.1f} s, intro {t1:.1f}-{t2:.1f} at {spd}x), top items {len(tl)}, close-ups {len(close)} = {got:.1f} s ({got / total:.0%}),",
          "bottom:", {k: round(sum(b - a for a, b, l in bot if l == k), 1) for k in "HMB"})

# ---------------- 10. Reel v3: the first Part 2 look (clips whole on the grid, its captions and header),
# with the v2 opening picture, a smooth eased zoom onto whoever talks, and the long celestial dragon scene ----------------
BOX = {"H": (0, 150, 860), "M": (930, 150, 860), "B": (285, 0, 1214)}   # (x, y, width) of the bottom crop in the source, 9:8

def top3_segment(name, j, item, dur, out):
    if j == 0: return top2_segment(name, j, item, dur, out)            # the opening picture fills the top
    if item[0] != "seq": return top_segment(name, j, item, dur, out)
    tot = sum(d for _, d in item[2]); parts = []; n = round(dur * FPS); used = 0
    for q, (a, d) in enumerate(item[2]):
        m = round(d * dur / tot * FPS) if q < len(item[2]) - 1 else n - used; used += m
        o = f"tmp/panels/{name}_v3_{j:02d}_{q}.mp4"; render_panel(o, item[1], a, m / FPS, 1.0, 1080, 960, 430, 1080, 800); parts.append(o)
    open(f"tmp/panels/{name}_v3_{j:02d}.txt", "w").write("".join(f"file '{os.path.basename(x)}'\n" for x in parts))
    ff(["-f", "concat", "-safe", "0", "-i", f"tmp/panels/{name}_v3_{j:02d}.txt", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14",
        "-pix_fmt", "yuv420p", out]); return out

GSUBS = {11.0: [(0.0, 0.55, "Saruman believes it is only great power\\Nthat can hold evil in check."), (0.55, 1.0, "But that is not what I have found.")],
         19.5: [(0.0, 0.6, "I found it is the small things,\\Neveryday deeds of ordinary folk,"), (0.6, 1.0, "that keep the darkness at bay.")],
         2.0: [(0.15, 1.0, "Mithrandir... why the Halfling?")],
         29.0: [(0.1, 1.0, "Simple acts of kindness and love.")],
         43.0: [(0.0, 0.5, "Why Bilbo Baggins?"), (0.5, 1.0, "Perhaps it is because I am afraid,\\Nand he gives me courage.")]}

def stage_reel_v3(name):
    total = length(name); os.makedirs("tmp/panels", exist_ok=True); os.makedirs("tmp/top", exist_ok=True)
    K = json.load(open(f"tmp/cutsk_{name}.json")); C = cuts(name); nh = HOOKN.get(name, 0)
    hook_cut = max([c[2] + c[1] - c[0] for c, k in zip(C, K) if min(k) < nh], default=0.0)
    items = []
    for r, it in enumerate(TOP2_HOOK[name]):
        st = min(c[2] for c, k in zip(C, K) if r in k); items.append((0.0 if r == 0 else snap(st), it))
    for sp in TOP2[name]:
        t = out_at(name, sp[0], sp[1])
        if t is None: print("skipped (cut):", sp[0]); continue
        items.append((max(hook_cut, snap(t - 0.1)), sp[2:]))
    items.sort(key=lambda x: x[0]); tl = []
    for i, (t, it) in enumerate(items):
        e = items[i + 1][0] if i + 1 < len(items) else total
        if e - t >= 0.5: tl.append((t, e, it))
    segs = [top3_segment(name, j, it, round(b * FPS) / FPS - round(a * FPS) / FPS, f"tmp/top/{name}_v3_{j:02d}.mp4") for j, (a, b, it) in enumerate(tl)]
    open(f"tmp/top/{name}_v3_list.txt", "w").write("".join(f"file '{os.path.basename(p_)}'\n" for p_ in segs))
    ff(["-f", "concat", "-safe", "0", "-i", f"tmp/top/{name}_v3_list.txt", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14",
        "-pix_fmt", "yuv420p", "-r", str(FPS), f"tmp/top3_{name}.mp4"])
    # bottom half: one crop that glides (0.55 s, eased) to a tight frame on whoever talks, or out to both of them
    modes = reel_modes(name, total, [], [], 0, split_solo=False)
    seg = []
    for a, b, l in modes:
        l = l if l in "HM" else "B"
        if a < 2.4: l = "B"
        if seg and (seg[-1][2] == l or b - a < 1.2): seg[-1] = (seg[-1][0], b, seg[-1][2]); continue
        seg.append((a, b, l))
    def glide(k):
        terms, prev = [], BOX[seg[0][2]][k]
        for a, b, l in seg:
            x = BOX[l][k]; pp = f"min(1,(t-{a:.3f})/0.55)"; ease = f"({pp})*({pp})*(3-2*({pp}))"
            terms.append(f"gte(t,{a:.3f})*lt(t,{b:.3f})*({prev}+({x - prev})*{ease})"); prev = x
        return "(" + "+".join(terms) + f"+gte(t,{seg[-1][1]:.3f})*{prev})"
    Wx, Xx, Yx = glide(2), glide(0), glide(1)
    bottom = (f"scale=w='trunc(1920*1080/{Wx}/2)*2':h='trunc(1080*1080/{Wx}/2)*2':eval=frame:flags=bicubic,"
              f"crop=1080:960:'min(iw-1080,{Xx}*1080/{Wx})':'min(ih-960,{Yx}*1080/{Wx})'")
    Wd = speaker_of_words(name); gaps = [snap((u["e"] + v["s"]) / 2) for u, v in zip(Wd, Wd[1:]) if v["s"] - u["e"] >= 0.12]
    weight = {"card": 3, "clip": 4, "pic": 1, "strip": 1, "seq": 9}; cand = []
    t_end = out_at(name, "that is all I will say", 712)
    for a, b, l in modes:
        if l not in ("H", "M") or a < hook_cut or a > t_end - 3 or b - a < (4.0 if l == "H" else 2.5): continue
        e = max([g for g in gaps if a + 2.5 <= g <= min(b, a + 8.0)], default=min(b, a + 8.0))
        if any(it[:2] == ("clip", "gandalf2") and t0 < e and t1 > a for t0, t1, it in tl): continue   # always show Gandalf
        hidden = sum(weight[it[0]] for t0, t1, it in tl if a + 0.3 < t0 < e - 0.3 or (it[0] == "seq" and t0 < e and t1 > a))
        cand.append((hidden + (2 if l == "H" else 0), -(e - a), a, e, l))
    close, got, her = [], 0.0, 0.0
    for hidden, neg, a, e, l in sorted(cand):
        if got >= CLOSE_SHARE * total: break
        if l == "H" and her + (e - a) > 0.4 * CLOSE_SHARE * total: continue
        close.append((a, e, l)); got += e - a; her += (e - a) if l == "H" else 0
    close.sort()
    def in_close(t): return next((l for a, e, l in close if a <= t < e), None)
    cl_en = lambda who: "+".join(f"between(t,{a:.3f},{e - 0.001:.3f})" for a, e, l in close if l in who) or "0"
    graph = [f"[0:v]split=3[p][hh][mm];[p]{bottom},setsar=1[bot]", "[1:v]setsar=1[top];[top][bot]vstack[v0]",
             f"[hh]{HER_SOLO},setsar=1[hs];[mm]{HIM_SOLO},setsar=1[ms]",
             f"[v0][hs]overlay=0:0:enable='{cl_en('H')}'[v1];[v1][ms]overlay=0:0:enable='{cl_en('M')}'[v2]",
             f"color=c=0x{'%02X%02X%02X' % ACC2}:s=1080x6:r={FPS}[seam];[v2][seam]overlay=0:957:shortest=1:enable='not({cl_en('HM')})'[sl]",
             f"color=c=0x{'%02X%02X%02X' % GOLD}:s=1080x8:r={FPS}[pb];[sl][pb]overlay=x='-1080+1080*t/{total:.3f}':y=0:shortest=1[pg]",
             f"[pg]subtitles='tmp/{name}_v3.ass':fontsdir='fonts'[sub0]"]
    # opening title on screen from frame 0 (v2), then the first version's header, captions, stickers and end card
    hk = V2_HOOK[name]; hook_end = snap(min(c[2] + c[1] - c[0] for c, k in zip(C, K) if 0 in k))
    E = [f"Dialogue: 5,{ts(hook_cut)},{ts(total)},Bug,,0,0,0,,{{\\pos(40,52)}}ANIME TALK · PART {name[-1]}",
         f"Dialogue: 5,{ts(hook_cut)},{ts(total)},Red,,0,0,0,,{{\\pos(1040,58)}}SPOILERS",
         f"Dialogue: 6,{ts(0)},{ts(hook_end)},Hook,,0,0,0,,{{\\an5\\pos(540,780)}}{hk[0]}",
         f"Dialogue: 6,{ts(0.35)},{ts(hook_end)},Hook,,0,0,0,,{{\\an5\\pos(540,920)\\c{ac(GOLD)}&\\fscx175\\fscy175\\t(0,110,\\fscx100\\fscy100)}}{hk[1]}"]
    sev = [(0.0, "hit", 0.25), (0.35, "hit", 0.34)]
    for a, b, it in tl:
        if it[0] == "clip" and it[1] == "gandalf2":
            for f0, f1, line in GSUBS.get(it[2], []):
                u, v = a + f0 * (b - a), a + f1 * (b - a)
                if not in_close(u + 0.1) and v - u > 0.5:
                    E.append(f"Dialogue: 4,{ts(u)},{ts(v)},MSub,,0,0,0,,{{\\an2\\pos(540,728)\\fad(80,80)}}{line}")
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
    E.append(f"Dialogue: 8,{ts(t_end)},{ts(total)},Hook,,0,0,0,,{{\\an5\\pos(540,700)\\fad(100,0)\\c{ac(GOLD)}&\\fscx125\\fscy125\\t(0,160,\\fscx100\\fscy100)}}LUFFY IS THE GOAT")
    E.append(f"Dialogue: 8,{ts(t_end)},{ts(total)},Stk,,0,0,0,,{{\\an5\\pos(540,840)\\fad(100,0)}}FOLLOW FOR MORE ANIME TALK")
    sev.append((t_end, "hit", 0.28))
    import stickers
    os.makedirs("tmp/stickers", exist_ok=True); sk_inputs, last = [], "sub0"
    for n_, (t, ch, d) in enumerate(sorted(place(name, CHARST[name]))):
        cl = in_close(t + 0.1); hgt = 500 if cl else 560
        mov, w_, h_ = stickers.render(ch, d, f"tmp/stickers/{name}_{n_:02d}_{ch}.mov", height=hgt, angle=(-7 if n_ % 2 else 6))
        if cl: x_ = 1080 - w_ - 10 if cl == "H" else 10; y_ = 1530 - h_
        else: x_ = 540 - w_ // 2; y_ = 1920 - h_ - 10
        k = 3 + len(sk_inputs); sk_inputs.append(mov)
        graph.append(f"[{k}:v]format=rgba,setpts=PTS-STARTPTS+{t:.3f}/TB[sk{n_}];[{last}][sk{n_}]overlay={x_}:{y_}:eof_action=pass[s{n_}]")
        last = f"s{n_}"; sev.append((t, "pop", 0.3))
    (ia, ib), spd = INTRO_FAST[name]
    inr = [(a, b, o) for a, b, o in C if a >= ia - 0.05 and b <= ib + 0.05]
    t1 = snap(inr[0][2]) if inr else 0.0; t2 = snap(max(o + b - a for a, b, o in inr)) if inr else 0.0
    if not inr: spd = 1.0; t1, t2 = 0.0, 1.0
    graph.append(f"[{last}]split=3[x0][x1][x2];[x0]trim=0:{t1:.4f},setpts=PTS-STARTPTS[y0];[x1]trim={t1:.4f}:{t2:.4f},setpts=(PTS-STARTPTS)/{spd}[y1];"
                 f"[x2]trim=start={t2:.4f},setpts=PTS-STARTPTS[y2];[y0][y1][y2]concat=n=3:v=1:a=0,fps={FPS}[out]")
    graph.append(f"[2:a]asplit=3[a0][a1][a2];[a0]atrim=0:{t1:.4f},asetpts=PTS-STARTPTS[z0];[a1]atrim={t1:.4f}:{t2:.4f},asetpts=PTS-STARTPTS,atempo={spd}[z1];"
                 f"[a2]atrim=start={t2:.4f},asetpts=PTS-STARTPTS[z2];[z0][z1][z2]concat=n=3:v=0:a=1[aout]")
    final = total - (t2 - t1) * (1 - 1 / spd)
    open(f"tmp/{name}_v3.ass", "w", encoding="utf-8").write(ass_head(1080, 1920) + "\n".join(E) + "\n")
    open(f"tmp/graph3_{name}.txt", "w").write(";".join(graph))
    json.dump({"close": close, "seg": seg, "top": [(a, b, list(it)) for a, b, it in tl], "intro": [t1, t2, spd]}, open(f"tmp/v3_{name}.json", "w"))
    mix(name, total, sev, bed_db=-27)
    out = f"../Anime_Part{name[-1]}_9x16.mp4"
    ff(["-i", f"tmp/spine_{name}_v.mp4", "-i", f"tmp/top3_{name}.mp4", "-i", f"tmp/mix_{name}.wav"] + sum([["-i", m_] for m_ in sk_inputs], []) +
       ["-filter_complex_script", f"tmp/graph3_{name}.txt", "-map", "[out]", "-map", "[aout]", "-t", f"{final:.3f}", "-r", str(FPS),
        "-c:v", "libx264", "-profile:v", "high", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p"] + SDR_TAGS +
       ["-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", out])
    print(out, f"{final:.1f} s, top items {len(tl)}, close-ups {len(close)} = {got:.1f} s ({got / total:.0%}), bottom glides {len(seg)}")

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
    elif cmd == "pan": stage_reel_pan("p" + sys.argv[2])
    elif cmd == "v2": stage_reel_v2("p" + sys.argv[2])
    elif cmd == "v3": stage_reel_v3("p" + sys.argv[2])
    elif cmd == "check":
        W = words()
        for nm in sys.argv[2:]:
            for k, (a, b) in enumerate(OUTS[nm][0]):
                ins = [w for w in W if a - 0.05 <= w["s"] and (w["s"] + w["e"]) / 2 <= b + 0.02]
                bad = [w["w"] for w in W if (w["s"] < a < w["e"] - 0.03) or (w["s"] + 0.03 < b < w["e"])]
                prv = [w for w in W if w["e"] <= a + 0.03][-1:]; nxt = [w for w in W if w["s"] >= b - 0.03][:1]
                print(f"{k:2d} {a:7.2f}-{b:7.2f} [{prv[0]['w'] if prv else ''} | {' '.join(x['w'] for x in ins[:3])} ... {' '.join(x['w'] for x in ins[-3:])} | {nxt[0]['w'] if nxt else ''}]"
                      + (f"  EDGE IN WORD: {bad}" if bad else ""))
    elif cmd == "text":
        for nm in sys.argv[2:]:
            print("=" * 20, nm); print(fix_text(" ".join(w["w"] for w in out_words(nm))))

def edge_report(nm):
    """for every range edge: is there sound right at the cut? (raw level, not the transcript)"""
    _, _, _, x = energy(); W = words(); hop = int(0.01 * SR)
    n = len(x) // hop; db = 20 * np.log10(np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(1) + 1e-10))
    floor = np.percentile(db, 10)
    def lvl(t): i = int(t / 0.01); return db[max(0, i - 2): i + 3].max() - floor
    for k, (a, b) in enumerate(OUTS[nm][0]):
        la, lb = lvl(a), lvl(b)
        wa = [w for w in W if w["s"] <= a + 0.25 and w["e"] >= a - 0.25]; wb = [w for w in W if w["s"] <= b + 0.25 and w["e"] >= b - 0.25]
        flag = ("  <-- start loud" if la > 18 else "") + ("  <-- end loud" if lb > 18 else "")
        print(f"{nm} {k:2d} {a:7.2f} (+{la:4.1f} dB) {[w['w'] for w in wa]}  |  {b:7.2f} (+{lb:4.1f} dB) {[w['w'] for w in wb]}{flag}")
