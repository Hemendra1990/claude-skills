#!/usr/bin/env python3
"""zelva_lint.py - check a script against the true-hero-story formula measured from five reference shorts.

Script format, one spoken line per row, speaker before the first colon:
    N: He walks into the fire while everyone else runs out.
    DRIVER: It won't move!
`N` (or NARRATOR) is the narrator; any other tag is a character speaking on screen. Blank lines and # comments are ignored.

    python3 zelva_lint.py script.txt [--seconds 90] [--json]

Bands come from five videos, so treat a MISS as a question to answer, not a law. Exit code 1 if any hard check fails.
"""
import sys, re, json

NUM = r"\b(\d[\d,.]*|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty|thirty|forty|fifty|hundred|hundreds|thousand|thousands|million|millions|billion)\b"
TIME = r"\b(years? (earlier|later|before|after)|months? (earlier|later)|weeks? (earlier|later)|days? (earlier|later)|hours? (earlier|later)|minutes? later|today|now|for (years|weeks|days|months)|it'?s (1[0-9]{3}|20[0-9]{2})|in (1[0-9]{3}|20[0-9]{2})|that night|the next (day|morning)|decades? later)\b"
PAST = r"\b(was|were|had|did|went|came|saw|took|made|said|got|gave|found|ran|walked|looked|knew|thought|told|became|left|felt|kept|began|stood|heard|brought|wrote|lost|paid|met|sat|won|died|lived|saved|killed)\b"


def parse(path):
    rows = []
    for raw in open(path, encoding="utf8"):
        s = raw.strip()
        if not s or s.startswith("#") or ":" not in s:
            continue
        who, text = s.split(":", 1)
        who = who.strip().upper(); text = text.strip()
        if text:
            rows.append(("N" if who in ("N", "NARRATOR", "NARR") else who, text))
    return rows


def sentences(t):
    return [x for x in re.split(r"(?<=[.?!])\s+", t.strip()) if x.strip()]


def wc(t):
    return len(re.findall(r"[A-Za-z0-9'’\-]+", t))


