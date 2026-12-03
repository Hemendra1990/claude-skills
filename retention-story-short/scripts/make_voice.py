"""Narration via VoiceStudio (local OmniVoice, http://localhost:3900): one continuous, loud, gap-free take.

  python make_voice.py voice.txt [--speed 1.07] [--profile 3fd58826] [--gap 0.07]

1. POST /generate with the saved narrator profile ("Shorts Narrator (EN)", design voice, seed 42) -> raw.wav
2. squeeze every pause to <= --gap seconds (10 ms crossfades), trim head/tail
3. even, loud level: 2-stage RMS compressor (slow leveller + fast 4:1) + 4x-oversampled peak limiter at -1.5 dBFS,
   then integrated loudness -16 LUFS (the mix masters to -15 LUFS)
4. words.json from faster-whisper "small" with word timestamps (asr venv) -> hand-check the printout
Writes voice.wav (48 kHz mono 16-bit), raw.wav, words_raw.json, words.json, report.txt.
"""
import argparse, json, os, subprocess, sys, wave
import numpy as np
from scipy import signal, ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
ASR_PY = os.path.expanduser("~/.cache/retention-short-venv/bin/python")  # the old elephants-bees-short/asr-venv is gone
SR = 48000


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "quiet", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def save(path, x):
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(np.clip(np.round(x * 32767), -32768, 32767).astype("<i2").tobytes())


def generate(text, profile, speed, seed, out):
    # engine=omnivoice: the app's ACTIVE engine can be MLX-Audio/Kokoro (seen 2026-11-20), which ignores clone profiles and
    # still answers HTTP 200 with a generic voice
    cmd = ["curl", "-s", "-m", "1200", "-X", "POST", "localhost:3900/generate", "-F", "engine=omnivoice", "-F", f"text={text}", "-F", "language=en",
           "-F", f"profile_id={profile}", "-F", f"seed={seed}", "-F", "num_step=32", "-F", f"speed={speed}", "-o", out, "-w", "%{http_code}"]
    code = subprocess.run(cmd, capture_output=True, text=True).stdout
    if code != "200":
        raise SystemExit(f"VoiceStudio /generate failed: HTTP {code} (is the VoiceStudio app running? curl localhost:3900/health)")


ASR_CHECK = r"""
import json, sys
from faster_whisper import WhisperModel
m = WhisperModel("small", device="cpu", compute_type="int8", download_root="/Users/hemendra/.cache/huggingface/hub")
out = {}
for f in sys.argv[1:]:
    _ld = lambda f: __import__("numpy").frombuffer(__import__("subprocess").run(["ffmpeg", "-nostdin", "-v", "quiet", "-i", f, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, dtype="float32")  # PyAV in the venv rejects metadata_errors: decode with ffmpeg
    segs, _ = m.transcribe(_ld(f), language="en", beam_size=5)
    out[f] = " ".join(s.text for s in segs)
print(json.dumps(out))
"""


_ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
_TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()


