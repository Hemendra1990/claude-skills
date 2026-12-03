"""Original horror bed: low drone (A1 + Bb1 beating), filtered wind noise, detuned music-box motif in A minor, stings.
usage: horror_bed.py OUT.wav DURATION [--stings 22.1,30.0,40.9]"""
import sys, subprocess, numpy as np
SR = 48000; dur = float(sys.argv[2]); out = sys.argv[1]
stings = [float(x) for x in sys.argv[sys.argv.index("--stings") + 1].split(",")] if "--stings" in sys.argv else []
t = np.arange(int(dur * SR)) / SR; rng = np.random.default_rng(3)
lfo = 0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * t)
drone = (np.sin(2 * np.pi * 55 * t) + 0.7 * np.sin(2 * np.pi * 58.27 * t) + 0.35 * np.sin(2 * np.pi * 110.3 * t) + 0.2 * np.sin(2 * np.pi * 164.8 * t)) * lfo
n = rng.standard_normal(len(t)); N = np.fft.rfft(n); f = np.fft.rfftfreq(len(n), 1 / SR); N *= np.exp(-((f - 420) / 260) ** 2); wind = np.fft.irfft(N, len(n))
wind *= (0.5 + 0.5 * np.sin(2 * np.pi * 0.11 * t + 1)) / (np.abs(wind).max() + 1e-9)
def box(freq, start, length=2.2):
    i0 = int(start * SR); L = int(length * SR); tt = np.arange(L) / SR
    w = sum(a * np.sin(2 * np.pi * freq * m * tt * (1 + 0.004 * np.sin(2 * np.pi * 5 * tt))) for m, a in ((1, 1), (2.01, 0.35), (3.98, 0.12))) * np.exp(-tt * 2.2)
    return i0, w
motif = [440.0, 523.25, 659.25, 587.33, 523.25, 493.88, 440.0, 0, 415.3, 440.0, 0, 0]   # A C E D C B A . G# A
mb = np.zeros(len(t)); step = 0.62; s = 2.0
while s < dur - 3:
    for k, fr in enumerate(motif):
        if fr and s + k * step < dur - 2.3:
            i0, w = box(fr * (0.5 if (int(s) // 12) % 2 else 1), s + k * step); e = min(len(mb), i0 + len(w)); mb[i0:e] += w[:e - i0]
    s += len(motif) * step + 1.5
sting = np.zeros(len(t))
for st in stings:
    i0 = int(st * SR); L = int(3.5 * SR); tt = np.arange(L) / SR
    w = (np.sin(2 * np.pi * 36.7 * tt) + 0.6 * np.sin(2 * np.pi * 73.4 * tt * (1 - 0.05 * tt)) + 0.4 * rng.standard_normal(L) * np.exp(-tt * 6)) * np.exp(-tt * 1.1)
    e = min(len(sting), i0 + L); sting[i0:e] += w[:e - i0]
mix = 0.30 * drone + 0.18 * wind + 0.22 * mb + 0.55 * sting
# cheap reverb: a few decaying taps
for d, g in ((0.031, 0.5), (0.067, 0.4), (0.113, 0.3), (0.197, 0.22), (0.293, 0.15)):
    k = int(d * SR); mix[k:] += g * mix[:-k] * 0.5
mix[:SR] *= np.linspace(0, 1, SR); mix[-2 * SR:] *= np.linspace(1, 0, 2 * SR)
mix = 0.8 * mix / np.abs(mix).max()
subprocess.run(["ffmpeg", "-v", "quiet", "-y", "-f", "f64le", "-ar", str(SR), "-ac", "1", "-i", "-", out], input=mix.astype(np.float64).tobytes(), check=True)
print("wrote", out, f"{dur:.1f}s")
