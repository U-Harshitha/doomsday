"""Road to Doomsday - Episode 07 (Loki) build.
Stages:  python build.py plan | spine | segs | xf | words | ass | audio | final | all   (seg 3,7 re-renders single segments)
Run from this folder. Everything is driven by the tables below (CUTS, PLAN, COLD).
"""
import sys, os, json, subprocess, math, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import shutil
_WIN_FF = "" + os.path.expandvars("%LOCALAPPDATA%").replace("\\","/") + r"/Microsoft/WinGet/Packages/Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-9.1-full_build/bin/ffmpeg.exe"
FF = os.environ.get("FFMPEG") or shutil.which("ffmpeg") or _WIN_FF   # set FFMPEG=... on another machine if ffmpeg is not on PATH
ROOT = os.path.abspath("../..")
TAKES = {1: "IMG_2679", 2: "IMG_2680"}
SRC = {k: f"{ROOT}/Loki/{v}.MP4" for k, v in TAKES.items()}
TRAILER = f"{ROOT}/avengers-doomsday-final-trailer-in-theaters-december-18-804-ytshorts.savetube.me.mp4"
FPS = 30
W, H = 1080, 1920
os.makedirs("tmp/segs", exist_ok=True); os.makedirs("tmp/gfx", exist_ok=True)

# ---------- brand ----------
INK, INK2, INK3 = "#0B0E14", "#141924", "#222938"
STEEL, BONE, GOLD, RED = "#A7B0C0", "#F1F3F7", "#F2B53A", "#D72631"
CONF, RUM = "#3DBE7A", "#F2C531"
ACC, ACC_HI = "#2F7A45", "#6CC889"          # Ep 07 Loki (green)
COUNTDOWN = "11 DAYS TO DOOMSDAY"
EP_TAG = "EP 07 · LOKI"
OUT_BASE = f"{ROOT}/Episode 07/EP07_Loki"
F_BEBAS, F_XB, F_SB, F_MONO, F_MONOM = "fonts/BebasNeue-Regular.ttf", "fonts/RTD-InterXB.ttf", "fonts/RTD-InterSB.ttf", "fonts/RTD-Mono.ttf", "fonts/RTD-MonoM.ttf"
def font(p, s): return ImageFont.truetype(p, s)

def ff(args, **kw):
    r = subprocess.run([FF, "-hide_banner", "-v", "error", "-y"] + args, **kw)
    if r.returncode: raise SystemExit("ffmpeg failed: " + " ".join(map(str, args))[:600])

# ---------- 1. the spine: which bits of the two takes we keep ----------
# (take, first word start, last word start) -> looked up in the word list; raw seconds also accepted.
SPANS = [
    # take 1: drops "Welcome to Episode 4 of Road to Doomsday" (wrong number - this is Ep 07; the title card says EP 07)
    (1, ("raw", 10.33, 19.10)), # "Today's character started as a villain ... Let's talk about Loki."  (starts after the soft "and")
    (1, 19.92, 27.88),          # "Loki started with a lie ... as Thor's brother."   (trimmed for length: "Smarter, quieter, but always second.")
    (1, 30.66, 37.04),          # "He finds out the truth ... brings an alien army to New York."
    (1, (40.30, 45.56)),        # (trimmed: "His mother dies, he fakes his own death, and") "then finally in Ragnarok ... Thanos kills him."
    (1, 48.42, 57.98),          # (trimmed: "and that should have been the last we've seen of him.") "But after Endgame ... the Time Variance Authority."
                                # (trimmed: "an office at the end of time.")
    (1, ("raw", 63.55, 65.70)), # cut the false start "His job is to protect." -> "Their job is to protect one"
    (1, ("raw", 66.48, 77.30)), # cut the stumble "secret ti-" -> "sacred timeline ... Loki sees where he belongs."
    (1, ("raw", 80.60, 89.90)), # cut the false start "Then he meets the variance, the TV-" (78.33-80.50) -> "Then he meets the variant the TVA fears the most ... apocalypses."
    (1, 98.27, 101.81),         # (trimmed: Kid / Classic / Alligator Loki) "and the TVA's gods are fake robots. Someone else was running everything."
    # take 2 re-does the He Who Remains part (take 1 ran out at 2:00)
    (2, ("raw", 7.50, 27.40)),  # "At the end of time ... Loki starts time-slipping."   (trimmed: "He's yanked between past and future without control.")
    (2, ("raw", 30.15, 37.98)), # "The machine holding timelines ... for what feels like centuries,"   (trimmed: "learning every science ... another Kang variant.")
    (2, ("raw", 43.48, 65.58)), # "Nothing works ... from 2014, he becomes the God of Stories,"   (trimmed: "exactly his title in the show,")
    (2, ("raw", 67.86, 81.70)), # "and learns that any story can be rewritten ... already been breaking?"   (trimmed: "Does Loki end up saving everyone?")
    (2, ("raw", 84.55, 88.95)), # "How do you think Thor and Loki's reunion is gonna be this time? Comment down below."
    (2, ("raw", 91.25, 94.10, "keep")), # (keep: the soft "-Man" sits under the level gate) drops the first "Tomorrow, let's close up the Kangs." -> "Tomorrow, let's close up the Kang story by talking about Ant-Man."
]
PRE, POST, MAXGAP, KEEPGAP = 0.10, 0.17, 0.40, 0.12

def load_words(k):
    return json.load(open(f"tmp/{TAKES[k]}.words.json", encoding="utf-8"))

def snap(t): return round(t * FPS) / FPS

_EN = {}
def energy(k):
    """10 ms RMS in dB for take k, plus a speech threshold"""
    if k not in _EN:
        import wave
        wp = f"tmp/{TAKES[k]}.wav"
        if not os.path.exists(wp):   # fresh clone: re-create the take's audio
            ff(["-i", SRC[k], "-vn", "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", wp])
        w = wave.open(wp); sr = w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        hop = int(sr * 0.01); n = len(x) // hop
        rms = np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(1) + 1e-10)
        db = 20 * np.log10(rms)
        db = np.convolve(db, np.ones(3) / 3, mode="same")
        thr = max(np.percentile(db, 92) - 26, np.percentile(db, 8) + 9)
        _EN[k] = (db, 0.01, thr)
    return _EN[k]

def build_cuts():
    Wd = {1: load_words(1), 2: load_words(2)}
    cuts = []
    for sp in SPANS:
        k = sp[0]; ws = Wd[k]
        if isinstance(sp[1], tuple) and sp[1][0] == "raw":   # raw seconds, no word lookup (stutters inside a word list)
            cuts.append([k, snap(sp[1][1]), snap(sp[1][2])] + (["keep"] if "keep" in sp[1] else [])); continue
        if isinstance(sp[1], tuple):
            a, e = sp[1]
            i0 = next(i for i, w in enumerate(ws) if w["s"] >= a - 0.05)
            i1 = max(i for i, w in enumerate(ws) if w["s"] <= e + 0.05)
            seg = [dict(s=a, e=ws[i0]["e"])] + ws[i0 + 1:i1 + 1] if ws[i0]["s"] < a else ws[i0:i1 + 1]
            seg = ws[i0:i1 + 1]; seg[0] = dict(seg[0]); seg[0]["s"] = a   # start exactly at the clean restart
        else:
            i0 = min(range(len(ws)), key=lambda i: abs(ws[i]["s"] - sp[1]))
            i1 = min(range(len(ws)), key=lambda i: abs(ws[i]["s"] - sp[2]))
            seg = ws[i0:i1 + 1]
        # split at long internal pauses
        groups, cur = [], [seg[0]]
        for w in seg[1:]:
            if w["s"] - cur[-1]["e"] > MAXGAP: groups.append(cur); cur = [w]
            else: cur.append(w)
        groups.append(cur)
        allw = ws
        for g in groups:
            gi0 = allw.index(g[0]) if g[0] in allw else None
            prev_e = allw[gi0 - 1]["e"] if gi0 else 0
            nxt = [w for w in allw if w["s"] > g[-1]["s"] + 0.01]
            next_s = nxt[0]["s"] if nxt else 1e9
            a = max(g[0]["s"] - PRE, prev_e + 0.03) if gi0 is not None else g[0]["s"] - 0.04
            b = min(g[-1]["e"] + POST, next_s - 0.04)
            cuts.append([k, snap(a), snap(b)])
    # refine with the real audio level: drop every pause longer than SIL inside a cut, trim silent edges
    SIL, HEAD, TAIL = 0.30, 0.08, 0.15
    refined = []
    for k, a, b, *flag in cuts:
        if flag:   # level gate would eat a soft word: keep the span, only trim the silent head
            db, hop, thr = energy(k); i0 = int(a / hop); sp = np.where(db[i0:int(b / hop)] > thr)[0]
            refined.append([k, snap(max(a, a + sp[0] * hop - HEAD)) if len(sp) else a, b]); continue
        db, hop, thr = energy(k)
        i0, i1 = int(a / hop), int(b / hop)
        sp = db[i0:i1] > thr
        if not sp.any(): continue
        idx = np.where(sp)[0]
        pieces, s0, last = [], idx[0], idx[0]
        for j in idx[1:]:
            if (j - last) * hop > SIL: pieces.append((s0, last)); s0 = j
            last = j
        pieces.append((s0, last))
        for (p0, p1) in pieces:
            pa = max(a, a + p0 * hop - HEAD); pb = min(b, a + (p1 + 1) * hop + TAIL)
            refined.append([k, snap(pa), snap(pb)])
    cuts = refined
    # merge cuts that touch
    out = []
    for c in cuts:
        if out and out[-1][0] == c[0] and c[1] - out[-1][2] < 0.05: out[-1][2] = max(out[-1][2], c[2])
        else: out.append(c)
    t = 0
    for c in out: c.append(round(t, 4)); t += c[2] - c[1]
    return out, t

