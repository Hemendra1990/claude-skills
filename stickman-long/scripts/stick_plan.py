#!/usr/bin/env python3
"""Resolve and check a stickman film plan.

usage:
  stick_plan.py resolve FILM_DIR [--project /Volumes/Learning/KevitChannel2DAnimation/stickman]
      reads FILM_DIR/plan.json (+ FILM_DIR/layers/<bg>/layers.json + depth.png from depth_layers.py,
      + optional FILM_DIR/captions.json, mouth.json, chapters.json), copies each background's layers to
      PROJECT/public/films/<slug>/<bg>/, puts every actor key on the depth layer under its feet (band + z),
      and writes FILM_DIR/props.json = {"plan": ...} for `remotion render ... --props`.
  stick_plan.py check FILM_DIR      retention / continuity checks; exit 1 on any HARD failure.

plan.json (seconds, fractions of the frame):
{ "fps": 30, "width": 1920, "height": 1080,
  "backgrounds": { "street": {"horizon": 0.62, "actorFilter": ""} },          # layers come from layers/street/
  "cast": { "ravi": {"shirt": "#3D7DF2", "hat": "cap", "scale": 1.1} },        # rig.tsx Look + scale (height per unit below horizon)
  "shots": [ {"id": "s01", "start": 0, "end": 4.2, "bg": "street", "line": "...",
              "cam": {"move": "arcR", "amt": 1, "shake": 0},
              "actors": [ {"id": "ravi", "keys": [ {"t": 0, "x": 0.1, "y": 0.86, "pose": "walk"},
                                                   {"t": 2.5, "x": 0.45, "y": 0.86, "pose": "wave", "expr": "happy"} ]} ],
              "fx": ["dust"], "trans": "cut"} ] }
"""
import json, os, re, shutil, subprocess, sys
import numpy as np
import cv2

PROJECT = "/Volumes/Learning/KevitChannel2DAnimation/stickman"
MOVES = {"hold", "push", "pull", "right", "left", "rise", "sink", "arcR", "arcL", "follow", "custom"}
FX = {"rain", "snow", "dust", "leaves", "embers", "sparkle", "bubbles"}
EXPR = {"neutral", "happy", "sad", "angry", "scared", "surprised", "think", "smug"}

def poses(project):
    src = open(os.path.join(project, "src/stick/rig.tsx")).read()
    body = src[src.index("export const POSES"):src.index("export const POSE_NAMES")]
    return set(re.findall(r"^\s{2}(\w+):", body, re.M))

def load(film):
    return json.load(open(os.path.join(film, "plan.json")))

def band_of(meta, depth, x, y):
    H, W = depth.shape
    xi, yi = int(np.clip(x * W, 0, W - 1)), int(np.clip(y * H, 0, H - 1))
    win = depth[max(0, yi - 6):yi + 1, max(0, xi - 6):xi + 7].astype(np.float32) / 255.0  # just above the feet: the ground they stand on
    d = float(np.median(win)) if win.size else float(depth[yi, xi]) / 255.0
    L = meta["layers"]
    for k in range(len(L) - 1, -1, -1):
        if d >= L[k]["from"] - 1e-6: return k, L[k]["z"], d
    return 0, L[0]["z"], d

def occluder(film, pub, bgname, meta, depth, ds, margin=0.035):
    """Things in the actor's own depth band that stand NEARER than its feet (a plant pot, a bench, a fern) must cover it.
    Band layers cannot do that alone (the actor draws over its whole band), so write a matte of the original picture where
    depth > feet depth + margin, limited to that band, drawn right after the actor with the band's parallax."""
    b = max(x[0] for x in ds); thr = round(max(x[1] for x in ds if x[0] == b) + margin, 2)
    L = meta["layers"]; hi = L[b + 1]["from"] if b + 1 < len(L) else 1.01
    name = f"occ_b{b}_{int(thr * 100):03d}.png"; dst = os.path.join(pub, bgname, name)
    if os.path.exists(dst) and os.path.getmtime(dst) >= os.path.getmtime(os.path.join(pub, bgname, L[0]["file"])): return {"file": name, "band": b, "z": L[b]["z"]}
    d = depth.astype(np.float32) / 255.0
    a = np.clip((d - thr) / 0.02, 0, 1) * np.clip((hi + 0.03 - d) / 0.03, 0, 1)
    if a.mean() < 1e-4: return None
    src = cv2.imread(meta["source"], cv2.IMREAD_COLOR)
    src = cv2.resize(src, (depth.shape[1], depth.shape[0]), interpolation=cv2.INTER_AREA)
    cv2.imwrite(dst, np.dstack([src, (a * 255).astype(np.uint8)]), [cv2.IMWRITE_PNG_COMPRESSION, 3])
    return {"file": name, "band": b, "z": L[b]["z"]}

