# Prompt for the next episode

Open this repo in Claude Code (any machine), make sure the footage is in place, then paste the prompt below. Fill in the parts in [brackets].

---

Make **Road to Doomsday Episode [02] — [Sam Wilson & Bucky]**.

Use the `road-to-doomsday-episode` skill and follow it exactly: copy `Episode 01/work` to `Episode [02]/work` and only change the tables. It must look and sound like Episode 01 (read `Episode 01/README.md` and `_brand/BRAND.md` first): vertical 1080x1920 Reel, animated comic-book cards (never plain text), horizontal clips shown whole and never cropped, source tags only on full-screen clips, red countdown "[16] DAYS TO DOOMSDAY" in every frame, accent [#6B7890 / #A9B6CC], captions with one gold keyword per line, −14 LUFS.

Footage (in `[Sam and Bucky]/`):
- Raw takes of me talking, in this order: [rawfootage1.MP4 (main, comes first)], [rawfootage2.MP4]
- Scene pack: [scenepack.mp4] — split it into shots and place 2–5 s clips where they match what I'm saying
- Trailer: `avengers-doomsday-final-trailer-...mp4` at the repo root — use only shots where [Sam / Bucky] is clearly on screen, at the start (cold open) and at the end
- My screen recordings: [screenrec1.mp4 → put it where I say "..."], [screenrec2.mp4 → "..."]

Cut rough bits and gaps but never cut a word. Keep the end card teasing tomorrow: [Ep 03 · Thor].

Build it on this machine, check it (contact sheet, a still from every clip, loudness, black frames), then give me the final MP4 plus a phone-size preview, and commit + push `Episode [02]/` to GitHub.

---

## Notes
- Countdown = 18 − episode number. Accents for every episode are in the skill and in `_brand/BRAND.md`.
- First run on a new machine: see `SETUP.md`.
- Building in a Claude **cloud** session was tried for Ep 01 and produced nothing for hours; build locally.
