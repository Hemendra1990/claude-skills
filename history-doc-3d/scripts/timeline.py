#!/usr/bin/env python3
"""timeline.py <project>: docs/story.json + voice/lines.json -> web/public/timeline.json and lips.json.
A "song" scene plays a finished recording: "audio", optional "vocals" (separated singing, for lip tracks),
"lines" [{t, t1, text, who}] and shots with "at" (seconds into the song)."""
import json, os, subprocess, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import project

P, story, cfg, args = project(sys.argv)
FPS = 24
lines = json.load(open(os.path.join(P, "voice", "lines.json")))
tags = story.get("tags", {})
t = 0.0
shots, audio, over, marks, chapters = [], [], [], [], []
for n, s in enumerate(story["scenes"]):
    sid, kind = s["id"], s["kind"]
    start = t
    nxt = story["scenes"][n + 1] if n + 1 < len(story["scenes"]) else None
    if n == 0:
        chapters.append({"t": 0, "title": s.get("chapter") or story["title"]})
    if kind in ("narration", "dialogue"):
        if sid not in lines:
            sys.exit(f"no voice take for {sid}: run voice.py (or voice.py --guide)")
        L, who = lines[sid], s.get("who", "narrator")
        c = story["cast"][who]
        pc = story.get("pace", {})   # optional per-film tightening: {"n_lead", "n_gap", "d_lead", "d_gap", "d_gap_dlg"} seconds
        lead = (pc.get("n_lead", 0.45 if n == 0 else 0.35) if n else 0.45) if kind == "narration" else pc.get("d_lead", 0.2)
        gap = pc.get("n_gap", 0.35) if kind == "narration" else (pc.get("d_gap_dlg", 0.22) if nxt and nxt["kind"] == "dialogue" else pc.get("d_gap", 0.42))
        audio.append({"id": sid, "kind": kind, "who": who, "look": c.get("look"), "wav": L["wav"], "t": round(start + lead, 3), "dur": L["dur"], "text": s["text"]})
        end = start + lead + L["dur"] + gap + s.get("hold", 0)
        if kind == "dialogue":
            over.append({"type": "line", "name": c["name"], "color": c.get("color", "#E4472E"), "text": s["text"], "t0": start + 0.08, "t1": end - 0.02})
            if not c.get("present") and tags.get("dramatized"):
                over.append({"type": "tag", "text": tags["dramatized"], "t0": start, "t1": end})
        if s.get("cite"):
            over.append({"type": "cite", "text": s["cite"]["text"], "source": s["cite"].get("source", ""), "t0": start + lead, "t1": end - 0.2})
    elif kind == "card":
        end = start + s.get("dur", 4.2)
        if s.get("refs"):
            prev = story["scenes"][n - 1]
            over.append({"type": "refs", "text": s["title"], "items": s["refs"], "t0": start + 0.2, "t1": end - 0.1})
            if not prev.get("refs"):
                over.append({"type": "dip", "t0": start - 0.45, "t1": start + 0.45})
                chapters.append({"t": round(start, 2), "title": s["title"]})
        else:
            over.append({"type": "title", "text": s["title"], "sub": s.get("card", ""), "t0": start + 0.35, "t1": end - 0.15})
        if n and not s.get("refs"):
            over.append({"type": "dip", "t0": start - 0.45, "t1": start + 0.45})
            chapters.append({"t": round(start, 2), "title": f'{s.get("card", "")}: {s["title"]}'.strip(": ")})
    elif kind == "song":
        length = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", s["audio"]], capture_output=True, text=True, check=True).stdout)
        end = start + length + s.get("hold", 0)
        audio.append({"id": sid, "kind": "song", "who": None, "look": None, "wav": s["audio"], "t": round(start, 3), "dur": round(length, 3), "text": "", "lufs": s.get("lufs", -14.0)})
        cut_dir = os.path.join(P, "voice", "song"); os.makedirs(cut_dir, exist_ok=True)
        for i, x in enumerate(s["lines"], 1):
            lid, cut = f"{sid}L{i:02d}", os.path.join(cut_dir, f"{sid}L{i:02d}.wav")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f'{x["t"]:.3f}', "-t", f'{x["t1"] - x["t"]:.3f}', "-i", s.get("vocals", s["audio"]), "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", cut], check=True)
            audio.append({"id": lid, "kind": "lyric", "who": x.get("who"), "look": None, "wav": cut, "t": round(start + x["t"], 3), "dur": round(x["t1"] - x["t"], 3), "text": x.get("say", x["text"])})
            nxt_t = s["lines"][i]["t"] if i < len(s["lines"]) else length
            over.append({"type": "lyric", "text": x["text"], "t0": start + x["t"] - 0.12, "t1": start + min(nxt_t - 0.12, x["t1"] + 0.5)})
        marks.append({"type": "music", "t": round(start, 3), "cue": "stop"})
        marks.append({"type": "amb", "t": round(start, 3), "name": "none"})
        over.append({"type": "dip", "t0": start - 0.45, "t1": start + 0.45})
        chapters.append({"t": round(start, 2), "title": s.get("title", "ଗୀତ")})
    else:
        end = start + s.get("dur", 6.0)
    if s.get("super"):
        over.append({"type": "super", "text": s["super"], "t0": start + 0.3, "t1": min(end, start + 4.8)})
    if s.get("music"):
        m = s["music"] if isinstance(s["music"], dict) else {"cue": s["music"]}
        marks.append({"type": "music", "t": round(start + m.get("at", 0), 3), **{k: v for k, v in m.items() if k != "at"}})
    if s.get("amb") is not None:
        marks.append({"type": "amb", "t": round(start, 3), "name": s["amb"]})
    for e in s.get("sfx", []):
        name, _, at = e.partition("@")
        at, _, db = at.partition(":")          # "name@seconds:dB"
        marks.append({"type": "sfx", "t": round(start + float(at or 0), 3), "name": name, "gain": float(db or 0)})
    sh = s["shots"]; total = sum(x.get("share", 1) for x in sh) or 1
    acc = start
    for k, x in enumerate(sh):
        if kind == "song":                                 # cuts sit on the sung lines, not on equal shares
            d = (start + (sh[k + 1]["at"] if k + 1 < len(sh) else end - start)) - acc
        else:
            d = (end - start) * x.get("share", 1) / total
        shot = {"id": f"{sid}_{k + 1}", "t0": round(acc, 3), "t1": round(end if k == len(sh) - 1 else acc + d, 3), "set": x["set"], "line": sid if kind == "dialogue" else None}
        shots.append(shot)
        for h in x.get("hits", []):                       # story hits for actions that are visible in this shot
            marks.append({"type": "sfx", "t": round(acc + h.get("at", 0), 3), "name": h["s"], "gain": h.get("g", 0)})
        acc += d
    t = end

