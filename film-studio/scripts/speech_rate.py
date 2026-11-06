#!/usr/bin/env python3
"""Check how fast the voice track speaks, from a film's voice manifest.

    python3 speech_rate.py path/to/audio/voice/manifest.json [--min 3.1] [--line-min 2.6]

Counts lines of five words or more, so one-word shouts and held beats do not skew the result.
Exits 1 when the film or any speaker is under --min, so a stage can stop on it.
Film 8 measured 2.59 words/s on this check and the producer called it slow.
"""
import argparse
import json
import sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("manifest")
    ap.add_argument("--min", type=float, default=3.1, help="words per second for the film and for each speaker")
    ap.add_argument("--line-min", type=float, default=2.6, help="lines under this are listed as retakes")
    a = ap.parse_args()
    lines = json.load(open(a.manifest, encoding="utf-8"))["lines"]
    rows = []
    for lid, v in lines.items():
        n = len(v["text"].split())
        if n >= 5 and v["duration_s"] > 0:
            rows.append((lid, v["speaker"], n, v["duration_s"]))
    if not rows:
        sys.exit("no lines of five words or more")
    rate = lambda r: sum(x[2] for x in r) / sum(x[3] for x in r)
    fail = False
    film = rate(rows)
    print(f"film        {film:.2f} words/s, {film * 60:.0f} wpm, {len(rows)} lines   target {a.min}+")
    fail |= film < a.min
    speakers = sorted({r[1] for r in rows})
    for s in speakers:
        sub = [r for r in rows if r[1] == s]
        print(f"{s:<11} {rate(sub):.2f}  ({len(sub)} lines)")
        fail |= rate(sub) < a.min
    slow = sorted((r for r in rows if r[2] / r[3] < a.line_min), key=lambda r: r[2] / r[3])
    if slow:
        print(f"slowest of {len(slow)} lines under {a.line_min}:")
        for lid, spk, n, d in slow[:12]:
            print(f"  {lid} {spk} {n / d:.2f}")
    print("VERDICT:", "SLOW" if fail else "OK")
    sys.exit(1 if fail else 0)


if __name__ == "__main__":
    main()