def sprite_of(film, pub, tr):
    """track {"cast": "cast/<shot>/<name>"} -> sprite files copied to public + feet; keys default to the drawn feet"""
    d, name = os.path.split(tr["cast"]); src = os.path.join(film, d); meta = json.load(open(os.path.join(src, "cast.json")))
    fig = next((g for g in meta["figures"] if g["name"] == name), None)
    if fig is None: sys.exit(f"{tr['cast']}: no figure {name} in {d}/cast.json (have {[g['name'] for g in meta['figures']]})")
    tag = d.replace("/", "_"); dst = os.path.join(pub, tag); os.makedirs(dst, exist_ok=True)
    files = {"file": fig["sprite"]}; patches = {}
    for k, v in fig.items():
        if isinstance(v, str) and v.endswith(".png") and k != "sprite": patches[k] = v
    for f_ in [fig["sprite"], *patches.values()]:
        s_, t_ = os.path.join(src, f_), os.path.join(dst, f_)
        if not os.path.exists(t_) or os.path.getmtime(t_) < os.path.getmtime(s_): shutil.copy2(s_, t_)
    tr["sprite"] = {"dir": f"films/{os.path.basename(pub)}/{tag}", "file": fig["sprite"], "feet": fig["feet"], "patches": patches}
    if not tr.get("keys"): tr["keys"] = [{"t": 0}]
    for k in tr["keys"]: k.setdefault("x", fig["feet"][0] + k.get("dx", 0)); k.setdefault("y", fig["feet"][1] + k.get("dy", 0))