def lint(rows, seconds=None):
    R = []
    def add(name, ok, got, want, hard=False, why=""):
        R.append({"check": name, "ok": bool(ok), "got": got, "want": want, "hard": hard, "why": why})
    narr = [t for w, t in rows if w == "N"]; talk = [(w, t) for w, t in rows if w != "N"]
    total = sum(wc(t) for _, t in rows); nwords = sum(wc(t) for t in narr); twords = sum(wc(t) for _, t in talk)
    sents = [s for t in narr for s in sentences(t)]
    first = sentences(rows[0][1])[0] if rows else ""
    first2 = " ".join(sentences(" ".join(t for _, t in rows[:3]))[:2])
    # length
    if seconds:
        wps = total / seconds
        add("pace words/s (all speech / runtime)", 2.45 <= wps <= 2.95, round(wps, 2), "2.45-2.95", True,
            "references 2.59-2.83; slower leaves dead air, faster cannot be acted on screen")
    else:
        add("length", 150 <= total <= 300, total, "150-300 words (225-291 in the references = 85-105 s)", False, "pass --seconds to check pace")
    # hook
    add("line 1 is the narrator", rows and rows[0][0] == "N", rows[0][0] if rows else None, "N", True, "voice starts at 0.0 s in 5 of 5")
    add("first sentence length", 8 <= wc(first) <= 14, wc(first), "8-14 words", True, "references 10-13; it must finish inside 4 s")
    add("first sentence shows a person doing something", bool(re.match(r"^(he|she|they|a|an|the|six|two|three|four|five|seven|eight|nine|ten|\d+)\b", first.lower())), first[:60], "starts with He/She/They/The/A or a number of people", False,
        "5 of 5 open on the hero or the threat mid-action, never on a place, a date or a question")
    add("first sentence is present tense", not re.search(PAST, first.lower()), first[:60], "no past-tense verb", True, "5 of 5; the story is happening now")
    add("a number in the first two sentences", bool(re.search(NUM, first2.lower())), first2[:80], "age, head count or deadline", True,
        "5 of 5: 15 kids, 400 people, six men, 10 days, six years old; the number is the stakes")
    add("no question in the hook", "?" not in first2, first2[:60], "statement", False, "0 of 5 open on a question")
    # body
    if sents:
        m = sum(wc(s) for s in sents) / len(sents)
        add("mean narrator sentence", 6.0 <= m <= 10.5, round(m, 1), "6-10.5 words", True, "references 7.0-10.4; one sentence = one picture")
        long = [s for s in sents if wc(s) > 20]
        add("no narrator sentence over 20 words", not long, len(long), 0, False, "; ".join(x[:40] for x in long[:2]))
        past = sum(bool(re.search(PAST, s.lower())) for s in sents[:-2]) / max(1, len(sents) - 2)
        add("narration stays in present tense", past <= 0.20, round(past, 2), "<= 0.20 of sentences with a past-tense verb (last two excluded)", False,
            "the name reveal and epilogue may switch to past")
    add("characters speak", 2 <= len(talk) <= 9, len(talk), "2-9 spoken lines", True, "references 2-7; the narrator never quotes, the character says it on screen")
    if talk:
        share = twords / max(1, total)
        add("spoken share of words", 0.03 <= share <= 0.20, round(share, 2), "0.03-0.20", False, "references ~0.04-0.15; more turns it into a dialogue film")
        mx = max(wc(t) for _, t in talk)
        add("longest spoken line", mx <= 14, mx, "<= 14 words", True, "longest in the references is 13; lines are shouted or whispered, not explained")
        pos = 0; firstpos = None
        for w, t in rows:
            if w != "N" and firstpos is None:
                firstpos = pos / max(1, total)
            pos += wc(t)
        add("first spoken line arrives early", firstpos is not None and firstpos <= 0.35, round(firstpos or 0, 2), "<= 0.35 of the script", False, "4 of 5 by 0.26")
    alltext = " ".join(t for _, t in rows).lower()
    add("a time jump", bool(re.search(TIME, alltext)), bool(re.search(TIME, alltext)), "'years earlier', 'months earlier', 'a year later', 'today'", False,
        "5 of 5; the jump is where the second act or the legacy begins")
    # names
    caps = []
    pos = 0
    for w, t in rows:
        if w == "N":
            for mt in re.finditer(r"(?<![.?!]\s)(?<!^)\b([A-Z][a-z]+(?:\s[A-Z][a-z]+)+)\b", t):
                caps.append((pos / max(1, total), mt.group(1)))
        pos += wc(t)
    early = [c for p, c in caps if p < 0.30]
    add("hero is not named early", not early, early[:3], "no full name before 0.30", False, "the hero is 'he' or a role; 2 of 5 give the name as the last-line reveal, 2 never name him")
    # ending
    last = sentences(rows[-1][1])[-1] if rows else ""
    add("last line is the narrator", rows and rows[-1][0] == "N", rows[-1][0] if rows else None, "N", True, "5 of 5")
    add("last sentence length", 4 <= wc(last) <= 18, wc(last), "4-18 words", False, "a name, a number or a one-line meaning; nothing after it")
    add("no call to action", not re.search(r"\b(subscribe|follow|like and|comment below|link in)\b", alltext), None, "none", True, "0 of 5")
    return {"words": total, "narrator_words": nwords, "spoken_words": twords, "spoken_lines": len(talk), "sentences": len(sents), "checks": R}


def main():
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"):
        print(__doc__); return 0
    seconds = float(a[a.index("--seconds") + 1]) if "--seconds" in a else None
    r = lint(parse(a[0]), seconds)
    if "--json" in a:
        print(json.dumps(r, indent=1)); return 0
    print(f"words {r['words']} (narrator {r['narrator_words']}, spoken {r['spoken_words']} in {r['spoken_lines']} lines), narrator sentences {r['sentences']}")
    bad = 0
    for c in r["checks"]:
        tag = "ok  " if c["ok"] else ("FAIL" if c["hard"] else "warn")
        bad += (not c["ok"]) and c["hard"]
        print(f"  {tag} {c['check']}: {c['got']}  (want {c['want']})" + ("" if c["ok"] or not c["why"] else f"\n       why: {c['why']}"))
    print("RESULT", "PASS" if not bad else f"{bad} hard check(s) failed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
