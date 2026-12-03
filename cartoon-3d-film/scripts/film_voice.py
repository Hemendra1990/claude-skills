#!/usr/bin/env python3
"""Record a dialogue film: every spoken line of script.txt is its own VoiceStudio take in its character's locked voice, checked by
speech recognition, then laid on one timeline together with the timed actions.

usage: film_voice.py script.txt cast.json OUTDIR [--lang hi] [--tempo 1.0] [--only 12,40 [--bump 2]] [--skip-gen] [--fps 30]

script.txt   # SCENE n: title            scene heading
             ROLE (mood): text           one take (ids are s<scene>_<k>, k counts the takes of that scene from 1)
             ROLE: caption || spoken     optional: the voice reads `spoken` (use it to turn a short question into a statement when the
                                         take pitches up a whole speaker: "क्या सुना? || क्या सुना।"); captions keep `caption`
             @ 2.5 id: what happens      an action that takes 2.5 s of screen time (no speech)
cast.json    {"CHINTU": {"profile": "6094520f", "speed": 1.0, "seed": 512}, ...}  locked clone profiles only
writes OUTDIR/lines/NNN_ROLE.wav (+ _sq), voice.wav (-16 LUFS), stem_<ROLE>.wav, timeline.json, captions.json, report.txt

timeline.json  {"fps", "frames", "items": [{"id","type","scene","role","mood","text","start","end","f0","f1"}], "scenes": [{"n","title","f0","f1"}]}
captions.json  [{"f","e","t","role"}] the script text in phrases of at most 6 words, timed inside each line by length
Why the script text for captions: speech recognition misspells Hindi; the words we asked for are the words on screen."""
import argparse, difflib, importlib.util, json, os, re, subprocess, sys
import numpy as np

MV = os.path.expanduser("~/.claude/skills/retention-story-short/scripts/make_voice.py")
spec = importlib.util.spec_from_file_location("make_voice", MV); mv = importlib.util.module_from_spec(spec); spec.loader.exec_module(mv)
SR = mv.SR
GAP_SAME, GAP_TURN, GAP_AFTER_ACTION = 0.12, 0.2, 0.08
_spec_el = importlib.util.spec_from_file_location("eleven_tts", os.path.join(os.path.dirname(os.path.abspath(__file__)), "eleven_tts.py"))
eleven = importlib.util.module_from_spec(_spec_el); _spec_el.loader.exec_module(eleven)
# Voice engines (user rule 2026-11-20: every new video asks ElevenLabs or VoiceStudio):
#   VoiceStudio  cast entry {"profile": "<id>", "speed", "seed", "moods": {...}}             (default)
#   ElevenLabs   cast entry {"engine": "elevenlabs", "voice_id": "<id>", "seed", "tempo": 1.0, "stability": 0.5,
#                            "moods": {"angry": {"stability": 0.3}}}  - moods become v4 audio tags ([angry], [whispers] ...)
LANG = {"hi": "large-v3-turbo", "en": "small"}

def norm(t, lang):
    if lang == "hi":
        t = re.sub(r"[^ऀ-ॿ]", "", t)
        for a, b in [("़", ""), ("ँ", "ं"), ("ी", "ि"), ("ू", "ु"), ("ई", "इ"), ("ऊ", "उ"), ("ॉ", "ा"), ("ऑ", "आ"), ("।", "")]: t = t.replace(a, b)
        return t
    return re.sub(r"[^a-z0-9]", "", t.lower())
def match(a, b, lang): return difflib.SequenceMatcher(None, norm(a, lang), norm(b, lang)).ratio()

def parse(path):
    items, scene, k, scenes = [], 0, 0, []
    for raw in open(path, encoding="utf8"):
        s = raw.strip()
        if not s or s.startswith(">"): continue
        m = re.match(r"#\s*SCENE\s*(\d+)\s*:?\s*(.*)", s, re.I)
        if m: scene, k = int(m.group(1)), 0; scenes.append({"n": scene, "title": m.group(2).split("|")[0].strip()}); continue
        m = re.match(r"^@\s*([\d.]+)\s+(\w+)\s*:\s*(.*)$", s)
        if m: items.append({"id": m.group(2), "type": "action", "scene": scene, "dur": float(m.group(1)), "text": m.group(3)}); continue
        m = re.match(r"^([A-Z][A-Z0-9_]*)(?:\s*\((.*?)\))?:\s*(.+)$", s)
        if not m: sys.exit(f"cannot read line: {s[:80]}")
        text, _, say = m.group(3).partition("||")      # "caption text || what the voice is asked to read" (e.g. a question re-punctuated as a statement)
        k += 1; items.append({"id": f"s{scene}_{k}", "type": "line", "scene": scene, "role": m.group(1), "mood": m.group(2) or "", "text": text.strip(), "say": (say or text).strip()})
    return items, scenes

