# Episode 06 — Black Panther & Namor (DRAFT 1)

| File | Use |
|---|---|
| `EP06_BlackPanther_Namor_InstagramReels_9x16.mp4` | Instagram Reels · 1080x1920 · 30 fps · H.264 CRF 17 (max 12 Mbps) · AAC 256k |
| `EP06_BlackPanther_Namor_YouTubeShorts_9x16.mp4` | YouTube Shorts · 1080x1920 · 30 fps · H.264 CRF 16 · AAC 320k |
| `EP06_BlackPanther_Namor_preview_phone.mp4` | Small 720p preview for checking on a phone |
| `contact_sheet.jpg` | One frame every 3 s |

1:50.1 · −14.3 LUFS · true peak −1.1 dB · no black frames · countdown **12 DAYS TO DOOMSDAY** · accent #5B3FA0 / #A58CF0.
Screen time: movie scenes 66% (cold open 4% + full clips 30% + clip-over-face 32%) · comic cards 22% · face alone 13%.

## Footage
| File | Role |
|---|---|
| `raw1.MP4` | Main take. Kept 5.09–18.35, 20.00–61.73, 64.50–94.33 s |
| `raw2.MP4` | Second take, all of it (0.24–27.74 s) |
| `2k_4k Black Panther scenepack…mp4` | 13 shots (crop 1280:716:0:2) |
| `Black Panther (Shuri) - All Fight Scenes…mp4` | 86 shots, letterboxed → crop 1280:536:0:92 |
| `Wakandans & Talocanians unite…mp4` | 18 shots (has burned-in subtitles on some shots) |
| `doom-wakandacomic.jpeg` | Doomwar page, animated panel by panel (cards doomwar1/doomwar2) |
| `avengers-doomsday-final-trailer…mp4` | Cold open + Shuri/Wakanda/Doom shots. Wakandans meet the FF 127.62–128.52, Shuri close-up 128.54–129.02, Doom arms open 138.25–140.40 |
| `Black Panther/yt/*.mp4` (yt-dlp, 720p) | Zf-7EDXG4HY Origin of Wakanda · Gtepp-acYOY Killmonger on the throne · y8kMcazwcwg UN speech · NmYCM3Xwe40 Shuri becomes Black Panther · T3B4zHMmn58 Namor's origin (7juuyQF4zvI was a fan edit, not used) |

## Edit decisions
- Cut from raw1: the first "Welcome to episode 6" (3.3–4.3 s), the stumble "a meteor vibrate," (18.83–19.85 s), the false start "In her grief she" (62.54–63.85 s), and everything after "one fragile peace" (raw2 re-says it cleanly). All pauses > 0.30 s removed by audio level.
- New in this episode: comic character cards made from movie stills (posterized + ink lines + purple halftone, slow push-in): T'Challa, Chadwick Boseman tribute (calm, mono, no shake), Shuri, Namor, "Mutant", plus the creator's Doomwar comic page.
- Clip layouts now sit on a blurred, darkened copy of the clip (with the series grid over it) instead of the flat grid; 6–8 frame crossfades between segments; armour wipes at block changes.
- Tags: CONFIRMED on "Shuri and Namor are confirmed for Doomsday", MY THEORY on "the first fight might take place in Wakanda".
- Caption fixes: Noomstay→Doomsday, Challa→T'Challa, Bursman→Boseman, Kilmonger→Killmonger, Amanda→Ramonda, Talakin→Talokan, hub→herb, grave→grief, piece→peace, Black Manta→Black Panther, mourn→want.

## Rebuild (in `work/`)
```
python -X utf8 build.py plan        # timeline + screen-time split
python -X utf8 build.py seg 31      # re-render one segment, then: xf, ass, final
python -X utf8 build.py all         # everything (~15 min)
python -X utf8 qa.py ../EP06_BlackPanther_Namor_YouTubeShorts_9x16.mp4
```
Change what's on screen in `PLAN` (build.py), card contents in `scene()` (comic.py).

