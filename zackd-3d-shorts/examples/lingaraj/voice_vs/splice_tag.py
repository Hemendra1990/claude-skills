"""v2: append the narrated end-card tag ("That's the real platform. Go on, take a peek.") after the last line.
Source: tag/b_512.wav (VoiceStudio ca2b8a4d, seed 512, speed 0.875, generated after the last line for natural prosody);
the tag is cut from it and level-matched to the last line. Earlier word times do not move."""
import json, shutil, subprocess, os
import numpy as np
SR = 48000
def load(p):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "quiet", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                        capture_output=True).stdout, np.float32).astype(np.float64)
def save(p, x):
    import wave
    with wave.open(p, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(np.clip(np.round(x * 32767), -32768, 32767).astype("<i2").tobytes())
if not os.path.exists("voice_v1.wav"):
    for a, b in (("voice.wav", "voice_v1.wav"), ("words.json", "words_v1.json"), ("lines.json", "lines_v1.json"), ("voice_eq.wav", "voice_eq_v1.wav")):
        shutil.copy(a, b)
v = load("voice_v1.wav"); W = json.load(open("words_v1.json")); L = json.load(open("lines_v1.json"))
src = load("tag/b_512.wav"); TW = json.load(open("tag/wb_512.json"))
i0 = [k for k, w in enumerate(TW) if w["word"].strip().lower().startswith("that")][0]
a, b = TW[i0]["start"] - 0.03, TW[-1]["end"] + 0.12
def squeeze(x, words, base, keep=0.08):
    """Shrink the quiet run around each pause between tag words to `keep` seconds (energy based, 10 ms frames)."""
    hop = 480; fr = x[: len(x) // hop * hop].reshape(-1, hop); r = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)
    quiet = r < r.max() - 32; cuts = []
    for w0, w1 in zip(words, words[1:]):
        mid = ((w0["end"] + w1["start"]) / 2 - base)
        k = int(mid * SR / hop)
        if not (0 < k < len(quiet)) or not quiet[k] or w1["start"] - w0["end"] < 0.1:
            continue
        lo, hi = k, k
        while lo > 0 and quiet[lo - 1]: lo -= 1
        while hi < len(quiet) - 1 and quiet[hi + 1]: hi += 1
        run = (hi - lo + 1) * hop / SR
        if run > keep:
            rem = run - keep; c0 = (lo * hop / SR) + keep / 2
            cuts.append((c0, rem))
    out, last = [], 0.0
    for c0, rem in sorted(cuts):
        out.append(x[int(last * SR):int(c0 * SR)]); last = c0 + rem
    out.append(x[int(last * SR):])
    def mp(t):
        return t - sum(rem for c0, rem in cuts if c0 < t - base) if True else t
    return np.concatenate(out), cuts


def active_rms(x):
    fr = x[: len(x) // 480 * 480].reshape(-1, 480); r = np.sqrt((fr ** 2).mean(1)); thr = r.max() * 10 ** (-30 / 20)
    return np.sqrt((fr[r > thr] ** 2).mean())
tag = src[int(a * SR):int(b * SR)].copy()
tag, CUTS = squeeze(tag, TW[i0:], a)
def tmap(t):                                              # source time -> time inside the squeezed tag
    u = t - a
    return u - sum(rem for c0, rem in CUTS if c0 < u)
last = [w for w in W if w["line"] == W[-1]["line"]]
ref = v[int(last[0]["start"] * SR):int(last[-1]["end"] * SR)]
g = active_rms(ref) / active_rms(tag); tag *= g
n = int(0.01 * SR); tag[:n] *= np.linspace(0, 1, n); tag[-n:] *= np.linspace(1, 0, n)
T0 = round(W[-1]["end"] + 0.12, 3)                        # 0.12 s after "standing." (under the 150 ms gap count)
out = np.concatenate([v[:int(T0 * SR)], tag])
peak = np.abs(out).max()
if peak > 0.89: out *= 0.89 / peak
save("voice.wav", out)
li = W[-1]["line"] + 1
for w in TW[i0:]:
    W.append(dict(word=w["word"].strip(), start=round(T0 + tmap(w["start"]), 3), end=round(T0 + tmap(w["end"]), 3), line=li))
json.dump(W, open("words.json", "w"), indent=0)
tagw = [w for w in W if w["line"] == li]
L.append(dict(line=li + 1, t0=tagw[0]["start"], t1=tagw[-1]["end"], first=tagw[0]["word"], last=tagw[-1]["word"], n=len(tagw)))
json.dump(L, open("lines.json", "w"), indent=0)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "voice.wav", "-af", "equalizer=f=2800:t=q:w=1.0:g=3.5", "-ar", "48000", "-ac", "1",
                "-c:a", "pcm_s16le", "voice_eq.wav"], check=True)
print("cuts", [(round(c, 2), round(r, 2)) for c, r in CUTS]); print("gain %.2f dB, tag %.2f-%.2f s, voice length %.3f s, last word end %.3f" % (20 * np.log10(g), T0, T0 + len(tag) / SR, len(out) / SR, W[-1]["end"]))
print(" ".join("%s@%.2f" % (w["word"], w["start"]) for w in tagw))
