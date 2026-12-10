#!/usr/bin/env python3
"""Record every VO beat of doc.json with ElevenLabs (narrator + quote reader voices), verify each take with Scribe,
trim, squeeze over-long internal pauses, optional tempo, level, and write VOICE_DIR/beats.json for doc_timeline.py.

usage:
  doc_voice.py doc.json VOICE_DIR [--only c1,a2_3 --bump 1] [--dry]       # --dry: character count + credit estimate only
  doc_voice.py doc.json VOICE_DIR --audition "text" --voices ID1,ID2,...  # one take per voice for an A/B reel
doc.json "voices": {"narrator": {"voice_id": "...", "stability": 0.5, "tempo": 1.0, "maxpause": 0.35},
                    "reader":   {"voice_id": "...", "stability": 0.4}}
Narration keeps natural sentence pauses (maxpause 0.35 s default, vs 0.10 in the shorts): documentary breathing room.
Every speech call costs credits - run --dry first and get the user's yes before the first real recording.
"""
import argparse, difflib, importlib.util, json, os, re, subprocess, sys, unicodedata
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import doclib as L

ELS = os.path.expanduser("~/.claude/skills/cartoon-3d-film/scripts/eleven_tts.py")
SR = 48000
_el = None


def el():
    global _el
    if _el is None:
        sp = importlib.util.spec_from_file_location("eleven_tts", ELS); _el = importlib.util.module_from_spec(sp); sp.loader.exec_module(_el)
    return _el


ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()


