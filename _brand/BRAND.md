# Road to Doomsday: brand spec

Source of truth: the brand kit page (claude.ai artifact RoLzGk6gdnRSMREnBFMjgV). This file is the text copy for editors and agents.

MCU-*inspired* fan series. Never use the Marvel Studios logo, the flip-book intro or official title fonts.

## Series colours (fixed in all 17 episodes)
| Name | Hex | Use |
|---|---|---|
| Snap Black | #0B0E14 | Graphics background, map grid base |
| Panel | #141924 | Panels |
| Raised / grid lines | #222938 | Grid lines, raised panels |
| Vibranium Silver | #A7B0C0 | Secondary text, outlines, REPORTED tag |
| Arc White | #F1F3F7 | All main text on video |
| Stark Gold | #F2B53A | ONE keyword per subtitle line, theory links |
| Assemble Red | #D72631 | Countdown ONLY |
| Time Stone Green | #3DBE7A | CONFIRMED tag |
| Mind Stone Yellow | #F2C531 | RUMOUR tag |

## Hero accent (the only colour that changes per episode)
Used on: lower third, PiP ring, map highlight, armour wipe, episode number.
Ep 01 Captain America: base **#2B5FB8**, bright **#6E9BEA** (shield blue). Countdown in Ep 01: **17 DAYS TO DOOMSDAY**.
(Ep N countdown = 18 - N days.)

## Fonts (in `_brand/fonts/`, never add a fourth)
- **Bebas Neue**, ALL CAPS, tracking +5: titles, thumbnails, quote cards, lower third line 1, big hook words
- **Inter** ExtraBold 800 for subtitles, SemiBold 600 for labels, sentence case
- **JetBrains Mono** Bold 700: countdown, dates, source tags, fact tags (UPPERCASE)

Sizes at 1080 wide: title card 220px · quote card 120px · lower third l1 64px · subtitles 54px · labels 36px · source tag 30px · countdown/tags 32px.

## Components
- **Countdown**: top-right in EVERY frame. Assemble Red box, Arc White JetBrains Mono 700.
- **Fact tags** (top-left, while the claim is being said, every claim about Doomsday): CONFIRMED (green bg, black text) · REPORTED (silver bg) · RUMOUR (yellow bg) · MY THEORY (transparent, Arc White outline).
- **Subtitles**: max 2 lines, centred, Inter 800, Arc White with black shadow, ONE keyword per line in Stark Gold. NO word-by-word bounce; 4-frame fade only.
- **Source tag** on every movie clip for its whole duration: JetBrains Mono, Arc White on Snap Black 80%, left bar in hero accent bright. E.g. `CAPTAIN AMERICA: THE FIRST AVENGER (2011)`, `AVENGERS: DOOMSDAY — FINAL TRAILER`.
- **Lower third** once per episode (~0:15): line 1 Bebas on hero accent, line 2 Inter on Arc White (`Road to Doomsday`).
- **Title card** 2 s right after the cold open: grid background, `EP 01 / 17` (mono, hero accent bright), hero name huge in Bebas, one-line question in Inter 600 silver.
- **Series bug**: "ROAD TO DOOMSDAY" small, top-left, when no fact tag is showing.

## Layouts (only these)
A face · B clip full + source tag · C clip + face circle (PiP, hero-accent ring) · D split · E map/timeline on grid · F title/quote card.
Reel (9:16) variant: clip on top, face below, subtitles on the seam; first 3 s put the hook in Bebas over the clip.

## Transitions and motion
- Hard cut by default.
- "Armour wipe": 6-frame hero-accent bar sweeping left→right, ONLY between blocks.
- Text animates in over 8 frames, slide up 20 px.
- NO zoom punches, star wipes, glitch effects.

## Pacing
- Face alone max 10 s. No screen lasts > 6 s without a change.
- Every fact gets a picture (clip, map or card).
- Clips 2–5 s each (fair use), never a whole scene, always with commentary over or right after.

## Sound
Voice always loudest, export ~ −14 LUFS integrated, true peak ≤ −1 dBTP. Music bed 20–25 dB under voice. Same 3 s sting on the title card each episode. Clip audio only for iconic lines; otherwise duck under voice.

## Look of face footage
Slightly cool grade, natural skin, same preset on every face shot.

## Approved series format (from Episode 01, 2026-12-01) — overrides the 16:9 notes above
- **Deliver as a vertical Reel**: 1080x1920, 30 fps. The creator's footage is vertical; the 16:9 layouts above are the YouTube reference only.
- **No plain text cards.** Every graphic card is an animated comic-book panel (halftone dots in the hero accent, speed lines, panel border, gold narration boxes, starbursts, speech bubbles, Bebas lettering with black stroke + accent shadow, pop/burst/slam with a short impact shake). Implementation: `Episode 01/work/comic.py`.
- **Source tag only when the clip is full screen** (CLIP layout, cold open). Clips sitting above the creator's head (REEL layout) have no tag.
- Horizontal movie clips are always shown whole at full width — never cropped.
- Countdown box top-right at y≈150 (inside the Reels safe area); bug/tags top-left at the same height; bug has a dark backing so it reads on light walls.
- Captions: Inter ExtraBold 56 px; y = 1420 face, 985 reel, 1430 full clip, 1480 card.
- The full approved recipe is the `road-to-doomsday-episode` skill (`.claude/skills/`).
