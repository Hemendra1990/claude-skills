import json, sys, re, wave, numpy as np, difflib
from faster_whisper import WhisperModel
d = sys.argv[1]
lines = [l.strip() for l in open(f"{d}/voice.txt") if l.strip()]
only = [int(x) for x in sys.argv[2:]]
m = WhisperModel("small", device="cpu", compute_type="int8", download_root="/Users/hemendra/.cache/huggingface/hub")
norm = lambda t: re.findall(r"[a-z0-9']+", t.lower().replace("-", " "))
for i, l in enumerate(lines):
    if only and i not in only: continue
    f = f"{d}/line_{i:02d}_sq.wav" if not only else f"{d}/line_{i:02d}.wav"
    w = wave.open(f); x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float32) / 32768; sr = w.getframerate()
    y = np.concatenate([np.zeros(sr), x, np.zeros(sr)])
    o = wave.open(f"{d}/_wc.wav", "wb"); o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes((y * 32767).astype("<i2").tobytes()); o.close()
    _ld = lambda f: __import__("numpy").frombuffer(__import__("subprocess").run(["ffmpeg", "-nostdin", "-v", "quiet", "-i", f, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, dtype="float32")  # PyAV in the venv rejects metadata_errors: decode with ffmpeg
    segs, _ = m.transcribe(_ld(f"{d}/_wc.wav"), language="en", beam_size=5)
    got = norm(" ".join(s.text for s in segs)); want = norm(l)
    ops = [(a, want[i1:i2], got[j1:j2]) for a, i1, i2, j1, j2 in difflib.SequenceMatcher(None, want, got).get_opcodes() if a != "equal"]
    print(i, "OK" if not ops else ops, flush=True)