def num2w(n):
    n = int(n)
    if n < 20: return ONES[n]
    if n < 100: return TENS[n // 10] + ("" if n % 10 == 0 else ONES[n % 10])
    if n < 1000: return ONES[n // 100] + "hundred" + ("" if n % 100 == 0 else num2w(n % 100))
    if 1100 <= n < 2000 and n % 100: return num2w(n // 100) + num2w(n % 100)  # 1817 -> eighteenseventeen
    if n < 1000000: return num2w(n // 1000) + "thousand" + ("" if n % 1000 == 0 else num2w(n % 1000))
    return str(n)


def norm(t, extra=None):
    t = unicodedata.normalize("NFKD", t).lower().replace(",", "")
    t = re.sub(r"£", " pounds ", t)
    t = re.sub(r"\d+", lambda m: " " + num2w(m.group()) + " ", t)
    t = t.replace("-", " ").replace(" and ", " ")
    for k, v in (extra or {}).items(): t = t.replace(k.lower(), v.lower())
    return re.sub(r"[^a-z]+", "", t)


def frames_db(y, hop=240):
    n = len(y) // hop; e = np.sqrt(np.mean(y[:n * hop].reshape(n, hop) ** 2, axis=1) + 1e-12); return 20 * np.log10(e), hop


def trim(y, thr=-42):
    db, hop = frames_db(y); idx = np.where(db > thr)[0]
    if not len(idx): return y
    a = max(0, idx[0] * hop - int(0.01 * SR)); b = min(len(y), (idx[-1] + 1) * hop + int(0.05 * SR)); return y[a:b]


def squeeze(y, maxpause, thr=-40):
    db, hop = frames_db(y); quiet = db < thr; out = []; i = 0; n = len(db); keep = int(maxpause * SR / hop)
    while i < n:
        j = i
        while j < n and quiet[j] == quiet[i]: j += 1
        seg = y[i * hop:j * hop]
        if quiet[i] and (j - i) > keep and i > 0 and j < n:
            hh = keep * hop // 2; fade = np.linspace(1, 0, min(hh, 240))
            a = seg[:hh].copy(); b = seg[-hh:].copy(); a[-len(fade):] *= fade; b[:len(fade)] *= fade[::-1]
            seg = np.concatenate([a, b])
        out.append(seg); i = j
    return np.concatenate(out + [y[n * hop:]])


def beats_of(doc):
    out = []
    for act in doc["acts"]:
        for b in act["beats"]:
            if b.get("text", "").strip(): out.append(b)
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("doc"); ap.add_argument("out")
    ap.add_argument("--only", default=""); ap.add_argument("--bump", type=int, default=0); ap.add_argument("--seed", type=int, default=512)
    ap.add_argument("--dry", action="store_true"); ap.add_argument("--audition"); ap.add_argument("--voices", default="")
    ap.add_argument("--min_match", type=float, default=0.95)
    a = ap.parse_args(); doc = L.load(a.doc); os.makedirs(a.out, exist_ok=True)
    V = doc.get("voices", {}); pron = doc.get("pronounce", {}); asr_alias = doc.get("asr_alias", {})
    if a.audition:
        for vid in [v for v in a.voices.split(",") if v]:
            f = os.path.join(a.out, f"aud_{vid}.wav"); el().gen(a.audition, vid, f, lang="en", seed=a.seed); print(f)
        return
    beats = beats_of(doc)
    chars = sum(len(b["text"]) for b in beats)
    print(f"{len(beats)} VO beats, {chars} characters, ~{int(chars * 0.5)} credits at ~0.5/char (eleven_v4 measured 0.45)")
    if a.dry: return
    only = set(x for x in a.only.split(",") if x)
    seeds_f = os.path.join(a.out, "seeds.json"); seeds = json.load(open(seeds_f)) if os.path.exists(seeds_f) else {}
    bj_f = os.path.join(a.out, "beats.json"); BJ = json.load(open(bj_f)) if os.path.exists(bj_f) else {}
    u0 = el().credits()[0]; rep = []
    for i, b in enumerate(beats):
        bid = b["id"]; spk = b.get("speaker", "narrator"); vc = V[spk]
        say = b.get("say", b["text"])
        for k, v in pron.items(): say = re.sub(rf"\b{re.escape(k)}\b", v, say)
        raw = os.path.join(a.out, f"{bid}_raw.wav"); fin = os.path.join(a.out, f"{bid}.wav")
        sig = L.h([say, vc])
        if bid in only and os.path.exists(raw):
            os.remove(raw); seeds[bid] = seeds.get(bid, a.seed) + 1000 * max(1, a.bump)
        if os.path.exists(raw) and BJ.get(bid, {}).get("sig") != sig: os.remove(raw)   # text or voice changed
        prev = beats[i - 1]["text"] if i > 0 and beats[i - 1].get("speaker", "narrator") == spk else None
        nxt = beats[i + 1]["text"] if i + 1 < len(beats) and beats[i + 1].get("speaker", "narrator") == spk else None
        m = 0.0; heard = ""
        for attempt in range(4):
            if not os.path.exists(raw):
                sd = seeds.get(bid, a.seed) + 1000 * attempt
                el().gen(say, vc["voice_id"], raw, lang="en", seed=sd, stability=vc.get("stability", 0.5), prev_text=prev, next_text=nxt,
                         model=vc.get("model"))
                seeds[bid] = sd
            r = el().client().speech_to_text.convert(file=open(raw, "rb"), model_id="scribe_v2", language_code="en")
            heard = r.text; m = difflib.SequenceMatcher(None, norm(b["text"], asr_alias), norm(heard, asr_alias)).ratio()
            if m >= a.min_match or attempt == 3: break   # keep last take, flag below
            print(f"{bid}: match {m:.3f} -> regen | {heard}"); os.remove(raw)
        y, sr = sf.read(raw); assert sr == SR
        y = squeeze(trim(y), vc.get("maxpause", 0.35))
        sf.write(os.path.join(a.out, f"{bid}_sq.wav"), y, SR)
        tempo = vc.get("tempo", 1.0)
        af = (f"atempo={tempo:.4f}," if abs(tempo - 1) > 1e-3 else "") + "acompressor=threshold=-22dB:ratio=2.5:attack=8:release=140:makeup=1.5,highshelf=f=2400:g=2"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(a.out, f"{bid}_sq.wav"), "-af", af, "-ar", str(SR), "-ac", "1", fin], check=True)
        d = len(sf.read(fin)[0]) / SR
        BJ[bid] = {"wav": os.path.abspath(fin), "dur": round(d, 4), "speaker": spk, "match": round(m, 3), "seed": seeds[bid], "sig": sig}
        rep.append(f"{bid:10s} {spk:9s} {d:6.2f}s match {m:.3f} | {heard}"); print(rep[-1], flush=True)
        json.dump(seeds, open(seeds_f, "w"), indent=1); json.dump(BJ, open(bj_f, "w"), indent=1)
    tot = sum(v["dur"] for v in BJ.values())
    rep.append(f"TOTAL VO {tot:.1f} s, credits used this run {el().credits()[0] - u0}")
    print(rep[-1]); open(os.path.join(a.out, "report.txt"), "a").write("\n".join(rep) + "\n")


if __name__ == "__main__":
    main()
