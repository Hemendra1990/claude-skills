#!/usr/bin/env python3
"""retention_curve.py - read a YouTube Studio audience-retention export for a SHORT and name what was said at each drop.

    python3 retention_curve.py retention.csv --duration 55.7 --words stories/<slug>/voice_vs/words.json
    python3 retention_curve.py retention.csv --video final.mp4 --words .../words.json      # duration from ffprobe
    python3 retention_curve.py a.csv b.csv --duration 55 --json                           # several shorts, one table
    options: --open 3 (opening window s)  --offset S (voice start in the video)  --col N  --axis sec|pct

Get the file: YouTube Studio -> the short -> Analytics -> Engagement -> audience-retention chart -> download icon.
The tool takes the first numeric column as the position (percent of the video, or seconds) and the second as the
percentage still watching; use --col N to pick a different retention column (0-based among numeric columns) and read
the header it prints to check it picked the right one. Shorts curves can go above 100 % because of loops and rewatches.

What it reports:
  OPENING   points lost in the first --open seconds (default 3 s; our real loss is the swipe-away in 0-2 s,
            see SKILL.md "First 2 seconds"). No healthy/unhealthy verdict: compare against our other shorts.
  CLIFFS    the steepest single drops, with the narrator's words around each one from words.json (+-1.5 s)
  SLIDE     the average bleed per second after the opening
It does not see the "viewed vs swiped away" number; read that one in Studio separately.

Adapted from yt-retention/retention.py and yt-edit/deadair.py in Jake Schincariol's youtube-agent-skill (MIT, see
LICENSE-youtube-agent-skill.txt next to this file). Changes for our shorts: a 3 s opening window instead of 30 s,
words.json input, seconds everywhere, several files in one run, no long-form thresholds.
"""
import csv, json, os, re, subprocess, sys


def load_curve(path, col):
    header, rows = None, []
    with open(path, newline="", encoding="utf-8-sig", errors="replace") as fh:
        for r in csv.reader(fh):
            nums = []
            for c in r:
                c = c.strip().replace("%", "").replace(",", "")
                try:
                    nums.append(float(c))
                except ValueError:
                    pass
            if len(nums) >= 2 + col:
                rows.append((nums[0], nums[1 + col]))
            elif header is None and any(x.strip() for x in r):
                header = r
    return header, rows


def parse_ts(s):
    s = s.strip().replace(",", ".")
    p = s.split(":")
    return int(p[0]) * 3600 + int(p[1]) * 60 + float(p[2]) if len(p) == 3 else int(p[0]) * 60 + float(p[1])


def load_words(path):
    """Return [(start, end, text)]. Reads our words.json (list of {word,start,end}), whisper json, .srt or .vtt."""
    raw = open(path, encoding="utf-8", errors="replace").read()
    if path.endswith(".json"):
        d = json.loads(raw)
        if isinstance(d, list) and d and "word" in d[0]:
            return [(float(w["start"]), float(w["end"]), str(w["word"])) for w in d]
        segs = d.get("segments", []) if isinstance(d, dict) else d
        return [(float(s["start"]), float(s["end"]), (s.get("text") or "").strip()) for s in segs]
    cues, cur = [], None
    for line in raw.splitlines():
        m = re.match(r"\s*(\d[\d:.,]+)\s*-->\s*(\d[\d:.,]+)", line)
        if m:
            cur = [parse_ts(m.group(1)), parse_ts(m.group(2)), []]
            cues.append(cur)
        elif cur is not None and line.strip() and not line.strip().isdigit():
            cur[2].append(line.strip())
    return [(a, b, " ".join(t)) for a, b, t in cues if t]


def probe_duration(video):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video],
                         capture_output=True, text=True)
    return float(out.stdout.strip())


def detect_axis(header, max_x, duration, forced):
    """'sec' or 'pct'. A short's seconds axis also stays under 100, so 'max <= 100' alone is wrong for shorts."""
    if forced:
        return forced, "forced by --axis"
    name = (header[0] if header else "").lower()
    if re.search(r"sec|time|\(s\)", name):
        return "sec", f'header "{header[0].strip()}"'
    if re.search(r"%|percent|pct", name):
        return "pct", f'header "{header[0].strip()}"'
    if max_x > 100.5:
        return "sec", "positions run past 100"
    if duration and abs(max_x - duration) <= max(2.0, 0.1 * duration) and abs(max_x - 100) > 0.6:
        return "sec", f"positions end near the {duration:g} s duration"
    return "pct", "positions end at about 100 (assumed percent; pass --axis sec if wrong)"


