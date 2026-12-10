#!/usr/bin/env python3
"""asr_mix.py: Scribe (ori) on every voiced line cut out of the finished mix, scored like voice.py scores the clean take, compared with the
clean take's own score in voice/lines.json. A line whose mix score falls well under its clean score has a word the bed, music or an effect masks.
usage: asr_mix.py [--only S001,S002] [--out file.json]"""
import io, json, os, sys, difflib, importlib.util
import numpy as np, soundfile as sf
from concurrent.futures import ThreadPoolExecutor
P = "/Volumes/Learning/KevitChannel2DAnimation/Projects/laxmi-jagannath-untold"
V = "/Volumes/Learning/KevitChannel2DAnimation/Videos/Long/2026-12-09/laxmi-jagannath-untold/drafts/mix"
sys.path.insert(0, os.path.expanduser("~/.claude/skills/cartoon-3d-film/scripts"))
import eleven_tts as el
spec = importlib.util.spec_from_file_location("v3", os.path.expanduser("~/.claude/skills/history-doc-3d/scripts/voice.py")); v3 = importlib.util.module_from_spec(spec)
sys.path.insert(0, os.path.expanduser("~/.claude/skills/history-doc-3d/scripts")); spec.loader.exec_module(v3)
T = json.load(open(os.path.join(P, "web", "public", "timeline.json")))
L = json.load(open(os.path.join(P, "voice", "lines.json")))
mix, sr = sf.read(os.path.join(V, "mix.wav"), always_2d=True, dtype="float32"); mix = mix.mean(1)
args = sys.argv[1:]; only = set((args[args.index("--only") + 1] if "--only" in args else "").split(",")) - {""}
outp = args[args.index("--out") + 1] if "--out" in args else os.path.join(V, "asr_mix.json")
c = el.client()
def run(a):
    sid = a["id"]
    if only and sid not in only: return None
    t0 = max(0, a["t"] - 0.15); t1 = a["t"] + a["dur"] + 0.25
    seg = mix[int(t0 * sr):int(t1 * sr)]
    from scipy.signal import resample_poly
    seg16 = resample_poly(seg, 1, 3)
    seg16 = seg16 / (np.abs(seg16).max() + 1e-9) * 0.9                       # same level as the clean take (Scribe is level-tolerant; this isolates masking)
    b = io.BytesIO(); sf.write(b, seg16, 16000, format="WAV", subtype="PCM_16"); b.seek(0); b.name = f"{sid}.wav"
    for k in range(3):
        try:
            heard = c.speech_to_text.convert(file=b, model_id="scribe_v2", language_code="ori").text; break
        except Exception as e:
            heard = None; b.seek(0)
    say = L[sid].get("say") or L[sid]["text"]
    sc = round(difflib.SequenceMatcher(None, v3.norm(say), v3.norm(heard or "")).ratio(), 2) if heard is not None else None
    return {"id": sid, "t": a["t"], "mix_score": sc, "clean_score": L[sid].get("score"), "heard": heard, "clean_heard": L[sid].get("heard"), "say": say}
auds = [a for a in T["audio"] if a["kind"] in ("narration", "dialogue")]
with ThreadPoolExecutor(4) as ex: res = [r for r in ex.map(run, auds) if r]
json.dump(res, open(outp, "w"), ensure_ascii=False, indent=1)
bad = [r for r in res if r["mix_score"] is None or (r["clean_score"] is not None and r["mix_score"] < r["clean_score"] - 0.12) or r["mix_score"] < 0.6]
print(f"lines {len(res)}  mean mix score {np.mean([r['mix_score'] for r in res if r['mix_score'] is not None]):.3f}  mean clean score {np.mean([r['clean_score'] for r in res if r['clean_score'] is not None]):.3f}")
print("flagged (mix score under clean by more than 0.12, or under 0.6):")
for r in bad: print(f"  {r['id']} t={r['t']:.1f} mix {r['mix_score']} clean {r['clean_score']}")
