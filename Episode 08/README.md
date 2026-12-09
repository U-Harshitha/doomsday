# Episode 08: Ant-Man & Kang (DRAFT 1)

| File | Use |
|---|---|
| `EP08_AntMan_Kang_InstagramReels_9x16.mp4` | Instagram Reels · 1080x1920 · 30 fps · H.264 CRF 17 (max 12 Mbps) · AAC 256k |
| `EP08_AntMan_Kang_YouTubeShorts_9x16.mp4` | YouTube Shorts · 1080x1920 · 30 fps · H.264 CRF 16 · AAC 320k |
| `EP08_AntMan_Kang_preview_phone.mp4` | Small 720p preview for checking on a phone (24.5 MB) |
| `contact_sheet.jpg` | One frame every 3 s |
| `CAPTIONS.md` | Instagram and YouTube post copy |

**2:10.8** · 1080x1920 · 30 fps · **−14.2 LUFS**, true peak **−1.6 dBTP** · black frames: only the planned 0.1 s fade-to-black dips at the scene breaks · countdown **10 DAYS TO DOOMSDAY** · accent #A8322F / #E97F6E.
Screen time: movie scenes 67% (cold open 3% + scene breaks 24% + full clips 20% + clip-over-face 20%) · comic cards 26% · face alone 7%.

## Scene breaks
| # | Scene | Source | Comes after |
|---|---|---|---|
| 1 | "Cassie?" "Dad?" (FIVE YEARS LATER) | Avengers: Endgame (2019), XdNy2GzjIjs 21.40–30.60 | "…but for the world, five years." |
| 2 | "You're an Avenger? Have I killed you before? … They all blur together after a while." | Quantumania (2023), 8WXC7JOg4uY 37.55–48.40 | "…a variant of He Who Remains from Loki." |
| 3 | "How many did you call?" "All of us." (Council of Kangs) | Quantumania mid-credits, Gfkc2NivMk0 55.20–66.80 (uploader watermark covered with delogo) | "…a whole Council of Kangs, thousands of them." |

Break subtitles are in `work/tmp/dlg_<id>.json`. Whisper garbled breaks 1 and 3, so I typed those from a prompted re-transcription.