def mouth_from_stem(path, fps, frames):
    """per-frame mouth opening 0..1 from a speaker's stem (lip flap for drawn characters)"""
    raw = subprocess.run(["ffmpeg", "-v", "quiet", "-i", path, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
    y = np.frombuffer(raw, np.float32); hop = 16000 // fps; n = min(frames, len(y) // hop)
    r = np.sqrt(np.array([np.mean(y[i * hop:(i + 1) * hop] ** 2) for i in range(n)]) + 1e-12)
    ref = np.percentile(r[r > 1e-3], 90) if np.any(r > 1e-3) else 1.0
    m = np.clip((20 * np.log10(r / ref) + 24) / 18, 0, 1); m = np.convolve(m, [0.25, 0.5, 0.25], "same")
    return [round(float(v), 2) for v in m] + [0.0] * (frames - n)

def resolve(film, project):
    plan = load(film); slug = os.path.basename(os.path.abspath(film).rstrip("/"))
    pub = os.path.join(project, "public", "films", slug); os.makedirs(pub, exist_ok=True)
    metas, depths = {}, {}
    for name, bg in plan["backgrounds"].items():
        src = os.path.join(film, "layers", bg.get("layers_from", name))
        if bg.get("video"):
            v = os.path.join(film, bg["video"]); shutil.copy2(v, os.path.join(pub, os.path.basename(v)))
            bg["video"] = f"films/{slug}/{os.path.basename(v)}"; bg.setdefault("layers", [{"file": "", "z": 8}]); continue
        meta = json.load(open(os.path.join(src, "layers.json"))); metas[name] = meta
        depths[name] = cv2.imread(os.path.join(src, "depth.png"), cv2.IMREAD_GRAYSCALE)
        dst = os.path.join(pub, name); os.makedirs(dst, exist_ok=True)
        for l in meta["layers"]:
            s, d = os.path.join(src, l["file"]), os.path.join(dst, l["file"])
            if not os.path.exists(d) or os.path.getmtime(d) < os.path.getmtime(s): shutil.copy2(s, d)
        bg["dir"] = f"films/{slug}/{name}"; bg["layers"] = [{"file": l["file"], "z": l["z"]} for l in meta["layers"]]
        bg.setdefault("horizon", 0.55)
    for sh in plan["shots"]:
        for tr in sh.get("actors", []):
            if tr.get("cast"): sprite_of(film, pub, tr)
            ds = []
            for k in tr["keys"]:
                if sh["bg"] in metas and "band" not in k:
                    # a drawn (sprite) actor keeps the band of its DRAWN feet while it slides: no size/parallax pop mid-shot
                    fx, fy = tr["sprite"]["feet"] if tr.get("sprite") else (k["x"], k["y"])
                    b, z, d = band_of(metas[sh["bg"]], depths[sh["bg"]], fx, fy); k["band"], k["z"] = b, z; ds.append((b, d))
            close_up = bool(tr.get("sprite")) and tr["sprite"]["feet"][1] > 0.97   # cut by the frame bottom = nearest thing in shot
            if ds and sh["bg"] in metas and not close_up:
                occ = occluder(film, pub, sh["bg"], metas[sh["bg"]], depths[sh["bg"]], ds)
                if occ: tr["occ"] = occ
    fps = plan.setdefault("fps", 30); plan.setdefault("width", 1920); plan.setdefault("height", 1080)
    plan["frames"] = int(round(max(s["end"] for s in plan["shots"]) * fps))
    vd = plan.get("voice_dir")
    if vd:
        plan.setdefault("mouth", {})
        for role in sorted({tr["voice"] for sh in plan["shots"] for tr in sh.get("actors", []) if tr.get("voice")}):
            st = os.path.join(film, vd, f"stem_{role}.wav")
            if os.path.exists(st): plan["mouth"][role] = mouth_from_stem(st, fps, plan["frames"])
        cp = os.path.join(film, vd, "captions.json")
        if os.path.exists(cp) and not os.path.exists(os.path.join(film, "captions.json")): plan["captions"] = json.load(open(cp))
    for extra in ("captions", "mouth", "chapters"):
        p = os.path.join(film, f"{extra}.json")
        if os.path.exists(p): plan[extra] = {**plan.get(extra, {}), **json.load(open(p))} if extra == "mouth" else json.load(open(p))
    if plan.get("chapters") and "title" not in plan["chapters"][0]:  # gen_timeline_long.py writes [{chapter, f}]; titles come from script.txt
        sp = os.path.join(film, "script.txt"); titles = {}
        if os.path.exists(sp):
            for ln in open(sp, encoding="utf8"):
                m = re.match(r"#\s*CHAPTER\s+(\d+)\s*:\s*(.+)", ln.strip())
                if m: titles[int(m.group(1))] = m.group(2).strip()
        plan["chapters"] = [{"f": c["f"], "title": titles.get(int(c["chapter"]), f"Chapter {c['chapter']}")} for c in plan["chapters"]]
    json.dump({"plan": plan}, open(os.path.join(film, "props.json"), "w"))
    print(f"resolved {len(plan['shots'])} shots, {plan['frames']} frames ({plan['frames'] / fps / 60:.2f} min) -> {film}/props.json")

def check(film, project):
    plan = load(film); P = poses(project); hard, warn = [], []
    shots = sorted(plan["shots"], key=lambda s: s["start"]); fps = plan.get("fps", 30)
    total = max(s["end"] for s in shots)
    for a, b in zip(shots, shots[1:]):
        if abs(a["end"] - b["start"]) > 1e-3: hard.append(f"{a['id']}->{b['id']}: gap/overlap {b['start'] - a['end']:+.2f}s")
        if a["bg"] == b["bg"] and (a.get("cam") or {}).get("move") == (b.get("cam") or {}).get("move"): warn.append(f"{a['id']}->{b['id']}: same background AND same camera move (reads as one long shot)")
    if shots[0]["start"] > 1e-3: hard.append("first shot does not start at 0")
    lens = [s["end"] - s["start"] for s in shots]
    for s, L in zip(shots, lens):
        if L > 8.0: hard.append(f"{s['id']}: {L:.1f}s > 8 s (no shot over 8 s)")
        if L < 0.6: warn.append(f"{s['id']}: {L:.2f}s is very short")
        if s["bg"] not in plan["backgrounds"]: hard.append(f"{s['id']}: unknown background {s['bg']}")
        if not os.path.exists(os.path.join(film, "layers", plan["backgrounds"].get(s["bg"], {}).get("layers_from", s["bg"]), "layers.json")) and not plan["backgrounds"].get(s["bg"], {}).get("video"):
            hard.append(f"{s['id']}: no layers for {s['bg']} (run depth_layers.py)")
        mv = (s.get("cam") or {}).get("move", "hold")
        if mv not in MOVES: hard.append(f"{s['id']}: camera move {mv!r} unknown")
        for k in s.get("fx", []):
            if k not in FX: hard.append(f"{s['id']}: fx {k!r} unknown")
        for tr in s.get("actors", []):
            if tr.get("cast"):
                if not os.path.exists(os.path.join(film, os.path.dirname(tr["cast"]), "cast.json")): hard.append(f"{s['id']}: {tr['cast']} has no cast.json (run anime_cast.py)")
                continue
            if tr["id"] not in plan["cast"]: hard.append(f"{s['id']}: actor {tr['id']} not in cast")
            ks = tr["keys"]
            if ks[0]["t"] != 0: warn.append(f"{s['id']}/{tr['id']}: first key at t={ks[0]['t']} (actor pops in)")
            for k in ks:
                if k.get("pose", "stand") not in P: hard.append(f"{s['id']}/{tr['id']}: pose {k.get('pose')!r} unknown (have: {', '.join(sorted(P))})")
                if k.get("expr", "neutral") not in EXPR: hard.append(f"{s['id']}/{tr['id']}: expr {k.get('expr')!r} unknown")
                if not (-0.3 <= k["x"] <= 1.3 and 0 <= k["y"] <= 1.05): hard.append(f"{s['id']}/{tr['id']}: key t={k['t']} feet off frame ({k['x']}, {k['y']})")
                if k["t"] > L + 1e-3: warn.append(f"{s['id']}/{tr['id']}: key t={k['t']} after shot end {L:.2f}")
                hz = plan["backgrounds"].get(s["bg"], {}).get("horizon", 0.55)
                if k.get("h") is None and k["y"] - hz < 0.08: warn.append(f"{s['id']}/{tr['id']}: feet {k['y']} only {k['y'] - hz:.2f} below horizon {hz}: tiny figure (set h)")
    # retention budgets for long videos (retention-long-video: first minute decides)
    first30 = [s for s in shots if s["start"] < 30]; need30 = int(np.ceil(10 * min(30.0, total) / 30.0))
    if len(first30) < need30: hard.append(f"first {min(30, total):.0f} s has {len(first30)} shots (need {need30}+: 10 per 30 s)")
    ppm = len(shots) / (total / 60)
    if ppm < 12: warn.append(f"{ppm:.1f} pictures a minute (aim 12-20)")
    moves = [(s.get("cam") or {}).get("move", "hold") for s in shots]
    if moves.count("hold") > 0.25 * len(moves): warn.append(f"{moves.count('hold')} of {len(moves)} shots are 'hold' (feels static)")
    bgs = {s["bg"] for s in shots}
    with_actor = sum(1 for s in shots if s.get("actors"))
    print(f"{len(shots)} shots, {total / 60:.2f} min, {ppm:.1f}/min, {len(bgs)} backgrounds, {with_actor} shots with a stickman, mean shot {np.mean(lens):.1f}s")
    for w in warn: print("WARN ", w)
    for h in hard: print("HARD ", h)
    if total < 480 and plan.get("target_min", 8) >= 8: print(f"NOTE  runtime {total / 60:.2f} min is under the 8-minute minimum (fine for a test)")
    sys.exit(1 if hard else 0)

if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("resolve", "check"): sys.exit(__doc__)
    proj = sys.argv[sys.argv.index("--project") + 1] if "--project" in sys.argv else PROJECT
    (resolve if sys.argv[1] == "resolve" else check)(sys.argv[2], proj)