dur = round(t + 1.4, 3)
shots[-1]["t1"] = dur
# no fade-in: frame 0 is the hook picture and the thumbnail
over.append({"type": "dip", "t0": dur - 1.4, "t1": dur + 1.4})
if tags.get("reconstruction"):
    for c in chapters:
        a, b = c["t"] + (0.4 if c["t"] == 0 else 4.4), c["t"] + (4.4 if c["t"] == 0 else 8.4)
        if b < dur and not any(o["type"] == "refs" and o["t0"] < b and o["t1"] > a for o in over) and not any(o["type"] == "tag" and o["t0"] < b and o["t1"] > a for o in over):
            over.append({"type": "tag", "text": tags["reconstruction"], "t0": a, "t1": b})
for o in over:
    o["t0"], o["t1"] = round(o["t0"], 3), round(o["t1"], 3)
cast = {k: {"name": v.get("name"), "look": v.get("look")} for k, v in story["cast"].items()}
tl = {"fps": FPS, "dur": dur, "shots": shots, "audio": audio, "over": over, "marks": marks, "chapters": chapters, "cast": cast}
json.dump(tl, open(os.path.join(P, "web", "public", "timeline.json"), "w"), ensure_ascii=False)

# ---------------------------------------------------------------- lip tracks: visemes from the letters, openness from loudness
VOW = {**dict(zip("ଅଆଇଈଉଊଋଏଐଓଔ", "AAIIUUUEEOO")), **dict(zip("ାିୀୁୂୃେୈୋୌ", "AIIUUUEEOO")),
       **dict(zip("अआइईउऊऋएऐओऔ", "AAIIUUUEEOO")), **dict(zip("ािीुूृेैोौ", "AIIUUUEEOO")),
       **dict(zip("aeiouy", "AEIOUI"))}
