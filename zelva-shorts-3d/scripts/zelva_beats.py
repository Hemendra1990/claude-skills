#!/usr/bin/env python3
"""zelva_beats.py - check a beat plan against the camera grammar of the five reference shorts, before anything is built.

beats.json:
  {"seconds": 92.0, "beats": [
     {"t0": 0.0, "t1": 1.8, "arrive": "open", "size": "MCU", "move": "track_back", "who": "driver", "speaker": "N",
      "light": "fire_night", "action": "driver grips the lever, flames behind", "words": "He's standing in fire"}, ...]}

  arrive : open | move (camera travels there, no cut) | hidden (cut hidden in a whip, wipe, flash, fill-the-frame object)
           | cut (visible hard cut) | dissolve
  size   : ECU CU MCU MS WS AERIAL TOP POV INSERT
  move   : what the camera does during the beat; "static" or "hold" means it does not move
  speaker: N for the narrator, otherwise the character who says the line on screen
  who    : who or what the frame is about

    python3 zelva_beats.py beats.json [--json]

Bands are from five videos (references/camera_grammar.md). FAIL = outside every reference; warn = worth a second look.
"""
import sys, json

FACE = {"ECU", "CU", "MCU"}; SIZES = {"ECU", "CU", "MCU", "MS", "WS", "AERIAL", "TOP", "POV", "INSERT"}
ARR = {"open", "move", "hidden", "cut", "dissolve"}


def lint(p):
    B = p["beats"]; dur = float(p.get("seconds") or B[-1]["t1"]); R = []
    def add(name, ok, got, want, hard=False, why=""):
        R.append({"check": name, "ok": bool(ok), "got": got, "want": want, "hard": hard, "why": why})
    bad = [i + 1 for i, b in enumerate(B) if b.get("size", "").upper() not in SIZES or b.get("arrive") not in ARR or not b.get("action")]
    add("every beat has size, arrive and action", not bad, bad[:8], "none missing", True, "a beat with no action is a held picture")
    gaps = [i + 1 for i in range(1, len(B)) if abs(B[i]["t0"] - B[i - 1]["t1"]) > 0.05]
    add("beats are contiguous", not gaps, gaps[:8], "t0 = previous t1", True)
    n = len(B); rate = n / dur * 10; L = [b["t1"] - b["t0"] for b in B]
    add("beats per 10 s", 5.0 <= rate <= 7.2, round(rate, 1), "5.0-7.2", True, "references 5.5, 5.8, 6.0, 6.6, 6.7: a new composition about every 1.5-1.8 s")
    add("longest beat", max(L) <= 6.0, round(max(L), 2), "<= 6.0 s", True, "longest single beat in the references is 5.8 s")
    arr = [b["arrive"] for b in B[1:]]
    mv = arr.count("move") / max(1, len(arr)); vis = arr.count("cut"); hid = arr.count("hidden")
    add("share of beats reached by camera move", mv >= 0.55, round(mv, 2), ">= 0.55", True, "references 0.60-0.71; the camera is the editor")
    add("visible hard cuts per 10 s", vis / dur * 10 <= 1.4, round(vis / dur * 10, 2), "<= 1.4", True, "references 0.8-1.3, kept for a new place, a time jump or a new speaker")
    add("hidden cuts used", hid >= 3, hid, ">= 3", False, "references 6-13: every location change that is not a visible cut hides in a whip, wipe, flash or a frame-filling object")
    st = sum(str(b.get("move", "")).lower() in ("static", "hold", "locked", "") for b in B) / n
    add("static beats", st <= 0.20, round(st, 2), "<= 0.20", True, "references 0-0.19; even a held face has a slow push")
    # takes
    takes = []; cur = B[0]["t1"] - B[0]["t0"]
    for b in B[1:]:
        if b["arrive"] == "move":
            cur += b["t1"] - b["t0"]
        else:
            takes.append(cur); cur = b["t1"] - b["t0"]
    takes.append(cur)
    add("longest unbroken take", max(takes) <= 15.5, round(max(takes), 1), "<= 15.5 s", False, "references 9.7-14.3 s; longer and the set must be very large")
    add("has a long take", max(takes) >= 8.0, round(max(takes), 1), ">= 8 s", False, "5 of 5 have a take of 9 s or more holding 6-10 compositions")
    # sizes
    sz = [b["size"].upper() for b in B]
    face = sum(s in FACE for s in sz) / n; wide = sum(s in ("WS", "AERIAL", "TOP") for s in sz) / n
    add("face-led sizes (ECU+CU+MCU)", 0.22 <= face <= 0.50, round(face, 2), "0.22-0.50", False, "references 0.30-0.38 (0.50 with inserts)")
    add("wide sizes (WS+AERIAL+TOP)", 0.18 <= wide <= 0.40, round(wide, 2), "0.18-0.40", False, "references 0.23-0.33; wides show the stakes, faces show the cost")
    runs = [i + 1 for i in range(2, n) if sz[i] == sz[i - 1] == sz[i - 2]]
    add("no three beats in a row at one size", not runs, runs[:8], "alternate scale", False, "the references jump ECU to wide inside one move")
    add("opens on a person, not a place", sz[0] in FACE | {"MS"} and B[0]["t0"] == 0, sz[0], "ECU/CU/MCU/MS at t=0", True, "5 of 5; 4 of 5 open on a face in its worst moment")
    add("first beat is short", L[0] <= 3.0, round(L[0], 2), "<= 3.0 s", False, "2-3 compositions inside the first 3 s in 5 of 5")
    # dialogue
    talk = [(i + 1, b) for i, b in enumerate(B) if str(b.get("speaker", "N")).upper() not in ("N", "NARRATOR", "")]
    bad = [i for i, b in talk if b["size"].upper() not in FACE | {"MS"} or str(b.get("who", "")).lower() != str(b["speaker"]).lower()]
    add("spoken lines show the speaker, face readable", not bad, bad, "who == speaker, size ECU/CU/MCU/MS", True, "the speaker is on screen within 0-8 frames of the first word; no reaction shots")
    add("characters speak on screen", 2 <= len(talk), len(talk), ">= 2 beats", False, "2-7 spoken lines per film")
    lights = {b.get("light") for b in B if b.get("light")}
    add("light recipes", len(lights) >= 2, sorted(lights), ">= 2", False, "each location has its own recipe (4-6 per film)")
    add("ending holds", L[-1] >= 1.0, round(L[-1], 2), ">= 1.0 s", False, "last beat 1.2-3.8 s on the hero image; no end card, no fade in the references")
    return {"beats": n, "seconds": dur, "takes": [round(t, 1) for t in takes], "visible_cuts": vis, "hidden_cuts": hid, "checks": R}


def main():
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"):
        print(__doc__); return 0
    r = lint(json.load(open(a[0])))
    if "--json" in a:
        print(json.dumps(r, indent=1)); return 0
    print(f"{r['beats']} beats in {r['seconds']} s, {len(r['takes'])} takes, {r['visible_cuts']} visible cuts, {r['hidden_cuts']} hidden")
    bad = 0
    for c in r["checks"]:
        tag = "ok  " if c["ok"] else ("FAIL" if c["hard"] else "warn"); bad += (not c["ok"]) and c["hard"]
        print(f"  {tag} {c['check']}: {c['got']}  (want {c['want']})" + ("" if c["ok"] or not c["why"] else f"\n       why: {c['why']}"))
    print("RESULT", "PASS" if not bad else f"{bad} hard check(s) failed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
