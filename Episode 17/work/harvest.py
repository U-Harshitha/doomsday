"""Lift clean movie clips out of earlier finished episodes.

YouTube refuses downloads from the cloud machine this episode was built on, so clips that earlier
episodes already used full screen (CLIP / BREAK layout: the whole frame sits between two black
rules, with captions, tags and keywords outside it) are cut back out of those finals.
The clip rectangle is found from the black rules; the first/last frames are trimmed so no
crossfade or wipe from the old edit survives.

usage: python harvest.py            -> ../../Doom/harvest/<name>.mp4 (+ a still for checking)
"""
import os, subprocess, shutil
import numpy as np

FF = os.environ.get("FFMPEG") or shutil.which("ffmpeg")
ROOT = os.path.abspath("../..")
OUT = f"{ROOT}/Doom/harvest"
E07 = f"{ROOT}/Episode 07/EP07_Loki_YouTubeShorts_9x16.mp4"
E08 = f"{ROOT}/Episode 08/EP08_AntMan_Kang_YouTubeShorts_9x16.mp4"
# name: (final, start, end in the final, keep sound, the source's aspect ratio as that episode's SRCS had it)   times from that episode's README timeline
H = {
    "loki_hands": (E07, 10.30, 13.07, False, 1920 / 1012),   # Loki S2 finale: the multiverse in his hands
    "tva":        (E07, 63.17, 64.60, False, 16 / 9),   # Loki S1: Time Variance Authority
    "sacred":     (E07, 64.60, 67.50, False, 16 / 9),   # Loki S1: the Sacred Timeline
    "hwr":        (E07, 99.77, 101.90, False, 1920 / 804),  # Loki S1E6: He Who Remains
    "born":       (E07, 112.70, 114.63, False, 1920 / 1012), # Loki S2 finale: the multiverse is born
    "slip":       (E07, 114.63, 117.07, False, 1280 / 582), # Loki S2E1: time-slipping
    "loom":       (E07, 117.07, 119.97, False, 1280 / 582), # Loki S2E4: the Temporal Loom
    "dying":      (E07, 129.37, 131.03, False, 1920 / 1012), # Loki S2 finale: every dying timeline (ends before an old caption)
    "godbreak":   (E07, 133.30, 142.60, True, 1920 / 1012),  # Loki S2 finale scene with its own sound
    "council":    (E08, 74.07, 76.47, False, 1920 / 804),   # Quantumania mid-credits: Council of Kangs
    "heist":      (E08, 47.85, 49.43, False, 1280 / 532),   # Endgame: the time-heist idea (starts after an old caption)
}
HEAD, TAIL = 0.34, 0.04            # skip the old crossfade / wipe at the head
BRK_HEAD, BRK_TAIL = 0.45, 0.10    # breaks start with a 12-frame fade from black

def frame(path, t):
    raw = subprocess.run([FF, "-v", "error", "-ss", f"{t:.3f}", "-i", path, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(1920, 1080, 3).astype(np.int16)

def clip_rect(path, a, b):
    """rows of the clip: between the black rule above (4 px) and below (3-4 px)"""
    tops, bots = [], []
    for t in np.linspace(a + 0.5, b - 0.3, 3):
        f = frame(path, t)
        black = (f.max(axis=2).max(axis=1) < 14)                      # whole row (near) black
        rows = np.where(black[400:1500])[0] + 400
        # group consecutive rows; the clip lies between the first group ending above 960 and the first group starting below 960
        groups, cur = [], [rows[0]]
        for r in rows[1:]:
            if r == cur[-1] + 1: cur.append(r)
            else: groups.append(cur); cur = [r]
        groups.append(cur)
        up = [g for g in groups if g[-1] < 960 and len(g) <= 8]
        dn = [g for g in groups if g[0] > 960 and len(g) <= 8]
        if up and dn: tops.append(up[-1][-1] + 1); bots.append(dn[0][0])
    top, bot = int(np.median(tops)), int(np.median(bots))
    return top, (bot - top) // 2 * 2

def clip_geom(ar):
    """same maths as clip_geom() in the episode builds (CLIP layout, centred on y=960)"""
    ch = int(round(1080 / ar / 2) * 2)
    return int(960 - ch / 2) // 2 * 2, ch

def main():
    os.makedirs(OUT, exist_ok=True)
    for name, (src, a, b, snd, ar) in H.items():
        y, h = clip_geom(ar)
        hd, tl = (BRK_HEAD, BRK_TAIL) if snd else (HEAD, TAIL)
        s, d = a + hd, (b - tl) - (a + hd)
        out = f"{OUT}/{name}.mp4"
        aud = ["-c:a", "aac", "-b:a", "320k", "-ar", "48000"] if snd else ["-an"]
        subprocess.run([FF, "-v", "error", "-y", "-ss", f"{s:.3f}", "-i", src, "-t", f"{d:.3f}", "-vf", f"crop=1080:{h}:0:{y},setsar=1",
                        "-c:v", "libx264", "-preset", "slow", "-crf", "12", "-pix_fmt", "yuv420p"] + aud + [out], check=True)
        print(f"{name:11s} y={y} h={h} {d:.2f}s", flush=True)

if __name__ == "__main__":
    main()