def spine_time(k, t):
    """map a source time of take k to spine time"""
    cuts, _ = CUTS
    best = None
    for c in cuts:
        if c[0] != k: continue
        if c[1] - 0.02 <= t <= c[2]: return c[3] + (t - c[1])
        if c[1] > t and (best is None or c[1] < best[1]): best = c
    return best[3]

def stage_spine():
    cuts, total = CUTS
    print(f"{len(cuts)} cuts, spine {total:.2f}s")
    vf, af = [], []
    for i, (k, a, b, _) in enumerate(cuts):
        vf.append(f"[v{k}]trim=start={a:.4f}:end={b:.4f},setpts=PTS-STARTPTS[x{i}]")
        d = b - a
        af.append(f"[{k-1}:a]atrim=start={a:.4f}:end={b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={d-0.015:.4f}:d=0.015[y{i}]")
    n = len(cuts)
    use = {k for k, *_ in cuts}
    pre = []
    for k in (1, 2):
        cnt = sum(1 for c in cuts if c[0] == k)
        pre.append(f"[{k-1}:v]fps={FPS},split={cnt}" + "".join(f"[s{k}_{j}]" for j in range(cnt)))
    # rename per-cut video sources
    idx = {1: 0, 2: 0}; lines = []
    for i, (k, a, b, _) in enumerate(cuts):
        lines.append(vf[i].replace(f"[v{k}]", f"[s{k}_{idx[k]}]")); idx[k] += 1
    grade = ("scale=1080:1920:flags=lanczos,"
             "colorbalance=rs=-0.03:bs=0.035:rm=-0.01:bm=0.02,eq=contrast=1.05:saturation=1.03:gamma=0.98,format=yuv420p")
    g = ";".join(pre + lines + af) + ";" + "".join(f"[x{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0,{grade}[vo];" + \
        "".join(f"[y{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1,aresample=48000[ao]"
    open("tmp/spine_filter.txt", "w").write(g)
    ff(["-i", SRC[1], "-i", SRC[2], "-/filter_complex", "tmp/spine_filter.txt", "-map", "[vo]", "-c:v", "libx264", "-preset", "medium", "-crf", "12",
        "-r", str(FPS), "-an", "tmp/spine.mp4", "-map", "[ao]", "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", "tmp/spine.wav"])
    json.dump(cuts, open("tmp/cuts.json", "w"))

# ---------- 2. clip sources ----------
YT = f"{ROOT}/Loki/yt"
# kind -> (path, crop/grade filter applied before scaling, aspect after crop, default source tag)
SRCS = {
    "trailer": (TRAILER, "", 1920 / 804, "AVENGERS: DOOMSDAY — FINAL TRAILER"),
    "frost":   (f"{YT}/VaFmSSpEECU.mp4", "eq=gamma=1.3:brightness=0.02", 2.0, "THOR (2011)"),
    "glory":   (f"{YT}/hMJGJreEExw.mp4", "", 16 / 9, "THE AVENGERS (2012)"),
    "death":   (f"{YT}/7UOO6UJ3CVA.mp4", "eq=gamma=1.2", 16 / 9, "AVENGERS: INFINITY WAR (2018)"),
    "rag":     (f"{YT}/h4uX_B-dtFk.mp4", "", 16 / 9, "THOR: RAGNAROK (2017)"),
    "series":  (f"{YT}/AkN8T6uS3HI.mp4", "", 16 / 9, "LOKI — SEASON 1 (2021)"),
    "future":  (f"{YT}/eOIBeVAHQzE.mp4", "crop=1920:804:0:138,eq=gamma=1.15", 1920 / 804, "LOKI — S1 E1 (2021)"),
    "hwr":     (f"{YT}/GDxyQLPwdzA.mp4", "crop=1920:804:0:138,eq=gamma=1.25", 1920 / 804, "LOKI — S1 E6 (2021)"),
    "finale":  (f"{YT}/Y4LpPs2dc28.mp4", "crop=1920:1012:0:34", 1920 / 1012, "LOKI — S2 FINALE (2023)"),
    "slip":    (f"{YT}/ddY3pfxoZN0.mp4", "crop=1280:582:0:68,eq=gamma=1.15", 1280 / 582, "LOKI — S2 E1 (2023)"),
    "loomx":   (f"{YT}/w25CZgK_uJ0.mp4", "", 1280 / 582, "LOKI — S2 E4 (2023)"),
    "slips":   (f"{YT}/Ae7vApcefsA.mp4", "crop=1920:872:0:104,eq=gamma=1.15", 1920 / 872, "LOKI — SEASON 2 (2023)"),
}
PACKSRC = {}   # per-shot tag overrides (only CLIP / BREAK layouts show tags)
SHOTS = {}
def shots(prefix):
    return {int(l.split()[0]): (float(l.split()[1]), float(l.split()[2])) for l in open(f"tmp/{prefix}_shots.txt")}
def load_shots():
    for k in SRCS:
        if os.path.exists(f"tmp/{k}_shots.txt"): SHOTS[k] = shots(k)

# ---------- 3. the plan over the spine ----------
# (take, source word time, layout, arg)
#  FACE: "wide"/"tight" · REEL: (kind, shot#|None, offset) · CLIP: (kind, shot#|None, offset, keyword) · CARD: comic card name
#  shot None = offset is an absolute time in that source
PLAN = [
    (1, 10.34, "FACE", "wide"),                                         # Today's character
    (1, 10.96, "REEL", ("glory", None, 56.4)),                          # started as a villain (the grin)
    (1, 12.36, "REEL", ("death", None, 15.2)),                          # died ...
    (1, 13.36, "REEL", ("series", None, 19.8)),                         # came back as a copy of himself (2012 Loki in the desert)
    (1, 15.26, "CLIP", ("finale", None, 95.2, "THE MULTIVERSE IN HIS HANDS")),
    (1, 18.10, "FACE", "tight"),                                        # Let's talk about Loki.
    (1, 19.92, "FACE", "wide"),                                         # Loki started with a lie.
    (1, 21.42, "CARD", "frostgiant"),                                   # born a Frost Giant, the enemy of Asgard
    (1, 23.92, "REEL", ("frost", None, 71.2)),                          # abandoned as a baby
    (1, 25.00, "REEL", ("frost", None, 76.2)),                          # Odin takes him home
    (1, 26.40, "CLIP", ("rag", None, 24.4, "THOR'S BROTHER")),          # adopts him as Thor's brother. Smarter, quieter, always second.
    (1, 30.66, "REEL", ("frost", None, 92.5)),                          # He finds out the truth.
    (1, 31.88, "CARD", "void"),                                         # He breaks and falls into the void.
    (1, 33.82, "REEL", ("glory", None, 72.9)),                          # comes back angry
    (1, 35.44, "CLIP", ("glory", None, 26.8, "NEW YORK, 2012")),        # brings an alien army
    (1, 40.34, "REEL", ("rag", 8, 0.2)),                                # then finally in Ragnarok
    (1, 41.88, "CLIP", ("rag", None, 73.35, "SIDE BY SIDE")),           # the brothers fight side by side
    (1, 43.90, "REEL", ("death", None, 8.0)),                           # In Infinity War Thanos kills him
    (1, 48.42, "FACE", "wide"),                                         # But after Endgame, the Loki series comes.
    (1, 51.36, "REEL", ("series", None, 0.2)),                          # 2012 Loki grabs the Tesseract and vanishes
    (1, 54.60, "REEL", ("series", None, 43.0)),                         # arrested instantly by the TVA
    (1, 57.18, "CLIP", ("series", None, 79.6, "TIME VARIANCE AUTHORITY")), # an office at the end of time
    (1, 63.60, "CLIP", ("series", None, 92.0, "ONE SACRED TIMELINE")),
    (1, 68.00, "REEL", ("series", None, 62.0)),                         # steps off it -> variant -> erased
    (1, 71.18, "REEL", ("series", None, 124.5)),                        # the agent named Mobius
    (1, 72.38, "CLIP", ("future", None, 27.6, "HIS FUTURE")),           # shows Loki his future, his mother's death
    (1, 74.72, "CLIP", ("future", None, 111.4, "HIS OWN DEATH")),
    (1, 75.90, "REEL", ("future", None, 116.5)),                        # for the first time Loki sees where he belongs
    (1, 78.40, "FACE", "tight"),                                        # Then he meets the variant
    (1, 81.75, "REEL", ("series", None, 420.0)),                        # the TVA fears the most.
    (1, 83.30, "CLIP", ("series", None, 383.0, "SYLVIE")),              # Sylvie, a Loki arrested as a child
    (1, 86.42, "REEL", ("series", None, 376.0)),                        # escapes, hides in apocalypses
    (1, 98.27, "CARD", "keepers"),                                      # and the TVA's gods are fake robots
    (1, 100.81, "FACE", "wide"),                                        # Someone else was running everything.
    (2, 7.66, "REEL", ("hwr", None, 2.0)),                              # At the end of time, they meet him,
    (2, 9.70, "CLIP", ("hwr", None, 28.4, "HE WHO REMAINS")),           # He Who Remains, a variant of Kang
    (2, 12.02, "REEL", ("finale", None, 75.6)),                         # erasing timelines
    (2, 14.86, "REEL", ("hwr", None, 31.6)),                            # a war across universes
    (2, 17.36, "FACE", "wide"),                                         # He gives them a choice
    (2, 20.92, "REEL", ("hwr", None, 38.0)),                            # Loki hesitates, but Sylvie kills him.
    (2, 23.08, "CLIP", ("finale", None, 179.2, "THE MULTIVERSE IS BORN")),
    (2, 25.14, "FACE", "tight"),                                        # In season 2,
    (2, 25.98, "CLIP", ("slip", None, 18.4, "TIME-SLIPPING")),         # Loki starts time-slipping.
    (2, 30.28, "CLIP", ("loomx", None, 1.0, "THE TEMPORAL LOOM")),     # the Loom is overloading
    (2, 33.20, "REEL", ("slips", None, 165.6)),                        # so he learns to control it
    (2, 34.86, "CARD", "centuries"),                                    # again and again for centuries
    (2, 43.58, "REEL", ("slips", None, 231.6)),                        # Nothing works, so Loki makes a choice
    (2, 46.82, "REEL", ("finale", None, 49.0)),                         # He walks out alone
    (2, 47.98, "REEL", ("finale", None, 67.4)),                         # destroys the Loom
    (2, 48.78, "CLIP", ("finale", None, 84.4, "EVERY DYING TIMELINE")), # with his own hands
    (2, 51.48, "REEL", ("finale", None, 184.1)),                        # puts them into a tree
    (2, 53.12, "CARD", "throne"),                                       # He wanted a throne... it's a prison
    (2, 58.96, "FACE", "wide"),                                         # So, coming back to how Loki can stop Doom
    (2, 61.12, "CARD", "agent1"),                                       # Loki: Agent of Asgard (2014) -> God of Stories
    (2, 67.92, "CARD", "agent2"),                                       # any story can be rewritten
    (2, 72.32, "FACE", "tight"),                                        # And in the Doomsday teaser series, we see Loki
    (2, 75.22, "REEL", ("trailer", None, 21.2)),                        # knocking on Steve's door.
    (2, 77.18, "CARD", "lokivsdoom"),                                   # why would he leave his throne?
    (2, 84.62, "REEL", ("trailer", None, 175.6)),                       # Thor and Loki's reunion
    (2, 88.34, "FACE", "wide"),                                         # Comment down below. Tomorrow: Ant-Man
]
# scene breaks: the voice pauses and the real scene plays full screen with its own sound + subtitles.
# (take, word time the break comes BEFORE, kind, source start, source end, title)
BREAKS = [
    (1, 40.34, "glory",  148.45, 161.50, "GLORIOUS PURPOSE"),
    (1, 48.42, "death",  10.40,  18.60,  "THE LAST WORDS"),
    (1, 78.40, "future", 55.95,  64.55,  "MY SONS"),
    (2, 53.12, "finale", 16.05,  25.35,  "THE GOD HE NEEDS TO BE"),
]
BRK_GAIN = {"finale": 0.8, "frost": 1.15}   # by-ear trims after levelling (the finale cue has loud score under the line)
WIPES = [(1, 19.92), (1, 48.42), (2, 7.66), (2, 58.96)]
TAGS = [
    (2, 77.18, 81.4, "MY THEORY"),
]
# cold open: (audio start, video start, duration, playback speed); video + score from COLD_KIND
COLD_KIND = "finale"
COLD = [(180.2, 49.6, 1.00, 1.0), (181.2, 67.5, 1.00, 1.0), (182.2, 191.4, 1.60, 1.0)]
HOOK = ("STARTED AS A VILLAIN", "NOW HE HOLDS THE MULTIVERSE")
TITLE_D, END_D = 2.0, 3.0
XF = 8   # crossfade length in frames between segments
SPEED = {}   # (kind, shot) -> playback speed for a few short shots

def cap_frames(s):
    """frames a clip segment can hold from its source"""
    if s["layout"] == "BREAK": return s["f1"] - s["f0"]
    if s["layout"] not in ("REEL", "CLIP"): return 10 ** 9
    kind, shot, off = s["arg"][0], s["arg"][1], s["arg"][2]
    if shot is None: return 10 ** 9
    sh = SHOTS[kind][shot]
    return int((sh[1] - sh[0] - 0.08) / SPEED.get((kind, shot), 1.0) * FPS)

COLD_LEN = round(sum(c[2] for c in COLD) * FPS) / FPS
T0 = COLD_LEN + TITLE_D
_BRK = None
def breaks():
    """[(spine position, duration, kind, src start, src end, title)] - a break sits exactly on a PLAN boundary"""
    global _BRK
    if _BRK is None:
        out = []
        for (k, s_, kind, a, b, title) in BREAKS:
            assert any(p[0] == k and abs(p[1] - s_) < 1e-6 for p in PLAN), f"break at {k},{s_} needs a PLAN entry there"
            out.append((max(0.0, spine_time(k, s_) - 0.06), round((b - a) * FPS) / FPS, kind, a, b, title))
        _BRK = sorted(out)
    return _BRK

def D(x, incl=True):
    """total break time inserted before spine position x"""
    return sum(d for p, d, *_ in breaks() if (p <= x + 1e-6 if incl else p < x - 1e-6))

def T(sp):
    """spine time -> output time"""
    return T0 + sp + D(sp)

def timeline():
    cuts, spine_len = CUTS
    cold_len = COLD_LEN
    t0 = T0
    segs = []
    t = 0
    for c in COLD:
        segs.append(dict(start=t, end=t + c[2], layout="COLD", arg=c)); t += c[2]
    segs[-1]["end"] = cold_len
    segs.append(dict(start=cold_len, end=t0, layout="CARD", arg="title"))
    starts = [max(0.0, spine_time(k, s) - 0.06) for (k, s, *_rest) in PLAN]
    starts[0] = 0.0
    bpos = {round(p, 4): (p, d, kind, a, b, title) for p, d, kind, a, b, title in breaks()}
    for i, (k, s, lay, arg) in enumerate(PLAN):
        a = starts[i]; b = starts[i + 1] if i + 1 < len(PLAN) else spine_len
        if round(a, 4) in bpos:
            p, d, kind, sa, sb, title = bpos[round(a, 4)]
            bs = t0 + p + D(p, incl=False)
            segs.append(dict(start=bs, end=bs + d, layout="BREAK", arg=(kind, sa, sb, title), spine=p))
        segs.append(dict(start=t0 + a + D(a), end=t0 + b + D(b, incl=False), layout=lay, arg=arg, spine=a))
    te = t0 + spine_len + D(spine_len + 1)
    segs.append(dict(start=te, end=te + END_D, layout="CARD", arg="end"))
    for s in segs: s["f0"] = round(s["start"] * FPS); s["f1"] = round(s["end"] * FPS)
    cap = cap_frames
    def fit(s):
        if cap(s) == 10 ** 9 or s["layout"] == "BREAK": return
        sh = SHOTS[s["arg"][0]][s["arg"][1]]
        n = (s["f1"] - s["f0"]) / FPS * SPEED.get((s["arg"][0], s["arg"][1]), 1.0)
        off = min(s["arg"][2], max(0.0, sh[1] - sh[0] - 0.06 - n))
        s["arg"] = (s["arg"][0], s["arg"][1], off) + tuple(s["arg"][3:])
    out = []; i = 0
    while i < len(segs):
        s = segs[i]
        n = s["f1"] - s["f0"]; c = cap(s)
        if n > c:
            rem = n - c
            nxt = segs[i + 1] if i + 1 < len(segs) else None
            if rem < 0.95 * FPS and nxt is not None and nxt["layout"] != "COLD" and (nxt["f1"] - nxt["f0"] + rem) <= cap(nxt):
                s["f1"] -= rem; nxt["f0"] -= rem   # (a BREAK never takes extra frames: its cap is its own length)
                if "spine" in nxt: nxt["spine"] -= rem / FPS
            else:
                s2 = dict(s); s2.update(layout="FACE", arg="tight", f0=s["f0"] + c, spine=s["spine"] + c / FPS)
                s["f1"] = s["f0"] + c
                fit(s); out += [s, s2]; i += 1; continue
        fit(s); out.append(s); i += 1
    j = 1
    while j < len(out) - 1:
        s = out[j]
        if s["layout"] == "FACE" and s["f1"] - s["f0"] < 0.9 * FPS:
            p, q = out[j - 1], out[j + 1]
            n = s["f1"] - s["f0"]
            if q["layout"] in ("FACE", "CARD") or (q["layout"] != "BREAK" and (q["f1"] - q["f0"] + n) <= cap(q)):
                q["f0"] = s["f0"]
                if "spine" in q: q["spine"] = s["spine"]
                fit(q); out.pop(j); continue
            if p["layout"] in ("FACE", "CARD") or (p["layout"] != "BREAK" and (p["f1"] - p["f0"] + n) <= cap(p)):
                p["f1"] = s["f1"]; fit(p); out.pop(j); continue
            if n < 4 and p["layout"] != "BREAK":   # a 1-3 frame face flash: let the previous clip run on (its last frame is held if needed)
                p["f1"] = s["f1"]; out.pop(j); continue
        j += 1
    return out, t0, cold_len, spine_len

# ---------- 4. graphics ----------
def text_c(d, xy, s, f, fill, anchor="mm", spacing=0, tracking=0, stroke=0):
    if tracking:
        total = sum(d.textlength(ch, font=f) for ch in s) + tracking * (len(s) - 1)
        x = xy[0] - total / 2 if anchor[0] == "m" else xy[0]
        for ch in s:
            d.text((x, xy[1]), ch, font=f, fill=fill, anchor="l" + anchor[1], stroke_width=stroke, stroke_fill="#000000"); x += d.textlength(ch, font=f) + tracking
    else:
        d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill="#000000")

def src_tag(label):
    f = font(F_MONOM, 28)
    tw = int(ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(label, font=f))
    im = Image.new("RGBA", (tw + 44, 52), (11, 14, 20, 215)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 7, 51], fill=ACC_HI)
    d.text((26, 27), label, font=f, fill=BONE, anchor="lm")
    return im

