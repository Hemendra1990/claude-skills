"""Render ToonStudio cast members as transparent sprites (the channel's own rigs) for the 3D shorts.
Run from the cartoon repo:  uv run python ~/elephant-ants-short/sprites/render_kids.py"""
import json, sys
from pathlib import Path
from toonstudio import blender_runner
from toonstudio.characters import load_json
from toonstudio.reference_sheet import _pose

OUT = Path.home() / "elephant-ants-short" / "sprites"
CAST = {
    # sprite name: (character, facing, actions)
    "chintu_scared": ("chintu", "right", [{"type": "gesture", "name": "shrug", "start_s": 0, "end_s": 2, "blend_in_s": 0, "blend_out_s": 0},
                                           {"type": "expression", "name": "scared", "start_s": 0, "blend_s": 0}], 0.2),
    "chintu_happy": ("chintu", "right", [{"type": "expression", "name": "happy", "start_s": 0, "blend_s": 0}], 0.0),
    "munni_point": ("munni", "left", [{"type": "gesture", "name": "point", "start_s": 0, "end_s": 2, "blend_in_s": 0, "blend_out_s": 0},
                                       {"type": "expression", "name": "laugh", "start_s": 0, "blend_s": 0}], 0.2),
    "munni_neutral": ("munni", "left", [{"type": "expression", "name": "happy", "start_s": 0, "blend_s": 0}], 0.0),
}
repo = Path("/Volumes/Learning/KevitChannel2DAnimation/cartoon")
by_char = {}
for name, (cid, facing, actions, t) in CAST.items():
    by_char.setdefault(cid, []).append((name, facing, actions, t))
for cid, items in by_char.items():
    puppet = repo / "assets" / "characters" / cid / "puppet.json"
    spec = load_json(puppet)
    h = spec["height"]
    stills = []
    for name, facing, actions, t in items:
        if not any(e.get("name") in spec["expressions"] for e in actions if e["type"] == "expression"):
            actions = [a for a in actions if a["type"] != "expression"] + [{"type": "expression", "name": "happy", "start_s": 0, "blend_s": 0}]
        cam = {"center": [0.0, h / 2 + 0.02], "width": h * 0.75}
        stills.append({"name": name, "group": "sprite", "label": name, "camera": cam, "resolution": [900, int(900 * h * 1.04 / (h * 0.75))],
                       "pose": _pose(spec, actions, t, facing)})
    work = OUT / f"_{cid}"
    work.mkdir(parents=True, exist_ok=True)
    (work / "stills.json").write_text(json.dumps({"stills": stills}))
    blender_runner.run("render_stills", ["--puppet", str(puppet.resolve()), "--stills", str((work / "stills.json").resolve()),
                                         "--out", str(OUT.resolve())], log_path=work / "stills.log")
    print(cid, "->", [s["name"] for s in stills], "expressions available:", spec["expressions"])