LAB = set("ପଫବଭମ" "पफबभम" "pbm")


def is_consonant(c):
    return 0x0B15 <= ord(c) <= 0x0B39 or c in "ୟୱଡଢ" or 0x0915 <= ord(c) <= 0x0939


def visemes(text, lang):
    out = []
    if lang == "en":
        for c in text.lower():
            if c in VOW:
                out.append((VOW[c], 1.0, 1.0))
            elif c in LAB:
                out.append(("M", 0.55, 0.0))
    else:
        chars = [c for c in text if 0x0900 <= ord(c) <= 0x0D7F and c not in "଼़"]
        for i, c in enumerate(chars):
            nx = chars[i + 1] if i + 1 < len(chars) else ""
            if c in VOW:
                out.append((VOW[c], 1.0, 1.0))
            elif is_consonant(c):
                if c in LAB:
                    out.append(("M", 0.55, 0.0))
                if nx not in VOW and nx not in ("୍", "्"):
                    out.append(("A" if i % 3 else "O", 0.8, 0.62))
    return out or [("A", 1, 1)]


def track(path, text, lang):
    w = wave.open(path)
    sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
    x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768
    if ch > 1:
        x = x.reshape(-1, ch).mean(1)
    hop = sr / FPS
    nf = int(np.ceil(len(x) / hop))
    rms = np.array([np.sqrt(np.mean(x[int(i * hop):int((i + 1) * hop) + 1] ** 2) + 1e-12) for i in range(nf)])
    p95 = np.percentile(rms, 95)
    voiced = rms > max(0.11 * p95, 0.004)
    units = visemes(text, lang)
    cum = np.cumsum([u[1] for u in units])
    idx = np.cumsum(voiced) - 1
    nv = max(1, voiced.sum())
    v, o = [], []
    for i in range(nf):
        if not voiced[i]:
            v.append("-"); o.append(0); continue
        pos = (idx[i] + 0.5) / nv * cum[-1]
        u = units[min(len(units) - 1, int(np.searchsorted(cum, pos)))]
        v.append(u[0])
        o.append(int(round(100 * min(1.0, (rms[i] / p95) ** 0.65) * u[2])))
    return {"fps": FPS, "v": "".join(v), "o": o}


lips = {a["id"]: track(a["wav"], a["text"], story["lang"]) for a in audio if a["kind"] != "song"}   # a song's mouths come from its lyric cuts
json.dump(lips, open(os.path.join(P, "web", "public", "lips.json"), "w"))
d = sorted(round(x["t1"] - x["t0"], 2) for x in shots)
print(f"duration {dur:.1f}s ({int(dur // 60)}:{int(dur % 60):02d})  shots {len(shots)}  shortest {d[:3]}  longest {d[-3:]}")
long = [x["id"] for x in shots if x["t1"] - x["t0"] > 10]
if long:
    print("warn: shots over 10 s (split them or add a second action):", " ".join(long))
print("chapters", "  ".join(f'{int(c["t"] // 60):02d}:{int(c["t"] % 60):02d}' for c in chapters))