def clip_geom(kind, where):
    """(clip w, h, y) for a 1080-wide fit, never cropped"""
    ar = SRCS[kind][2]
    ch = int(round(W / ar / 2) * 2)
    cy = 450 if where == "REEL" else 960
    return W, ch, int(cy - ch / 2) // 2 * 2

_GRID = {}
def grid_overlay(h, alpha=46):
    """transparent grid + soft vignette, laid over the blurred backdrop"""
    if h in _GRID: return _GRID[h].copy()
    im = Image.new("RGBA", (W, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for x in range(0, W + 1, 86): d.line([(x, 0), (x, h)], fill=(34, 41, 56, alpha), width=1)
    for y in range(0, h + 1, 86): d.line([(0, y), (W, y)], fill=(34, 41, 56, alpha), width=1)
    yy, xx = np.mgrid[0:h, 0:W]
    r = np.sqrt(((xx - W / 2) / (W * 0.7)) ** 2 + ((yy - h / 2) / (h * 0.7)) ** 2)
    v = (np.clip(r - 0.45, 0, 1) * 330).clip(0, 200).astype(np.uint8)
    vig = Image.new("RGBA", (W, h), (11, 14, 20, 0)); vig.putalpha(Image.fromarray(v))
    im = Image.alpha_composite(vig, im)
    _GRID[h] = im
    return im.copy()

def deco_reel(kind):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    im.paste(grid_overlay(900), (0, 0))
    d = ImageDraw.Draw(im)
    cw, ch, cy = clip_geom(kind, "REEL")
    d.rectangle([0, cy - 4, W, cy - 1], fill=(0, 0, 0, 255)); d.rectangle([0, cy + ch, W, cy + ch + 3], fill=(0, 0, 0, 255))
    d.rectangle([0, 896, W, 903], fill=ACC)
    return im

def deco_clip(kind, label, keyword):
    im = grid_overlay(H); d = ImageDraw.Draw(im)
    cw, ch, cy = clip_geom(kind, "CLIP")
    d.rectangle([0, cy - 4, W, cy - 1], fill=(0, 0, 0, 255)); d.rectangle([0, cy + ch, W, cy + ch + 3], fill=(0, 0, 0, 255))
    if label:
        t = src_tag(label); im.alpha_composite(t, (36, cy + ch + 18))
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
    if keyword:
        f = font(F_BEBAS, 132 if len(keyword) < 16 else (108 if len(keyword) < 22 else 92))
        text_c(ld, (W // 2, cy - 110), keyword, f, BONE, tracking=4, stroke=3)
        ld.rectangle([W // 2 - 60, cy - 36, W // 2 + 60, cy - 30], fill=ACC_HI)
    return im, layer

# ---------- 5. render segments ----------
def src_of(kind, shot, off):
    path, flt, ar, tag = SRCS[kind]
    t = off if shot is None else SHOTS[kind][shot][0] + off
    if kind == "pack" and shot in PACKSRC: tag = PACKSRC[shot]
    return path, t, tag, flt

def backdrop(w, h, label="bb"):
    """blurred, darkened copy of the clip filling the frame behind the sharp clip"""
    return (f"scale={w // 10}:{h // 10}:force_original_aspect_ratio=increase,crop={w // 10}:{h // 10},boxblur=5:2,"
            f"scale={w}:{h}:flags=bicubic,eq=brightness=-0.20:saturation=1.25,setsar=1[{label}]")

def render(i, s, extra):
    n = s["f1"] - s["f0"] + extra; dur = n / FPS
    out = f"tmp/segs/{i:03d}.mp4"
    enc = ["-frames:v", str(n), "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-pix_fmt", "yuv420p", "-an", out]
    lay, arg = s["layout"], s["arg"]
    sp = s.get("spine", 0)
    face_in = ["-ss", f"{sp:.4f}", "-t", f"{dur + 0.5:.3f}", "-i", "tmp/spine.mp4"]
    if lay == "FACE":
        vf = "[0:v]crop=900:1600:80:120,scale=1080:1920:flags=lanczos,setsar=1[v]" if arg == "tight" else "[0:v]setsar=1[v]"
        # pad the end by cloning the last frame if the spine runs out (last segment's crossfade tail)
        ff(face_in + ["-filter_complex", vf.replace("[v]", ",tpad=stop_mode=clone:stop_duration=1[v]"), "-map", "[v]"] + enc)
    elif lay == "REEL":
        kind, shot, off = arg[0], arg[1], arg[2]
        f, t, label, flt = src_of(kind, shot, off)
        dp = f"tmp/gfx/reel_{i:03d}.png"; deco_reel(kind).save(dp)
        cw, ch, cy = clip_geom(kind, "REEL")
        pre = (flt + ",") if flt else ""
        sp_ = SPEED.get((kind, shot), 1.0)
        if sp_ != 1.0: pre += f"setpts=PTS/{sp_},"
        g = (f"[1:v]{pre}fps={FPS},setsar=1,tpad=stop_mode=clone:stop_duration=1,split=2[c0][c1];[c0]scale={cw}:{ch}:flags=lanczos[c];[c1]{backdrop(W, 900)};"
             f"[bb]pad={W}:{H}:0:0:color=0x0B0E14[b0];[b0][c]overlay=0:{cy}[b1];"
             f"[0:v]crop=1080:1020:0:500,setsar=1,tpad=stop_mode=clone:stop_duration=1[fc];[b1][fc]overlay=0:900[b2];"
             f"[2:v]format=rgba[d];[b2][d]overlay=0:0,format=yuv420p[v]")
        ff(face_in + ["-ss", f"{t:.4f}", "-t", f"{dur + 0.5:.3f}", "-i", f, "-loop", "1", "-t", f"{dur + 0.5:.3f}", "-i", dp,
            "-filter_complex", g, "-map", "[v]"] + enc)
    elif lay in ("CLIP", "COLD", "BREAK"):
        speed = 1.0
        if lay == "COLD":
            kind, kw = COLD_KIND, None
            f, t, label, flt = src_of(COLD_KIND, None, arg[1]); speed = arg[3]; label = None
        elif lay == "BREAK":
            kind, sa, sb, kw = arg
            f, t, label, flt = src_of(kind, None, sa)
        else:
            kind, shot, off, kw = arg
            f, t, label, flt = src_of(kind, shot, off); speed = SPEED.get((kind, shot), 1.0)
        deco, layer = deco_clip(kind, label, kw)
        if lay == "COLD":
            ld = ImageDraw.Draw(layer)
            for j, (line, col) in enumerate(((HOOK[0], BONE), (HOOK[1], GOLD))):
                sz = 124
                while ld.textlength(line, font=font(F_BEBAS, sz)) + 4 * len(line) > W - 90: sz -= 4
                text_c(ld, (W // 2, 520 + 116 * j), line, font(F_BEBAS, sz), col, tracking=4, stroke=3)
        if lay == "BREAK":   # "THE SCENE" pill above the title: the voice is paused, the movie plays
            ld = ImageDraw.Draw(layer)
            cw_, ch_, cy_ = clip_geom(kind, "CLIP")
            fm = font(F_MONOM, 30); lab = "▶  THE SCENE"
            tw = ld.textlength(lab, font=fm)
            y0 = cy_ - 250
            ld.rectangle([W // 2 - tw / 2 - 24, y0 - 26, W // 2 + tw / 2 + 24, y0 + 26], fill=ACC)
            ld.text((W // 2, y0), lab, font=fm, fill=BONE, anchor="mm")
        dp, lp = f"tmp/gfx/clip_{i:03d}.png", f"tmp/gfx/clipL_{i:03d}.png"
        deco.save(dp); layer.save(lp)
        cw, ch, cy = clip_geom(kind, "CLIP")
        pre = (flt + ",") if flt else ""
        slow = f"setpts=PTS/{speed},"if speed != 1.0 else ""
        anim = "1" if (lay in ("CLIP", "BREAK") or i == 0) else "0"
        g = (f"[0:v]{pre}{slow}fps={FPS},setsar=1,tpad=stop_mode=clone:stop_duration=1,split=2[c0][c1];[c0]scale={cw}:{ch}:flags=lanczos[c];[c1]{backdrop(W, H)};"
             f"[bb][c]overlay=0:{cy}[b1];[1:v]format=rgba[d];[b1][d]overlay=0:0[b2];"
             f"[2:v]format=rgba,fade=t=in:st=0:d=0.267:alpha={anim}[L];[b2][L]overlay=0:'if({anim},max(0,20-75*t),0)',format=yuv420p[v]")
        ff(["-ss", f"{t:.4f}", "-t", f"{dur / speed + 0.5:.3f}", "-i", f, "-loop", "1", "-t", f"{dur + 0.5:.3f}", "-i", dp,
            "-loop", "1", "-t", f"{dur + 0.5:.3f}", "-i", lp, "-filter_complex", g, "-map", "[v]"] + enc)
    elif lay == "CARD":
        import comic
        comic.render_card(arg, n, out, FF, dur=(s["f1"] - s["f0"]) / FPS)
    return out

def xf_kind(a, b):
    """transition between segment a and b: (xfade name, frames); 0 frames = hard cut"""
    la, lb = a["layout"], b["layout"]
    if la == "FACE" and lb == "FACE": return None, 0
    if la == "COLD" and lb == "COLD": return "fade", 5
    if "BREAK" in (la, lb): return "fadeblack", 12
    if "CARD" in (la, lb): return "fade", 6
    return "fade", XF

def stage_segs(only=None):
    segs, *_ = TL
    for i, s in enumerate(segs):
        if only is not None and i not in only: continue
        extra = XF if i + 1 < len(segs) else 0
        render(i, s, extra); print(f"seg {i:03d} {s['layout']:5s} {s['f0']/FPS:7.2f}-{s['f1']/FPS:7.2f} {s['arg']}", flush=True)

def stage_xf():
    """crossfade each segment's first frames with the previous segment's tail, then join"""
    segs, *_ = TL
    lst = []
    os.makedirs("tmp/xf", exist_ok=True)
    for i, s in enumerate(segs):
        n = s["f1"] - s["f0"]; o = f"tmp/xf/{i:03d}.mp4"
        enc = ["-frames:v", str(n), "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-pix_fmt", "yuv420p", "-an", o]
        name, k = xf_kind(segs[i - 1], s) if i else (None, 0)
        if k:
            pn = segs[i - 1]["f1"] - segs[i - 1]["f0"]
            g = (f"[0:v]trim=start_frame={pn},setpts=PTS-STARTPTS,fps={FPS},settb=AVTB,format=yuv420p[a];"
                 f"[1:v]fps={FPS},settb=AVTB,format=yuv420p[b];[a][b]xfade=transition={name}:duration={k / FPS:.4f}:offset=0[v]")
            ff(["-i", f"tmp/segs/{i-1:03d}.mp4", "-i", f"tmp/segs/{i:03d}.mp4", "-filter_complex", g, "-map", "[v]"] + enc)
        else:
            ff(["-i", f"tmp/segs/{i:03d}.mp4", "-vf", "setsar=1"] + enc)
        lst.append(f"file 'xf/{i:03d}.mp4'")
    open("tmp/concat.txt", "w").write("\n".join(lst))
    ff(["-f", "concat", "-safe", "0", "-i", "tmp/concat.txt", "-c", "copy", "tmp/picture.mp4"])
    print("picture ok")

# ---------- 6. captions from a fresh transcription of the spine ----------
PHRASES = [  # whole-phrase caption fixes (Whisper mishearings of the Ep 07 spine; checked against the takes)
    (["loki's", "character"], ["Today's", "character"]), (["diddy's", "character"], ["Today's", "character"]),
    (["in", "trunnifers,"], ["in", "Infinity", "War", "first,"]), (["in", "tranifers,"], ["in", "Infinity", "War", "first,"]),
    (["born", "of", "frost", "giant,"], ["born", "a", "Frost", "Giant,"]), (["frost", "giant,"], ["Frost", "Giant,"]),
    (["gets", "a", "race."], ["gets", "erased."]), (["secret", "timeline."], ["sacred", "timeline."]),
    (["sees", "what", "he", "becomes."], ["sees", "where", "he", "belongs."]), (["sees", "what", "he", "sees."], ["sees", "where", "he", "belongs."]), (["sees", "what", "he", "belongs."], ["sees", "where", "he", "belongs."]),
    (["child", "sks"], ["child,", "escapes"]), (["the", "riebe", "gods"], ["the", "TVA's", "gods"]), (["the", "revere", "gods"], ["the", "TVA's", "gods"]),
    (["he", "who", "remains,"], ["He", "Who", "Remains,"]), (["still", "weakles", "him."], ["Sylvie", "kills", "him."]),
    (["like", "sentry."], ["like", "centuries."]), (["to", "throw", "in"], ["a", "throne"]),
    (["stop", "in"], ["stop", "Doom,", "in"]), (["agent", "of", "asgard"], ["Agent", "of", "Asgard"]),
    (["god", "of", "stories"], ["God", "of", "Stories,"]), (["can", "be", "written", "and"], ["can", "be", "rewritten.", "And"]), (["can", "be", "written"], ["can", "be", "rewritten."]),
    (["endgame", "onkar", "series,"], ["Doomsday", "teaser", "series,"]), (["endgame", "onker", "series,"], ["Doomsday", "teaser", "series,"]),
    (["been", "rigged?"], ["been", "breaking?"]), (["gang", "story"], ["Kang", "story"]), (["about", "anhan."], ["about", "Ant-Man."]),
    (["over", "-lowering,"], ["overloading,"]), (["over-lowering,"], ["overloading,"]), (["like", "send", "shit."], ["like", "centuries."]),
    (["alone", "destroys", "the", "loon,"], ["alone,", "destroys", "the", "Loom,"]), (["the", "loon,"], ["the", "Loom,"]),
    (["works", "so"], ["works,", "so"]), (["the", "stage", "door."], ["Steve's", "door."]),
    (["season", "two"], ["season", "2,"]), (["the", "loom", "is"], ["the", "Loom,", "is"]), (["timelines", "the", "loom"], ["timelines,", "the", "Loom"]),
]
def fix_phrases(Wd):
    out, i = [], 0
    norm = lambda w: re.sub(r"[^\w'-]", "", w).lower()
    while i < len(Wd):
        for pat, rep in PHRASES:
            seg = Wd[i:i + len(pat)]
            if len(seg) == len(pat) and all(norm(a["w"]) == norm(b) for a, b in zip(seg, pat)):
                a, e = seg[0]["s"], seg[-1]["e"]; tail = seg[-1]["w"][-1] if seg[-1]["w"][-1] in ".,?!" and rep[-1][-1] not in ".,?!" else ""
                for k, w in enumerate(rep):
                    out.append(dict(w=w + (tail if k == len(rep) - 1 else ""), s=a + (e - a) * k / len(rep), e=a + (e - a) * (k + 1) / len(rep), p=1))
                i += len(pat); break
        else:
            out.append(Wd[i]); i += 1
    return out

FIX = {"doomsday": "Doomsday", "noomstay": "Doomsday", "doom": "Doom", "dume": "Doom", "noom": "Doom", "mcu": "MCU", "earth": "Earth",
       "tesseract": "Tesseract", "dasirank": "Tesseract", "mobia": "Mobius", "mobius": "Mobius", "silvie": "Sylvie", "sylvie": "Sylvie",
       "varian": "variant", "variance": "Variance", "tva": "TVA", "thanh": "Kang", "kang": "Kang", "kang's": "Kang", "kangs": "Kang",
       "feets": "fakes", "ragnarok": "Ragnarok", "asgard": "Asgard", "odin": "Odin", "maldives": "multiverse", "loom": "Loom",
       "timely": "Timely", "rotodomes": "Road to Doomsday", "endgame": "Endgame", "apocalypses": "apocalypses", "infinity": "Infinity"}
DLG_FIX = {"God": "god", "Loki.": "Loki,", "Love": "love", "sons": "sons.", "missing.": "messier."}

def load16k(path, ff):
    import numpy as np, subprocess
    raw = subprocess.run([ff, "-v", "error", "-i", path, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()

def stage_words():
    from faster_whisper import WhisperModel
    m = WhisperModel("small.en", device="cpu", compute_type="int8")
    segs, info = m.transcribe(load16k("tmp/spine.wav", FF), word_timestamps=True, vad_filter=False, beam_size=5, condition_on_previous_text=False,
                              initial_prompt="Road to Doomsday. Loki, Thor, Odin, Asgard, Frost Giant, Tesseract, Ragnarok, Infinity War, Thanos, Endgame, TVA, Time Variance Authority, Mobius, Sylvie, Kid Loki, Classic Loki, Alligator Loki, He Who Remains, Kang, Victor Timely, the Loom, multiverse, Loki: Agent of Asgard, God of Stories, Doctor Doom, Steve, Ant-Man.")
    Wd = [dict(w=w.word.strip(), s=round(w.start, 3), e=round(w.end, 3), p=round(w.probability, 2)) for s in segs for w in s.words]
    json.dump(Wd, open("tmp/spine.words.json", "w", encoding="utf-8"), ensure_ascii=False)
    print(" ".join(w["w"] for w in Wd))

STOP = set("the a an of to in on and but or for with his her he she it its is was are be been by from at as that this they them their we you i my me our so then when where who not just one all".split())
KEY = ["Doomsday", "Doom", "Loki", "Thor", "Odin", "Asgard", "Frost", "villain", "multiverse", "Tesseract", "TVA", "Mobius", "Sylvie", "Kang",
       "Thanos", "Ragnarok", "Endgame", "Infinity", "Loom", "throne", "prison", "Stories", "rewritten", "variant", "variants", "timeline", "timelines",
       "death", "void", "lie", "baby", "brother", "second", "truth", "army", "apocalypses", "robots", "centuries", "choice", "alone", "tree", "everyone",
       "Steve's", "Ant-Man", "Timely", "Alligator", "hands", "Remains", "born", "universe", "breaking", "reunion", "York", "future"]

def clean_word(w):
    core = re.sub(r"[^\w.'-]", "", w)
    low = core.lower().strip(".,")
    if low in FIX:
        rep = FIX[low]; return re.sub(re.escape(core.strip('.,')), rep, w, flags=re.I) if core else w
    return w

def caption_chunks(Wd, MAXC=34):
    """split into sentences, then each sentence into balanced chunks of <= MAXC chars (2 lines max)"""
    sents, cur = [], []
    for w in Wd:
        cur.append(w)
        if w["w"][-1:] in ".?!" or w.get("brk"): sents.append(cur); cur = []
    if cur: sents.append(cur)
    chunks = []
    L = lambda ws: len(" ".join(x["w"] for x in ws))
    for s in sents:
        n = L(s); k = max(1, math.ceil(n / MAXC)); target = n / k
        cur = []
        for i, w in enumerate(s):
            cur.append(w)
            if i == len(s) - 1: break
            ln = L(cur); nxt = s[i + 1]
            would = ln + 1 + len(nxt["w"])
            comma = w["w"][-1:] in ",;:"
            gap = nxt["s"] - w["e"]
            rest = L(s[i + 1:])
            name = w["w"][:1].isupper() and nxt["w"][:1].isupper() and not comma   # keep "Red Skull", "Sam Wilson" together
            if name and would <= MAXC + 6: continue
            if rest < 8 and would <= MAXC + 8: continue                          # no orphan last word
            if would > MAXC or (ln >= target * 0.85 and (comma or gap > 0.3)) or (ln >= target * 1.05 and rest >= 8) or (comma and ln >= 14 and rest >= 10):
                chunks.append(cur); cur = []
        if cur:
            if chunks and L(cur) < 7 and L(chunks[-1]) + 1 + L(cur) <= MAXC + 6 and chunks[-1][-1]["w"][-1:] not in ".?!" and not chunks[-1][-1].get("brk"):
                chunks[-1] += cur
            else: chunks.append(cur)
    return chunks

def keyword_line(words):
    plain = [re.sub(r"[^\w.]", "", w).strip(".") for w in words]
    best = None
    for k in KEY:
        for j, p in enumerate(plain):
            if p.lower() == k.lower().strip("."): best = j; break
        if best is not None: break
    if best is None:
        cands = [(len(p), j) for j, p in enumerate(plain) if p.lower() not in STOP and len(p) >= 6]
        best = max(cands)[1] if cands else None
    return best

def ass_color(hx, a=0):
    hx = hx.lstrip("#"); return f"&H{a:02X}{hx[4:6]}{hx[2:4]}{hx[0:2]}".upper()

def ts(t):
    t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

def stage_ass():
    segs, t0, cold_len, spine_len = TL
    total = segs[-1]["f1"] / FPS
    Wd = json.load(open("tmp/spine.words.json", encoding="utf-8"))
    Wd = [dict(w, w=clean_word(w["w"])) for w in Wd]
    # merge "multi -universe" -> multiverse, "re -released"
    M = []
    for w in Wd:
        if M and w["w"].startswith("-"):
            M[-1]["w"] = (M[-1]["w"] + w["w"]).replace("multi-universe", "multiverse"); M[-1]["e"] = w["e"]
        else: M.append(dict(w))
    Wd = fix_phrases(M)
    def layout_at(t):
        for s in segs:
            if s["f0"] / FPS <= t < s["f1"] / FPS: return s["layout"]
        return "FACE"
    hdr = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,RTD Inter XB,56,{ass_color(BONE)},{ass_color(BONE)},&H64000000,&H8C000000,0,0,0,0,100,100,0,0,1,3,4,5,60,60,0,1
Style: Box,RTD Mono,32,{ass_color(BONE)},{ass_color(BONE)},{ass_color(RED)},{ass_color(RED)},0,0,0,0,100,100,2,0,3,14,0,9,0,0,0,1
Style: Draw,RTD Mono,32,{ass_color(BONE)},{ass_color(BONE)},&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: Bug,Bebas Neue,46,{ass_color(BONE)},{ass_color(BONE)},&H40140E0B,&H40140E0B,0,0,0,0,100,100,2,0,3,10,0,7,0,0,0,1
Style: LT1,Bebas Neue,66,{ass_color(BONE)},{ass_color(BONE)},{ass_color(ACC)},{ass_color(ACC)},0,0,0,0,100,100,2,0,3,16,0,1,0,0,0,1
Style: Dlg,RTD Inter SB,50,{ass_color(BONE)},{ass_color(BONE)},&H00000000,&H8C000000,0,0,0,0,100,100,0,0,1,3,3,5,60,60,0,1
Style: LT2,RTD Inter SB,32,{ass_color(INK)},{ass_color(INK)},{ass_color(BONE)},{ass_color(BONE)},0,0,0,0,100,100,0,0,3,10,0,1,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    E = []
    # countdown, every frame (top-right, inside the platform-safe area)
    E.append(f"Dialogue: 5,{ts(0)},{ts(total + 1)},Box,,0,0,0,,{{\\an9\\pos(1040,150)}}{COUNTDOWN}")
    # fact tags + series bug (bug hides while a tag is up)
    tag_iv = []
    for k, a, b, tag in TAGS:
        ta, tb = T(spine_time(k, a)) - 0.06, T(spine_time(k, b))
        tag_iv.append((ta, tb))
        bg = {"CONFIRMED": CONF, "REPORTED": STEEL, "RUMOUR": RUM, "MY THEORY": None}[tag]
        if bg:
            E.append(f"Dialogue: 6,{ts(ta)},{ts(tb)},Box,,0,0,0,,{{\\an7\\pos(54,150)\\1c{ass_color(INK)}\\3c{ass_color(bg)}\\4c{ass_color(bg)}\\fad(133,100)}}{tag}")
        else:
            E.append(f"Dialogue: 6,{ts(ta)},{ts(tb)},Box,,0,0,0,,{{\\an7\\pos(54,150)\\1c{ass_color(BONE)}\\3c{ass_color(BONE)}\\4c&HFF000000&\\bord3\\fad(133,100)}}{{\\bord0\\3a&HFF&\\4a&HFF&}}  {tag}  ")
            # outline box for MY THEORY
            E.append(f"Dialogue: 6,{ts(ta)},{ts(tb)},Draw,,0,0,0,,{{\\an7\\pos(40,136)\\bord0\\shad0\\1a&HFF&\\3c{ass_color(BONE)}\\bord4\\fad(133,100)\\p1}}m 0 0 l 236 0 236 62 0 62{{\\p0}}")
    # bug
    t = cold_len
    pts = sorted(tag_iv)
    cur = t0
    for a, b in pts + [(total + 1, total + 1)]:
        if a - cur > 0.3:
            E.append(f"Dialogue: 4,{ts(cur)},{ts(a)},Bug,,0,0,0,,{{\\an7\\pos(54,138)\\fad(133,100)}}ROAD TO {{\\c{ass_color(ACC_HI)}}}DOOMSDAY")
        cur = max(cur, b)
    # lower third once (~0:15 into the episode)
    la, lb = t0 + 0.5, t0 + 4.1
    E.append(f"Dialogue: 7,{ts(la)},{ts(lb)},LT1,,0,0,0,,{{\\an1\\move(70,1150,70,1130,0,267)\\fad(267,200)}}{EP_TAG}")
    E.append(f"Dialogue: 7,{ts(la)},{ts(lb)},LT2,,0,0,0,,{{\\an1\\move(70,1210,70,1190,0,267)\\fad(267,200)}}Road to Doomsday")
    # armour wipes (6 frames, accent bar left->right) at block changes, incl. after cold open and before end card
    wipe_ts = [cold_len - 0.1, t0 - 0.1] + [T(spine_time(k, a)) - 0.16 for k, a in WIPES] + [T(spine_len + 1) - 0.1]
    for wt in wipe_ts:
        E.append(f"Dialogue: 9,{ts(wt)},{ts(wt + 0.2)},Draw,,0,0,0,,{{\\an7\\1c{ass_color(ACC)}\\bord0\\shad0\\move(-1300,0,1300,0)\\p1}}m 0 0 l 1200 0 1100 1920 -100 1920{{\\p0}}")
        E.append(f"Dialogue: 9,{ts(wt + 0.03)},{ts(wt + 0.2)},Draw,,0,0,0,,{{\\an7\\1c{ass_color(ACC_HI)}\\bord0\\shad0\\move(-1500,0,1100,0)\\p1}}m 0 0 l 60 0 -40 1920 -100 1920{{\\p0}}")
    # captions
    BK = breaks()
    # Whisper can stamp the last word before a break a little late (after the cut): a sentence-ending
    # word that starts < 0.3 s after a break, right after a word before it, belongs before the break
    for j in range(1, len(Wd)):
        w = Wd[j]
        for p, *_ in BK:
            if p <= w["s"] < p + 0.3 and Wd[j - 1]["s"] < p and w["w"][-1:] in ".?!":
                w["s"], w["e"] = max(Wd[j - 1]["e"], p - 0.25), p - 0.02
    for j, w in enumerate(Wd[:-1]):
        if any(w["s"] < p <= Wd[j + 1]["s"] for p, *_ in BK): w["brk"] = True
    bstarts = [T0 + p + D(p, incl=False) for p, *_ in BK]
    CH = caption_chunks(Wd)
    for ci, ch in enumerate(CH):
        a = T(ch[0]["s"])
        nx = T(CH[ci + 1][0]["s"]) if ci + 1 < len(CH) else 1e9
        b = min(max(T(ch[-1]["e"]) + 0.15, a + 0.7), nx - 0.02)
        b = min([b] + [bs - 0.02 for bs in bstarts if bs > a])
        words = [w["w"] for w in ch]
        txt = " ".join(words)
        if len(txt) > 22 and len(words) > 2:
            # two lines, balanced
            best = min(range(1, len(words)), key=lambda j: abs(len(" ".join(words[:j])) - len(" ".join(words[j:]))))
            lines = [words[:best], words[best:]]
        else: lines = [words]
        out = []
        for ln in lines:
            k = keyword_line(ln)
            out.append(" ".join((f"{{\\c{ass_color(GOLD)}}}{w}{{\\c{ass_color(BONE)}}}" if j == k else w) for j, w in enumerate(ln)))
        lay = layout_at((a + b) / 2)
        y = {"REEL": 985, "CLIP": 1430, "CARD": 1480}.get(lay, 1420)
        E.append(f"Dialogue: 3,{ts(a)},{ts(b)},Cap,,0,0,0,,{{\\an5\\pos(540,{y})\\fad(133,80)}}" + "\\N".join(out))
    # scene dialogue: subtitles in the film's own words (no keyword colour)
    for (p, d, kind, sa, sb, title), bs in zip(BK, bstarts):
        dl = [w for w in json.load(open(f"tmp/dlg_{os.path.basename(SRCS[kind][0])[:-4]}.json")) if (w["e"] > sa + 0.2 or w["s"] >= sa - 0.05) and w["s"] < sb - 0.1]
        dl = [dict(w, s=max(w["s"], sa)) for w in dl]
        dl = [dict(w, w=DLG_FIX.get(w["w"], w["w"])) for w in dl if w["e"] <= sb + 0.1]   # drop a word cut off by the break end ("Loki!")
        DC = caption_chunks(dl, 30)
        for ci, ch in enumerate(DC):
            a = bs + max(0.0, ch[0]["s"] - sa)
            nxt = DC[ci + 1][0]["s"] if ci + 1 < len(DC) else 1e9
            b = min(bs + min(ch[-1]["e"], sb) - sa + 0.35, bs + nxt - sa - 0.02, bs + d - 0.15)
            words = [w["w"] for w in ch]; txt = " ".join(words)
            if len(txt) > 22 and len(words) > 2:
                k = min(range(1, len(words)), key=lambda j: abs(len(" ".join(words[:j])) - len(" ".join(words[j:]))))
                txt = " ".join(words[:k]) + "\\N" + " ".join(words[k:])
            E.append(f"Dialogue: 3,{ts(a)},{ts(b)},Dlg,,0,0,0,,{{\\an5\\pos(540,1440)\\fad(120,120)}}" + txt)
    open("tmp/ep07.ass", "w", encoding="utf-8").write(hdr + "\n".join(E) + "\n")
    print(len(E), "ass events")

# ---------- 7. audio ----------
def load_wav(p):
    import wave
    w = wave.open(p); n = w.getnframes(); ch = w.getnchannels(); sr = w.getframerate()
    a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768
    a = a.reshape(-1, ch).mean(axis=1); assert sr == 48000, sr
    return a

def save_wav(p, a):
    import wave
    a = np.clip(a, -1, 1)
    st = np.stack([a, a], 1) if a.ndim == 1 else a
    w = wave.open(p, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(48000)
    w.writeframes((st * 32767).astype(np.int16).tobytes()); w.close()

def bed(total, sr=48000, seed=3):
    """dark, slow string-like pad: Dm - Bb - F - C, 8 s per chord, with a low pulse"""
    t = np.arange(int(total * sr)) / sr
    chords = [[38, 50, 53, 57], [34, 46, 50, 53], [41, 48, 53, 57], [36, 48, 52, 55]]
    out = np.zeros_like(t)
    per = 8.0
    rng = np.random.default_rng(seed)
    for ci in range(int(total / per) + 2):
        notes = chords[ci % 4]; st = ci * per - 1.0
        m = (t >= st) & (t < st + per + 2.0)
        tt = t[m] - st
        env = np.clip(tt / 1.8, 0, 1) * np.clip((per + 2.0 - tt) / 2.0, 0, 1)
        sig = np.zeros_like(tt)
        for n in notes:
            f = 440 * 2 ** ((n - 69) / 12)
            for det in (-0.12, 0.0, 0.13):
                ph = rng.uniform(0, 6.28)
                sig += np.sin(2 * np.pi * f * (1 + det / 100) * tt + ph) * 0.18 + np.sin(4 * np.pi * f * (1 + det / 100) * tt + ph) * 0.05
        out[m] += sig * env
    # low pulse on the beat (72 bpm)
    beat = 60 / 72
    ph = (t % beat) / beat
    out += np.sin(2 * np.pi * 36.7 * t) * np.exp(-ph * 9) * 0.5
    out /= np.max(np.abs(out)) + 1e-9
    return out

def sting(sr=48000):
    d = 3.0; t = np.arange(int(d * sr)) / sr
    boom = np.sin(2 * np.pi * (55 * np.exp(-t * 1.2) + 30) * t) * np.exp(-t * 2.2)
    rng = np.random.default_rng(7)
    noise = rng.standard_normal(len(t))
    # metallic shimmer: a few inharmonic partials
    shim = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * dcy) for f, dcy in ((1180, 2.5), (1730, 3.2), (2450, 4.0), (3120, 5.0))) * 0.25
    hit = noise * np.exp(-t * 30) * 0.4
    s = boom + shim + hit
    s[: int(0.004 * sr)] *= np.linspace(0, 1, int(0.004 * sr))
    return s / np.max(np.abs(s))

def clip_audio(kind, a, b, out):
    ff(["-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", SRCS[kind][0], "-vn", "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", out])
    return load_wav(out)

def active_rms(x, sr=48000):
    """RMS of the loud (speech) part of a signal"""
    hop = int(sr * 0.05); n = len(x) // hop
    r = np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(1) + 1e-12)
    db = 20 * np.log10(r); thr = np.percentile(db, 90) - 14
    return np.sqrt(np.mean(r[db > thr] ** 2))

def stage_audio():
    segs, t0, cold_len, spine_len = TL
    sr = 48000; total = segs[-1]["f1"] / FPS
    mix = np.zeros(int((total + 0.5) * sr))
    # cold open: the finale's own score, one continuous run under the three shots
    ca = clip_audio(COLD_KIND, COLD[0][0], COLD[0][0] + cold_len + 0.3, "tmp/cold.wav")[: int(cold_len * sr)]
    fl = int(0.02 * sr); ca[:fl] *= np.linspace(0, 1, fl); fo = int(0.25 * sr); ca[-fo:] *= np.linspace(1, 0.15, fo)
    mix[: len(ca)] += ca * 0.5
    # title sting
    st = sting(); i0 = int((cold_len - 0.05) * sr); mix[i0: i0 + len(st)] += st * 0.55
    # voice: the spine, split at every scene break and shifted past it
    # clarity (EP 07 note "increase the clarity of the audio a little"): rumble cut, light denoise,
    # less low-mid mud, presence + air lift, gentle compression so soft words stay forward
    VOICE_EQ = ("highpass=f=85,afftdn=nf=-30:nr=6,equalizer=f=280:t=q:w=1.1:g=-2.5,"
                "equalizer=f=3200:t=q:w=1.0:g=3,highshelf=f=8500:g=2,"
                "acompressor=threshold=-22dB:ratio=2.5:attack=8:release=120:makeup=1.5,alimiter=limit=0.95")
    ff(["-i", "tmp/spine.wav", "-af", VOICE_EQ, "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", "tmp/spine_clear.wav"])
    v = load_wav("tmp/spine_clear.wav")
    vref = active_rms(v)
    cuts = [0.0] + [p for p, *_ in breaks()] + [len(v) / sr]
    for a, b in zip(cuts[:-1], cuts[1:]):
        piece = v[int(a * sr): int(b * sr)].copy()
        f = int(0.01 * sr)
        if len(piece) > 2 * f: piece[:f] *= np.linspace(0, 1, f); piece[-f:] *= np.linspace(1, 0, f)
        o = int((t0 + a + D(a)) * sr); mix[o: o + len(piece)] += piece[: len(mix) - o]
    # scene breaks: the film's own sound, levelled to the voice
    duck = []
    for p, d, kind, sa, sb, title in breaks():
        x = clip_audio(kind, sa, sa + d, f"tmp/brk_{kind}.wav")
        x = x * min(4.0, (vref * 1.0) / (active_rms(x) + 1e-9)) * BRK_GAIN.get(kind, 1.0)
        fi, fo = int(0.12 * sr), int(0.35 * sr)
        x[:fi] *= np.linspace(0, 1, fi); x[-fo:] *= np.linspace(1, 0, fo)
        o = int((t0 + p + D(p, incl=False)) * sr); mix[o: o + len(x)] += x[: len(mix) - o]
        duck.append((o / sr, o / sr + d))
    # music bed under the voice (27 dB under), out during scene breaks, swelling into the end card
    b = bed(total - t0 + 0.5)
    vol = np.full(len(b), 10 ** (-27 / 20))
    te = segs[-1]["f0"] / FPS
    e0 = int((te - t0) * sr)
    ramp = np.linspace(10 ** (-27 / 20), 10 ** (-12 / 20), int(0.6 * sr))
    vol[e0: e0 + len(ramp)] = ramp[: len(vol[e0: e0 + len(ramp)])]; vol[e0 + len(ramp):] = 10 ** (-12 / 20)
    tt = np.arange(len(b)) / sr + t0
    g = np.ones(len(b))
    for a, z in duck:
        g = np.minimum(g, np.clip(np.maximum((a - tt) / 0.3, (tt - z) / 0.5), 0, 1))
    vol *= g
    fo = int(1.2 * sr); vol[-fo:] *= np.linspace(1, 0, fo)
    fi = int(1.0 * sr); vol[:fi] *= np.linspace(0, 1, fi)
    mix[int(t0 * sr): int(t0 * sr) + len(b)] += (b * vol)[: len(mix) - int(t0 * sr)]
    # end sting
    i0 = int(te * sr); mix[i0: i0 + len(st)] += st[: len(mix) - i0] * 0.45
    mix = mix[: int(total * sr)]
    save_wav("tmp/mix.wav", mix * 0.8)
    # two-pass loudnorm to -14 LUFS / -1.5 dBTP
    r = subprocess.run([FF, "-hide_banner", "-i", "tmp/mix.wav", "-af", "loudnorm=I=-14:TP=-2.0:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    _i = r.stderr.rfind("{"); js = json.loads(r.stderr[_i: r.stderr.find("}", _i) + 1])
    af = (f"loudnorm=I=-14:TP=-2.0:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
          f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    ff(["-i", "tmp/mix.wav", "-af", af + ",aresample=48000", "-c:a", "pcm_s16le", "tmp/mix_norm.wav"])
    print("audio ok", js["input_i"])

# ---------- 8. final ----------
def stage_final():
    fdir = os.path.abspath("fonts").replace("\\", "/").replace(":", r"\:")
    ass = os.path.abspath("tmp/ep07.ass").replace("\\", "/").replace(":", r"\:")
    master = "tmp/master.mp4"
    ff(["-i", "tmp/picture.mp4", "-i", "tmp/mix_norm.wav", "-vf", f"subtitles='{ass}':fontsdir='{fdir}'",
        "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-profile:v", "high", "-pix_fmt", "yuv420p",
        "-r", str(FPS), "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", "-shortest", master])
    # YouTube Shorts: highest quality (YouTube re-encodes anyway)
    ff(["-i", master, "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-profile:v", "high", "-level", "4.2", "-pix_fmt", "yuv420p",
        "-r", str(FPS), "-g", "15", "-bf", "2", "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", OUT_BASE + "_YouTubeShorts_9x16.mp4"])
    # Instagram Reels: capped bitrate so Instagram's re-encode keeps it sharp
    ff(["-i", master, "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-maxrate", "12M", "-bufsize", "24M", "-profile:v", "high", "-level", "4.2",
        "-pix_fmt", "yuv420p", "-r", str(FPS), "-g", "60", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", OUT_BASE + "_InstagramReels_9x16.mp4"])
    # phone preview (small)
    ff(["-i", master, "-vf", "scale=720:1280:flags=lanczos", "-c:v", "libx264", "-preset", "medium", "-b:v", "1500k", "-maxrate", "1800k", "-bufsize", "3M",
        "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", OUT_BASE + "_preview_phone.mp4"])
    print("final ->", OUT_BASE + "_*.mp4")

CUTS = build_cuts()
if __name__ == "__main__":
    st = sys.argv[1] if len(sys.argv) > 1 else "all"
    load_shots()
    if st in ("spine", "all"): stage_spine()
    TL = timeline()
    if st == "plan":
        for i, s in enumerate(TL[0]): print(i, s["layout"], f"{s['f0']/FPS:.2f}-{s['f1']/FPS:.2f}", round((s['f1']-s['f0'])/FPS, 2), s["arg"])
        tot = TL[0][-1]["f1"] / FPS
        share = {}
        for s in TL[0]: share[s["layout"]] = share.get(s["layout"], 0) + (s["f1"] - s["f0"]) / FPS
        print("cold", TL[2], "spine", round(TL[3], 2), "total", tot, {k: f"{v/tot*100:.0f}%" for k, v in share.items()})
    if st in ("segs", "all"): stage_segs()
    if st == "seg": stage_segs(only={int(x) for x in sys.argv[2].split(",")})
    if st in ("xf", "all"): stage_xf()
    if st in ("words", "all"): stage_words()
    if st in ("ass", "all"): stage_ass()
    if st in ("audio", "all"): stage_audio()
    if st in ("final", "all"): stage_final()
