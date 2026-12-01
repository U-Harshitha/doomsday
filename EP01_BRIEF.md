# Episode 01 — Captain America / Steve Rogers: edit brief (FIRST DRAFT)

Read `_brand/BRAND.md` first and follow it exactly. Accent #2B5FB8 / #6E9BEA. Countdown "17 DAYS TO DOOMSDAY".

## Goal from the creator
"Follow the brand, make an elegant, exciting video." This is a **first draft with the main flow and clips**; the creator will review and request changes, then a final export.

## Output format
- **Vertical Reel, 1080x1920, 30 fps**, H.264 High, CRF ~16–18 (high quality, aim ≤ ~15 Mbps), AAC 320k 48 kHz, −14 LUFS.
- Upscale the 720x1280 face footage with lanczos; do not crop it.

## Footage (all in this repo, Git LFS — run `git lfs pull` first)
| File | Spec | Role |
|---|---|---|
| `Captain America/rawfootage1.MP4` | 720x1280, 30 fps, 2:00, mono | Creator talking — **comes FIRST** |
| `Captain America/rawfootage2.MP4` | 720x1280, 30 fps, 0:27 | Creator talking — comes SECOND |
| `Captain America/cap-transformation.MP4` | 884x1920 vertical, 60 fps, 6 s, HEVC | Super-soldier serum transformation |
| `Captain America/captain-america-scenepack.mp4` | 1920x1080, 60 fps, 1:40, AV1 | Many different Captain America scenes |
| `avengers-doomsday-final-trailer-...mp4` | 1920x804 (2.39:1), 23.976 fps, 3:15, AV1 | Avengers: Doomsday final trailer |

## Structure
1. **Cold open (beginning):** clips from the Doomsday trailer that show **Steve Rogers** (find them by looking at frames — only shots where Steve/Cap is on screen). Hook text in Bebas over the clip in the first 3 s. Then the title card (2 s, sting).
2. **Main body:** rawfootage1 then rawfootage2 as the spine (the creator's voice drives everything).
   - **Cut rough bits, false starts, repeated lines and silent gaps.** Never cut a word abruptly: cut in the gaps between words using word-level timestamps (faster-whisper), keep ~80–120 ms of pad, and use short (10–20 ms) audio crossfades at every cut to avoid pops. Re-listen to every cut.
   - Where the creator mentions the **super-soldier serum / transformation**, put `cap-transformation.MP4` there (it's already vertical — fit it full-frame, voice over it).
   - Split the **scene pack** into its individual shots (scene detection) and place 2–5 s clips where they match what the creator is saying (WWII/First Avenger, shield, Avengers, Winter Soldier, Civil War, Endgame "Avengers assemble", passing the shield, etc. — match by content). Keep a healthy mix: the brand target is roughly 30% face / 45% clips / 25% graphics; PiP (clip + face circle) counts as clip time.
   - Face alone never more than ~10 s; no screen longer than 6 s without a change.
   - Lower third once around 0:15. Fact tags (CONFIRMED / REPORTED / RUMOUR / MY THEORY) whenever a Doomsday claim is made.
3. **Ending:** more Steve Rogers shots from the Doomsday trailer under the creator's take/tease, then end.

## Horizontal clips in a vertical frame — DO NOT CROP CONTENT
All movie clips (scene pack, trailer) are horizontal. Show the **whole frame, uncropped**: scale to the full 1080 width (16:9 → 1080x608; trailer 2.39:1 → 1080x452) on a Snap Black / grid panel. Two layouts:
- **Clip over face (Reel layout):** clip in the top half, the creator's face below, subtitles on the seam. Use while the creator is talking about the clip.
- **Clip full (layout B vertical):** clip centred, Bebas keyword or quote above, source tag below, subtitles bottom area.
Every movie clip gets its source tag for its full duration. Countdown top-right always.

## Audio
Creator voice is the lead. Duck clip audio under voice; let an iconic line through only if it plays in a gap. Optional subtle music bed 20–25 dB under the voice (synthesize it or leave it out — no copyrighted music beyond the trailer's own audio in the cold open/ending). Two-pass loudnorm to −14 LUFS.

## Captions
Transcribe the final cut (faster-whisper, word timestamps). Max 2 lines, Inter 800, 54 px, one Stark Gold keyword per line, 4-frame fade, no bounce. Check spelling of names (Steve Rogers, Bucky, Peggy, Erskine, HYDRA, Doomsday, Doctor Doom, Sam Wilson).

## Deliverables (commit to branch `ep01-draft`, NOT main)
- `Episode 01/EP01_CaptainAmerica_DRAFT_9x16.mp4` (Git LFS)
- `Episode 01/EP01_timeline.md` — a timecoded list of every segment: source file + in/out, layout used, on-screen text, what was cut from the raw footage (so the creator can ask for changes by timecode).
- `Episode 01/contact_sheet.jpg` — one frame every ~3 s, for a quick visual check.
- The build scripts in `Episode 01/work/` so the final can be re-rendered after notes.
Don't commit intermediate renders or extracted frames.

## Quality checks before pushing
- Watch frames at every cut and every clip (extract stills) — no black frames, no cropped clip content, text inside safe area (top 220 px / bottom 380 px reserved for platform UI except the countdown and subtitles placement per brand), countdown visible in every frame.
- Measure loudness (target −14 LUFS ±1, TP ≤ −1).
- Re-transcribe the final audio and confirm no word is clipped at a cut.