def gen(text, profile, speed, seed, out, lang, extra=None):
    # engine=omnivoice on every call: the app's ACTIVE engine can be MLX-Audio/Kokoro (found 2026-11-20), which silently ignores
    # clone profiles and returns a generic voice with HTTP 200
    ex = [x for k, v in (extra or {}).items() for x in ("-F", f"{k}={v}")]
    code = subprocess.run(["curl", "-s", "-m", "1200", "-X", "POST", "localhost:3900/generate", "-F", "engine=omnivoice", "-F", f"text={text}", "-F", f"language={lang}", "-F", f"profile_id={profile}", "-F", f"seed={seed}",
                           "-F", "num_step=32", "-F", f"speed={speed}", *ex, "-o", out, "-w", "%{http_code}"], capture_output=True, text=True).stdout
    if code != "200": sys.exit(f"VoiceStudio /generate failed: HTTP {code} (curl localhost:3900/health)")

def asr(files, lang):
    code = ("import json,sys,numpy as np,subprocess\nfrom faster_whisper import WhisperModel\n"
            f"m=WhisperModel('{LANG[lang]}',device='cpu',compute_type='int8',download_root='/Users/hemendra/.cache/huggingface/hub')\nout={{}}\n"
            "for f in sys.argv[1:]:\n"
            "    raw=subprocess.run(['ffmpeg','-v','quiet','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout\n"
            "    y=np.frombuffer(raw,np.float32); y=np.concatenate([np.zeros(8000,np.float32),y,np.zeros(8000,np.float32)])\n"
            f"    out[f]=' '.join(s.text for s in m.transcribe(y,language='{lang}',beam_size=5)[0])\n"
            "print(json.dumps(out))")
    res = subprocess.run([mv.ASR_PY, "-c", code, *files], capture_output=True, text=True).stdout.strip().splitlines()
    return json.loads(res[-1]) if res else {}

def f0_of(x):
    import librosa
    y = librosa.resample(x.astype(np.float32), orig_sr=SR, target_sr=16000); p, v, _ = librosa.pyin(y, fmin=65, fmax=520, sr=16000, frame_length=1024)
    q = p[~np.isnan(p)]; return float(np.median(q)) if len(q) else 0.0

def whisperize(x, sr=SR, seed=7):
    """same voice, whispered: keep each frame's spectral envelope (cepstral smoothing keeps the formants, so Hindi ASR still
    reads the words) and replace the voiced excitation with noise. Measured 2026-11-20: voicing 0.68 -> 0.00, ASR exact."""
    n, hop = 2048, 512; win = np.hanning(n); rng = np.random.default_rng(seed); lift = int(34 * sr / 24000)
    pad = np.concatenate([np.zeros(n), x, np.zeros(n)]); out = np.zeros(len(pad) + n); nm = np.zeros_like(out)
    for i in range(0, len(pad) - n, hop):
        F = np.fft.rfft(pad[i:i + n] * win); mag = np.abs(F) + 1e-9
        c = np.fft.irfft(np.log(mag)); c[lift:-lift] = 0; env = np.exp(np.fft.rfft(c).real)
        nz = np.fft.rfft(rng.standard_normal(n) * win); Y = env * nz / (np.abs(nz) + 1e-9) * np.sqrt(np.mean(mag ** 2) / np.mean(env ** 2))
        out[i:i + n] += np.fft.irfft(Y) * win; nm[i:i + n] += win ** 2
    y = (out / np.maximum(nm, 1e-6))[n:n + len(x)]
    Yf = np.fft.rfft(y); f = np.fft.rfftfreq(len(y), 1 / sr); Yf *= np.clip((f - 150) / 250, 0, 1) * (1 + 0.6 * np.exp(-((f - 4000) / 2000) ** 2))
    y = np.fft.irfft(Yf, len(y)); return y * (np.sqrt(np.mean(x ** 2)) / (np.sqrt(np.mean(y ** 2)) + 1e-9)) * 0.8

def voice_for(c, mood):
    """cast entry + "(mood)" from the script -> (profile, speed, extra form fields, whisper?, squeeze or None).
    cast.json may give a role "moods": {"angry": {"profile": "<angry clone>", "position_temperature": 8}, "whisper": {"whisper": true},
    "slow": {"speed": 0.85, "squeeze": 0}} ; several moods can be combined: "ROLE (angry, slow): ..." """
    prof, speed, extra, wh, squeeze = c.get("profile"), c.get("speed", 1.0), {}, False, c.get("squeeze", 0.12)
    for m in [x.strip().lower() for x in (mood or "").split(",") if x.strip()]:
        d = c.get("moods", {}).get(m, {"whisper": True} if m == "whisper" else {})
        prof = d.get("profile", prof); speed = d.get("speed", speed); wh = wh or bool(d.get("whisper")); squeeze = d.get("squeeze", squeeze)
        extra.update({k: v for k, v in d.items() if k not in ("profile", "speed", "whisper", "squeeze")})
    return prof, speed, extra, wh, squeeze

