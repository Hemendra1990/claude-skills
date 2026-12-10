#!/usr/bin/env python3
"""Pick the video lists and score outliers. No network, no key.

Outlier score = a video's views / the middle value (median) of the views of the
channel's last 10 OTHER videos. Reads <folder>/raw, writes search.txt and outliers.txt.
"""
import argparse
import datetime as dt
import json
import re
import statistics
from pathlib import Path

SHORT_MAX = 180  # seconds. YouTube has no "is a Short" field, so length is a GUESS.
BASELINE = 10
BLOCKS = {"odia": (0x0B00, 0x0B7F), "hindi": (0x0900, 0x097F), "bengali": (0x0980, 0x09FF)}
CODES = {"or": "odia", "hi": "hindi", "bn": "bengali"}
NAMES = {"odia": r"\b(odia|oriya)\b", "hindi": r"\bhindi\b", "bengali": r"\b(bangla|bengali)\b"}


def save(path, source, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    doc = {"date": dt.date.today().isoformat(), "source": source, "data": data}
    path.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")


def load(path, default=None):
    return json.loads(path.read_text(encoding="utf-8"))["data"] if path.exists() else default


def count_scripts(text):
    counts = dict.fromkeys([*BLOCKS, "latin"], 0)
    for ch in text:
        if ch in "।॥":  # the danda sits in the Hindi block; Odia and Bengali use it too
            continue
        if ch.isascii() and ch.isalpha():
            counts["latin"] += 1
        for name, (lo, hi) in BLOCKS.items():
            if lo <= ord(ch) <= hi:
                counts[name] += 1
    return counts


def script_of(text):
    counts = count_scripts(text)
    best = max(counts, key=counts.get)
    return best if counts[best] else "none"


def language_of(v):
    title = v.get("title") or ""
    in_title = count_scripts(title)
    for name in BLOCKS:
        if in_title[name] >= 3:
            return name
    code = (v.get("audio_lang") or "").split("-")[0].lower()
    if code in CODES:
        return CODES[code]
    for name, pattern in NAMES.items():
        if re.search(pattern, title, re.I):
            return name
    in_desc = count_scripts((v.get("description") or "")[:600])
    best = max(BLOCKS, key=in_desc.get)
    if in_desc[best] >= 10:
        return best
    return "english" if code == "en" else "unclear"


def kind(v):
    seconds = v.get("seconds")
    if v.get("short") or (seconds and seconds <= SHORT_MAX):
        return "short"
    return "long" if seconds or v.get("short") is False else "unknown"


def read_ids(path):
    if not path.exists():
        return set()
    return {line.split()[0] for line in path.read_text(encoding="utf-8").splitlines() if line.strip()}


def select(videos, lang="odia", fmt="both", drop=(), also=(), skip_channel=None, keep=40, keep_other=15):
    """Remove duplicates, split by language, keep 40 in the main list."""
    seen, places, unique = set(), {}, []
    for v in videos:
        if v["id"] in seen or v["id"] in drop or v.get("live"):
            continue
        if skip_channel and v.get("channel_id") == skip_channel:
            continue
        if fmt != "both" and kind(v) != {"shorts": "short", "long": "long"}[fmt]:
            continue
        seen.add(v["id"])
        key = (" ".join((v.get("title") or "").casefold().split()), v.get("seconds") or v.get("channel_id"))
        if key in places:  # same title and length again: a re-upload, keep the bigger one
            if (v.get("views") or 0) > (unique[places[key]].get("views") or 0):
                unique[places[key]] = v
            continue
        places[key] = len(unique)
        unique.append(v)
    lists = {lang: []}
    for v in unique:
        label = lang if v["id"] in also else language_of(v)
        if lang == "english" and label == "unclear":
            label = "english"
        group = lists.setdefault(label, [])
        if v.get("from") == "feed" or len(group) < (keep if label == lang else keep_other):
            group.append(v)
    return lists


def lists_for(folder, lang, fmt):
    raw = folder / "raw"
    return select(load(raw / "videos.json", []), lang, fmt,
                  drop=read_ids(folder / "drop.txt"), also=read_ids(folder / "also.txt"),
                  skip_channel=load(raw / "own.json", {}).get("channel_id"))


def baseline(video, recent):
    others = [r for r in recent
              if r["id"] != video["id"] and r.get("views") is not None and not r.get("live")]
    others.sort(key=lambda r: r.get("published") or "", reverse=True)
    others = others[:BASELINE]
    return (statistics.median(r["views"] for r in others) if others else None), others


def age_days(published, fetched):
    try:
        age = (dt.date.fromisoformat(fetched) - dt.date.fromisoformat(published[:10])).days
    except (TypeError, ValueError):
        return None
    return None if age < -1 or published[:4] < "2005" else max(age, 0)


def score_video(v, channel, my_subs=None, min_score=3.0, min_views=500):
    views, subs = v.get("views"), channel.get("subs")
    median, others = baseline(v, channel.get("recent", []))
    age = age_days(v.get("published"), v.get("fetched"))
    score = views / median if views is not None and median else None
    why_not, notes = [], []
    if score is None:
        why_not.append("no score: views of this video or of the channel's other videos are not available")
    elif score < min_score:
        why_not.append(f"below {min_score:g}x")
    if views is not None and views < min_views:
        why_not.append(f"under {min_views:,} views, too small to trust")
    if len(others) < BASELINE:
        why_not.append(f"weak comparison: only {len(others)} other videos on the channel (need {BASELINE})")
    if age is None:
        why_not.append("wrong or missing publish date")
    elif age < 2:
        notes.append("published under 2 days ago, numbers are still moving")
    if kind(v) != "unknown" and others and sum(kind(o) == kind(v) for o in others) * 2 < len(others):
        why_not.append("compared mostly with videos of the other length (Short against long)")
    near = None if my_subs is None or subs is None else subs <= max(10 * my_subs, 10_000)
    per_day = None if age is None or views is None else views / max(age, 1)
    return {**v, "score": score, "median": median, "compared": len(others), "per_day": per_day,
            "subs": subs, "near": near, "real": not why_not, "why_not": why_not, "notes": notes}


def rank(rows):
    """Real outliers first (channels near your size ahead), then everything by score."""
    return sorted(rows, key=lambda r: (not r["real"], not (r["real"] and r["near"]), -(r["score"] or 0)))


def num(x):
    return "not available" if x is None else f"{x:,.0f}"


def clock(seconds):
    if seconds is None:
        return "not available"
    m, s = divmod(int(seconds), 60)
    h, m = divmod(m, 60)
    return f"{h}:{m:02}:{s:02}" if h else f"{m}:{s:02}"


def header(videos):
    feeds = {"feed": "YouTube public channel feed (RSS)", "api": "YouTube Data API v3"}
    sources = sorted({feeds.get(v.get("from"), "unknown") for v in videos}) or ["none (no videos came back)"]
    days = sorted({v["fetched"] for v in videos if v.get("fetched")})
    read = f", numbers read on {' to '.join(dict.fromkeys([days[0], days[-1]]))}" if days else ""
    return f"Date: {dt.date.today().isoformat()}\nData source: {' + '.join(sources)}{read}\n"


def write_search(folder, lists, lang):
    videos = [v for group in lists.values() for v in group]
    out = [header(videos), "Candidate videos. Add off-topic video ids to drop.txt (one per line, reason after it)."]
    for name, group in lists.items():
        out.append(f"\n=== {name.upper()}{'  (your main list)' if name == lang else '  (separate list)'}: {len(group)} videos ===")
        for i, v in enumerate(group, 1):
            out.append(f"{i}. {v.get('title')}\n   channel: {v.get('channel')} | views: {num(v.get('views'))} | "
                       f"likes: {num(v.get('likes'))} | comments: {num(v.get('comments'))} | "
                       f"published: {(v.get('published') or 'not available')[:10]} | length: {clock(v.get('seconds'))}\n"
                       f"   https://www.youtube.com/watch?v={v['id']}")
    if not videos:
        out.append("\nNo videos found. Draw no conclusions. Try wider search words or a nearby language.")
    (folder / "search.txt").write_text("\n".join(out) + "\n", encoding="utf-8")


def run(folder, lang="odia", fmt="both", my_subs=None, min_score=3.0, min_views=500):
    folder = Path(folder)
    raw = folder / "raw"
    folder.mkdir(parents=True, exist_ok=True)
    lists = lists_for(folder, lang, fmt)
    write_search(folder, lists, lang)
    channels = load(raw / "channels.json", {})
    if my_subs is None:
        my_subs = load(raw / "own.json", {}).get("subs")
    videos = [v for group in lists.values() for v in group]
    scored = {name: rank([score_video(v, channels.get(v.get("channel_id"), {}), my_subs, min_score, min_views)
                          for v in group]) for name, group in lists.items()}
    real = sum(r["real"] for r in scored[lang])
    out = [header(videos),
           f"Language: {lang}   Format: {fmt}",
           f"Score = views / the middle value (median) of the channel's last {BASELINE} other videos.",
           f"REAL = at least {min_score:g}x, at least {min_views:,} views, {BASELINE} videos to compare with, "
           "good date, and compared with videos of similar length.",
           f"Your subscribers: {num(my_subs)}. 'Near your size' = up to 10 times yours, or up to 10,000; their real outliers come first.",
           f"\nREAL OUTLIERS IN THE {lang.upper()} LIST: {real}"]
    if not videos:
        out.append("No videos found. Draw no conclusions. Try wider search words or a nearby language.")
    elif real < 6:
        out.append("FEWER THAN 6 REAL OUTLIERS. This is too little to call anything a pattern.")
    if videos and not channels:
        out.append("No channel numbers yet: run the 'channels' step first, then this again.")
    for name, rows in scored.items():
        shown = rows[:10]
        if not shown:
            continue
        out.append(f"\n=== {name.upper()} TOP {len(shown)}{'' if name == lang else '  (separate list, never mixed in)'} ===")
        for i, r in enumerate(shown, 1):
            ratio = "no score" if r["score"] is None else f"{r['score']:.1f}x"
            size = "" if r["near"] is None else (", near your size" if r["near"] else ", much bigger than you")
            out.append(f"{i}. {ratio}  {'REAL' if r['real'] else 'NOT COUNTED'}  |  {r.get('title')}\n"
                       f"   https://www.youtube.com/watch?v={r['id']}\n"
                       f"   views: {num(r.get('views'))} ({num(r['per_day'])} per day) | usual for this channel: "
                       f"{num(r['median'])} (from {r['compared']} videos)\n"
                       f"   channel: {r.get('channel')} (subscribers: {num(r['subs'])}{size}) | "
                       f"published: {(r.get('published') or 'not available')[:10]} | length: {clock(r.get('seconds'))}")
            for line in r["why_not"] + r["notes"]:
                out.append(f"   - {line}")
    (folder / "outliers.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
    return scored, real


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder")
    p.add_argument("--lang", default="odia")
    p.add_argument("--format", default="both", choices=["both", "shorts", "long"])
    p.add_argument("--my-subs", type=int)
    p.add_argument("--min-score", type=float, default=3.0)
    p.add_argument("--min-views", type=int, default=500)
    a = p.parse_args()
    _, real = run(a.folder, a.lang, a.format, a.my_subs, a.min_score, a.min_views)
    print(f"Wrote search.txt and outliers.txt in {a.folder}. Real {a.lang} outliers: {real}"
          + ("  (fewer than 6: say so to the owner)" if real < 6 else ""))


if __name__ == "__main__":
    main()
