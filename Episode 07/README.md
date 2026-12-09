# Episode 07: Loki (DRAFT 1)

| File | Use |
|---|---|
| `EP07_Loki_InstagramReels_9x16.mp4` | Instagram Reels · 1080x1920 · 30 fps · H.264 CRF 17 (max 12 Mbps) · AAC 256k |
| `EP07_Loki_YouTubeShorts_9x16.mp4` | YouTube Shorts · 1080x1920 · 30 fps · H.264 CRF 16 · AAC 320k |
| `EP07_Loki_preview_phone.mp4` | Small 720p preview for checking on a phone |
| `contact_sheet.jpg` | One frame every 3 s |

**2:57.6** · 1080x1920 · 30 fps · **−14.1 LUFS**, true peak **−1.6 dBTP** · black frames: only the 7 planned 0.1 s fade-to-black dips around the 4 scene breaks · countdown **11 DAYS TO DOOMSDAY** · accent #2F7A45 / #6CC889.
Screen time: movie scenes 70% (cold open 2% + **scene breaks 21%** + full clips 15% + clip-over-face 32%) · comic cards 18% · face alone 11%.

## New in this episode: scene breaks
The voice pauses and the real scene plays full screen with its own sound. It has a "▶ THE SCENE" pill, a title, the source tag and subtitles in the film's own words. The music bed ducks out, the scene audio is levelled to the voice, and there is a 12-frame fade through black in and out.

| # | Scene | Source | Comes after |
|---|---|---|---|
| 1 | Fury: "This doesn't have to get any messier." Loki: "Of course it does. I've come too far for anything else. I am Loki of Asgard, and I am burdened with glorious purpose." (whole exchange, draft-2 note) | The Avengers (2012), hMJGJreEExw 148.45–161.50 | "…an alien army to New York." |
| 2 | "You… will never be… a god." | Infinity War (2018), 7UOO6UJ3CVA 10.40–18.60 | "Thanos kills him." |
| 3 | "I love you, my sons. Remember this place. Home." (on the TVA screen) | Loki S1E1, eOIBeVAHQzE 55.95–64.55 | "…Loki sees where he belongs." |
| 4 | "I know what kind of god I need to be. For you. For all of us." | Loki S2 finale, Y4LpPs2dc28 16.05–25.35 | "…puts them into a tree." |

Change them in `BREAKS` (build.py): (take, word the break comes before, clip, start, end, title). `BRK_GAIN` trims a scene's level by ear.

