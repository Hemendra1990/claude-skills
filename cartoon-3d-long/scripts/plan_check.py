#!/usr/bin/env python3
"""Check a long video's plan.json for retention risks before anything is built. Seconds to run; finding the same problem after
a two-hour render costs the render.
usage: plan_check.py plan.json [general|family|kids]        exit 1 on any HARD failure

plan.json:
{"title": "...", "thumbnail": "...", "duration": 420,
 "chapters": [{"n": 1, "title": "...", "start": 0, "end": 70, "question": "the open question this chapter raises", "answer_at": 365, "turn": 52}],
 "shots": [{"t0": 0, "t1": 2.8, "line": "spoken words", "picture": "what is literally on screen", "move": "drone rise",
            "thumb": true, "set_piece": false}]}
Targets come from retention-long-video (general / family / kids) plus the user's rule that every line is shown literally."""
import json, sys
from collections import Counter

T = {"general": dict(first30=12, per_min=20, max_shot=8.0), "family": dict(first30=10, per_min=15, max_shot=7.0), "kids": dict(first30=8, per_min=12, max_shot=6.0)}

def main():
    d = json.load(open(sys.argv[1])); aud = sys.argv[2] if len(sys.argv) > 2 else "general"; t = T[aud]
    S = sorted(d["shots"], key=lambda s: s["t0"]); C = d.get("chapters", []); D = d.get("duration") or S[-1]["t1"]
    rows = []
    def chk(kind, ok, msg): rows.append((kind, ok, msg))
    chk("HARD", bool(d.get("title")) and bool(d.get("thumbnail")), "title and thumbnail written before the story (first_minute.md cause 6)")
    chk("HARD", S[0]["t0"] <= 0.05, f"first shot starts at frame 0 (starts {S[0]['t0']:.2f} s)")
    chk("HARD", any(s.get("thumb") and s["t0"] <= 15 for s in S), "the thumbnail's moment is on screen in the first 15 s")
    n30 = sum(1 for s in S if s["t0"] < 30); chk("HARD", n30 >= t["first30"], f"new pictures in the first 30 s: {n30} (target {t['first30']}+)")
    long_ = [s for s in S if s["t1"] - s["t0"] > t["max_shot"]]; chk("HARD", not long_, f"no shot longer than {t['max_shot']} s ({len(long_)} longer: " + ", ".join(f"{s['t0']:.0f}s" for s in long_[:6]) + ")")
    per = Counter(int(s["t0"] // 60) for s in S); weak = [m for m in range(int(D // 60)) if per.get(m, 0) < t["per_min"]]
    chk("HARD", not weak, f"pictures per minute >= {t['per_min']} in every full minute (weak minutes: {weak})")
    empty = [s for s in S if not s.get("picture", "").strip() or (s.get("line", "").strip() and len(s["picture"].split()) < 3)]
    chk("HARD", not empty, f"every spoken line has a literal picture described in 3+ words ({len(empty)} missing)")
    rep = [S[i]["t0"] for i in range(1, len(S)) if S[i]["picture"].strip().lower() == S[i - 1]["picture"].strip().lower()]
    chk("HARD", not rep, f"no two consecutive shots with the same picture ({len(rep)} repeats)")
    sp = [s for s in S if s.get("set_piece")]; chk("HARD", any(0.5 * D <= s["t0"] <= 0.72 * D for s in sp), "the biggest set piece starts at 50-70 % of the runtime")
    holes = [x for x in range(15, int(0.9 * D)) if not any(c["start"] <= x < c.get("answer_at", c["end"]) for c in C if c.get("question"))]
    chk("HARD", not holes, f"an open question carries every second from 15 s to 90 % (uncovered: {holes[:1]}..{holes[-1:]} {len(holes)} s)" if holes else "an open question carries every second from 15 s to 90 %")
    for c in C:
        ln = c["end"] - c["start"]; chk("SOFT", 45 <= ln <= 150, f"chapter {c['n']} length {ln:.0f} s (45-150)")
        chk("SOFT", c.get("turn") is not None, f"chapter {c['n']} has a turn (a reversal or new question)")
    turns = sorted([c["turn"] for c in C if c.get("turn") is not None]); gaps = [b - a for a, b in zip([0] + turns, turns + [D])]
    chk("SOFT", all(g <= 95 for g in gaps), f"a reversal at least every 60-90 s (longest gap {max(gaps) if gaps else D:.0f} s)")
    ending = D - max((c["start"] for c in C), default=0); chk("SOFT", ending <= max(60, 0.12 * D), f"last chapter is short ({ending:.0f} s)")
    moves = [s for s in S if s.get("move")]; chk("SOFT", len(moves) >= 0.6 * len(S), f"camera or actor movement planned on {len(moves)}/{len(S)} shots")
    hard_fail = 0
    for kind, ok, msg in rows:
        print(f"{'ok  ' if ok else 'FAIL'} {kind} {msg}"); hard_fail += (kind == "HARD" and not ok)
    print(f"\n{len(S)} shots, {D / 60:.1f} min, {len(S) / D * 60:.1f} pictures/min, audience {aud}: {'PASS' if not hard_fail else f'{hard_fail} HARD failure(s)'}")
    sys.exit(1 if hard_fail else 0)

if __name__ == "__main__":
    main()
