---
name: road-to-doomsday-episode
description: Make the next "Road to Doomsday" episode (vertical 9:16 Reel, MCU countdown series) so it looks and sounds exactly like Episode 01. Use whenever the user asks to edit, build, render or change any Road to Doomsday episode, or says "make episode N", "next episode", "same as episode 1".
---

# Road to Doomsday — episode workflow

Episode 01 (`Episode 01/`) is the approved reference. Every new episode is built by **copying `Episode 01/work/` and editing its tables**, never by redesigning. Read `_brand/BRAND.md` (look) and `Episode 01/README.md` (what the approved cut does) before starting.

## What the creator approved (do not change unless asked)
- **Format:** vertical Reel 1080x1920, 30 fps, H.264 High CRF 17 `slow`, AAC 320k, −14 LUFS, true peak ≤ −1.5 dBTP. ~2:00–2:15.
- **Structure:** cold open (≈5–6 s of trailer shots where the hero is clearly on screen, trailer audio, Bebas hook line from the creator's own script on top, line 2 in Stark Gold) → animated comic **title card** 2 s with sting → the creator's takes as the spine → animated comic **end card** 3 s teasing tomorrow's episode.
- **Spine:** takes in the order the creator gives. Remove false starts / repeated lines / stumbles by reading the word transcript; remove pauses by **audio level** (pauses > 0.30 s, keep 0.08 s before speech and 0.15 s after). Never cut inside a word. Re-transcribe the cut and check every word survived.
- **Layouts only:** FACE (wide / tight crop), REEL (movie clip in a grid panel above the face, accent seam line, **no source tag**), CLIP (clip full screen on the grid with a Bebas keyword above and **source tag below**), CARD (animated comic panel — never plain text). Horizontal clips are always shown **whole, full width, never cropped**.
- **Comic cards (`comic.py`):** halftone dots in the hero accent, slowly rotating speed lines, thick comic panel (y 250–1380), gold mono narration boxes, starbursts, white speech bubbles, Bebas lettering with black stroke + accent drop shadow, pop / burst / slam entrances with a 4-frame impact shake. Plain area outside the panel so captions stay clean.
- **Always on:** red countdown top-right (`NN DAYS TO DOOMSDAY`, NN = 18 − episode), "ROAD TO DOOMSDAY" bug top-left on a dark backing (hidden while a fact tag shows), fact tags REPORTED / MY THEORY / CONFIRMED / RUMOUR on Doomsday claims, lower third once at ~0:08–0:12.
- **Captions:** Inter ExtraBold 56, sentence-based chunks ≤ 34 chars, max 2 lines, one Stark Gold keyword per line, 4-frame fade, no bounce. Y: face 1420, reel 985, clip 1430, card 1480. Fix names with the `FIX` table (Whisper mishears: Bucky, S.H.I.E.L.D., Agent Carter, 70, multiverse…).
- **Sound:** voice leads; dark synthesized pad 27 dB under; sting on title and end card; clip audio muted in the body (trailer audio only in the cold open).
- **Clip choice:** 2–5 s each, matched to what is being said. Scene detection misses soft cuts — **always confirm the hero is actually on screen** with a frame strip before using a shot (Ep 01 lost time to a Peggy shot labelled as Steve).
- **Creator's own screen recordings** (e.g. `screenrec*.mp4`): crop off cursor, player UI and burned subtitles; slow down at most 1.5× to fill a line; place exactly where the creator asks.

## Steps for episode N
1. `git lfs pull`. Put footage in `<Hero folder>/` (raw takes, scene pack, any recordings). Trailer stays at the repo root.
2. `cp -r "Episode 01/work" "Episode NN/work"` and delete `Episode NN/work/tmp/*` except nothing (start clean).
3. In `Episode NN/work`: `python ../../tools/transcribe.py tmp "<take1>" "<take2>"` (word JSON + wav), then scene-detect the scene pack and trailer and make contact sheets with `sheets.py` (see `Episode 01/README.md` for the exact commands). Look at the sheets and frame strips.
4. Edit the tables in `build.py` (all marked in `Episode 01/README.md` → "What to change per episode"): accent colours, countdown, source paths, `SPANS`, `PLAN`, `WIPES`, `TAGS`, `COLD`, `PACKSRC`, `REC`, `FIX`, `KEY`, lower-third + hook text. Edit `scene()` in `comic.py` for the new cards (keep the same building blocks).
5. `python build.py plan` → check no face flash < 0.9 s and every clip fits its shot. Then `spine`, `segs`, `words`, `ass`, `audio`, `final` (or `all`). Renders take ~25 min on an 8 GB laptop; run long stages in the background.
6. QA: contact sheet (`fps=1/3,tile=8x6`), a still from the middle of every clip segment, `ebur128` loudness, `blackdetect`. Then a ≤ 30 MB phone preview (`-b:v 1500k`).
7. Commit `Episode NN/` (final MP4 is LFS-tracked) and push.

## Per-episode accents (base / bright)
01 Captain America #2B5FB8/#6E9BEA · 02 Sam and Bucky #6B7890/#A9B6CC · 03 Thor #3A7BD5/#8CC4FF · 04 Iron Man #B3262E/#F06A5A · 05 Black Widow family #8E1B24/#E0545E · 06 Black Panther and Namor #5B3FA0/#A58CF0 · 07 Loki #2F7A45/#6CC889 · 08 Ant-Man #A8322F/#E97F6E · 09 Hulk and Shang-Chi #4E8A2E/#9BD36A · 10 Doctor Strange #C25E1F/#F29A55 · 11 Wanda and Vision #A3123A/#F2577F · 12 Spider-Man #C4161C/#F05A5F · 13 Thunderbolts #5A5F68/#B9BEC7 · 14 Fantastic Four #1F6FD1/#6FB0FF · 15 X-Men part 1 #7A2048/#D4709A · 16 X-Men part 2 #D4A017/#F5CF5A · 17 Doom and the Multiverse #2F7A57/#5CC28F
