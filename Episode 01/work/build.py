"""Road to Doomsday - Episode 01 (Captain America) build.
Stages:  python build.py spine | gfx | segs | words | ass | audio | final | all
Run from this folder. Everything is driven by the tables below (CUTS, PLAN, COLD).
"""
import sys, os, json, subprocess, math, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import shutil
_WIN_FF = r"C:/Users/harsh/AppData/Local/Microsoft/WinGet/Packages/Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-9.1-full_build/bin/ffmpeg.exe"
FF = os.environ.get("FFMPEG") or shutil.which("ffmpeg") or _WIN_FF   # set FFMPEG=... on another machine if ffmpeg is not on PATH
ROOT = os.path.abspath("../..")
SRC = {1: f"{ROOT}/Captain America/rawfootage1.MP4", 2: f"{ROOT}/Captain America/rawfootage2.MP4"}
PACK = f"{ROOT}/Captain America/captain-america-scenepack.mp4"
XFORM = f"{ROOT}/Captain America/cap-transformation.MP4"
TRAILER = f"{ROOT}/avengers-doomsday-final-trailer-in-theaters-december-18-804-ytshorts.savetube.me.mp4"
FPS = 30
W, H = 1080, 1920
os.makedirs("tmp/segs", exist_ok=True); os.makedirs("tmp/gfx", exist_ok=True)

# ---------- brand ----------
INK, INK2, INK3 = "#0B0E14", "#141924", "#222938"
STEEL, BONE, GOLD, RED = "#A7B0C0", "#F1F3F7", "#F2B53A", "#D72631"
CONF, RUM = "#3DBE7A", "#F2C531"
ACC, ACC_HI = "#2B5FB8", "#6E9BEA"          # Ep 01 Captain America (shield blue)
COUNTDOWN = "17 DAYS TO DOOMSDAY"
F_BEBAS, F_XB, F_SB, F_MONO, F_MONOM = "fonts/BebasNeue-Regular.ttf", "fonts/RTD-InterXB.ttf", "fonts/RTD-InterSB.ttf", "fonts/RTD-Mono.ttf", "fonts/RTD-MonoM.ttf"
def font(p, s): return ImageFont.truetype(p, s)

def ff(args, **kw):
    r = subprocess.run([FF, "-hide_banner", "-v", "error", "-y"] + args, **kw)
    if r.returncode: raise SystemExit("ffmpeg failed: " + " ".join(map(str, args))[:600])

# ---------- 1. the spine: which bits of the two takes we keep ----------
# (take, first word start, last word start) -> looked up in the word list; raw seconds also accepted.
SPANS = [
    (1, 5.17, 11.63), (1, 12.81, 16.49), (1, 17.33, 20.95), (1, 21.65, 25.49), (1, 26.49, 28.29),
    (1, 29.23, 34.55), (1, 35.47, 40.43), (1, 40.91, 44.45), (1, 45.39, 49.37), (1, 50.05, 58.41),
    (1, 59.53, 60.19), (1, 61.01, 63.11), (1, 64.03, 66.59),
    (1, 74.07, 74.37),                      # "In the process"
    (1, (75.80, 78.83)),                    # "he gets a glimpse of his old life and Agent Carter" (2nd, clean attempt)
    (1, 79.73, 89.21), (1, 90.17, 93.99), (1, 94.77, 102.31), (1, 102.81, 105.55), (1, 106.29, 106.47),
    (1, 107.27, 114.05),
    (1, 114.65, 115.69), (1, 116.97, 118.27),   # "If Loki is at his door," + "the timeline must be in danger." (drops the stumble)
    (2, 5.66, 7.64), (2, 8.60, 10.44), (2, 11.44, 11.84), (2, 12.78, 17.54), (2, 18.50, 23.54),
]
PRE, POST, MAXGAP, KEEPGAP = 0.10, 0.17, 0.40, 0.12

def load_words(k):
    return json.load(open(f"tmp/rawfootage{k}.words.json", encoding="utf-8"))

def snap(t): return round(t * FPS) / FPS

_EN = {}
def energy(k):
    """10 ms RMS in dB for take k, plus a speech threshold"""
    if k not in _EN:
        import wave
        wp = f"tmp/rawfootage{k}.wav"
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
    for k, a, b in cuts:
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

# ---------- 2. shots ----------
def shots(prefix):
    return {int(l.split()[0]): (float(l.split()[1]), float(l.split()[2])) for l in open(f"tmp/{prefix}_shots.txt")}
PS, TS = None, None