## Timeline
| # | Time | Layout | What's on screen |
|---|---|---|---|
| 0 | 0:00.00–0:01.00 | COLD | Doomsday trailer @ 127.62s · hook text |
| 1 | 0:01.00–0:02.00 | COLD | Doomsday trailer @ 128.54s (slow 0.5x) · hook text |
| 2 | 0:02.00–0:04.00 | COLD | Doomsday trailer @ 138.30s · hook text |
| 3 | 0:04.00–0:06.00 | CARD | Comic card: title |
| 4 | 0:06.00–0:10.33 | FACE | Face (wide) |
| 5 | 0:10.33–0:11.80 | CLIP | yt: Origin of Wakanda @ 63.2s · keyword "WAKANDA" |
| 6 | 0:11.80–0:13.23 | CLIP | yt: Namor's origin shot #11 +0.20s · keyword "TALOKAN" |
| 7 | 0:13.23–0:15.57 | CLIP | yt: Origin of Wakanda @ 23.6s · keyword "VIBRANIUM" |
| 8 | 0:15.57–0:17.60 | REEL | Doomsday trailer shot #29 +0.03s |
| 9 | 0:17.60–0:20.97 | CLIP | yt: Origin of Wakanda @ 15.2s · keyword "A METEOR OF VIBRANIUM" |
| 10 | 0:20.97–0:24.60 | REEL | yt: Origin of Wakanda @ 60.8s |
| 11 | 0:24.60–0:26.30 | REEL | yt: Origin of Wakanda @ 84.6s |
| 12 | 0:26.30–0:28.37 | CLIP | yt: Origin of Wakanda @ 40.6s · keyword "THE BLACK PANTHER" |
| 13 | 0:28.37–0:30.57 | REEL | BP scene pack shot #10 +0.04s |
| 14 | 0:30.57–0:32.07 | REEL | yt: Shuri becomes Black Panther @ 88.6s |
| 15 | 0:32.07–0:34.13 | CARD | Comic card: tchalla |
| 16 | 0:34.13–0:35.57 | REEL | yt: Killmonger on the throne shot #3 +2.00s |
| 17 | 0:35.57–0:39.53 | CLIP | yt: Killmonger on the throne shot #18 +0.04s · keyword "“WHY DID WAKANDA HIDE?”" |
| 18 | 0:39.53–0:41.27 | REEL | yt: T'Challa UN speech shot #1 +0.30s |
| 19 | 0:41.27–0:43.07 | CLIP | yt: T'Challa UN speech shot #7 +0.40s · keyword "WAKANDA OPENS UP" |
| 20 | 0:43.07–0:45.53 | CARD | Comic card: tribute |
| 21 | 0:45.53–0:47.57 | REEL | yt: T'Challa UN speech shot #9 +0.00s |
| 22 | 0:47.57–0:50.40 | CLIP | yt: Shuri becomes Black Panther @ 112.6s · keyword "WAKANDA FOREVER" |
| 23 | 0:50.40–0:52.73 | CARD | Comic card: shuri |
| 24 | 0:52.73–0:54.20 | REEL | Wakandans & Talocanians unite shot #15 +0.00s |
| 25 | 0:54.20–0:56.33 | CLIP | yt: Shuri becomes Black Panther @ 43.0s · keyword "IN HER GRIEF" |
| 26 | 0:56.33–0:58.63 | REEL | yt: Shuri becomes Black Panther @ 89.6s |
| 27 | 0:58.63–1:00.27 | CLIP | yt: Shuri becomes Black Panther @ 102.4s · keyword "THE NEW BLACK PANTHER" |
| 28 | 1:00.27–1:01.70 | REEL | Shuri fight scenes shot #16 +0.05s |
| 29 | 1:01.70–1:03.50 | CARD | Comic card: namor |
| 30 | 1:03.50–1:07.00 | CLIP | yt: Namor's origin shot #12 +0.60s · keyword "AN UNDERWATER NATION" |
| 31 | 1:07.00–1:08.33 | REEL | yt: Namor's origin shot #19 +2.20s |
| 32 | 1:08.33–1:10.07 | REEL | Wakandans & Talocanians unite shot #17 +0.40s |
| 33 | 1:10.07–1:13.43 | CARD | Comic card: mutant |
| 34 | 1:13.43–1:15.60 | REEL | Wakandans & Talocanians unite shot #8 +0.04s |
| 35 | 1:15.60–1:17.53 | REEL | Shuri fight scenes shot #9 +1.00s |
| 36 | 1:17.53–1:18.50 | CLIP | Shuri fight scenes shot #85 +0.20s · keyword "SHURI WINS" |
| 37 | 1:18.50–1:21.00 | CLIP | Wakandans & Talocanians unite shot #16 +0.10s · keyword "ONE FRAGILE PEACE" |
| 38 | 1:21.00–1:22.77 | FACE | Face (wide) |
| 39 | 1:22.77–1:27.07 | CARD | Comic card: doomwar1 |
| 40 | 1:27.07–1:29.60 | CARD | Comic card: doomwar2 |
| 41 | 1:29.60–1:30.40 | REEL | Doomsday trailer shot #201 +0.00s |
| 42 | 1:30.40–1:31.20 | REEL | Doomsday trailer shot #202 +0.00s |
| 43 | 1:31.20–1:32.30 | FACE | Face (tight) |
| 44 | 1:32.30–1:33.50 | FACE | Face (tight) |
| 45 | 1:33.50–1:34.73 | REEL | BP scene pack shot #5 +0.30s |
| 46 | 1:34.73–1:36.20 | REEL | Shuri fight scenes shot #18 +0.20s |
| 47 | 1:36.20–1:37.23 | CLIP | Wakandans & Talocanians unite shot #11 +0.10s · keyword "AN UNDERWATER ARMY" |
| 48 | 1:37.23–1:39.33 | REEL | Doomsday trailer shot #203 +0.00s |
| 49 | 1:39.33–1:41.17 | CLIP | Doomsday trailer shot #68 +0.00s · keyword "FIRST STOP: WAKANDA?" |
| 50 | 1:41.17–1:47.10 | FACE | Face (wide) |
| 51 | 1:47.10–1:50.10 | CARD | Comic card: end |