## Footage
| File | Role |
|---|---|
| `antman-kang-raw.MP4` (repo root) | The single take. Kept per sentence: 3.47–10.97, 11.89–15.35, 16.15–21.27, 22.03–28.65, 29.09–31.65, 32.47–34.99, 35.49–39.13, 39.91–49.89, 50.87–59.25, 60.21–65.79, 66.61–67.09, 68.03–69.87, 70.91–83.67, 84.53–86.35, 86.53–95.29, 96.07–100.19 s; then pauses > 0.30 s removed by level (25 cuts, 90.5 s spine) |
| `Ant-Man/yt/W86hhvgAPNQ` · `ljYFHx-HlyQ` · `UqJqSmjPTiw` | Ant-Man (2015) bathtub shrink + title-card still · Hank Pym and the suit · Giant-Man (Civil War) |
| `Ant-Man/yt/Q7qTk9OFamU` · `tH4p4MfRDl0` | Kid Cassie (Ant-Man 2015) · grown Cassie (Quantumania) |
| `Ant-Man/yt/KuDAdtJNKNw` · `5lVwAaByhkw` | Ant-Man and the Wasp · its mid-credits Quantum Realm / Snap scene |
| `Ant-Man/yt/4i0Nxwu-BeM` · `sEWoAl-Sw7w` · `XdNy2GzjIjs` · `cLWmnkYJPc4` | Endgame: the rat (gamma 1.7) · escape and the memorial · Cassie reunion · time-heist brainstorm |
| `Ant-Man/yt/ZlNFpri-Y40` · `gK1Vep5QOTM` · `vxOEA__WzF0` · `8WXC7JOg4uY` · `S6dfSRWTgMg` | Quantumania: trailer (cold open, Kang's "I can get you home" audio) · pulled in · family · meeting Kang · final battle |
| `Ant-Man/yt/Gfkc2NivMk0` · `VmYRJhWboiI` | Mid-credits Council of Kangs · post-credits Victor Timely |
| `Loki/yt/GDxyQLPwdzA` · `Y4LpPs2dc28` | He Who Remains · Loki on the throne (reused from Ep 07) |
| `Ant-Man/news/clip_*.png` | Real headlines: NBC News (arrest, Mar 2023), PBS NewsHour (Disney drops him after the guilty verdict, Dec 2023), Euronews (found guilty). NBC cropped to logo, headline and date only (its page photo shows a different actor) |
| `Ant-Man/comics/` | Marvel Fandom scans: Kang & Doom (Infinity War), Fantastic Four Annual #2 cover and Rama-Tut page (1964), Iron Lad, Kang, Immortus (Avengers Forever #8), Timeless Kang |
| `avengers-doomsday-final-trailer…mp4` | Doom at 137.9 s |

## Edit decisions
- **Fumbles:** none in the take (breaths only between sentences). Each sentence is its own span, so no breath or half-word survives. I checked every word against a re-transcription of the cut.
- **Captions:**
  - Whisper fixes:
    - ex-sieve → ex-con
    - Quantum Mania → Quantumania
    - pro-credit → post-credit
    - Council of Kangs
    - iron lad → Iron Lad
    - ramen too / ramatude → Rama-Tut
    - Conquering → Conqueror
    - "Infantastic 4 annual 2… do meet" → "Fantastic Four Annual #2… Doom meets"
    - "Kang's room's descendant" → "Kang is Doom's descendant"
  - "So maybe Loki was the ___ of Kang's story": the word is quiet. An unprompted re-transcription hears **end**, and the caption uses it.
- **Fact tags:** CONFIRMED on the Majors conviction (news card), MY THEORY on "maybe Loki was the end of Kang's story".
- **Sound effects (synthesized, `SFX` table in build.py):**
  - a shrink zip on "size of an ant";
  - a grow swell on "giant";
  - a Quantum shimmer;
  - a whoosh on "pulled in";
  - a paper slap for each headline, and a thud on the FIRED stamp;
  - hits and ticks on comic panel entrances;
  - a whoosh into each wipe.
  
  All sit 12–23 dB under the voice.
- **Cold open:** three Quantumania-trailer shots with Kang's own line. Hook: "THE SMALLEST AVENGER / AND THE VILLAIN MARVEL ERASED".

## Rebuild (in `work/`)
```
python -X utf8 build.py plan        # timeline + screen-time split
python -X utf8 build.py seg 31      # re-render one segment, then: xf, ass, final
python -X utf8 build.py all         # everything (~30 min)
python -X utf8 qa.py ../EP08_AntMan_Kang_YouTubeShorts_9x16.mp4
```
Change what's on screen in `PLAN` / `BREAKS` / `SFX` (build.py) and card contents in `scene()` (comic.py).

## Timeline
| # | Time | Layout | Content |
|---|---|---|---|
| 0 | 0:00.00–0:01.00 | COLD | (105.6, 106.0, 1.0, 1.0) |
| 1 | 0:01.00–0:02.20 | COLD | (106.6, 113.2, 1.2, 1.0) |
| 2 | 0:02.20–0:03.60 | COLD | (107.8, 117.3, 1.4, 1.0) |
| 3 | 0:03.60–0:05.60 | CARD | title |
| 4 | 0:05.60–0:08.27 | FACE | wide |
| 5 | 0:08.27–0:09.43 | REEL | ('suit', None, 70.0) |
| 6 | 0:09.43–0:11.90 | REEL | ('battle', None, 172.4) |
| 7 | 0:11.90–0:13.67 | CLIP | ('battle', None, 199.8, 'ERASED') |
| 8 | 0:13.67–0:15.10 | FACE | tight |
| 9 | 0:15.10–0:17.93 | CLIP | ('cassie', None, 8.2, 'HIS DAUGHTER CASSIE') |
| 10 | 0:17.93–0:19.27 | REEL | ('hank', None, 14.6) |
| 11 | 0:19.27–0:20.47 | REEL | ('hank', None, 24.1) |
| 12 | 0:20.47–0:22.07 | CLIP | ('suit', None, 52.6, 'THE SIZE OF AN ANT') |
| 13 | 0:22.07–0:23.53 | CLIP | ('giant', None, 142.6, 'OR A GIANT') |
| 14 | 0:23.53–0:24.83 | CLIP | ('wasp', None, 36.0, 'ANT-MAN AND THE WASP') |
| 15 | 0:24.83–0:26.57 | REEL | ('qr', None, 42.2) |
| 16 | 0:26.57–0:28.60 | CLIP | ('qr', None, 97.6, 'THE QUANTUM REALM') |
| 17 | 0:28.60–0:30.37 | CLIP | ('qr', None, 105.2, 'THE SNAP') |
| 18 | 0:30.37–0:32.17 | REEL | ('rat', None, 3.8) |
| 19 | 0:32.17–0:33.20 | REEL | ('escape', None, 44.5) |
| 20 | 0:33.20–0:34.57 | FACE | wide |
| 21 | 0:34.57–0:36.20 | CLIP | ('escape', None, 119.2, '5 YEARS') |
| 22 | 0:36.20–0:45.40 | BREAK | ('reunion', 21.4, 30.6, 'FIVE YEARS LATER') |
| 23 | 0:45.40–0:47.63 | REEL | ('heist', None, 10.4) |
| 24 | 0:47.63–0:49.43 | CLIP | ('heist', None, 3.4, 'TIME TRAVEL') |
| 25 | 0:49.43–0:50.77 | CLIP | ('qtrailer', None, 117.1, 'QUANTUMANIA') |
| 26 | 0:50.77–0:51.90 | REEL | ('cassie3', None, 36.2) |
| 27 | 0:51.90–0:52.83 | REEL | ('family', None, 0.2) |
| 28 | 0:52.83–0:54.43 | CLIP | ('pulled', None, 139.0, 'PULLED IN') |
| 29 | 0:54.43–0:56.53 | REEL | ('kang', None, 13.6) |
| 30 | 0:56.53–0:57.63 | CLIP | ('kang', None, 23.3, 'KANG THE CONQUEROR') |
| 31 | 0:57.63–0:59.57 | REEL | ('hwr', None, 28.4) |
| 32 | 0:59.57–1:10.43 | BREAK | ('kang', 37.55, 48.4, 'HAVE I KILLED YOU BEFORE?') |
| 33 | 1:10.43–1:12.17 | REEL | ('battle', None, 155.0) |
| 34 | 1:12.17–1:14.07 | REEL | ('battle', None, 201.4) |
| 35 | 1:14.07–1:16.47 | CLIP | ('council', None, 70.2, 'THE COUNCIL OF KANGS') |
| 36 | 1:16.47–1:28.07 | BREAK | ('council', 55.2, 66.8, 'ALL OF US') |
| 37 | 1:28.07–1:30.70 | CLIP | ('timely', None, 17.2, 'THE WHOLE SAGA') |
| 38 | 1:30.70–1:37.83 | CARD | news |
| 39 | 1:37.83–1:38.87 | FACE | tight |
| 40 | 1:38.87–1:39.97 | CLIP | ('trailer', None, 137.9, 'DOOM') |
| 41 | 1:39.97–1:43.17 | CARD | century |
| 42 | 1:43.17–1:51.07 | CARD | ages |
| 43 | 1:51.07–1:52.60 | REEL | ('hwr', None, 31.6) |
| 44 | 1:52.60–1:54.57 | REEL | ('lokithrone', None, 191.2) |
| 45 | 1:54.57–1:55.70 | FACE | wide |
| 46 | 1:55.70–2:01.47 | CARD | annual |
| 47 | 2:01.47–2:03.30 | CARD | descendant |
| 48 | 2:03.30–2:06.87 | CARD | connect |
| 49 | 2:06.87–2:07.77 | FACE | wide |
| 50 | 2:07.77–2:10.77 | CARD | end |