TAG = re.compile(r"\[[^\]]*\]")   # [laughter] [sigh] [pause 700ms] ... are voice directions, never captions

def phrases(text, n=6):
    w = TAG.sub("", text).split(); out, cur = [], []
    for x in w:
        cur.append(x)
        if len(cur) >= n or (len(cur) >= 3 and re.search(r"[!?।,…]$|\.\.\.$", x)): out.append(" ".join(cur)); cur = []
    if cur:
        if out and len(cur) < 2: out[-1] += " " + " ".join(cur)
        else: out.append(" ".join(cur))
    return out

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("script"); ap.add_argument("cast"); ap.add_argument("out"); ap.add_argument("--lang", default="hi"); ap.add_argument("--tempo", type=float, default=1.0)
    ap.add_argument("--only", default=""); ap.add_argument("--bump", type=int, default=1); ap.add_argument("--skip-gen", action="store_true"); ap.add_argument("--fps", type=int, default=30); ap.add_argument("--tries", type=int, default=5)
    a = ap.parse_args(); items, scenes = parse(a.script); cast = json.load(open(a.cast)); os.makedirs(os.path.join(a.out, "lines"), exist_ok=True)
    lines = [it for it in items if it["type"] == "line"]
    for i, it in enumerate(lines): it["i"] = i
    missing = sorted({it["role"] for it in lines} - set(cast))
    if missing: sys.exit(f"cast.json has no voice for: {missing}")
    raw = lambda it: os.path.join(a.out, "lines", f"{it['i']:03d}_{it['role']}.wav"); sq = lambda it: raw(it).replace(".wav", "_sq.wav")
    only = {x for x in a.only.split(",") if x.strip()}; pick = lambda it: str(it["i"]) in only or it["id"] in only
    todo = [it for it in lines if pick(it) or (not a.skip_gen and not only and not os.path.exists(raw(it)))]
    seeds = {it["i"]: cast[it["role"]].get("seed", 512) + (7919 * a.bump if pick(it) else 0) for it in lines}; score = {}
    for attempt in range(a.tries):
        if not todo: break
        for it in todo:
            c = cast[it["role"]]; prof, spd, extra, wh, squeeze = voice_for(c, it["mood"])
            if c.get("engine") == "elevenlabs":
                same = [x for x in lines if x["role"] == it["role"]]; k = same.index(it)
                st = extra.get("stability", c.get("stability"))
                eleven.gen(it["say"], extra.get("voice_id", c["voice_id"]), raw(it), lang=a.lang, mood=it["mood"], seed=seeds[it["i"]],
                           prev_text=same[k - 1]["say"] if k > 0 else None, next_text=same[k + 1]["say"] if k + 1 < len(same) else None, stability=st)
                tp = extra.get("tempo", c.get("tempo", 1.0))
                if abs(tp - 1.0) > 1e-3:
                    tmp = raw(it).replace(".wav", "_t.wav"); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw(it), "-af", f"atempo={tp}", tmp], check=True); os.replace(tmp, raw(it))
                wh = bool(extra.get("whisper") and extra.get("dsp_whisper"))       # ElevenLabs whispers natively via [whispers]
            else:
                gen(it["say"], prof, spd, seeds[it["i"]], raw(it), a.lang, extra)
            y0 = mv.load(raw(it))
            if wh: y0 = whisperize(y0); mv.save(raw(it), y0)
            # a scripted [pause] or a mood with squeeze 0 keeps its silences; otherwise long gaps are squeezed
            mv.save(sq(it), y0 if ("[pause" in it["say"] or not squeeze) else mv.squeeze_gaps(y0, squeeze))
        heard = asr([sq(it) for it in todo], a.lang); bad = []
        for it in todo:
            sc = match(it["text"], heard.get(sq(it), ""), a.lang); need = 0.6 if len(it["text"].split()) <= 3 else 0.8; score[it["i"]] = sc
            print(f"  {it['i']:03d} {it['id']:<7} {it['role']:<9} seed {seeds[it['i']]} match {sc:.2f}: {heard.get(sq(it), '').strip()[:70]}", flush=True)
            if sc < need: bad.append(it); seeds[it["i"]] += 1000
        todo = bad
    report = []
    if todo: report.append("CHECK BY EAR (below the word match after retries): " + ", ".join(f"{it['i']} {it['id']}" for it in todo))
    ys = {}
    for it in lines:
        if not os.path.exists(sq(it)):
            _, _, _, _, sqz = voice_for(cast[it["role"]], it["mood"]); y0 = mv.load(raw(it))
            mv.save(sq(it), y0 if ("[pause" in it["say"] or not sqz) else mv.squeeze_gaps(y0, sqz))
        y = mv.load(sq(it))
        if a.tempo != 1.0:
            tp = sq(it).replace("_sq.wav", "_tp.wav"); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", sq(it), "-af", f"atempo={a.tempo}", tp], check=True); y = mv.load(tp)
        L = mv.lufs(y); rms = 20 * np.log10(np.sqrt(np.mean(y ** 2)) + 1e-9)
        g = (-20.0 - L) if np.isfinite(L) and L > -50 else (-23.0 - rms); ys[it["i"]] = y * 10 ** (g / 20) * 10 ** (cast[it["role"]].get("gain", 0) / 20); it["hz"] = round(f0_of(y))
    for role in sorted({it["role"] for it in lines}):
        hz = [it["hz"] for it in lines if it["role"] == role and it["hz"] > 0 and not it["mood"]]; med = float(np.median(hz)) if hz else 1
        for it in lines:
            if it["role"] == role and it["hz"] > 0 and not it["mood"] and abs(12 * np.log2(it["hz"] / med)) > 3: report.append(f"PITCH {it['i']:03d} {it['id']} {role}: {it['hz']} Hz against {med:.0f} -> re-roll with --only {it['i']}")
    # the timeline
    t, prev, parts = 0.0, None, []
    for it in items:
        if it["type"] == "action": it["start"] = round(t, 3); t += it["dur"]; it["end"] = round(t, 3); parts.append((None, it["dur"])); prev = it; continue
        g = 0 if prev is None else GAP_AFTER_ACTION if prev["type"] == "action" else GAP_SAME if prev.get("role") == it["role"] else GAP_TURN
        parts.append((None, g)); t += g; y = ys[it["i"]]; it["start"] = round(t, 3); parts.append((y, len(y) / SR)); t += len(y) / SR; it["end"] = round(t, 3); prev = it
    full = np.concatenate([np.zeros(int(round(d * SR))) if y is None else y for y, d in parts]); N = len(full)
    y = mv.compress(full); y = y * 10 ** ((-16.0 - mv.lufs(y)) / 20); y = mv.limit(y, -1.5); mv.save(os.path.join(a.out, "voice.wav"), y)
    for role in sorted({it["role"] for it in lines}):
        st = np.zeros(N)
        for it in lines:
            if it["role"] == role: i0, i1 = int(it["start"] * SR), min(N, int(it["end"] * SR)); st[i0:i1] = y[i0:i1]
        mv.save(os.path.join(a.out, f"stem_{role}.wav"), st)
    F = lambda s: int(round(s * a.fps)); caps = []
    for it in items:
        it["f0"], it["f1"] = F(it["start"]), F(it["end"])
        if it["type"] == "line":
            ph = phrases(it["text"]); tot = sum(len(p) for p in ph); c = it["start"]
            for p in ph: d = (it["end"] - it["start"]) * len(p) / tot; caps.append({"f": F(c), "e": F(c + d), "t": p, "role": it["role"]}); c += d
    for sc in scenes:
        its = [it for it in items if it["scene"] == sc["n"]]; sc["f0"], sc["f1"] = its[0]["f0"], its[-1]["f1"]
    keep = ("id", "type", "scene", "role", "mood", "text", "start", "end", "f0", "f1")
    json.dump({"fps": a.fps, "frames": F(N / SR), "items": [{k: it[k] for k in keep if k in it} for it in items], "scenes": scenes}, open(os.path.join(a.out, "timeline.json"), "w", encoding="utf8"), ensure_ascii=False, indent=0)
    json.dump(caps, open(os.path.join(a.out, "captions.json"), "w", encoding="utf8"), ensure_ascii=False, indent=0)
    spoken = sum(it["end"] - it["start"] for it in lines); nw = sum(len(it["text"].split()) for it in lines)
    summ = f"film {N / SR:.1f}s ({N / SR / 60:.2f} min), {len(lines)} takes, {nw} words, {nw / spoken:.2f} words/s while speaking, speech {100 * spoken * SR / N:.0f}% of the time"
    open(os.path.join(a.out, "report.txt"), "w").write(summ + "\n" + "\n".join(report) + "\n"); print(summ); print("\n".join(report) or "no flags")

if __name__ == "__main__":
    main()