REC = {  # user's screen recordings: path, usable length, crop (removes cursor / player text), tag, max slow-down
    "rec1": (f"{ROOT}/Captain America/screenrec1.mp4", 5.35, "crop=1642:880:0:100", "AVENGERS: ENDGAME (2019)", 1.0),
    "rec2": (f"{ROOT}/Captain America/screenrec2.mp4", 3.80, "crop=1426:804:0:76", "AVENGERS: INFINITY WAR (2018)", 1.0),
    "rec3": (f"{ROOT}/Captain America/screenrec3.mp4", 1.70, "crop=1572:840:0:20", "CAPTAIN AMERICA: THE FIRST AVENGER (2011)", 1.5),
}
SRCTAG = {
    "pack": None,  # per shot, see PACKSRC
    "trailer": "AVENGERS: DOOMSDAY \u2014 FINAL TRAILER",
    "xform": "CAPTAIN AMERICA: THE FIRST AVENGER (2011)",
}
PACKSRC = {
    0: "AVENGERS: ENDGAME (2019)", 2: "CAPTAIN AMERICA: THE FIRST AVENGER (2011)", 3: "AVENGERS: AGE OF ULTRON (2015)",
    6: "AVENGERS: ENDGAME (2019)", 7: "AVENGERS: ENDGAME (2019)", 8: "AVENGERS: ENDGAME (2019)", 9: "AVENGERS: ENDGAME (2019)",
    11: "AVENGERS: ENDGAME (2019)", 13: "AVENGERS: ENDGAME (2019)", 14: "THE AVENGERS (2012)", 16: "CAPTAIN AMERICA: CIVIL WAR (2016)",
    19: "CAPTAIN AMERICA: THE FIRST AVENGER (2011)", 20: "CAPTAIN AMERICA: THE WINTER SOLDIER (2014)",
    25: "CAPTAIN AMERICA: THE FIRST AVENGER (2011)", 29: "CAPTAIN AMERICA: THE FIRST AVENGER (2011)", 30: "AVENGERS: AGE OF ULTRON (2015)",
}

# ---------- 3. the plan over the spine ----------
# (take, source word time, layout, arg)
#  FACE: arg = "wide"/"tight";  REEL / CLIP: arg = ("pack"|"trailer"|"xform", shot#, offset into shot, keyword-for-CLIP)
#  CARD: arg = card name
PLAN = [
    (1, 5.17, "FACE", "wide"),
    (1, 9.43, "FACE", "tight"),
    (1, 12.81, "REEL", ("pack", 2, 0.1)),
    (1, 14.97, "REEL", ("trailer", 5, 0.05)),
    (1, 17.33, "CARD", "1943"),
    (1, 21.65, "FACE", "tight"),
    (1, 22.77, "CARD", "heart"),
    (1, 26.49, "CLIP", ("xform", 0, 0.6, "ONE SERUM LATER")),
    (1, 29.23, "REEL", ("pack", 29, 0.1)),
    (1, 31.95, "REEL", ("pack", 25, 0.05)),
    (1, 33.75, "REEL", ("pack", 19, 0.05)),
    (1, 35.47, "REEL", ("rec3", 0, 0.0)),
    (1, 37.87, "REEL", ("pack", 14, 0.05)),
    (1, 39.25, "REEL", ("pack", 3, 0.2)),
    (1, 41.97, "FACE", "tight"),
    (1, 43.35, "REEL", ("pack", 30, 0.05)),
    (1, 45.39, "REEL", ("pack", 20, 0.1)),
    (1, 50.05, "CLIP", ("pack", 16, 0.1, "THE AVENGERS, SPLIT")),
    (1, 52.77, "CARD", "infinity"),
    (1, 57.33, "CLIP", ("rec2", 0, 0.0, "THANOS WINS")),
    (1, 59.53, "CARD", "half"),
    (1, 61.01, "REEL", ("pack", 9, 0.1)),
    (1, 64.03, "REEL", ("pack", 0, 0.05)),
    (1, 65.51, "FACE", "tight"),
    (1, 74.07, "FACE", "wide"),
    (1, 75.80, "REEL", ("pack", 6, 0.05)),
    (1, 79.73, "CLIP", ("pack", 13, 0.2, "WORTHY")),
    (1, 81.69, "CLIP", ("pack", 11, 0.3, "AVENGERS, ASSEMBLE")),
    (1, 83.07, "FACE", "wide"),
    (1, 85.37, "REEL", ("pack", 8, 0.05)),
    (1, 90.17, "FACE", "tight"),
    (1, 91.81, "REEL", ("rec1", 0, 0.3)),
    (1, 94.77, "FACE", "tight"),
    (1, 96.75, "REEL", ("trailer", 19, 0.05)),
    (1, 99.39, "REEL", ("trailer", 16, 0.0)),
    (1, 101.51, "REEL", ("trailer", 0, 0.4)),
    (1, 102.81, "CARD", "loki"),
    (1, 106.29, "FACE", "tight"),
    (1, 107.27, "CARD", "branch1"),
    (1, 110.23, "CARD", "branch2"),
    (1, 114.65, "FACE", "wide"),
    (2, 5.66, "FACE", "tight"),
    (2, 8.60, "CARD", "russo"),
    (2, 11.44, "FACE", "tight"),
    (2, 12.78, "REEL", ("trailer", 102, 0.0)),
    (2, 14.40, "REEL", ("trailer", 8, 0.05)),
    (2, 18.50, "FACE", "wide"),
]
# armour wipes between blocks (spine anchors) + fact tags (take, from, to, TAG)
WIPES = [(1, 94.77), (2, 11.44)]
TAGS = [
    (1, 94.77, 106.0, "REPORTED"),
    (1, 107.27, 118.4, "MY THEORY"),
    (2, 8.60, 10.9, "REPORTED"),
    (2, 11.44, 17.9, "MY THEORY"),
]

