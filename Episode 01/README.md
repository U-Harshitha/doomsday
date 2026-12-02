# Episode 01 — Captain America / Steve Rogers (FINAL, approved)

**Final:** `EP01_CaptainAmerica_FINAL_9x16.mp4` · 1080x1920 · 30 fps · 2:05.7 · H.264 CRF 17 · AAC 320k · −14.1 LUFS, peak −1.1 dB.
`contact_sheet.jpg` = one frame every 3 s.

This episode is the reference for the whole series. To make the next one, copy `work/` and follow the `road-to-doomsday-episode` skill.

## Footage used
| File | Role |
|---|---|
| `Captain America/rawfootage1.MP4` | Main take (first), 720x1280 vertical |
| `Captain America/rawfootage2.MP4` | Second take: "If Loki is at his door…" re-take, Russo, theory, tomorrow tease |
| `Captain America/cap-transformation.MP4` | Serum scene. **Stored rotated** → `transpose=2` |
| `Captain America/captain-america-scenepack.mp4` | 32 shots; shot 31 is the uploader's credit note — never use it |
| `Captain America/screenrec1.mp4` | Steve & Peggy dance (Endgame) → "He finally gets that dance". Crop `1642:880:0:100` |
| `Captain America/screenrec2.mp4` | Thanos / the snap (Infinity War) → "they all lose to Thanos", full screen. Crop `1426:804:0:76` |
| `Captain America/screenrec3.mp4` | Shield in the ice → "discovered alive 70 years later". Crop `1572:840:0:20`, slowed 1.41× |
| `avengers-doomsday-final-trailer-...mp4` | Cold open + Steve shots near the end. Steve is clearly on screen only at 5.30–7.25 s (with Peggy), 7.55–9.32 s (at the door), 18.7–20.2 s, ~23.1–24.0 s and 34.7–37.6 s |

