"""Who is talking, per word: voice-timbre models (MFCC + GMM) for her (H) and him (M),
seeded from words whose pitch is clearly one or the other.  -> tmp/word_spk.json"""
import json, numpy as np, librosa
from sklearn.mixture import GaussianMixture
import pod

SR = 16000; HOP = 160
def features():
    y, _ = librosa.load("tmp/friend_talk.wav", sr=SR, mono=True)
    m = librosa.feature.mfcc(y=y, sr=SR, n_mfcc=20, n_fft=400, hop_length=HOP, n_mels=40)
    f = np.vstack([m[1:], librosa.feature.delta(m[1:])]).T
    f = (f - f.mean(0)) / (f.std(0) + 1e-6)
    rms = librosa.feature.rms(y=y, frame_length=400, hop_length=HOP)[0]
    return f, rms

def word_frames(w, n):
    a, b = int(w["s"] * SR / HOP), int(w["e"] * SR / HOP)
    return slice(max(0, a), min(n, max(b, a + 3)))

def main():
    W = pod.words(); f0 = json.load(open("tmp/word_f0.json")); f, rms = features(); n = len(f)
    loud = rms > np.percentile(rms, 40)
    def frames_of(idx):
        out = []
        for i in idx:
            sl = word_frames(W[i], n); fr = f[sl][loud[sl]]
            if len(fr): out.append(fr)
        return np.vstack(out) if out else np.zeros((0, f.shape[1]))
    seedH = [i for i, p in enumerate(f0) if p and 205 < p < 320 and W[i]["e"] - W[i]["s"] > 0.15]
    seedM = [i for i, p in enumerate(f0) if p and 85 < p < 145 and W[i]["e"] - W[i]["s"] > 0.15]
    rng = np.random.default_rng(0)
    def fit(idx): return GaussianMixture(16, covariance_type="diag", random_state=0, max_iter=200).fit(frames_of(idx))
    # held-out check against the confident pitch seeds
    tH, tM = set(rng.choice(seedH, len(seedH) // 2, replace=False)), set(rng.choice(seedM, len(seedM) // 2, replace=False))
    gH, gM = fit(sorted(tH)), fit(sorted(tM))
    def score(i, gH, gM):
        sl = word_frames(W[i], n); fr = f[sl][loud[sl]]
        return None if len(fr) < 3 else float(gH.score(fr) - gM.score(fr))
    okH = [score(i, gH, gM) for i in seedH if i not in tH]; okM = [score(i, gH, gM) for i in seedM if i not in tM]
    okH = [s for s in okH if s is not None]; okM = [s for s in okM if s is not None]
    print(f"held-out: her words right {np.mean([s > 0 for s in okH]):.1%} ({len(okH)}), his words right {np.mean([s < 0 for s in okM]):.1%} ({len(okM)})")
    gH, gM = fit(seedH), fit(seedM)
    sc = [score(i, gH, gM) for i in range(len(W))]
    lab = [None if s is None or abs(s) < 0.4 else ("H" if s > 0 else "M") for s in sc]
    json.dump({"score": sc, "who": lab}, open("tmp/word_spk.json", "w"))
    print("seeds", len(seedH), len(seedM), "labels", {k: lab.count(k) for k in ("H", "M", None)})

if __name__ == "__main__": main()