def spell(n):
    """digits as a narrator reads them: 953 -> nine hundred fifty three, 1799 -> seventeen ninety nine, 2003 -> two thousand three"""
    def two(k): return _ONES[k] if k < 20 else _TENS[k // 10] + ("" if k % 10 == 0 else " " + _ONES[k % 10])
    def three(k): return (_ONES[k // 100] + " hundred" + ("" if k % 100 == 0 else " " + two(k % 100))) if k >= 100 else two(k)
    if 1100 <= n <= 1999 and n % 100 != 0: return two(n // 100) + " " + (two(n % 100) if n % 100 >= 10 else "oh " + _ONES[n % 100])
    if n >= 1000: return three(n // 1000) + " thousand" + ("" if n % 1000 == 0 else " " + three(n % 1000))
    return three(n)


def norm_words(t):
    import re
    t = t.lower().replace("%", " percent").replace("-", " ")
    return " ".join(spell(int(w)) if w.isdigit() and len(w) < 7 else w for w in re.findall(r"[a-z0-9']+", t)).split()


def similarity(a, b):
    import difflib
    return difflib.SequenceMatcher(None, norm_words(a), norm_words(b)).ratio()


def generate_lines(lines, profile, speed, seed, tries=4, need=0.9):
    """one /generate call per line; every take is checked by ASR and regenerated with a new seed if it drifts"""
    files = [os.path.join(HERE, f"line_{i:02d}.wav") for i in range(len(lines))]
    seeds = [seed] * len(lines)
    todo = list(range(len(lines)))
    for attempt in range(tries):
        for i in todo:
            if attempt == 0 and os.environ.get("REUSE") and os.path.exists(files[i]):
                continue                                   # REUSE=1: keep takes already generated (e.g. after a crash in the ASR step)
            generate(lines[i], profile, speed, seeds[i], files[i])
        res = json.loads(subprocess.run([ASR_PY, "-c", ASR_CHECK, *[files[i] for i in todo]], capture_output=True, text=True).stdout.strip().splitlines()[-1])
        bad = []
        for i in todo:
            sc = similarity(lines[i], res[files[i]])
            print(f"  line {i:02d} seed {seeds[i]} match {sc:.2f}: {res[files[i]].strip()[:90]}")
            if sc < need: bad.append(i); seeds[i] += 1000
        todo = bad
        if not todo: break
    if todo: print("WARNING: lines still below match threshold:", todo)
    return files


def squeeze_gaps(x, gap, thr_db=-36.0):
    """cut every quiet run longer than `gap` down to `gap` (keep its edges), 10 ms crossfade at each join"""
    win = int(0.01 * SR)
    env = np.sqrt(ndimage.uniform_filter1d(x ** 2, win))
    quiet = env < 10 ** (thr_db / 20) * max(1e-9, np.percentile(np.abs(x), 99.5))
    runs, i, n = [], 0, len(x)
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]: j += 1
            runs.append((i, j)); i = j
        else:
            i += 1
    keep, last, xf = [], 0, int(0.01 * SR)
    for a, b in runs:
        if a == 0:  # leading silence: keep 30 ms
            last = max(0, b - int(0.03 * SR)); continue
        if b == n:  # tail: keep 0.25 s
            keep.append(x[last: min(n, a + int(0.25 * SR))]); last = n; break
        if (b - a) > gap * SR:
            h = int(gap * SR / 2)
            keep.append(x[last: a + h]); last = b - h
    if last < n: keep.append(x[last:])
    out = keep[0]
    for k in keep[1:]:
        r = np.linspace(0, 1, xf)
        out = np.concatenate([out[:-xf], out[-xf:] * (1 - r) + k[:xf] * r, k[xf:]])
    return out


def compress(x):
    def rms_db(y, ms):
        return 10 * np.log10(ndimage.uniform_filter1d(y ** 2, int(ms / 1000 * SR)) + 1e-12)
    # slow leveller: bring every phrase toward the same level (max +-9 dB)
    lvl = rms_db(x, 400)
    speech = lvl > np.percentile(lvl, 30)
    target = np.median(lvl[speech])
    g = np.clip(target - lvl, -9, 9) * speech
    g = ndimage.uniform_filter1d(g, int(0.3 * SR))
    x = x * 10 ** (g / 20)
    # fast 4:1 above -18 dB (re peak 1.0) after pre-gain
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.7
    l2 = rms_db(x, 15)
    over = np.maximum(0, l2 - (-18))
    gr = -over * (1 - 1 / 4)
    gr = ndimage.minimum_filter1d(gr, int(0.005 * SR))
    gr = ndimage.uniform_filter1d(gr, int(0.02 * SR))
    return x * 10 ** (gr / 20)


def limit(x, ceil_db=-1.5):
    up = signal.resample_poly(x, 4, 1)
    pk = np.abs(up).reshape(-1, 4).max(axis=1)[: len(x)]
    c = 10 ** (ceil_db / 20)
    g = np.minimum(1, c / np.maximum(pk, 1e-9))
    g = ndimage.minimum_filter1d(g, int(0.004 * SR))
    g = ndimage.uniform_filter1d(g, int(0.004 * SR))
    return x * np.minimum(g, 1)


def lufs(x):
    sys.path.insert(0, os.path.expanduser("~/.claude/skills/cartoon-3d-short/templates/audio"))  # old elephant-ants-short path is gone
    from dsp import integrated
    return integrated(np.stack([x, x])) - 3.01  # mono as one channel


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("text"); ap.add_argument("--speed", type=float, default=1.07); ap.add_argument("--profile", default="3fd58826")
    ap.add_argument("--seed", type=int, default=42); ap.add_argument("--gap", type=float, default=0.07); ap.add_argument("--skip-gen", action="store_true")
    a = ap.parse_args()
    lines = [l.strip() for l in open(a.text, encoding="utf8") if l.strip()]
    text = " ".join(lines)
    files = [os.path.join(HERE, f"line_{i:02d}.wav") for i in range(len(lines))]
    if not a.skip_gen: files = generate_lines(lines, a.profile, a.speed, a.seed)
    else:
        pass
    # each line: squeeze its pauses, trim; join lines with a fixed 60 ms breath; keep each line's offset
    JOIN = 0.03
    parts, offs, t = [], [], 0.0
    for f in files:
        y = squeeze_gaps(load(f), a.gap)
        offs.append(t); parts.append(y); parts.append(np.zeros(int(JOIN * SR)))
        save(f.replace(".wav", "_sq.wav"), y)
        t += (len(y) + int(JOIN * SR)) / SR
    y = np.concatenate(parts[:-1])
    save(os.path.join(HERE, "raw.wav"), y * 0.9 / max(1e-9, np.abs(y).max()))
    y = compress(y)
    y = y * 10 ** ((-16.0 - lufs(y)) / 20)
    y = limit(y, -1.5)
    y = y * 10 ** ((-16.0 - lufs(y)) / 20)
    y = limit(y, -1.5)
    save(os.path.join(HERE, "voice.wav"), y)
    env = np.sqrt(np.maximum(0, ndimage.uniform_filter1d(y ** 2, int(0.01 * SR))))
    q = env < 10 ** (-42 / 20) * np.percentile(np.abs(y), 99.5)
    runs, i = [], 0
    while i < len(q):
        if q[i]:
            j = i
            while j < len(q) and q[j]: j += 1
            runs.append((j - i) / SR); i = j
        else: i += 1
    rep = f"voice {len(y) / SR:.2f}s, {lufs(y):.1f} LUFS, peak {20 * np.log10(np.abs(y).max()):.1f} dBFS, longest internal pause {max(runs[1:-1] or [0]):.3f}s"
    print(rep)
    # word timings: per squeezed line (no prompt bias), shifted by the line offset
    code = r"""
import json, sys
from faster_whisper import WhisperModel
m = WhisperModel("small", device="cpu", compute_type="int8", download_root="/Users/hemendra/.cache/huggingface/hub")
out = []
for f in sys.argv[1:]:
    _ld = lambda f: __import__("numpy").frombuffer(__import__("subprocess").run(["ffmpeg", "-nostdin", "-v", "quiet", "-i", f, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, dtype="float32")  # PyAV in the venv rejects metadata_errors: decode with ffmpeg
    segs, _ = m.transcribe(_ld(f), word_timestamps=True, language="en", vad_filter=False)
    out.append([{"word": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)} for s in segs for w in s.words])
print(json.dumps(out))
"""
    res = json.loads(subprocess.run([ASR_PY, "-c", code, *[f.replace(".wav", "_sq.wav") for f in files]], capture_output=True, text=True).stdout.strip().splitlines()[-1])
    out = []
    for li, (ws, off) in enumerate(zip(res, offs)):
        for w in ws:
            tkn = w["word"].strip().lstrip("-")
            if tkn: out.append({"word": tkn, "start": round(w["start"] + off, 3), "end": round(w["end"] + off, 3), "line": li})
    for i in range(len(out) - 1):
        out[i]["end"] = min(out[i]["end"], out[i + 1]["start"])
    json.dump(out, open(os.path.join(HERE, "words.json"), "w"), indent=0)
    json.dump({"line_offsets": offs, "lines": lines}, open(os.path.join(HERE, "lines.json"), "w"), indent=1)
    open(os.path.join(HERE, "report.txt"), "w").write(rep + "\n" + " ".join(w["word"] for w in out) + "\n")
    print(" ".join(w["word"] for w in out))
    print(f"{len(out)} words, last ends {out[-1]['end']:.2f}s")


if __name__ == "__main__":
    main()
