#!/usr/bin/env python3
"""Record a long video's voice track: one narrator plus character lines, every line its own VoiceStudio take.

script.txt   one line per take. "SPEAKER: text" (no prefix = NARRATOR). "# CHAPTER <n>: <title>" starts a chapter.
cast.json    {"NARRATOR": {"profile": "ca2b8a4d", "seed": 512, "speed": 0.95}, "HUME": {"profile": "...", "seed": 512, "speed": 1.0}}
             (make_character_voice.py lock writes character entries; locked clone profiles only)

usage: voice_cast.py script.txt cast.json OUTDIR [--only 3,17 [--bump 2]] [--skip-gen] [--need 0.9] [--tries 4]
(--only re-rolls those lines with a new seed; use --bump 2, 3 ... to try further seeds)
writes OUTDIR/lines/NNN_SPEAKER.wav (+ _sq), voice.wav (-16 LUFS), stem_<SPEAKER>.wav (same length, only their lines),
words.json [{word,start,end,line,speaker}], lines.json [{i,speaker,text,chapter,start,end,f0}], chapters.json, report.txt

Why per line: one long /generate call drops or garbles sentences. Why ASR on the squeezed take: squeezing pauses can turn a
correct word into a wrong one ("stopped bothering" -> "stop authoring"). Why per-speaker pitch: a line can be word-perfect
and still sound like a different person; re-roll those lines with --only."""
import argparse, importlib.util, json, os, re, subprocess, sys
import numpy as np

MV = os.path.expanduser("~/.claude/skills/retention-story-short/scripts/make_voice.py")
spec = importlib.util.spec_from_file_location("make_voice", MV); mv = importlib.util.module_from_spec(spec); spec.loader.exec_module(mv)
SR = mv.SR
GAP_SAME, GAP_TURN, GAP_CHAPTER = 0.06, 0.18, 0.7       # narrator flow stays continuous; turns breathe a little; chapters rest
SQUEEZE = {"NARRATOR": 0.05}                             # max internal pause per speaker (s); characters default 0.08

NUMW = set("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand million and".split())
def words_nonum(t):
    """lower-case words with every number removed, so a spelled number and Whisper's digits compare as equal"""
    import re
    return [w for w in re.findall(r"[a-z0-9']+", t.lower().replace("-", " ")) if not w.isdigit() and w not in NUMW]
def match(a, b):
    import difflib
    return difflib.SequenceMatcher(None, words_nonum(a), words_nonum(b)).ratio()

def parse(path):
    items, chap = [], 0
    for raw in open(path, encoding="utf8"):
        s = raw.strip()
        if not s: continue
        if s.startswith("#"):
            m = re.match(r"#\s*CHAPTER\s*(\d+)", s, re.I); chap = int(m.group(1)) if m else chap + 1; continue
        m = re.match(r"^([A-Z][A-Z0-9_ ]{1,24}):\s*(.+)$", s)
        sp, text = (m.group(1).strip().replace(" ", "_"), m.group(2).strip()) if m else ("NARRATOR", s)
        items.append({"i": len(items), "speaker": sp, "text": text, "chapter": chap})
    return items

def asr_padded(files):
    code = r"""
import json, sys, numpy as np, subprocess
from faster_whisper import WhisperModel
m = WhisperModel("small", device="cpu", compute_type="int8")
out = {}
for f in sys.argv[1:]:
    raw = subprocess.run(["ffmpeg","-v","quiet","-i",f,"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout
    y = np.frombuffer(raw, np.float32); y = np.concatenate([np.zeros(16000, np.float32), y, np.zeros(16000, np.float32)])
    out[f] = " ".join(s.text for s in m.transcribe(y, language="en", beam_size=5)[0])
print(json.dumps(out))
"""
    res = subprocess.run([mv.ASR_PY, "-c", code, *files], capture_output=True, text=True).stdout.strip().splitlines()
    return json.loads(res[-1]) if res else {}