# cold open (trailer) : (trailer audio start, video start, duration)
COLD = [(34.75, 34.75, 2.55), (43.85, 26.40, 1.50), (45.35, 45.35, 1.70)]
TITLE_D, END_D = 2.0, 3.0

def timeline():
    cuts, spine_len = CUTS
    cold_len = round(sum(c[2] for c in COLD) * FPS) / FPS
    t0 = cold_len + TITLE_D
    segs = []
    t = 0
    for (a, v, d) in COLD:
        segs.append(dict(start=t, end=t + d, layout="COLD", arg=(v,))); t += d
    segs[-1]["end"] = cold_len
    segs.append(dict(start=cold_len, end=t0, layout="CARD", arg="title"))
    starts = [max(0.0, spine_time(k, s) - 0.06) for (k, s, *_rest) in PLAN]
    starts[0] = 0.0
    for i, (k, s, lay, arg) in enumerate(PLAN):
        a = starts[i]; b = starts[i + 1] if i + 1 < len(PLAN) else spine_len
        segs.append(dict(start=t0 + a, end=t0 + b, layout=lay, arg=arg, spine=a))
    segs.append(dict(start=t0 + spine_len, end=t0 + spine_len + END_D, layout="CARD", arg="end"))
    # frame-snap
    for s in segs: s["f0"] = round(s["start"] * FPS); s["f1"] = round(s["end"] * FPS)
    # clip longer than its shot -> split, remainder goes to a tight face
    def cap(s):
        """frames this clip segment can hold from its shot (offset may slide back to the shot start)"""
        if s["layout"] not in ("REEL", "CLIP") or s["arg"][0] not in ("pack", "trailer", "rec1", "rec2", "rec3"): return 10 ** 9
        if s["arg"][0] in REC: return int((REC[s["arg"][0]][1] - s["arg"][2]) * REC[s["arg"][0]][4] * FPS)
        sh = (PS if s["arg"][0] == "pack" else TS)[s["arg"][1]]
        return int((sh[1] - sh[0] - 0.08) * FPS)
    def fit(s):
        """slide the in-point back if needed so the clip stays inside its shot"""
        if cap(s) == 10 ** 9 or s["arg"][0] in REC: return
        sh = (PS if s["arg"][0] == "pack" else TS)[s["arg"][1]]
        n = (s["f1"] - s["f0"]) / FPS
        off = min(s["arg"][2], max(0.0, sh[1] - sh[0] - 0.06 - n))
        s["arg"] = (s["arg"][0], s["arg"][1], off) + tuple(s["arg"][3:])
    out = []
    i = 0
    while i < len(segs):
        s = segs[i]
        n = s["f1"] - s["f0"]; c = cap(s)
        if n > c:
            rem = n - c
            nxt = segs[i + 1] if i + 1 < len(segs) else None
            # a short overflow is handed to the next segment instead of flashing the face for a moment
            if rem < 0.95 * FPS and nxt is not None and nxt["layout"] != "COLD" and (nxt["f1"] - nxt["f0"] + rem) <= cap(nxt):
                s["f1"] -= rem; nxt["f0"] -= rem
                if "spine" in nxt: nxt["spine"] -= rem / FPS
            else:
                s2 = dict(s); s2.update(layout="FACE", arg="tight", f0=s["f0"] + c, spine=s["spine"] + c / FPS)
                s["f1"] = s["f0"] + c
                fit(s); out += [s, s2]; i += 1; continue
        fit(s); out.append(s); i += 1
    # any face shorter than 0.9 s left over: give it to its neighbour if that neighbour can hold it
    j = 1
    while j < len(out) - 1:
        s = out[j]
        if s["layout"] == "FACE" and s["f1"] - s["f0"] < 0.9 * FPS:
            p, q = out[j - 1], out[j + 1]
            n = s["f1"] - s["f0"]
            if q["layout"] in ("FACE", "CARD") or (q["f1"] - q["f0"] + n) <= cap(q):
                q["f0"] = s["f0"]
                if "spine" in q: q["spine"] = s["spine"]
                fit(q); out.pop(j); continue
            if p["layout"] in ("FACE", "CARD") or (p["f1"] - p["f0"] + n) <= cap(p):
                p["f1"] = s["f1"]; fit(p); out.pop(j); continue
        j += 1
    return out, t0, cold_len, spine_len

# ---------- 4. graphics ----------
def grid_bg(h=H, w=W):
    im = Image.new("RGB", (w, h), INK); d = ImageDraw.Draw(im)
    step = 86
    for x in range(0, w + 1, step): d.line([(x, 0), (x, h)], fill=INK3, width=1)
    for y in range(0, h + 1, step): d.line([(0, y), (w, y)], fill=INK3, width=1)
    # soft vignette: grid fades out toward the edges
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.sqrt(((xx - w / 2) / (w * 0.62)) ** 2 + ((yy - h / 2) / (h * 0.62)) ** 2)
    m = np.clip(1.25 - r, 0, 1) ** 0.8
    a = np.asarray(im).astype(np.float32); base = np.asarray(Image.new("RGB", (w, h), INK)).astype(np.float32)
    return Image.fromarray((base + (a - base) * m[..., None]).astype(np.uint8))