## Footage
| File | Role |
|---|---|
| `Loki/IMG_2679.MP4` | Take 1 (720x1280). Kept 10.33–19.10, 19.92–27.88, 30.66–37.04, 40.30–45.56, 48.42–57.98, 63.55–65.70, 66.48–77.30, 80.60–89.90, 98.27–101.81 s |
| `Loki/IMG_2680.MP4` | Take 2 (re-does He Who Remains onward). Kept 7.50–27.40, 30.15–37.98, 43.48–65.58, 67.86–69.14, 70.90–81.70, 84.55–88.95, 91.25–94.10 s |
| `Loki/comic_loki_page.webp` | Creator's comic page (Loki: Agent of Asgard), animated panel by panel in cards `agent1` / `agent2` |
| `Loki/comic_loki_vs_doom.png` | Creator's Loki vs Doom art (logo cropped off), card `lokivsdoom` |
| `Loki/yt/eOIBeVAHQzE.mp4` | Loki sees his future (TVA, S1E1); crop 1920:804:0:138 |
| `Loki/yt/h4uX_B-dtFk.mp4` | Ragnarok scene pack (26 shots; shot 25 is the uploader's "thanks for watching") |
| `Loki/yt/AkN8T6uS3HI.mp4` | Loki S1 scene pack (no audio) |
| `Loki/yt/Y4LpPs2dc28.mp4` | S2 finale fan edit (score + dialogue); crop 1920:1012:0:34. Throne: Loki visible only from 190.9 s |
| `Loki/yt/hMJGJreEExw.mp4` · `7UOO6UJ3CVA.mp4` · `VaFmSSpEECU.mp4` · `GDxyQLPwdzA.mp4` | Extra yt-dlp clips: Glorious Purpose · Loki's death (ends at 19 s; a cereal ad follows) · Frost Giant reveal (dark: gamma 1.3) · He Who Remains |
| `Loki/yt/ddY3pfxoZN0.mp4` · `Ae7vApcefsA.mp4` · `w25CZgK_uJ0.mp4` · `9QIPgQZDMvQ.mp4` · `9oCDNbVD3nA.mp4` | Season 2: elevator time-slip (S2E1, crop 1280:582:0:68) · every time-slip S2E1–6 (crop 1920:872:0:104) · the Temporal Loom overloading (S2E4) · S2E4 ending (Loom room, card still) · Ouroboros workshop (unused) |
| `avengers-doomsday-final-trailer…mp4` | Steve (21.2) and Thor (175.6) shots only; Loki is not in the trailer |

## Edit decisions
- **Fumbles cut:** "Welcome to Episode **4** of Road to Doomsday" (wrong number; the title card and lower third say EP 07, so the spine starts at "Today's character"), "His job is to protect." (false start), "one secret ti-" before "sacred timeline" (draft-2 note), the first of two "any story can be rewritten" (draft-2 note), "Then he meets the variance, the TV-" (false start), take 1's unfinished He Who Remains ending (take 2 re-says it), the first "Tomorrow, let's close up the Kangs." All pauses > 0.30 s removed by audio level. "-Man" of "Ant-Man" is quiet, so the last span skips the level gate.
- **Trimmed for length:** without these it was 3:29, over the 3:00 Reels/Shorts limit. The creator chose to keep all 5 scene breaks and cut lines. Cut: "Smarter, quieter, but always second." · "Together they find a place… Kid Loki, Classic Loki, even Alligator Loki," · "He's yanked between past and future without control." · "learning every science… Victor Timely, another Kang variant." · "exactly his title in the show," · "Does Loki end up saving everyone?". That was still 3:07, so these were also cut: "His mother dies, he fakes his own death, and" · "and that should have been the last we've seen of him." · "an office at the end of time." Cold open shortened to 3.6 s.
- **Captions:** "died in Infinity War first" and "Doomsday teaser series" confirmed by the creator (Whisper heard "trunnifers" / "Endgame Onkar"). Other fixes: Maldives/in her sons→multiverse in his hands, Tesseract, Mobius, Sylvie, gets erased, sacred timeline, TVA's gods, throne, centuries, rewritten, breaking, Kang, Ant-Man.
- **Tag:** MY THEORY on "Why would the man holding the universe leave his throne…" (over the Loki vs Doom card).
- **Draft 2 notes (creator):** fumbles at "sacred timeline" and "can be rewritten" cut · Glorious Purpose break now plays the whole exchange · "WHAT AM I?" (Thor 2011) break removed · the S2 section ("In season 2, Loki starts time-slipping … Nothing works") now shows Season 2 scenes instead of the finale: the elevator time-slip, the Temporal Loom overloading, Loki in the timestream library; the "centuries" card uses S2 stills (time-slip, Loom room) · voice clarity: high-pass 85 Hz, light denoise, −2.5 dB at 280 Hz, +3 dB at 3.2 kHz, +2 dB air shelf, gentle 2.5:1 compression (`VOICE_EQ` in `stage_audio`) · loudnorm target TP −2.0 so the AAC file stays under −1.5 dBTP.
- **Cold open:** three S2-finale shots on the finale's own score. Hook: "STARTED AS A VILLAIN / NOW HE HOLDS THE MULTIVERSE".

## Rebuild (in `work/`)
```
python -X utf8 build.py plan        # timeline + screen-time split
python -X utf8 build.py seg 31      # re-render one segment, then: xf, ass, final
python -X utf8 build.py all         # everything (~30 min)
python -X utf8 qa.py ../EP07_Loki_YouTubeShorts_9x16.mp4
```
Change what's on screen in `PLAN` / `BREAKS` (build.py) and card contents in `scene()` (comic.py).

## Timeline
| # | Time | Layout | Content |
|---|---|---|---|
| 0 | 0:00.00–0:01.00 | COLD | (180.2, 49.6, 1.0, 1.0) |
| 1 | 0:01.00–0:02.00 | COLD | (181.2, 67.5, 1.0, 1.0) |
| 2 | 0:02.00–0:03.60 | COLD | (182.2, 191.4, 1.6, 1.0) |
| 3 | 0:03.60–0:05.60 | CARD | title |
| 4 | 0:05.60–0:07.57 | REEL | ('glory', None, 56.4) |
| 5 | 0:07.57–0:08.57 | REEL | ('death', None, 15.2) |
| 6 | 0:08.57–0:10.30 | REEL | ('series', None, 19.8) |
| 7 | 0:10.30–0:13.07 | CLIP | ('finale', None, 95.2, 'THE MULTIVERSE IN HIS HANDS') |
| 8 | 0:13.07–0:14.13 | FACE | tight |
| 9 | 0:14.13–0:15.63 | FACE | wide |
| 10 | 0:15.63–0:18.13 | CARD | frostgiant |
| 11 | 0:18.13–0:19.20 | REEL | ('frost', None, 71.2) |
| 12 | 0:19.20–0:20.47 | REEL | ('frost', None, 76.2) |
| 13 | 0:20.47–0:22.37 | CLIP | ('rag', None, 24.4, "THOR'S BROTHER") |
| 14 | 0:22.37–0:23.60 | REEL | ('frost', None, 92.5) |
| 15 | 0:23.60–0:25.27 | CARD | void |
| 16 | 0:25.27–0:26.83 | REEL | ('glory', None, 72.9) |
| 17 | 0:26.83–0:28.70 | CLIP | ('glory', None, 26.8, 'NEW YORK, 2012') |
| 18 | 0:28.70–0:41.77 | BREAK | ('glory', 148.45, 161.5, 'GLORIOUS PURPOSE') |
| 19 | 0:41.77–0:43.33 | REEL | ('rag', 8, 0.2) |
| 20 | 0:43.33–0:45.03 | CLIP | ('rag', None, 73.35, 'SIDE BY SIDE') |
| 21 | 0:45.03–0:46.90 | REEL | ('death', None, 8.0) |
| 22 | 0:46.90–0:55.10 | BREAK | ('death', 10.4, 18.6, 'THE LAST WORDS') |
| 23 | 0:55.10–0:57.70 | FACE | wide |
| 24 | 0:57.70–1:00.73 | REEL | ('series', None, 0.2) |
| 25 | 1:00.73–1:03.17 | REEL | ('series', None, 43.0) |
| 26 | 1:03.17–1:04.60 | CLIP | ('series', None, 79.6, 'TIME VARIANCE AUTHORITY') |
| 27 | 1:04.60–1:07.50 | CLIP | ('series', None, 92.0, 'ONE SACRED TIMELINE') |
| 28 | 1:07.50–1:10.60 | REEL | ('series', None, 62.0) |
| 29 | 1:10.60–1:11.80 | REEL | ('series', None, 124.5) |
| 30 | 1:11.80–1:14.13 | CLIP | ('future', None, 27.6, 'HIS FUTURE') |
| 31 | 1:14.13–1:15.30 | CLIP | ('future', None, 111.4, 'HIS OWN DEATH') |
| 32 | 1:15.30–1:16.70 | REEL | ('future', None, 116.5) |
| 33 | 1:16.70–1:25.30 | BREAK | ('future', 55.95, 64.55, 'MY SONS') |
| 34 | 1:25.30–1:26.43 | FACE | tight |
| 35 | 1:26.43–1:27.87 | REEL | ('series', None, 420.0) |
| 36 | 1:27.87–1:30.83 | CLIP | ('series', None, 383.0, 'SYLVIE') |
| 37 | 1:30.83–1:34.30 | REEL | ('series', None, 376.0) |
| 38 | 1:34.30–1:36.47 | CARD | keepers |
| 39 | 1:36.47–1:38.00 | FACE | wide |
| 40 | 1:38.00–1:39.77 | REEL | ('hwr', None, 2.0) |
| 41 | 1:39.77–1:41.90 | CLIP | ('hwr', None, 28.4, 'HE WHO REMAINS') |
| 42 | 1:41.90–1:44.73 | REEL | ('finale', None, 75.6) |
| 43 | 1:44.73–1:47.23 | REEL | ('hwr', None, 31.6) |
| 44 | 1:47.23–1:50.67 | FACE | wide |
| 45 | 1:50.67–1:52.70 | REEL | ('hwr', None, 38.0) |
| 46 | 1:52.70–1:54.63 | CLIP | ('finale', None, 179.2, 'THE MULTIVERSE IS BORN') |
| 47 | 1:54.63–1:57.07 | CLIP | ('slip', None, 18.4, 'TIME-SLIPPING') |
| 48 | 1:57.07–1:59.97 | CLIP | ('loomx', None, 1.0, 'THE TEMPORAL LOOM') |
| 49 | 1:59.97–2:01.63 | REEL | ('slips', None, 165.6) |
| 50 | 2:01.63–2:04.57 | CARD | centuries |
| 51 | 2:04.57–2:07.40 | REEL | ('slips', None, 231.6) |
| 52 | 2:07.40–2:08.57 | REEL | ('finale', None, 49.0) |
| 53 | 2:08.57–2:09.37 | REEL | ('finale', None, 67.4) |
| 54 | 2:09.37–2:12.07 | CLIP | ('finale', None, 84.4, 'EVERY DYING TIMELINE') |
| 55 | 2:12.07–2:13.30 | REEL | ('finale', None, 184.1) |
| 56 | 2:13.30–2:22.60 | BREAK | ('finale', 16.05, 25.35, 'THE GOD HE NEEDS TO BE') |
| 57 | 2:22.60–2:27.77 | CARD | throne |
| 58 | 2:27.77–2:29.93 | FACE | wide |
| 59 | 2:29.93–2:34.43 | CARD | agent1 |
| 60 | 2:34.43–2:38.23 | CARD | agent2 |
| 61 | 2:38.23–2:41.07 | FACE | tight |
| 62 | 2:41.07–2:42.90 | REEL | ('trailer', None, 21.2) |
| 63 | 2:42.90–2:47.40 | CARD | lokivsdoom |
| 64 | 2:47.40–2:51.10 | REEL | ('trailer', None, 175.6) |
| 65 | 2:51.10–2:54.60 | FACE | wide |
| 66 | 2:54.60–2:57.60 | CARD | end |
