#!/usr/bin/env python3
"""fit_seq_speed.py - make every CG sequence long enough for its voiced beat without re-rendering.

For each `seq` shot in edl.json: needed = in + duration * fps frames. If the render folder holds fewer frames, set
`"speed"` on the matching shot in doc.json to (available - in - 1) / (needed - in) (0.83-0.98 is invisible on slow moves);
if it holds enough, remove any old `speed`. Warns below 0.8 (re-render with longer handles instead).
usage: fit_seq_speed.py doc.json edl.json [--apply]      then re-run doc_timeline.py
"""
import json, os, sys


def frames(folder):
    if not os.path.isdir(folder):
        return 0
    return sum(1 for f in os.listdir(folder) if f.lower().endswith((".jpg", ".png")) and os.path.getsize(os.path.join(folder, f)) > 20000)


def main():
    docp, edlp = sys.argv[1], sys.argv[2]
    apply = "--apply" in sys.argv
    root = os.path.dirname(os.path.abspath(docp))
    d, e = json.load(open(docp)), json.load(open(edlp))
    fps = e.get("fps", 24)
    norm = lambda p: os.path.normpath(os.path.join(root, os.path.expanduser(p.rstrip("/"))))
    need = {}
    for s in e["shots"]:
        if s.get("kind") != "seq" or not isinstance(s.get("src"), str):
            continue
        src = norm(s["src"])
        n = int(round(s.get("in", 0) + (s["t1"] - s["t0"]) * fps))
        need[src] = max(need.get(src, 0), n)
    plan = {}
    for src, n in need.items():
        plan[src] = (n, frames(src))
    changed = 0

    def walk(x):
        nonlocal changed
        if isinstance(x, dict):
            if x.get("kind") == "seq" and isinstance(x.get("src"), str) and norm(x["src"]) in plan:
                n, have = plan[norm(x["src"])]
                inn = x.get("in", 0)
                if have >= n:
                    if "speed" in x:
                        x.pop("speed"); changed += 1
                elif have > inn + 1:
                    sp = round((have - inn - 1) / max(1, n - inn), 3)
                    if x.get("speed") != sp:
                        x["speed"] = sp; changed += 1
                    flag = "  <-- below 0.8: re-render longer" if sp < 0.8 else ""
                    print(f"{x['src'].rstrip('/').split('/')[-1]:34s} need {n:4d} have {have:4d} speed {sp}{flag}")
                else:
                    print(f"{x['src']}: NO FRAMES ({have})")
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(d)
    if apply:
        json.dump(d, open(docp, "w"), indent=1, ensure_ascii=False)
    print(f"{changed} shot entries {'updated' if apply else 'would change'}")


if __name__ == "__main__":
    main()
