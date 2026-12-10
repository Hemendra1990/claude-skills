#!/usr/bin/env python3
"""lint_shots.py - check a shot list against the structure rules before anything is built.

    python3 lint_shots.py shots.json [--words words.json]

v2 (user rule 2026-11-29: "for each word there should be a new scene"; two shorts called boring because the same character
stayed on screen > 5 s and the camera barely moved. Ramappa, which passed, changed picture every 1-2 words.)

shots.json: [{"id":"S01","t0":0.0,"t1":0.9,"words":"bricks","shows":"a brick bobbing on the lake","lead":"Chinna",
              "who":"Chinna","expr":"shock","action":"drops the brick","cam":"push-in","framing":"CU|MS|WIDE|INSERT|AERIAL",
              "reaction":false,"location":"ghat","bg_life":"birds"}]
  words  = the caption chunk (1-3 spoken words) this scene illustrates
  shows  = the literal picture of those words (a thing, place or action you can point at), new every scene
  lead   = the main character in frame, or "" for a place / object / crowd scene
Rules (FAIL = fix before building):
- one scene per caption chunk: scenes >= spoken words / 3, mean scene 0.6-1.4 s, no scene > 1.6 s
  (exempt: the hook's first scene may run 2.4 s, house "hold first shot ~2 s"; "endcard": true scenes)
- every scene has words, shows, cam; "shows" differs from the previous scene's
- the same lead on screen in consecutive scenes for at most 2.0 s in a row; then cut to something else
  (a place, an object, another character) before they come back; >= 35 % of scenes have no lead or another lead
- camera never static: cam names a move (push, pull, pan, tilt, orbit, crane, dolly, track, whip, rise, drop)
- no two consecutive scenes with the same framing; location change needs "whip" or a travelling move (fly/track/rise/crane)
- every scene names bg_life
"""
import json, sys

MOVES = ("push", "pull", "pan", "tilt", "orbit", "crane", "dolly", "track", "whip", "rise", "drop", "fly", "zoom", "arc", "follow", "truck")
TRAVEL = ("whip", "fly", "track", "rise", "crane", "follow", "drop")


def main():
    shots = json.load(open(sys.argv[1]))
    words = None
    if "--words" in sys.argv:
        w = json.load(open(sys.argv[sys.argv.index("--words") + 1])); words = w.get("words", w) if isinstance(w, dict) else w
    fails, warns = [], []
    story = [s for s in shots if not s.get("endcard")]
    run_lead, run_t = None, 0.0
    for i, s in enumerate(story):
        sid = s.get("id", i)
        for k in ("words", "shows", "cam"):
            if not str(s.get(k, "")).strip():
                fails.append(f"{sid}: missing {k}")
        cam = str(s.get("cam", "")).lower()
        if not any(m in cam for m in MOVES):
            fails.append(f"{sid}: camera '{cam}' names no move")
        if not s.get("bg_life"):
            warns.append(f"{sid}: no background life named")
        d = s["t1"] - s["t0"]
        cap = 2.4 if i == 0 else 1.6
        if d > cap:
            fails.append(f"{sid}: {d:.2f} s long (> {cap})")
        lead = str(s.get("lead", "")).strip().lower()
        if lead and lead == run_lead:
            run_t += d
        else:
            run_lead, run_t = lead, d
        if lead and run_t > 2.0 + 1e-6:
            fails.append(f"{sid}: {s.get('lead')} on screen {run_t:.1f} s in a row (> 2.0)")
        if i:
            p = story[i - 1]
            if str(p.get("shows", "")).strip().lower() == str(s.get("shows", "")).strip().lower():
                fails.append(f"{sid}: shows the same picture as previous")
            if p.get("framing") and p.get("framing") == s.get("framing"):
                fails.append(f"{sid}: same framing as previous ({s.get('framing')})")
            if p.get("location") and s.get("location") and p["location"] != s["location"] and not any(m in cam for m in TRAVEL):
                fails.append(f"{sid}: location change without a whip or travelling move")
    n = len(story)
    dur = story[-1]["t1"] - story[0]["t0"]
    mean = dur / max(1, n)
    leads = [str(s.get("lead", "")).strip().lower() for s in story]
    from collections import Counter
    top, topn = (Counter([l for l in leads if l]).most_common(1) or [("", 0)])[0]
    away = 1 - topn / max(1, n)
    if not 0.6 <= mean <= 1.4:
        fails.append(f"mean scene {mean:.2f} s outside 0.6-1.4")
    if away < 0.35:
        fails.append(f"lead '{top}' in {topn}/{n} scenes; < 35 % of scenes away from them")
    print(f"{n} scenes over {dur:.1f} s, mean {mean:.2f} s, top lead '{top}' in {topn} ({1-away:.0%})")
    if words:
        nw = len(words)
        print(f"voice {nw} words -> {nw / max(1, n):.2f} words per scene")
        if n < nw / 3:
            fails.append(f"{n} scenes for {nw} words (< one per 3 words)")
        if shots[-1]["t1"] < words[-1]["end" if "end" in words[-1] else "e"]:
            fails.append("shots end before the last word")
    for w in warns:
        print("WARN", w)
    for f in fails:
        print("FAIL", f)
    print("PASS" if not fails else f"{len(fails)} FAIL")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
