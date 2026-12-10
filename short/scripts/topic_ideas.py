#!/usr/bin/env python3
"""Print fresh short-topic candidates for the `short` skill.

Sources: the Katoon 4000-question sheet (top picks not yet published or used),
the latest state-vs-state research file, and the shorts already made.
Usage: topic_ideas.py [per_category=3]
"""
import datetime, glob, os, random, re, sys

ROOT = os.environ.get("KEVIT_ROOT", "/Volumes/Learning/KevitChannel2DAnimation")
SHEET = os.path.join(ROOT, "Katoon_4000_Why_Questions.xlsx")
USED = os.path.join(ROOT, "Videos", "Shorts", "topics_used.txt")
CATEGORY_SHEETS = ["1 India Places and History", "2 Everyday India",
                   "3 Animals and Nature", "4 Science and Everyday"]


def used_topics():
    if not os.path.exists(USED):
        return set()
    with open(USED) as fh:
        return {l.split("\t", 1)[-1].strip().lower() for l in fh if l.strip()}


def sheet_ideas(per_cat):
    try:
        import openpyxl
    except ImportError:
        print("(openpyxl missing: pip install openpyxl)")
        return
    if not os.path.exists(SHEET):
        print(f"(sheet not found: {SHEET})")
        return
    used = used_topics()
    rng = random.Random(datetime.date.today().isoformat())
    wb = openpyxl.load_workbook(SHEET, read_only=True)
    for name in CATEGORY_SHEETS:
        if name not in wb.sheetnames:
            continue
        rows = [r for r in wb[name].iter_rows(min_row=2, values_only=True)
                if r and r[2] and r[3] == "Yes" and not r[4]
                and str(r[2]).strip().lower() not in used]
        print(f"\n## {name} ({len(rows)} unused top picks)")
        for r in rng.sample(rows, min(per_cat, len(rows))):
            print(f"- [{r[1]}] {r[2]}")


def state_fights():
    files = sorted(glob.glob(os.path.join(ROOT, "Videos", "Shorts", "*", "STATE_FIGHT_RESEARCH.md")))
    if not files:
        return
    print(f"\n## State-vs-state candidates ({os.path.relpath(files[-1], ROOT)})")
    slugs = made_slugs()
    with open(files[-1]) as fh:
        lines = fh.readlines()
    for line in lines:
        m = re.match(r"###\s+\d+\.\s+(.*)", line)
        if m:
            title = m.group(1).strip()
            key = re.split(r"[\s:]", title.lower(), maxsplit=1)[0]
            done = any(key and key in s for s in slugs)
            print(f"- {title}{'  (MADE, skip)' if done else ''}")


def made_slugs():
    return sorted({os.path.basename(p) for p in glob.glob(os.path.join(ROOT, "Videos", "Shorts", "*", "*"))
                   if os.path.isdir(p)})


def made():
    print("\n## Already made (do not repeat)\n" + ", ".join(made_slugs()))


if __name__ == "__main__":
    per_cat = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    sheet_ideas(per_cat)
    state_fights()
    made()
