"""Who is talking, per word: voice-timbre models (MFCC + GMM) for her (H) and him (M), seeded from words
whose pitch is clearly one or the other.  python speakers.py -> tmp/word_f0.json, tmp/word_spk.json"""
import json, numpy as np, librosa
from sklearn.mixture import GaussianMixture

SR = 16000; HOP = 160
WAV, WORDS = "tmp/anime_talk.wav", "tmp/anime_talk.words.json"

def main():
    W = json.load(open(WORDS)); y, _ = librosa.load(WAV, sr=SR, mono=True)
    f0 = librosa.yin(y, fmin=70, fmax=400, sr=SR, frame_length=1024, hop_length=HOP)
    rms = librosa.feature.rms(y=y, frame_length=400, hop_length=HOP)[0]; n = min(len(f0), len(rms))
    loud = rms[:n] > np.percentile(rms, 40)
    def wf(w): a, b = int(w["s"] * SR / HOP), int(w["e"] * SR / HOP); return slice(max(0, a), min(n, max(b, a + 3)))
    wp = []
    for w in W:
        sl = wf(w); v = f0[sl][loud[sl[0]:sl[1]] if False else loud[sl]] if True else None
        wp.append(float(np.median(v)) if len(v) >= 3 else None)
    json.dump(wp, open("tmp/word_f0.json", "w"))
    m = librosa.feature.mfcc(y=y, sr=SR, n_mfcc=20, n_fft=400, hop_length=HOP, n_mels=40)
    f = np.vstack([m[1:], librosa.feature.delta(m[1:])]).T[:n]; f = (f - f.mean(0)) / (f.std(0) + 1e-6)
    def frames_of(idx):
        out = [f[wf(W[i])][loud[wf(W[i])]] for i in idx]; out = [o for o in out if len(o)]
        return np.vstack(out) if out else np.zeros((0, f.shape[1]))
    print("pitch percentiles", np.percentile([p for p in wp if p], [10, 25, 50, 75, 90]).round())
    seedH = [i for i, p in enumerate(wp) if p and 205 < p < 330 and W[i]["e"] - W[i]["s"] > 0.15]
    seedM = [i for i, p in enumerate(wp) if p and 80 < p < 145 and W[i]["e"] - W[i]["s"] > 0.15]
    rng = np.random.default_rng(0)
    fit = lambda idx: GaussianMixture(16, covariance_type="diag", random_state=0, max_iter=200).fit(frames_of(idx))
    def score(i, gH, gM):
        fr = f[wf(W[i])][loud[wf(W[i])]]
        return None if len(fr) < 3 else float(gH.score(fr) - gM.score(fr))
    tH, tM = set(rng.choice(seedH, len(seedH) // 2, replace=False)), set(rng.choice(seedM, len(seedM) // 2, replace=False))
    gH, gM = fit(sorted(tH)), fit(sorted(tM))
    okH = [s for s in (score(i, gH, gM) for i in seedH if i not in tH) if s is not None]
    okM = [s for s in (score(i, gH, gM) for i in seedM if i not in tM) if s is not None]
    print(f"held-out: her words right {np.mean([s > 0 for s in okH]):.1%} ({len(okH)}), his {np.mean([s < 0 for s in okM]):.1%} ({len(okM)})")
    gH, gM = fit(seedH), fit(seedM)
    sc = [score(i, gH, gM) for i in range(len(W))]
    lab = [None if s is None or abs(s) < 0.4 else ("H" if s > 0 else "M") for s in sc]
    json.dump({"score": sc, "who": lab}, open("tmp/word_spk.json", "w"))
    print("seeds", len(seedH), len(seedM), "labels", {k: lab.count(k) for k in ("H", "M", None)})

if __name__ == "__main__": main()
