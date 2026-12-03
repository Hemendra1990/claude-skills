"""Append the narrated end-card tag ("That's the real tower today, in stone.") after the last line.
Source: tag/voice.wav (VoiceStudio ca2b8a4d, seed 512, speed 0.875, generated after the last line for natural prosody).
Earlier word times do not move. Keeps voice_main.wav / words_main.json as the untagged originals."""
import json, shutil, subprocess, os, wave
import numpy as np
SR = 48000
def load(p):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "quiet", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                        capture_output=True).stdout, np.float32).astype(np.float64)
def save(p, x):
    with wave.open(p, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(np.clip(np.round(x * 32767), -32768, 32767).astype("<i2").tobytes())
if not os.path.exists("voice_main.wav"):
    shutil.copy("voice.wav", "voice_main.wav"); shutil.copy("words.json", "words_main.json")
v = load("voice_main.wav"); W = json.load(open("words_main.json"))
src = load("tag/voice.wav"); TW = json.load(open("tag/words.json"))
i0 = [k for k, w in enumerate(TW) if w["word"].lower().startswith("that")][0]
a, b = TW[i0]["start"] - 0.03, TW[-1]["end"] + 0.15
tag = src[int(a * SR):int(b * SR)].copy()
def active_rms(x):
    fr = x[: len(x) // 480 * 480].reshape(-1, 480); r = np.sqrt((fr ** 2).mean(1)); thr = r.max() * 10 ** (-30 / 20)
    return np.sqrt((fr[r > thr] ** 2).mean())
last = [w for w in W if w["line"] == W[-1]["line"]]
ref = v[int(last[0]["start"] * SR):int(last[-1]["end"] * SR)]
tag *= active_rms(ref) / active_rms(tag)
n = int(0.01 * SR); tag[:n] *= np.linspace(0, 1, n); tag[-n:] *= np.linspace(1, 0, n)
T0 = round(W[-1]["end"] + 0.14, 3)
out = np.concatenate([v[:int(T0 * SR)], np.zeros(max(0, int(T0 * SR) - len(v))), tag])
save("voice.wav", out)
nl = W[-1]["line"] + 1
W2 = W + [dict(word=w["word"], start=round(T0 + w["start"] - a, 3), end=round(T0 + w["end"] - a, 3), line=nl, tag=True) for w in TW[i0:]]
json.dump(W2, open("words.json", "w"), indent=1)
print("TAG at %.2f s, voice now %.2f s, tag words:" % (T0, len(out) / SR), [(w["word"], w["start"]) for w in W2[len(W):]])