def text_c(d, xy, s, f, fill, anchor="mm", spacing=0, tracking=0):
    if tracking:
        total = sum(d.textlength(ch, font=f) for ch in s) + tracking * (len(s) - 1)
        x = xy[0] - total / 2 if anchor[0] == "m" else xy[0]
        for ch in s:
            d.text((x, xy[1]), ch, font=f, fill=fill, anchor="l" + anchor[1]); x += d.textlength(ch, font=f) + tracking
    else:
        d.text(xy, s, font=f, fill=fill, anchor=anchor)

def src_tag(label):
    f = font(F_MONOM, 28)
    tw = int(ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(label, font=f))
    im = Image.new("RGBA", (tw + 44, 52), (11, 14, 20, 205)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 7, 51], fill=ACC_HI)
    d.text((26, 27), label, font=f, fill=BONE, anchor="lm")
    return im

def clip_geom(kind, where):
    """returns (clip w, h, y) for a 1080-wide fit, never cropped"""
    ar = {"pack": 1920 / 1080, "trailer": 1920 / 804, "xform": 1920 / 884, "rec1": 1642 / 880, "rec2": 1426 / 804, "rec3": 1572 / 840}[kind]
    ch = int(round(W / ar / 2) * 2)
    cy = 540 if where == "REEL" else 960
    return W, ch, int(cy - ch / 2) // 2 * 2

def bg_reel(kind, label):
    im = grid_bg(900)
    full = Image.new("RGB", (W, H), INK); full.paste(im, (0, 0))
    d = ImageDraw.Draw(full)
    cw, ch, cy = clip_geom(kind, "REEL")
    d.rectangle([0, cy - 3, W, cy + ch + 2], fill="#000000")
    d.rectangle([0, 896, W, 903], fill=ACC)
    return full

