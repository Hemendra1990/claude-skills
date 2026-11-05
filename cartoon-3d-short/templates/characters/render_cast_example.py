"""Render the goat + lemon shorts' cast (ToonStudio rigs) as transparent sprites.
Run from the cartoon repo:  TOONSTUDIO_BLENDER=... PYTHONPATH=$PWD uv run python ~/shorts-cast/render_cast.py [goat|lemon] [char ...]"""
import json, sys
from pathlib import Path
from toonstudio import blender_runner
from toonstudio.characters import load_json
from toonstudio.reference_sheet import _pose
from toonstudio.motion import library as lib

repo = Path("/Volumes/Learning/KevitChannel2DAnimation/cartoon")
E = lambda n: [{"type": "expression", "name": n, "start_s": 0, "blend_s": 0}]
def G(n, **p):
    a = {"type": "gesture", "name": n, "start_s": 0, "end_s": 4, "blend_in_s": 0, "blend_out_s": 0}
    if p: a["params"] = p
    return [a]
def gait(kind, expr):
    cyc = lib.GAITS[kind]["cycle_s"]
    return {f"{kind}{k}": ([{"type": kind, "start_s": 0.0, "end_s": 3.0, "in_place": True, "blend_s": 0.0}] + E(expr), cyc * (0.25 * k + 0.125)) for k in range(4)}
def cast(exprs, gestures, run=None, walk=None):
    d = {e: (E(e), 0.0) for e in exprs}
    for name, v in gestures.items():
        g, e = v[0], v[1]; t = v[2] if len(v) > 2 else 0.6
        d[name] = (g + E(e), t)
    if run: d.update(gait("run", run))
    if walk: d.update(gait("walk", walk))
    return d
