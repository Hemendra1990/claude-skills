#!/usr/bin/env python3
"""outlier_swipe.py - rank shorts by how far each beat its OWN channel's median, not by raw views.

    uvx yt-dlp --js-runtimes node --flat-playlist -J --playlist-end 60 "https://www.youtube.com/@SomeChannel/shorts" > a.json
    python3 outlier_swipe.py a.json b.json c.json --min 2.0
    python3 outlier_swipe.py collected.json --json

Input: one or more files, each either yt-dlp's flat-playlist JSON (a dict with "entries"; the channel name is
taken from the top level, because flat entries do not carry it) or a list of
{"channel": ..., "title": ..., "views": ..., "url": ...}.

A 400K short on a channel whose median is 30K is the idea worth studying; a 400K short on a channel whose median
is 2M is a normal day. A channel needs at least 4 videos with a view count, or its median means nothing and the
channel is skipped and named. Use it in topic research (SKILL.md step 1) to see which stories over-performed in
our niche. Public listings only, never a signed-in session.

Adapted from yt-viral/swipe.py in Jake Schincariol's youtube-agent-skill (MIT, see LICENSE-youtube-agent-skill.txt
next to this file). Changes: reads yt-dlp output directly, several files per run, and no hook-formula column
(on 2026-11-17 it labelled every "Why" title the same way, so it said nothing about our niche).
"""
import json, os, re, statistics, sys


def load(path):
    d = json.load(open(path, encoding="utf-8"))
    if isinstance(d, dict) and "entries" in d:
        ch = d.get("channel") or d.get("uploader") or d.get("title") or os.path.basename(path)
        out = []
        for e in d["entries"] or []:
            if not e:
                continue
            out.append({"channel": e.get("channel") or ch, "title": e.get("title", ""),
                        "views": e.get("view_count"), "url": e.get("url") or e.get("webpage_url", "")})
        return out
    rows = d.get("videos", []) if isinstance(d, dict) else d
    return [{"channel": r.get("channel", "?"), "title": r.get("title", ""),
             "views": r.get("views", r.get("view_count")), "url": r.get("url", "")} for r in rows]


def main():
    a = sys.argv[1:]
    as_json = "--json" in a
    a = [x for x in a if x != "--json"]
    lo = 1.5
    if "--min" in a:
        i = a.index("--min")
        lo = float(a[i + 1])
        del a[i:i + 2]
    files = [x for x in a if not x.startswith("--")]
    if not files or not all(os.path.exists(f) for f in files):
        print(__doc__)
        sys.exit(1)
    rows = [r for f in files for r in load(f)]
    by = {}
    for r in rows:
        by.setdefault(r["channel"], []).append(r)
    out, thin = [], []
    for ch, vids in by.items():
        counted = [v for v in vids if isinstance(v["views"], (int, float))]
        if len(counted) < 4:
            thin.append((ch, len(counted)))
            continue
        med = statistics.median(float(v["views"]) for v in counted)
        for v in counted:
            m = float(v["views"]) / med if med else 0.0
            out.append({"channel": ch, "title": v["title"], "views": int(v["views"]), "median": int(med),
                        "multiple": round(m, 2), "url": v["url"]})
    out = [r for r in out if r["multiple"] >= lo]
    out.sort(key=lambda r: -r["multiple"])
    if as_json:
        print(json.dumps({"outliers": out, "skipped_thin_channels": thin}, indent=1))
        return
    print(f"\n  {len(rows)} videos across {len(by)} channel(s), outliers at {lo}x their channel median or better\n")
    for r in out[:30]:
        print(f"    {r['multiple']:5.2f}x  {r['views']:>11,} vs {r['median']:>10,} median   {r['channel'][:20]:<20} {r['title'][:60]}")
    if not out:
        print("    nothing cleared the threshold: collect more per channel or lower --min")
    if thin:
        print("\n  skipped (under 4 videos with a view count): " + ", ".join(f"{c} ({n})" for c, n in thin[:8]))
    print()


if __name__ == "__main__":
    main()
