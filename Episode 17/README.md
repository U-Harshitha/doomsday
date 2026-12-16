# Episode 17: Doctor Doom & the Multiverse (the finale)

| File | Use |
|---|---|
| `EP17_Doom_Multiverse_InstagramReels_9x16.mp4` | Instagram Reels · 1080x1920 · 30 fps · H.264 CRF 17 (max 12 Mbps) · AAC 256k |
| `EP17_Doom_Multiverse_YouTubeShorts_9x16.mp4` | YouTube Shorts · 1080x1920 · 30 fps · H.264 CRF 16 · AAC 320k |
| `EP17_Doom_Multiverse_preview_phone.mp4` | Small 720p preview for checking on a phone (not on GitHub) |
| `contact_sheet.jpg` | One frame every 3 s |
| `CAPTIONS.md` | Instagram and YouTube post copy |

**2:25.9** (limit 2:30) · 1080x1920 · 30 fps · **−14.1 LUFS**, true peak **−1.9 dBTP** · black frames: only the planned 0.1 s fade-to-black dips at the two scene breaks · countdown **1 DAY TO DOOMSDAY** · accent #2F7A57 / #5CC28F.
Screen time: movie scenes 59% (cold open 2% + scene breaks 8% + full clips 24% + clip-over-face 25%) · comic cards 33% · face alone 7%.
**No clip is used twice:** `build.py plan` checks every source range against every other one and prints `repeats: 0`.

## Scene breaks
| # | Scene | Source | Comes after |
|---|---|---|---|
| 1 | "I know what kind of god I need to be. For you. For all of us." | Loki S2 finale (lifted from the Ep 07 master, `godbreak` 1.90–8.75) | "…took over the throne" |
| 2 | "Steven Grant Rogers?" "Uh-oh." "Do you think that boy doesn't know who you are?" | Doomsday final trailer 21.45–26.20 | "…Thor's daughter Love," |

## Footage
| File | Role |
|---|---|
| `Doom/doom-raw.mp4` | The single take (720x1280, scaled to 1080x1920). Kept per sentence; then pauses > 0.30 s removed by level (36 cuts, 125.9 s spine) |
| `avengers-doomsday-final-trailer…mp4` (repo root) | Cold open (Doom in the storm, mask close-up, arms out), the knock at the door, Doom's hall, Steve & Peggy, the baby, Love, the stones case, Steve on the time platform, the old/new Avengers, Thunderbolts, X-Men, Fantastic Four, Doombots, the closing Steve/Thor shots. Avoided: Marvel Studios logo, "December 18" card, title card, "Infinity Vision" promo |
| `Doom/harvest/*.mp4` (made by `work/harvest.py`) | Clean clips lifted out of the finished Ep 07 (Loki) and Ep 08 (Ant-Man) masters, cut between the old captions: TVA, sacred timeline, He Who Remains, Loki slipping, the Loom, dying branches, the multiverse burst, Loki on the throne, the "god" scene, Council of Kangs, the time-heist shot |
| `The Marvels/monica-closes-the-tear.mp4` | The universes colliding (tear, beams, burst) and Captain Marvel powered up |
| `Captain America/captain-america-scenepack.mp4` · `screenrec1.mp4` | Steve & Tony in 1970, the quantum suits · Steve & Peggy's dance (Endgame) |
| `Doom/comics/` | Marvel Database cover scans: Fantastic Four #5 (1962), Books of Doom #1–3, New Avengers #1 (2013), Doctor Strange #1 (2015) and #169, Doctor Doom #1 (2019), Immortal Hulk #1, Scarlet Witch #1 (2023), Secret Wars #1 |

YouTube refused every download from the cloud machine ("Sign in to confirm you're not a bot"), so no new movie clips were downloaded for this episode. There is no footage of Hulk, Wanda, Doctor Strange, Love, Baby Franklin or The Void here; those are covered by comic cards.