clap = lambda e: {"clap0": (G("clap", rate=2.0), e, 0.25), "clap1": (G("clap", rate=2.0), e, 0.48)}
GOAT = {
    "tinsley": cast(["neutral", "happy", "thinking", "surprised", "laugh", "sad"], {"shrug_thinking": (G("shrug"), "thinking"), "shake_no": (G("shake_head"), "angry"), "wave_bye": (G("wave_bye"), "happy", 0.5), "arms_folded": (G("arms_folded"), "neutral"), "extend_hand": (G("extend_hand"), "happy")}, walk="neutral"),
    "mayberry": cast(["neutral", "happy", "surprised", "thinking", "sad", "scared", "laugh"], {"beg": (G("folded_hands"), "happy"), "extend_hand": (G("extend_hand"), "happy"), "shrug_sad": (G("shrug"), "sad"), "hands_cheeks": (G("hands_on_cheeks"), "surprised"), "chin": (G("hand_on_chin"), "thinking")}, walk="neutral", run="scared"),
    "timmy": cast(["neutral", "happy", "laugh", "surprised", "scared"], {**clap("happy"), "cheer": (G("cheer"), "laugh", 0.5), "hero": (G("hero_pose"), "happy"), "freeze": (G("shrug"), "happy"), "cover_mouth": (G("cover_mouth"), "surprised"), "raise_hands": (G("clap", rate=2.0), "scared", 0.25)}, run="happy"),
    "bud": cast(["neutral", "happy"], {**clap("happy"), "cheer": (G("cheer"), "laugh", 0.5)}),
    "lou": cast(["neutral", "happy"], {**clap("laugh"), "cheer": (G("cheer"), "happy", 0.5)}),
    "ray": cast(["neutral", "happy"], {**clap("happy"), "cheer": (G("cheer"), "happy", 0.5)}),
    "gus": cast(["happy", "laugh"], {"cheer0": (G("cheer"), "laugh", 0.5), "cheer1": (G("cheer"), "laugh", 0.75), "explain": (G("explain"), "happy")}),
    "hank": cast(["happy", "laugh", "surprised"], {"cheer0": (G("cheer"), "laugh", 0.5), "cheer1": (G("cheer"), "laugh", 0.75)}),
    "dale": cast(["happy", "neutral"], {"bucket": (G("carry_low"), "happy"), "surprised": (G("recoil"), "surprised")}),
}
LEMON = {
    "mcarthur": cast(["neutral", "happy", "laugh", "surprised", "scared", "sad", "thinking", "angry"],
        {"rub0": (G("hands_on_cheeks"), "happy"), "rub1": (G("rub_eyes"), "scared", 0.5), "rub2": (G("rub_eyes"), "scared", 0.8), "phone": (G("hold_phone"), "scared"),
         "hero": (G("hero_pose"), "happy"), "gloat": (G("gloat"), "laugh", 0.5), "hips": (G("hands_on_hips"), "happy"), "point": (G("point"), "surprised"), "shrug": (G("shrug"), "surprised"),
         "cheek_shock": (G("hands_on_cheeks"), "surprised"), "open_palms": (G("open_palms"), "angry"), "chin": (G("hand_on_chin"), "thinking"), "cheer": (G("cheer"), "laugh", 0.5), "carry": (G("carry_low"), "happy")}, walk="happy", run="scared"),
    "clifton": cast(["neutral", "happy", "laugh", "surprised", "thinking", "scared"], {"explain": (G("explain"), "happy"), "point": (G("point"), "happy"), "chin": (G("hand_on_chin"), "thinking"), "tap": (G("tap_chest"), "happy"), "gloat": (G("gloat"), "laugh", 0.5), "carry": (G("carry_low"), "happy")}, walk="happy", run="scared"),
    "officer_pitt": cast(["neutral", "happy", "angry", "surprised", "laugh", "sad"], {"pound": (G("pound_door"), "neutral", 0.35), "pound1": (G("pound_door"), "neutral", 0.6), "point": (G("point"), "neutral"), "hips": (G("hands_on_hips"), "neutral"), "arms": (G("arms_folded"), "neutral"), "open_palms": (G("open_palms"), "sad")}, walk="neutral"),
    "prof": cast(["neutral", "happy", "thinking", "surprised", "laugh"], {"read": (G("read_book"), "thinking"), "chin": (G("hand_on_chin"), "thinking"), "point": (G("point"), "happy"), "tap_board": (G("tap_board"), "happy"), "chalk": (G("chalk_write"), "thinking"), "explain": (G("explain"), "happy"), "shrug": (G("shrug"), "surprised")}, walk="neutral"),
    "secretary": cast(["neutral", "happy", "surprised", "scared"], {"cheeks": (G("hands_on_cheeks"), "surprised"), "offer": (G("offer_hand"), "scared"), "raise": (G("raise_palm"), "scared")}),
    "bud": cast(["neutral", "surprised", "laugh", "scared"], {"point": (G("point"), "laugh")}),
    "lou": cast(["neutral", "surprised", "laugh"], {"point": (G("point"), "laugh")}),
    "timmy": cast(["neutral", "happy", "laugh", "surprised"], {"hand_up": (G("hand_up"), "happy", 0.4), "read": (G("read_book"), "thinking")}),
    "ray": cast(["neutral", "happy", "laugh", "surprised"], {"hand_up": (G("hand_up"), "happy", 0.4)}),
    "hank": cast(["neutral", "happy", "laugh", "surprised"], {"hand_up": (G("hand_up"), "happy", 0.4)}),
}
which = sys.argv[1]
CAST, OUT = (GOAT, Path.home() / "fainting-goat-short" / "sprites") if which == "goat" else (LEMON, Path.home() / "lemon-juice-short" / "sprites")
only = set(sys.argv[2:])
for cid, items in CAST.items():
    if only and cid not in only: continue
    puppet = repo / "assets" / "characters" / cid / "puppet.json"
    spec = load_json(puppet); h = spec["height"]
    stills = []
    for name, (actions, t) in items.items():
        if not any(e.get("name") in spec["expressions"] for e in actions if e["type"] == "expression"):
            actions = [a for a in actions if a["type"] != "expression"] + E("happy")
        cam = {"center": [0.0, h / 2 + 0.02], "width": h * 0.75}
        try:
            stills.append({"name": f"{cid}_{name}", "group": "sprite", "label": name, "camera": cam, "resolution": [900, int(900 * 1.04 / 0.75)], "pose": _pose(spec, actions, t, "right")})
        except Exception as e:
            print("SKIP", cid, name, repr(e)[:160], flush=True)
    work = OUT / f"_{cid}"; work.mkdir(parents=True, exist_ok=True)
    (work / "stills.json").write_text(json.dumps({"stills": stills}))
    blender_runner.run("render_stills", ["--puppet", str(puppet.resolve()), "--stills", str((work / "stills.json").resolve()), "--out", str(OUT.resolve())], log_path=work / "stills.log")
    print(cid, len(stills), "sprites", flush=True)