def f0_of(x):
    import librosa
    y = librosa.resample(x.astype(np.float32), orig_sr=SR, target_sr=16000); p, v, _ = librosa.pyin(y, fmin=65, fmax=450, sr=16000, frame_length=1024)
    q = p[~np.isnan(p)]; return float(np.median(q)) if len(q) else 0.0

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("script"); ap.add_argument("cast"); ap.add_argument("out")
    ap.add_argument("--only", default=""); ap.add_argument("--skip-gen", action="store_true"); ap.add_argument("--need", type=float, default=0.9); ap.add_argument("--tries", type=int, default=4); ap.add_argument("--bump", type=int, default=1)
    a = ap.parse_args()
    items, cast = parse(a.script), json.load(open(a.cast)); os.makedirs(os.path.join(a.out, "lines"), exist_ok=True)
    missing = sorted({it["speaker"] for it in items} - set(cast)); 
    if missing: sys.exit(f"cast.json has no voice for: {missing}")
    raw = lambda it: os.path.join(a.out, "lines", f"{it['i']:03d}_{it['speaker']}.wav")
    only = {int(x) for x in a.only.split(",") if x.strip()}
    todo = [it for it in items if (it["i"] in only) or (not a.skip_gen and not only and not os.path.exists(raw(it)))]
    seeds = {it["i"]: cast[it["speaker"]].get("seed", 512) + (7919 * a.bump if it["i"] in only else 0) for it in items}
    for attempt in range(a.tries):
        if not todo: break
        for it in todo:
            c = cast[it["speaker"]]; mv.generate(it["text"], c["profile"], c.get("speed", 1.0), seeds[it["i"]], raw(it))
            y = mv.squeeze_gaps(mv.load(raw(it)), SQUEEZE.get(it["speaker"], 0.08)); mv.save(raw(it).replace(".wav", "_sq.wav"), y)
        heard = asr_padded([raw(it).replace(".wav", "_sq.wav") for it in todo]); bad = []
        for it in todo:
            sc = match(it["text"], heard.get(raw(it).replace(".wav", "_sq.wav"), ""))
            print(f"  {it['i']:03d} {it['speaker']:<10} seed {seeds[it['i']]} match {sc:.2f}: {heard.get(raw(it).replace('.wav', '_sq.wav'), '').strip()[:80]}")
            if sc < a.need: bad.append(it); seeds[it["i"]] += 1000
        todo = bad
    if todo: print("CHECK BY EAR (still below the word match after retries):", [it["i"] for it in todo])
    # load squeezed lines, level each to the same loudness so characters sit with the narrator
    ys = []
    for it in items:
        p = raw(it).replace(".wav", "_sq.wav")
        if not os.path.exists(p): mv.save(p, mv.squeeze_gaps(mv.load(raw(it)), SQUEEZE.get(it["speaker"], 0.08)))
        y = mv.load(p); L = mv.lufs(y); ys.append(y * 10 ** ((-20.0 - L) / 20) if np.isfinite(L) else y)
    # pitch per line against its speaker's median
    for it, y in zip(items, ys): it["f0"] = round(f0_of(y))
    report = []
    for sp in sorted({it["speaker"] for it in items}):
        med = float(np.median([it["f0"] for it in items if it["speaker"] == sp and it["f0"] > 0] or [1]))
        for it in items:
            if it["speaker"] == sp and it["f0"] > 0:
                st_ = abs(12 * np.log2(it["f0"] / med))
                if st_ > 1.5: report.append(f"PITCH {it['i']:03d} {sp}: {it['f0']} Hz is {st_:.1f} st from {med:.0f} -> re-roll with --only {it['i']}")
    # assemble
    parts, t, prev = [], 0.0, None
    for it, y in zip(items, ys):
        if prev is not None:
            g = GAP_CHAPTER if it["chapter"] != prev["chapter"] else GAP_SAME if it["speaker"] == prev["speaker"] == "NARRATOR" else GAP_TURN
            parts.append(np.zeros(int(g * SR))); t += g
        it["start"] = round(t, 3); parts.append(y); t += len(y) / SR; it["end"] = round(t, 3); prev = it
    full = np.concatenate(parts); N = len(full)
    y = mv.compress(full); y = y * 10 ** ((-16.0 - mv.lufs(y)) / 20); y = mv.limit(y, -1.5); y = y * 10 ** ((-16.0 - mv.lufs(y)) / 20); y = mv.limit(y, -1.5)
    mv.save(os.path.join(a.out, "voice.wav"), y)
    for sp in sorted({it["speaker"] for it in items}):
        st = np.zeros(N)
        for it in items:
            if it["speaker"] == sp: i0, i1 = int(it["start"] * SR), min(N, int(it["end"] * SR)); st[i0:i1] = y[i0:i1]
        mv.save(os.path.join(a.out, f"stem_{sp}.wav"), st)
    # word timings per squeezed line
    code = r"""
import json, sys
from faster_whisper import WhisperModel
m = WhisperModel("small", device="cpu", compute_type="int8")
_ld = lambda f: __import__("numpy").frombuffer(__import__("subprocess").run(["ffmpeg", "-nostdin", "-v", "quiet", "-i", f, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, dtype="float32")  # PyAV 19 in the venv rejects metadata_errors: decode with ffmpeg
print(json.dumps([[{"word": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)} for s in m.transcribe(_ld(f), word_timestamps=True, language="en", vad_filter=False)[0] for w in s.words] for f in sys.argv[1:]]))
"""
    res = json.loads(subprocess.run([mv.ASR_PY, "-c", code, *[raw(it).replace(".wav", "_sq.wav") for it in items]], capture_output=True, text=True).stdout.strip().splitlines()[-1])
    words = []
    for it, ws in zip(items, res):
        sc = (it["end"] - it["start"]) / max(1e-3, len(ys[it["i"]]) / SR)
        for w in ws:
            if w["word"].strip(): words.append({"word": w["word"].strip(), "start": round(it["start"] + w["start"] * sc, 3), "end": round(it["start"] + w["end"] * sc, 3), "line": it["i"], "speaker": it["speaker"]})
    for i in range(len(words) - 1): words[i]["end"] = min(words[i]["end"], words[i + 1]["start"])
    chapters = []
    for it in items:
        if not chapters or chapters[-1]["chapter"] != it["chapter"]: chapters.append({"chapter": it["chapter"], "start": it["start"]})
    json.dump(words, open(os.path.join(a.out, "words.json"), "w"), indent=0); json.dump(items, open(os.path.join(a.out, "lines.json"), "w"), indent=1)
    json.dump(chapters, open(os.path.join(a.out, "chapters.json"), "w"), indent=1)
    nw = len(words); dur = N / SR; nar = sum(it["end"] - it["start"] for it in items)
    summ = f"voice {dur:.1f}s ({dur/60:.1f} min), {len(items)} lines, {nw} words, {nw / max(1, nar):.2f} words/s while speaking, voiced {100 * nar / dur:.0f}% of the time"
    open(os.path.join(a.out, "report.txt"), "w").write(summ + "\n" + "\n".join(report) + "\n"); print(summ); print("\n".join(report) or "pitch: every line within 1.5 st of its speaker")

if __name__ == "__main__":
    main()
