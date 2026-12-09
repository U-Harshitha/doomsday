# Setting up on another computer

1. **Install**
   - Git + Git LFS (`git lfs install`)
   - FFmpeg **7 or newer**, a "full" build with libass, libx264 and libdav1d (AV1). Windows: `winget install Gyan.FFmpeg`. Mac: `brew install ffmpeg`. If it is not on PATH, set the `FFMPEG` environment variable to the ffmpeg executable.
   - Python 3.11, then `pip install -r requirements.txt` (on Windows, `pip install --user -r requirements.txt` if the system Python is locked).
   - Claude Code. The skills in `.claude/skills/` load automatically when you open this folder — nothing to install.
2. **Get the repo**
   ```
   git clone https://github.com/U-Harshitha/doomsday
   cd doomsday
   git lfs pull
   ```
3. **Check it works** — copy the footage in first (raw takes, clips and the trailer are not on GitHub), then re-render Episode 01 from scratch (≈25 min, needs ~1.5 GB free disk for intermediates):
   ```
   cd "Episode 01/work"
   python -X utf8 build.py all
   ```
   (The word lists, cut list and shot lists are committed in `Episode 01/work/tmp/`; the build re-creates everything else.)
   Whisper downloads the `small.en` model (~500 MB) the first time. On an 8 GB machine keep `small.en`; `medium.en` runs out of memory.
4. **Make the next episode** — paste the prompt in `NEXT_EPISODE_PROMPT.md` into Claude Code.

Notes
- Windows paths: run Python with `-X utf8` if you see encoding errors.
- The repo is private and contains movie clips used for commentary. Keep it private.
- Only final episode videos go to GitHub; footage is git-ignored. Git LFS on GitHub Free includes 10 GiB storage and 10 GiB download per month; each episode's two finals add ~230–370 MB.
