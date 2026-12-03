#!/usr/bin/env python3
"""Shot skeleton from the recorded voice: one shot per spoken phrase, cut on word boundaries, so every line gets its
own picture (house rule) and an 8-minute film's ~120 shots come pre-timed. You then fill bg / actors / fx per shot.

usage: plan_from_lines.py VOICE_DIR OUT.json [--max 5.0] [--min 1.6] [--tail 0.6] [--fps 30]
Reads VOICE_DIR/words.json + lines.json (voice_cast.py). Cuts at sentence ends first, then commas, then the longest
pause, until no shot is over --max seconds. Camera moves rotate so neighbours differ; first shot starts at 0, the last
ends at voice end + tail. Fill "bg": "TODO" from your background list before stick_plan.py check."""
import argparse, json, os, re

FUNC = set("the a an his her their its my your our of to in on at by for with from into onto and or but as is was are were be been than that this these those very so".split())
LEADS = set("and but then so because when while past with at in into until before after which who where".split())
MOVES = ["push", "right", "arcL", "rise", "pull", "left", "arcR", "push", "sink", "right"]

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("voice"); ap.add_argument("out"); ap.add_argument("--max", type=float, default=5.0)
    ap.add_argument("--min", type=float, default=1.6); ap.add_argument("--tail", type=float, default=0.6); ap.add_argument("--fps", type=int, default=30); a = ap.parse_args()
    W = json.load(open(os.path.join(a.voice, "words.json"))); L = json.load(open(os.path.join(a.voice, "lines.json")))
    groups = []
    for ln in L:
        ws = [w for w in W if w.get("line") == ln["i"]] or [w for w in W if ln["start"] - 0.01 <= w["start"] < ln["end"]]
        if not ws: continue
        stack = [ws]
        while stack:
            g = stack.pop(0)
            if g[-1]["end"] - g[0]["start"] <= a.max or len(g) < 4: groups.append(g); continue
            best, score = None, -1
            for i in range(2, len(g) - 1):  # split candidates: punctuation beats pauses; keep both halves >= min
                l, r = g[i - 1]["end"] - g[0]["start"], g[-1]["end"] - g[i]["start"]
                if l < a.min or r < a.min: continue
                p = 3 if re.search(r"[.!?]$", g[i - 1]["word"]) else 2 if re.search(r"[,;:]$", g[i - 1]["word"]) else 0
                lw = re.sub(r"[^a-z']", "", g[i - 1]["word"].lower()); rw = re.sub(r"[^a-z']", "", g[i]["word"].lower())
                glue = -4 if lw in FUNC else 0                      # never end a shot on "the", "a", "his", "in"...
                lead = 1 if rw in LEADS else 0                      # a new clause often starts here
                s = p + glue + lead + (g[i]["start"] - g[i - 1]["end"]) * 4 - abs(l - r) / 10
                if s > score: best, score = i, s
            if best is None: groups.append(g); continue
            stack[0:0] = [g[:best], g[best:]]
    groups.sort(key=lambda g: g[0]["start"])
    shots, prev = [], 0.0
    end_total = W[-1]["end"] + a.tail
    for i, g in enumerate(groups):
        nxt = groups[i + 1][0]["start"] if i + 1 < len(groups) else end_total
        end = round(nxt - 0.08, 3) if i + 1 < len(groups) else round(end_total, 3)  # cut a beat before the next phrase
        shots.append({"id": f"s{i + 1:03d}", "start": round(prev, 3), "end": end, "bg": "TODO",
                      "line": " ".join(w["word"] for w in g), "cam": {"move": MOVES[i % len(MOVES)], "amt": 1}, "actors": [], "fx": []})
        prev = end
    plan = {"fps": a.fps, "width": 1920, "height": 1080, "backgrounds": {}, "cast": {}, "music": [], "shots": shots}
    json.dump(plan, open(a.out, "w"), indent=1)
    lens = [s["end"] - s["start"] for s in shots]
    print(f"{len(shots)} shots over {end_total:.1f}s ({len(shots) / (end_total / 60):.1f}/min), shot {min(lens):.1f}-{max(lens):.1f}s -> {a.out}")

if __name__ == "__main__":
    main()