## Edit decisions
- **Fumbles cut:** the mumbled restart after "it's shown as" (58.2–61.5 s in the take) and a soft "it," before "Comment" (136.9 s). A fresh transcription of the cut reads cleanly, with no clipped words.
- **Less face:** face alone is 7% (the welcome, "let's put it all together", "today he holds every timeline together", "a fan theory suggests", "who is fighting against him?", the thank-you). Everything else is a clip, a clip over the face, or a comic card.
- **Captions:** Whisper fixes: Lord to Doomsday → Road to Doomsday · Dr. Doom → Doctor Doom · TVI → TVA · cost one → caused one · "Steve, R," → "Steve, Thor," · "the Doom got back" → "that Doom got back" · Doom's Day → Doomsday · X -Men → X-Men.
- **Fact tags:** CONFIRMED on the final trailer / time heist and on who is fighting Doom (all in the trailer), REPORTED on Doom's "stolen lives" line and on Doom collecting Hulk, RUMOUR on Wanda / Strange / Captain Marvel, MY THEORY on the fan theory about Doom's family.
- **Cold open:** three Doom shots under the trailer's own score. Hook: "TOMORROW, DOCTOR DOOM / IS KNOCKING ON OUR DOOR".
- **End card:** "TOMORROW · IN THEATERS / AVENGERS DOOMSDAY / Thank you for all 17 episodes! / NO SPOILERS!" in the series fonts (no official logo).
- **Sound effects:** paper slaps and hits on the comic cards, a thud on DESTROYED / MUST BE RETURNED / COLLECTED, shimmers on the multiverse, a whoosh on the collision and into each wipe. All sit well under the voice.

## Rebuild (in `work/`)
```
python harvest.py                   # once: lift the Loki / Kang / heist clips out of the Ep 07 and Ep 08 masters
python build.py plan                # timeline, screen-time split, repeat check, length check
python build.py seg 31              # re-render one segment, then: xf, ass, final
python build.py all                 # everything (~35 min in the cloud)
python qa.py ../EP17_Doom_Multiverse_YouTubeShorts_9x16.mp4
```
Change what's on screen in `PLAN` / `BREAKS` / `SFX` (build.py) and card contents in `scene()` (comic.py).

