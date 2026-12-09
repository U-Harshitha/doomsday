# Road to Doomsday — video series repo

- Only the final episode videos (`Episode NN/EP*_9x16.mp4`) are on GitHub, in Git LFS (`git lfs pull` after cloning). Raw takes, screen recordings, scene packs, yt-dlp clips and the trailer stay on the editing computer and are git-ignored; copy them in before rebuilding an episode. New machine: `SETUP.md`.
- **To make or change an episode, use the `road-to-doomsday-episode` skill.** Episode 01 is the approved reference: copy `Episode 01/work/` and change only its tables. `NEXT_EPISODE_PROMPT.md` is the prompt template.
- Brand rules: `_brand/BRAND.md` (always follow; the "Approved series format" section at the end wins). Fonts: `_brand/fonts/` (static render instances in `Episode 01/work/fonts/`).
- Editing skills are in `.claude/skills/` (hyperframes, caption-animation, audio-polish, short-form-video, video-design, ffmpeg, remotion, higgsfield (free tier only), unslop, video-perception, chatcut, …).
- Build locally. Claude cloud sessions were too slow for Episode 01.
- Commit finished episodes (`Episode NN/` with the final MP4, README, contact sheet and `work/` scripts) to `main`. Never commit intermediate renders (`work/tmp/` except the word/shot/cut lists).
- Footage includes copyrighted movie clips for commentary; this repo must stay private.