def bg_clip(kind, label, keyword):
    im = grid_bg().convert("RGBA"); d = ImageDraw.Draw(im)
    cw, ch, cy = clip_geom(kind, "CLIP")
    d.rectangle([0, cy - 3, W, cy + ch + 2], fill="#000000")
    t = src_tag(label); im.paste(t, (36, cy + ch + 16), t)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
    if keyword:
        f = font(F_BEBAS, 132 if len(keyword) < 16 else 108)
        text_c(ld, (W // 2, cy - 110), keyword, f, BONE, tracking=4)
        ld.rectangle([W // 2 - 60, cy - 36, W // 2 + 60, cy - 30], fill=ACC_HI)
    return im.convert("RGB"), layer

def card(name):
    """returns (background RGB, animated text layer RGBA)"""
    bg = grid_bg(); L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    B = lambda s: font(F_BEBAS, s); M = lambda s: font(F_MONO, s); SB = lambda s: font(F_SB, s); XB = lambda s: font(F_XB, s)
    cx = W // 2
    if name == "title":
        text_c(d, (120, 640), "EP 01 / 17", M(44), ACC_HI, anchor="lm", tracking=6)
        d.text((112, 700), "CAPTAIN", font=B(250), fill=BONE, anchor="lt")
        d.text((112, 920), "AMERICA", font=B(250), fill=BONE, anchor="lt")
        d.rectangle([120, 1170, 300, 1178], fill=ACC)
        d.multiline_text((120, 1210), "Why is the first Avenger\ncoming back for Doomsday?", font=SB(50), fill=STEEL, spacing=14)
    elif name == "1943":
        text_c(d, (cx, 610), "BROOKLYN, NEW YORK", M(40), ACC_HI, tracking=6)
        text_c(d, (cx, 820), "1943", B(400), BONE, tracking=8)
        d.rectangle([cx - 70, 1010, cx + 70, 1017], fill=ACC)
        text_c(d, (cx, 1095), "A kid who keeps getting", SB(54), STEEL)
        text_c(d, (cx, 1165), "rejected by the army.", SB(54), STEEL)
    elif name == "heart":
        text_c(d, (cx, 560), "WHY ERSKINE PICKED HIM", M(36), ACC_HI, tracking=5)
        d.text((cx, 690), "\u201C", font=B(200), fill=ACC_HI, anchor="mm")
        for i, ln in enumerate(["NOT FOR HIS", "STRENGTH.", "FOR HIS"]):
            text_c(d, (cx, 830 + i * 122), ln, B(140), BONE, tracking=4)
        text_c(d, (cx, 830 + 3 * 122), "HEART.", B(140), GOLD, tracking=4)
    elif name == "infinity":
        text_c(d, (cx, 470), "AVENGERS: INFINITY WAR (2018)", M(34), STEEL, tracking=3)
        def node(x, y, s, col=STEEL, txt=BONE, w=300, f=None):
            f = f or XB(42)
            d.rectangle([x - w // 2, y - 50, x + w // 2, y + 50], fill=INK2, outline=col, width=5)
            d.text((x, y), s, font=f, fill=txt, anchor="mm")
        node(cx, 640, "STEVE ROGERS", ACC_HI, w=460)
        d.rectangle([cx - 3, 690, cx + 3, 760], fill=ACC_HI)
        d.rectangle([200, 757, 880, 763], fill=ACC_HI)
        for x in (200, 540, 880): d.rectangle([x - 3, 760, x + 3, 820], fill=ACC_HI)
        node(200, 870, "WAKANDA", w=290); node(540, 870, "HULK", w=290); node(880, 870, "THOR", w=290)
        text_c(d, (cx, 990), "+ MANY MORE", M(36), STEEL, tracking=4)
        for y in range(1040, 1160, 24): d.rectangle([cx - 3, y, cx + 3, y + 12], fill=GOLD)
        node(cx, 1230, "THANOS", GOLD, w=460, f=B(90))
        text_c(d, (cx, 1330), "THEY ALL LOSE", M(36), GOLD, tracking=5)
    elif name == "half":
        text_c(d, (cx, 600), "THE SNAP", M(40), ACC_HI, tracking=8)
        text_c(d, (cx, 830), "HALF", B(380), BONE, tracking=10)
        # half of a row of dots fades out
        for i in range(10):
            x = cx - 405 + i * 90
            if i < 5: d.ellipse([x - 26, 1060 - 26, x + 26, 1060 + 26], fill=BONE)
            else: d.ellipse([x - 26, 1060 - 26, x + 26, 1060 + 26], outline=INK3, width=4)
        text_c(d, (cx, 1180), "of all life. Gone.", SB(58), STEEL)
    elif name == "loki":
        text_c(d, (cx, 560), "THE NEW ENDGAME SCENE", M(36), ACC_HI, tracking=5)
        text_c(d, (cx, 760), "LOKI", B(330), "#6CC889", tracking=10)
        text_c(d, (cx, 945), "IN HIS TVA OUTFIT", B(110), BONE, tracking=4)
        d.rectangle([cx - 70, 1020, cx + 70, 1027], fill=ACC)
        text_c(d, (cx, 1100), "at Steve and Peggy's door,", SB(52), STEEL)
        text_c(d, (cx, 1166), "offering her help.", SB(52), STEEL)
    elif name in ("branch1", "branch2"):
        text_c(d, (cx, 430), "THE TIMELINES", M(38), ACC_HI, tracking=8)
        x0 = 330
        d.rectangle([x0 - 4, 560, x0 + 4, 1360], fill=ACC_HI)
        d.rectangle([x0 - 150, 470, x0 + 150, 548], fill=INK2, outline=STEEL, width=4)
        d.text((x0, 509), "LOKI", font=B(66), fill="#6CC889", anchor="mm")
        d.text((x0 + 40, 600), "holds them together", font=SB(40), fill=STEEL, anchor="lm")
        d.text((x0 - 24, 1380), "SACRED TIMELINE", font=M(30), fill=STEEL, anchor="rt") if False else None
        text_c(d, (x0, 1400), "SACRED TIMELINE", M(30), STEEL)
        for yy, lab in ((760, "1945"), (980, "2012"), (1200, "2023")):
            d.ellipse([x0 - 16, yy - 16, x0 + 16, yy + 16], fill=INK, outline=ACC_HI, width=5)
            d.text((x0 - 40, yy), lab, font=M(32), fill=BONE, anchor="rm")
        if name == "branch2":
            # dashed gold branch out of 2023 back to 1945 -> Steve's own timeline
            pts = [(x0, 1200), (520, 1080), (680, 940), (760, 830), (790, 770)]
            for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
                n = int(math.hypot(xb - xa, yb - ya) / 22)
                for j in range(0, n, 2):
                    p = (xa + (xb - xa) * j / n, ya + (yb - ya) * j / n); q = (xa + (xb - xa) * (j + 1) / n, ya + (yb - ya) * (j + 1) / n)
                    d.line([p, q], fill=GOLD, width=8)
            d.rectangle([790 - 200, 660, 790 + 200, 770], fill=INK2, outline=GOLD, width=5)
            d.text((790, 700), "STEVE + PEGGY", font=XB(40), fill=BONE, anchor="mm")
            d.text((790, 745), "a timeline of its own", font=SB(30), fill=GOLD, anchor="mm")
    elif name == "russo":
        text_c(d, (cx, 560), "ANTHONY RUSSO, DIRECTOR", M(36), ACC_HI, tracking=5)
        d.text((cx, 690), "\u201C", font=B(200), fill=ACC_HI, anchor="mm")
        for i, ln in enumerate(["THIS MOMENT", "IS WHERE", "DOOMSDAY", "WAS BORN."]):
            text_c(d, (cx, 830 + i * 122), ln, B(140), GOLD if ln == "DOOMSDAY" else BONE, tracking=4)
    elif name == "end":
        text_c(d, (cx, 600), "TOMORROW  \u00B7  EP 02 / 17", M(40), ACC_HI, tracking=6)
        text_c(d, (cx, 800), "SAM", B(300), BONE, tracking=10)
        text_c(d, (cx, 1010), "& BUCKY", B(200), BONE, tracking=8)
        d.rectangle([cx - 70, 1130, cx + 70, 1137], fill=ACC)
        text_c(d, (cx, 1215), "Follow so you don't miss a day.", SB(48), STEEL)
        text_c(d, (cx, 1300), "ROAD TO DOOMSDAY", B(70), BONE, tracking=6)
    return bg, L

def stage_gfx():
    for n in ["title", "1943", "heart", "infinity", "half", "loki", "branch1", "branch2", "russo", "end"]:
        bg, L = card(n); bg.save(f"tmp/gfx/card_{n}_bg.png"); L.save(f"tmp/gfx/card_{n}_tx.png")
    print("cards ok")

# ---------- 5. render segments ----------
def clip_src(kind, shot, off):
    if kind == "pack": return PACK, PS[shot][0] + off, PACKSRC[shot]
    if kind == "trailer": return TRAILER, TS[shot][0] + off, SRCTAG["trailer"]
    if kind in REC: return REC[kind][0], off, REC[kind][3]
    return XFORM, off, SRCTAG["xform"]

def pre(kind, dur, off):
    """per-source filter prefix (rotation / crop / slow-down) and how much source to read"""
    if kind == "xform": return "transpose=2,", dur + 0.5
    if kind in REC:
        path, ln, crop, tag, mx = REC[kind]
        slow = min(mx, max(1.0, dur / max(0.1, ln - off)))
        return f"{crop},setpts=PTS*{slow:.4f},", dur / slow + 0.5
    return "", dur + 0.5

def render(i, s):
    n = s["f1"] - s["f0"]; dur = n / FPS
    out = f"tmp/segs/{i:03d}.mp4"
    enc = ["-frames:v", str(n), "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-pix_fmt", "yuv420p", "-an", out]
    lay, arg = s["layout"], s["arg"]
    sp = s.get("spine", 0)
    face_in = ["-ss", f"{sp:.4f}", "-t", f"{dur + 0.5:.3f}", "-i", "tmp/spine.mp4"]
    if lay == "FACE":
        if arg == "tight":
            vf = "[0:v]crop=900:1600:80:120,scale=1080:1920:flags=lanczos,setsar=1[v]"
        else:
            vf = "[0:v]setsar=1[v]"
        ff(face_in + ["-filter_complex", vf, "-map", "[v]"] + enc)
    elif lay == "REEL":
        kind, shot, off = arg[0], arg[1], arg[2]
        f, t, label = clip_src(kind, shot, off)
        bgp = f"tmp/gfx/reel_{i:03d}.png"; bg_reel(kind, label).save(bgp)
        cw, ch, cy = clip_geom(kind, "REEL")
        rot, tin = pre(kind, dur, off)
        g = (f"[1:v]{rot}fps={FPS},scale={cw}:{ch}:flags=lanczos,setsar=1[c];"
             f"[0:v]crop=1080:1020:0:500,setsar=1[fc];"
             f"[2:v]format=yuv420p[bg];[bg][c]overlay=0:{cy}[b1];[b1][fc]overlay=0:900[v]")
        ff(face_in + ["-ss", f"{t:.4f}", "-t", f"{tin:.3f}", "-i", f, "-loop", "1", "-t", f"{dur + 0.5:.3f}", "-i", bgp,
            "-filter_complex", g, "-map", "[v]"] + enc)
    elif lay in ("CLIP", "COLD"):
        if lay == "COLD":
            kind, f, t, label, kw = "trailer", TRAILER, arg[0], SRCTAG["trailer"], None
        else:
            kind, shot, off, kw = arg
            f, t, label = clip_src(kind, shot, off)
        bg, layer = bg_clip(kind, label, kw)
        if lay == "COLD":
            ld = ImageDraw.Draw(layer)
            text_c(ld, (W // 2, 520), "THE MAN WHO WASN'T", font(F_BEBAS, 118), BONE, tracking=4)
            text_c(ld, (W // 2, 630), "SUPPOSED TO COME BACK", font(F_BEBAS, 118), GOLD, tracking=4)
        bgp, lp = f"tmp/gfx/clip_{i:03d}.png", f"tmp/gfx/clipL_{i:03d}.png"
        bg.save(bgp); layer.save(lp)
        cw, ch, cy = clip_geom(kind, "CLIP")
        rot, tin = pre(kind, dur, 0 if lay == "COLD" else off)
        anim = "1" if (lay == "CLIP" or i == 0) else "0"
        g = (f"[0:v]{rot}fps={FPS},scale={cw}:{ch}:flags=lanczos,setsar=1[c];[1:v]format=yuv420p[bg];[bg][c]overlay=0:{cy}[b1];"
             f"[2:v]format=rgba,fade=t=in:st=0:d=0.267:alpha={anim}[L];[b1][L]overlay=0:'if({anim},max(0,20-75*t),0)'[v]")
        ff(["-ss", f"{t:.4f}", "-t", f"{tin:.3f}", "-i", f, "-loop", "1", "-t", f"{dur + 0.5:.3f}", "-i", bgp,
            "-loop", "1", "-t", f"{dur + 0.5:.3f}", "-i", lp, "-filter_complex", g, "-map", "[v]"] + enc)
    elif lay == "CARD":
        import comic
        comic.render_card(arg, n, out, FF)          # animated comic-book card
    return out

def stage_segs(only=None):
    segs, *_ = TL
    lst = []
    for i, s in enumerate(segs):
        if only is None or i in only:
            render(i, s); print(f"seg {i:03d} {s['layout']:5s} {s['f0']/FPS:7.2f}-{s['f1']/FPS:7.2f} {s['arg']}", flush=True)
        lst.append(f"file 'segs/{i:03d}.mp4'")
    open("tmp/concat.txt", "w").write("\n".join(lst))
    ff(["-f", "concat", "-safe", "0", "-i", "tmp/concat.txt", "-c", "copy", "tmp/picture.mp4"])

# ---------- 6. captions from a fresh transcription of the spine ----------
FIX = {"buggy": "Bucky", "hydra": "HYDRA", "seven": "70", "seventy": "70", "endgame": "Endgame",
       "infinity": "Infinity", "red": "Red", "skull": "Skull", "tesseract": "Tesseract", "avengers": "Avengers", "avenger": "Avenger",
       "tva": "TVA", "ai": "AI", "earth": "Earth", "low": "Loki", "loki's": "Loki's", "sheil": "S.H.I.E.L.D.", "asian": "Agent", "there": "them", "alive,": "alive"}
def stage_words():
    from faster_whisper import WhisperModel
    m = WhisperModel("small.en", device="cpu", compute_type="int8")
    segs, info = m.transcribe("tmp/spine.wav", word_timestamps=True, vad_filter=False, beam_size=5, condition_on_previous_text=False,
                              initial_prompt="Road to Doomsday. Captain America, Steve Rogers, Peggy, Agent Carter, Bucky, HYDRA, S.H.I.E.L.D., Red Skull, Tesseract, Ultron, Thanos, Wakanda, Loki, TVA, Anthony Russo, Sam Wilson, multiverse.")
    Wd = [dict(w=w.word.strip(), s=round(w.start, 3), e=round(w.end, 3), p=round(w.probability, 2)) for s in segs for w in s.words]
    json.dump(Wd, open("tmp/spine.words.json", "w", encoding="utf-8"), ensure_ascii=False)
    print(" ".join(w["w"] for w in Wd))

STOP = set("the a an of to in on and but or for with his her he she it its is was are be been by from at as that this they them their we you i my me our so then when where who not just one all".split())
KEY = ["Steve", "Rogers", "Captain", "America", "Brooklyn", "1943", "serum", "Arctic", "Bucky", "HYDRA", "Thanos", "Wakanda", "Loki", "Peggy",
       "Carter", "Doomsday", "Endgame", "Infinity", "Ultron", "TVA", "Russo", "multiverse", "theory", "heart", "Avengers", "Sam", "Wilson",
       "70", "S.H.I.E.L.D.", "hammer", "dance", "timeline", "timelines", "danger", "September", "stay", "December", "Avenger", "Tesseract", "Hulk", "Thor"]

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
        if w["w"][-1:] in ".?!": sents.append(cur); cur = []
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
            if chunks and L(cur) < 7 and L(chunks[-1]) + 1 + L(cur) <= MAXC + 6 and chunks[-1][-1]["w"][-1:] not in ".?!":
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
    Wd = M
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
        ta, tb = t0 + spine_time(k, a) - 0.06, t0 + spine_time(k, b)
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
    la, lb = t0 + 1.0, t0 + 5.2
    E.append(f"Dialogue: 7,{ts(la)},{ts(lb)},LT1,,0,0,0,,{{\\an1\\move(70,1150,70,1130,0,267)\\fad(267,200)}}EP 01 \u00B7 CAPTAIN AMERICA")
    E.append(f"Dialogue: 7,{ts(la)},{ts(lb)},LT2,,0,0,0,,{{\\an1\\move(70,1210,70,1190,0,267)\\fad(267,200)}}Road to Doomsday")
    # armour wipes (6 frames, accent bar left->right) at block changes, incl. after cold open and before end card
    wipe_ts = [cold_len - 0.1, t0 - 0.1] + [t0 + spine_time(k, a) - 0.16 for k, a in WIPES] + [t0 + spine_len - 0.1]
    for wt in wipe_ts:
        E.append(f"Dialogue: 9,{ts(wt)},{ts(wt + 0.2)},Draw,,0,0,0,,{{\\an7\\1c{ass_color(ACC)}\\bord0\\shad0\\move(-1300,0,1300,0)\\p1}}m 0 0 l 1200 0 1100 1920 -100 1920{{\\p0}}")
        E.append(f"Dialogue: 9,{ts(wt + 0.03)},{ts(wt + 0.2)},Draw,,0,0,0,,{{\\an7\\1c{ass_color(ACC_HI)}\\bord0\\shad0\\move(-1500,0,1100,0)\\p1}}m 0 0 l 60 0 -40 1920 -100 1920{{\\p0}}")
    # captions
    CH = caption_chunks(Wd)
    for ci, ch in enumerate(CH):
        a = t0 + ch[0]["s"]
        nx = t0 + CH[ci + 1][0]["s"] if ci + 1 < len(CH) else 1e9
        b = min(max(t0 + ch[-1]["e"] + 0.15, a + 0.7), nx - 0.02)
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
    # end-card line timing for captions is handled by the word list itself
    open("tmp/ep01.ass", "w", encoding="utf-8").write(hdr + "\n".join(E) + "\n")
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

def stage_audio():
    segs, t0, cold_len, spine_len = TL
    sr = 48000; total = segs[-1]["f1"] / FPS
    mix = np.zeros(int((total + 0.5) * sr))
    # cold open: trailer audio
    ff(["-i", TRAILER, "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", "tmp/trailer.wav"])
    tr = load_wav("tmp/trailer.wav")
    pos = 0.0
    for (aa, vv, dd) in COLD:
        chunk = tr[int(aa * sr): int((aa + dd) * sr)].copy()
        fl = int(0.012 * sr); chunk[:fl] *= np.linspace(0, 1, fl); chunk[-fl:] *= np.linspace(1, 0, fl)
        mix[int(pos * sr): int(pos * sr) + len(chunk)] += chunk * 1.0; pos += dd
    # title sting
    st = sting(); i0 = int((cold_len - 0.05) * sr); mix[i0: i0 + len(st)] += st * 0.55
    # voice
    v = load_wav("tmp/spine.wav"); i0 = int(t0 * sr); mix[i0: i0 + len(v)] += v * 1.0
    # music bed under the voice (approx 22 dB under), swelling into the end card
    b = bed(total - t0 + 0.5)
    vol = np.full(len(b), 10 ** (-27 / 20))
    e0 = int((spine_len) * sr)
    ramp = np.linspace(10 ** (-27 / 20), 10 ** (-12 / 20), int(0.6 * sr))
    vol[e0: e0 + len(ramp)] = ramp[: len(vol[e0: e0 + len(ramp)])]; vol[e0 + len(ramp):] = 10 ** (-12 / 20)
    fo = int(1.2 * sr); vol[-fo:] *= np.linspace(1, 0, fo)
    fi = int(1.0 * sr); vol[:fi] *= np.linspace(0, 1, fi)
    mix[int(t0 * sr): int(t0 * sr) + len(b)] += (b * vol)[: len(mix) - int(t0 * sr)]
    # end sting
    i0 = int((t0 + spine_len) * sr); mix[i0: i0 + len(st)] += st[: len(mix) - i0] * 0.45
    mix = mix[: int(total * sr)]
    save_wav("tmp/mix.wav", mix * 0.8)
    # two-pass loudnorm to -14 LUFS / -1.5 dBTP
    r = subprocess.run([FF, "-hide_banner", "-i", "tmp/mix.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    _i = r.stderr.rfind("{"); js = json.loads(r.stderr[_i: r.stderr.find("}", _i) + 1])
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
          f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    ff(["-i", "tmp/mix.wav", "-af", af + ",aresample=48000", "-c:a", "pcm_s16le", "tmp/mix_norm.wav"])
    print("audio ok", js["input_i"])

# ---------- 8. final ----------
def stage_final(out=None):
    out = out or f"{ROOT}/Episode 01/EP01_CaptainAmerica_FINAL_9x16.mp4"
    fdir = os.path.abspath("fonts").replace("\\", "/").replace(":", "\\:")
    ass = os.path.abspath("tmp/ep01.ass").replace("\\", "/").replace(":", "\\:")
    ff(["-i", "tmp/picture.mp4", "-i", "tmp/mix_norm.wav", "-vf", f"subtitles='{ass}':fontsdir='{fdir}'",
        "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-profile:v", "high", "-pix_fmt", "yuv420p",
        "-r", str(FPS), "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", "-shortest", out])
    print("final ->", out)

CUTS = build_cuts()
if __name__ == "__main__":
    st = sys.argv[1] if len(sys.argv) > 1 else "all"
    PS, TS = shots("pack"), shots("trailer")
    TS[101] = (5.30, 7.25)   # Steve + Peggy (hand-checked; detector missed the cut)
    TS[102] = (7.55, 9.32)   # Steve at the door
    if st in ("spine", "all"): stage_spine()
    TL = timeline()
    if st == "plan":
        for i, s in enumerate(TL[0]): print(i, s["layout"], f"{s['f0']/FPS:.2f}-{s['f1']/FPS:.2f}", round((s['f1']-s['f0'])/FPS, 2), s["arg"])
        print("cold", TL[2], "spine", TL[3], "total", TL[0][-1]["f1"] / FPS)
    if st in ("gfx", "all"): stage_gfx()
    if st in ("segs", "all"): stage_segs()
    if st == "seg": stage_segs(only={int(x) for x in sys.argv[2].split(",")})
    if st in ("words", "all"): stage_words()
    if st in ("ass", "all"): stage_ass()
    if st in ("audio", "all"): stage_audio()
    if st in ("final", "all"): stage_final()
