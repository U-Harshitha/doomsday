"""Bleep the swear words (bitch, fuck) in the finished rant videos by replacing their audio track only.
python bleep.py [p1 p2 long]  -> rewrites ../Doomsday_Rant_*.mp4 audio from tmp/mix_*.wav (video stream copied untouched)"""
import json, re, subprocess, sys, wave, os, numpy as np, pod
BAD = re.compile(r"(fuck|bitch)", re.I)
SR = 48000

def windows(name):
    ws = [w for w in pod.out_words(name) if BAD.search(w["w"])]
    if name == "long": ws = [dict(w, s=pod.shift(w["s"]), e=pod.shift(w["e"])) for w in ws]
    return [(w["s"] - 0.06, w["e"] + 0.10, w["w"]) for w in ws]

def bleep(src, dst, wins):
    w = wave.open(src); ch = w.getnchannels(); a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32).reshape(-1, ch) / 32768
    for s, e, _ in wins:
        i, j = int(s * SR), int(e * SR); n = j - i; t = np.arange(n) / SR
        b = 0.28 * np.sin(2 * np.pi * 1000 * t); r = min(240, n // 4)
        env = np.ones(n); env[:r] = np.linspace(0, 1, r); env[-r:] = np.linspace(1, 0, r)
        a[i:j] = a[i:j] * (1 - env)[:, None] + (b * env)[:, None]
    o = wave.open(dst, "wb"); o.setnchannels(ch); o.setsampwidth(2); o.setframerate(SR)
    o.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes()); o.close()

for name, mixf, outs in [("p1", "tmp/mix_p1.wav", [("../Doomsday_Rant_Part1_9x16.mp4", "320k")]),
                         ("p2", "tmp/mix_p2.wav", [("../Doomsday_Rant_Part2_9x16.mp4", "320k")]),
                         ("long", "tmp/mix_longx.wav", [("../Doomsday_Rant_Long_16x9.mp4", "320k"), ("../Doomsday_Rant_Long_16x9_send.mp4", "192k")])]:
    if len(sys.argv) > 1 and name not in sys.argv[1:]: continue
    wins = windows(name); print(name, [(round(s, 2), wd) for s, e, wd in wins])
    clean = f"tmp/mix_{name}_clean.wav"; bleep(mixf, clean, wins)
    for out, br in outs:
        if not os.path.exists(out): continue
        tmp = out.replace(".mp4", ".tmp.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-i", clean, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", br,
                        "-shortest", "-movflags", "+faststart", tmp], check=True)
        os.replace(tmp, out); print("  bleeped", out)