## Timeline
| # | Time | Layout | Content |
|---|---|---|---|
| 0 | 0:00.00–0:01.10 | COLD | (136.6, 95.15, 1.1, 1.0) |
| 1 | 0:01.10–0:01.70 | COLD | (0, 98.95, 0.6, 1.0) |
| 2 | 0:01.70–0:03.40 | COLD | (0, 138.62, 1.7, 1.0) |
| 3 | 0:03.40–0:05.40 | CARD | title |
| 4 | 0:05.40–0:07.70 | FACE | wide |
| 5 | 0:07.70–0:09.97 | CLIP | ('trailer', None, 0.3, 'DOOM IS KNOCKING') |
| 6 | 0:09.97–0:12.00 | REEL | ('trailer', None, 83.85) |
| 7 | 0:12.00–0:13.67 | REEL | ('trailer', None, 27.0) |
| 8 | 0:13.67–0:18.43 | CARD | latveria |
| 9 | 0:18.43–0:21.77 | CARD | mephisto |
| 10 | 0:21.77–0:26.10 | CARD | science |
| 11 | 0:26.10–0:27.70 | CLIP | ('trailer', None, 92.55, 'THE MULTIVERSE') |
| 12 | 0:27.70–0:29.63 | REEL | ('council', 0, 0.0) |
| 13 | 0:29.63–0:31.83 | REEL | ('loom', 0, 0.0) |
| 14 | 0:31.83–0:34.00 | REEL | ('trailer', None, 5.15) |
| 15 | 0:34.00–0:36.03 | CLIP | ('born', 0, 0.0, 'A NEW UNIVERSE') |
| 16 | 0:36.03–0:37.00 | CLIP | ('tva', 0, 0.0, 'THE TVA') |
| 17 | 0:37.00–0:38.03 | REEL | ('dying', 0, 0.0) |
| 18 | 0:38.03–0:39.40 | CLIP | ('sacred', 0, 0.0, 'THE SACRED TIMELINE') |
| 19 | 0:39.40–0:41.07 | REEL | ('hwr', 0, 0.0) |
| 20 | 0:41.07–0:42.07 | CLIP | ('loki_hands', 0, 0.92, 'THE THRONE') |
| 21 | 0:42.07–0:48.93 | BREAK | ('godbreak', 1.9, 8.75, 'THE GOD HE NEEDS TO BE') |
| 22 | 0:48.93–0:51.00 | FACE | tight |
| 23 | 0:51.00–0:52.80 | REEL | ('pack', None, 25.0) |
| 24 | 0:52.80–0:55.77 | REEL | ('marvtear', None, 0.5) |
| 25 | 0:55.77–0:57.87 | CLIP | ('marvtear', None, 9.2, 'TWO BUBBLES') |
| 26 | 0:57.87–0:59.87 | REEL | ('marvtear', None, 14.4) |
| 27 | 0:59.87–1:02.43 | CLIP | ('marvtear', None, 45.55, 'A UNIVERSE, GONE') |
| 28 | 1:02.43–1:10.17 | CARD | incursion |
| 29 | 1:10.17–1:14.23 | CARD | rule |
| 30 | 1:14.23–1:17.63 | CARD | strange |
| 31 | 1:17.63–1:18.97 | CLIP | ('trailer', None, 53.25, 'THE FINAL TRAILER') |
| 32 | 1:18.97–1:20.37 | REEL | ('trailer', None, 55.2) |
| 33 | 1:20.37–1:21.47 | CLIP | ('heist', 0, 0.0, 'THE TIME HEIST') |
| 34 | 1:21.47–1:23.07 | REEL | ('pack', None, 0.3) |
| 35 | 1:23.07–1:27.13 | CARD | stolen |
| 36 | 1:27.13–1:28.27 | CLIP | ('dance', None, 2.0, 'STEVE AND PEGGY') |
| 37 | 1:28.27–1:29.30 | REEL | ('trailer', None, 15.0) |
| 38 | 1:29.30–1:30.53 | CLIP | ('trailer', None, 90.3, "THOR'S DAUGHTER, LOVE") |
| 39 | 1:30.53–1:35.27 | BREAK | ('trailer', 21.45, 26.2, 'STEVEN GRANT ROGERS?') |
| 40 | 1:35.27–1:36.97 | FACE | tight |
| 41 | 1:36.97–1:38.20 | REEL | ('trailer', None, 87.0) |
| 42 | 1:38.20–1:39.70 | CLIP | ('trailer', None, 126.3, 'DESTROYED?') |
| 43 | 1:39.70–1:41.70 | REEL | ('trailer', None, 173.06) |
| 44 | 1:41.70–1:43.67 | FACE | wide |
| 45 | 1:43.67–1:45.77 | CLIP | ('trailer', None, 158.3, 'THE OLD AVENGERS') |
| 46 | 1:45.77–1:46.27 | REEL | ('trailer', None, 129.25) |
| 47 | 1:46.27–1:46.73 | REEL | ('trailer', None, 96.4) |
| 48 | 1:46.73–1:47.53 | REEL | ('trailer', None, 114.12) |
| 49 | 1:47.53–1:48.97 | CLIP | ('trailer', None, 122.9, 'THE NEW AVENGERS') |
| 50 | 1:48.97–1:50.60 | CLIP | ('trailer', None, 112.2, 'THE THUNDERBOLTS') |
| 51 | 1:50.60–1:52.27 | CLIP | ('trailer', None, 141.2, 'THE ORIGINAL X-MEN') |
| 52 | 1:52.27–1:53.30 | CLIP | ('trailer', None, 119.76, 'THE FANTASTIC FOUR') |
| 53 | 1:53.30–1:55.77 | REEL | ('trailer', None, 64.55) |
| 54 | 1:55.77–1:56.20 | REEL | ('trailer', None, 162.0) |
| 55 | 1:56.20–1:57.37 | CLIP | ('trailer', None, 136.78, "ON DOOM'S SIDE") |
| 56 | 1:57.37–2:05.37 | CARD | side |
| 57 | 2:05.37–2:06.37 | CLIP | ('marvtear', None, 57.65, 'CAPTAIN MARVEL') |
| 58 | 2:06.37–2:08.83 | CLIP | ('trailer', None, 155.55, 'TOMORROW') |
| 59 | 2:08.83–2:09.60 | REEL | ('trailer', None, 133.4) |
| 60 | 2:09.60–2:10.60 | REEL | ('trailer', None, 135.25) |
| 61 | 2:10.60–2:12.27 | CLIP | ('slip', 0, 0.0, "LOKI'S ROLE?") |
| 62 | 2:12.27–2:16.07 | CARD | questions |
| 63 | 2:16.07–2:17.33 | CLIP | ('trailer', None, 171.5, 'SOON ENOUGH') |
| 64 | 2:17.33–2:19.90 | FACE | wide |
| 65 | 2:19.90–2:22.93 | REEL | ('trailer', None, 177.0) |
| 66 | 2:22.93–2:25.93 | CARD | end |