## Edit decisions
- Cut from take 1: everything before 5.1 s; the first "They travel back… and uses this" restart (66.9–74.0 s); the stuttered "he gets a glimpse of his" (74.7–75.8 s); "and the then" (115.9–117.0 s); every pause > 0.30 s.
- Cold open: trailer 34.75 s (Steve close-up, "…for an instant he doesn't know you?"), "Are you Steve Rogers?" (audio 43.85 s over Steve at 26.4 s), 45.35 s. Hook: "THE MAN WHO WASN'T / SUPPOSED TO COME BACK" (his own line).
- Comic cards: title (shield + CAPTAIN AMERICA), 1943 + REJECTED stamp, "Not for his strength… HEART", Infinity War lineup vs THANOS, SNAP! (dots turn to dust), KNOCK KNOCK → LOKI, the timelines (line draws; branch to STEVE + PEGGY), Russo quote bubble, end card SAM & BUCKY.
- Fact tags: REPORTED on the re-released scene + Loki (spine 94.8–106 s of take 1) and on the Russo quote; MY THEORY on the timeline explanation and "So my theory…".
- Source tag only on full-screen clips and the cold open (creator's request).
- Caption fixes: seven→70, Sheil→S.H.I.E.L.D., Asian→Agent (Carter), there→them, Buggy→Bucky, multi-universe→multiverse.

## What to change per episode (in `work/build.py` / `work/comic.py`)
- `ACC`, `ACC_HI`, `COUNTDOWN`
- `SRC`, `PACK`, `XFORM`, `TRAILER`, `REC` (paths, crops, tags)
- `SPANS` (which words of which take to keep), `PLAN` (what is on screen from which word), `WIPES`, `TAGS`, `COLD`
- `PACKSRC` (film name per scene-pack shot), `FIX`, `KEY` (gold keywords)
- Hook text in `render()` (COLD), lower third text in `stage_ass()` ("EP 01 · CAPTAIN AMERICA")
- `comic.py` → `scene()` card contents (title shows "EP 01 / 17", end card shows the next episode)

## Build commands (run in `work/`)
```
python -X utf8 ../../tools/transcribe.py tmp "<take1>" "<take2>"            # word timings
ffmpeg -i <video> -vf "scale=320:-1,select='gt(scene,0.25)',showinfo" -an -f null - 2>&1 | grep -o "pts_time:[0-9.]*" | cut -d: -f2 > tmp/scenes_pack.txt
python sheets.py <video> tmp/scenes_pack.txt tmp/pack <duration>              # contact sheet + tmp/pack_shots.txt
python -X utf8 build.py plan                                                  # print the timeline
python -X utf8 build.py all                                                   # spine, gfx, segs, words, ass, audio, final
```

## Timeline of the final cut
| # | Time | Layout | What's on screen |
|---|---|---|---|
| 0 | 0:00.00–0:02.53 | COLD | Doomsday trailer @ 34.75s (cold open, hook text) |
| 1 | 0:02.53–0:04.07 | COLD | Doomsday trailer @ 26.40s (cold open, hook text) |
| 2 | 0:04.07–0:05.73 | COLD | Doomsday trailer @ 45.35s (cold open, hook text) |
| 3 | 0:05.73–0:07.73 | CARD | Comic card: title |
| 4 | 0:07.73–0:12.03 | FACE | Face (wide) |
| 5 | 0:12.03–0:15.20 | FACE | Face (tight) |
| 6 | 0:15.20–0:17.37 | REEL | scene pack shot #2 +0.10s |
| 7 | 0:17.37–0:18.73 | REEL | Doomsday trailer shot #5 +0.03s |
| 8 | 0:18.73–0:23.47 | CARD | Comic card: 1943 |
| 9 | 0:23.47–0:24.57 | FACE | Face (tight) |
| 10 | 0:24.57–0:27.87 | CARD | Comic card: heart |
| 11 | 0:27.87–0:30.20 | CLIP | cap-transformation.MP4 #0 +0.60s · keyword "ONE SERUM LATER" |
| 12 | 0:30.20–0:32.70 | REEL | scene pack shot #29 +0.04s |
| 13 | 0:32.70–0:34.70 | REEL | scene pack shot #25 +0.05s |
| 14 | 0:34.70–0:36.10 | REEL | scene pack shot #19 +0.05s |
| 15 | 0:36.10–0:38.50 | REEL | screenrec3 (shield in ice) #0 +0.00s |
| 16 | 0:38.50–0:39.90 | REEL | scene pack shot #14 +0.05s |
| 17 | 0:39.90–0:42.30 | REEL | scene pack shot #3 +0.20s |
| 18 | 0:42.30–0:43.70 | FACE | Face (tight) |
| 19 | 0:43.70–0:45.37 | REEL | scene pack shot #30 +0.05s |
| 20 | 0:45.37–0:49.27 | REEL | scene pack shot #20 +0.02s |
| 21 | 0:49.27–0:52.33 | CLIP | scene pack shot #16 +0.10s · keyword "THE AVENGERS, SPLIT" |
| 22 | 0:52.33–0:56.90 | CARD | Comic card: infinity |
| 23 | 0:56.90–0:58.70 | CLIP | screenrec2 (Thanos snap) #0 +0.00s · keyword "THANOS WINS" |
| 24 | 0:58.70–0:59.83 | CARD | Comic card: half |
| 25 | 0:59.83–1:02.53 | REEL | scene pack shot #9 +0.10s |
| 26 | 1:02.53–1:04.00 | REEL | scene pack shot #0 +0.05s |
| 27 | 1:04.00–1:06.17 | FACE | Face (tight) |
| 28 | 1:06.17–1:09.10 | REEL | scene pack shot #6 +0.04s |
| 29 | 1:09.10–1:11.70 | CLIP | scene pack shot #13 +0.20s · keyword "WORTHY" |
| 30 | 1:11.70–1:13.07 | CLIP | scene pack shot #11 +0.30s · keyword "AVENGERS, ASSEMBLE" |
| 31 | 1:13.07–1:15.37 | FACE | Face (wide) |
| 32 | 1:15.37–1:17.27 | REEL | scene pack shot #8 +0.04s |
| 33 | 1:17.27–1:19.93 | FACE | Face (tight) |
| 34 | 1:19.93–1:21.57 | FACE | Face (tight) |
| 35 | 1:21.57–1:24.40 | REEL | screenrec1 (dance) #0 +0.30s |
| 36 | 1:24.40–1:26.07 | FACE | Face (tight) |
| 37 | 1:26.07–1:27.73 | REEL | Doomsday trailer shot #19 +0.03s |
| 38 | 1:27.73–1:28.70 | FACE | Face (tight) |
| 39 | 1:28.70–1:30.03 | REEL | Doomsday trailer shot #16 +0.00s |
| 40 | 1:30.03–1:32.00 | REEL | Doomsday trailer shot #0 +0.40s |
| 41 | 1:32.00–1:35.27 | CARD | Comic card: loki |
| 42 | 1:35.27–1:38.97 | CARD | Comic card: branch1 |
| 43 | 1:38.97–1:43.03 | CARD | Comic card: branch2 |
| 44 | 1:43.03–1:46.07 | FACE | Face (wide) |
| 45 | 1:46.07–1:48.67 | FACE | Face (tight) |
| 46 | 1:48.67–1:51.07 | CARD | Comic card: russo |
| 47 | 1:51.07–1:52.00 | FACE | Face (tight) |
| 48 | 1:52.00–1:53.60 | REEL | Doomsday trailer shot #102 +0.00s |
| 49 | 1:53.60–1:56.00 | REEL | Doomsday trailer shot #8 +0.04s |
| 50 | 1:56.00–1:57.23 | FACE | Face (tight) |
| 51 | 1:57.23–2:02.70 | FACE | Face (wide) |
| 52 | 2:02.70–2:05.70 | CARD | Comic card: end |