def analyse(path, duration, open_s, words, offset, col, forced_axis=None):
    header, rows = load_curve(path, col)
    if len(rows) < 8:
        return {"file": path, "error": "could not read at least 8 data points"}
    rows.sort()
    axis, why = detect_axis(header, max(x for x, _ in rows), duration, forced_axis)
    pct_axis = axis == "pct"
    if pct_axis and not duration:
        return {"file": path, "error": "position axis read as percent: pass --duration SECONDS or --video FILE (or --axis sec if it is seconds)"}
    sec = (lambda x: x / 100.0 * duration) if pct_axis else (lambda x: x)
    pts = [(sec(x), y) for x, y in rows]
    start = pts[0][1]
    after_open = [y for t, y in pts if t <= open_s]
    at_open = after_open[-1] if after_open else start
    drops = []
    for (t0, y0), (t1, y1) in zip(pts, pts[1:]):
        span = (t1 - t0) or 1e-6
        drops.append(((y0 - y1) / span, t0, t1, y0 - y1))
    cliffs = []
    for rate, t0, t1, lost in sorted(drops, reverse=True)[:5]:
        if lost <= 0.8:
            continue
        said = ""
        if words:
            lo, hi = t0 + offset - 1.5, t1 + offset + 1.5
            said = " ".join(w for a, b, w in words if b >= lo and a <= hi)[:160]
        cliffs.append({"from_s": round(t0, 2), "to_s": round(t1, 2), "lost": round(lost, 2),
                       "per_s": round(rate, 2), "in_opening": t0 < open_s, "said": said})
    mid = [d for d in drops if d[1] >= open_s]
    slide = sum(d[0] for d in mid) / len(mid) if mid else 0.0
    return {"file": path, "header": header, "axis": axis, "axis_reason": why,
            "points": len(pts), "duration_s": round(pts[-1][0], 2),
            "start": start, "end": pts[-1][1], "peak": max(y for _, y in pts),
            "open_s": open_s, "opening_loss": round(start - at_open, 2),
            "cliffs": cliffs, "slide_per_s": round(slide, 3)}


def show(r):
    if "error" in r:
        print(f"\n  {r['file']}: {r['error']}")
        return
    print(f"\n  {r['file']}   {r['points']} points over {r['duration_s']:.1f} s   {r['start']:.1f}% -> {r['end']:.1f}%")
    if r["header"]:
        print(f"  header read: {', '.join(c.strip() for c in r['header'] if c.strip())[:110]}")
    print(f"  position axis: {'percent of video' if r['axis'] == 'pct' else 'seconds'} ({r['axis_reason']})")
    if r["peak"] > 100.5:
        print(f"  curve peaks at {r['peak']:.1f}% (loops and rewatches count, so above 100 is normal for shorts)")
    print(f"\n  OPENING  {r['opening_loss']:.1f} points lost in the first {r['open_s']:g} s")
    print("  CLIFFS   steepest single drops")
    for c in r["cliffs"]:
        tag = "  (opening)" if c["in_opening"] else ""
        said = f'   "{c["said"]}"' if c["said"] else ""
        print(f"    -{c['lost']:5.1f}  at {c['from_s']:5.1f}-{c['to_s']:5.1f} s{tag}{said}")
    if not r["cliffs"]:
        print("    none steeper than 0.8 points: the loss is all slide")
    print(f"  SLIDE    {r['slide_per_s']:.3f} points per second after the opening")


def main():
    a = sys.argv[1:]
    def opt(name, cast, default=None):
        if name in a:
            i = a.index(name)
            v = cast(a[i + 1])
            del a[i:i + 2]
            return v
        return default
    as_json = "--json" in a
    a = [x for x in a if x != "--json"]
    duration = opt("--duration", float)
    video = opt("--video", str)
    words_path = opt("--words", str)
    open_s = opt("--open", float, 3.0)
    offset = opt("--offset", float, 0.0)
    col = opt("--col", int, 0)
    axis = opt("--axis", str)
    if axis not in (None, "sec", "pct"):
        print("--axis takes sec or pct")
        sys.exit(1)
    files = [x for x in a if not x.startswith("--")]
    if not files or not all(os.path.exists(f) for f in files):
        print(__doc__)
        sys.exit(1)
    if video and not duration:
        duration = probe_duration(video)
    words = load_words(words_path) if words_path else None
    out = [analyse(f, duration, open_s, words, offset, col, axis) for f in files]
    if as_json:
        print(json.dumps(out, indent=1))
        return
    for r in out:
        show(r)
    good = [r for r in out if "error" not in r]
    if len(good) > 1:
        print("\n  file                                   opening loss   slide/s   end")
        for r in sorted(good, key=lambda r: r["opening_loss"]):
            print(f"  {os.path.basename(r['file'])[:38]:<38} {r['opening_loss']:8.1f}   {r['slide_per_s']:8.3f}  {r['end']:5.1f}%")
    print()


if __name__ == "__main__":
    main()
