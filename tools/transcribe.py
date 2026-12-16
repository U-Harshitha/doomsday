"""Word-level Whisper transcription. usage: python transcribe.py <out_dir> <media>... -> <out_dir>/<name>.words.json + .wav"""
import sys, json, os, subprocess
from faster_whisper import WhisperModel
import shutil
FF = os.environ.get("FFMPEG") or shutil.which("ffmpeg") or r"C:/Users/harsh/AppData/Local/Microsoft/WinGet/Packages/Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-9.1-full_build/bin/ffmpeg.exe"
out = sys.argv[1]
m = WhisperModel("small.en", device="cpu", compute_type="int8")
for p in sys.argv[2:]:
    name = os.path.splitext(os.path.basename(p))[0].replace(" ", "_")
    wav = os.path.join(out, name + ".wav")
    subprocess.run([FF, "-v", "error", "-y", "-i", p, "-vn", "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", wav], check=True)
    # decode with ffmpeg (avoids PyAV version mismatches inside faster-whisper)
    pcm = subprocess.run([FF, "-v", "error", "-i", wav, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    import numpy as np
    audio = np.frombuffer(pcm, dtype=np.float32).copy()
    segs, info = m.transcribe(audio, word_timestamps=True, vad_filter=True, condition_on_previous_text=False, beam_size=5,
                              initial_prompt="Um, uh, so, like. Okay, so here's the thing.")
    W = []
    for s in segs:
        for w in s.words: W.append({"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3), "p": round(w.probability, 2)})
    json.dump(W, open(os.path.join(out, name + ".words.json"), "w", encoding="utf-8"))
    print("=====", name, flush=True)
    line = []
    for i, w in enumerate(W):
        gap = w["s"] - W[i - 1]["e"] if i else 0
        if gap > 0.3: line.append(f" |{gap:.2f}| ")
        line.append(f"{w['w']}@{w['s']:.2f}" + ("" if w['p'] > 0.6 else f"(p{w['p']})"))
    print(" ".join(line), flush=True)
