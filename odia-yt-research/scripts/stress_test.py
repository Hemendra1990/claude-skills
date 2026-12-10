#!/usr/bin/env python3
"""The stress tests from the master prompt, on made-up data. No network, no key.

Usage: stress_test.py [research folder]   (with a folder, also writes stress_test.txt there)
"""
import datetime as dt
import sys
import tempfile
from pathlib import Path

import check_script
import outliers
import yt_fetch

TODAY = "2026-06-30"


def video(vid, views, day, title=None, channel="C1", seconds=600):
    return {"id": vid, "views": views, "published": f"2026-{day}T00:00:00Z", "fetched": TODAY, "from": "api",
            "title": title or f"odia story {vid}", "channel_id": channel, "seconds": seconds}


def maths():
    # newest 10 others have views 100..1000, so the middle value is (500 + 600) / 2 = 550.
    # Two older giants must be ignored, and so must the video itself.
    star = video("star", 5500, "06-20")
    recent = [star] + [video(f"v{i}", i * 100, f"05-{10 + i}") for i in range(1, 11)]
    recent += [video("old1", 999999, "01-01"), video("old2", 999999, "01-02")]
    r = outliers.score_video(star, {"recent": recent, "subs": 900}, my_subs=100)
    ok = r["median"] == 550 and r["score"] == 10 and r["per_day"] == 550 and r["real"] and r["near"]
    return ok, f"usual views {r['median']:g}, score {r['score']:g}x, {r['per_day']:g} per day", "none needed"


def empty_niche():
    with tempfile.TemporaryDirectory() as folder:
        _, real = outliers.run(folder)
        text = (Path(folder) / "outliers.txt").read_text(encoding="utf-8")
    ok = real == 0 and "No videos found" in text and text.startswith("Date:")
    return ok, "report says no videos found, nothing ranked", "try wider words or a nearby language"


def small_channel():
    star = video("star", 9000, "06-20")
    r = outliers.score_video(star, {"recent": [star] + [video(f"v{i}", 100, "06-01") for i in range(4)]})
    ok = r["compared"] == 4 and not r["real"] and any("weak comparison" in w for w in r["why_not"])
    return ok, f"{r['score']:g}x shown but NOT COUNTED (only 4 videos to compare)", "treat as a hint, not proof"


def missing_transcript():
    class NoCaptions:
        def list(self, vid):
            raise RuntimeError("captions are off")

    got = yt_fetch.get_transcript("abc", client=NoCaptions())
    ok = got["status"] == "not available" and "snippets" not in got
    return ok, "marked 'not available', no words made up", "skip its hook; use another video"


def duplicate_video():
    a = video("aaa", 100, "06-01", "Same Story")
    lists = outliers.select([a, dict(a), video("bbb", 900, "06-02", "same  story")])
    kept = [v["id"] for group in lists.values() for v in group]
    return kept == ["bbb"], f"3 entries became {len(kept)} (the one with most views)", "count each video once"


def wrong_date():
    bad = {**video("bad", 9000, "06-20"), "published": "2031-01-01T00:00:00Z"}
    r = outliers.score_video(bad, {"recent": [video(f"v{i}", 100, "06-01") for i in range(10)]})
    ok = r["per_day"] is None and not r["real"] and "wrong or missing publish date" in r["why_not"]
    return ok, "no views-per-day, NOT COUNTED", "check the date on YouTube before using it"


def copied_line():
    # The "caption" splits two words the way Odia auto captions do; the script writes them joined.
    caption = "ଏହି ଝରଣା ତଳେ ଜଣେ ଯୁବକ ପାଣିରେ ଭଗବାନ କୁ ଖୋଜୁଛି। ଲୋକେ କୁହନ୍ତି ଏହା ସତ"
    sources = {"src": "".join(check_script.words(caption))}
    copied = "TITLE: ପାଣି ତଳର ମନ୍ଦିର\nଶୁଣନ୍ତୁ।\nଜଣେ ଯୁବକ ପାଣିରେ ଭଗବାନକୁ ଖୋଜୁଛି ଲୋକେ କୁହନ୍ତି\n"
    clean = "TITLE: ପାଣି ତଳର ମନ୍ଦିର\nଆଜି ଆମେ ଏକ ନୂଆ କାହାଣୀ ଶୁଣିବା, ଯାହା କେହି କହିନାହାନ୍ତି।\n"
    long_title = "TITLE: " + "a" * 61 + "\n"
    bad, _ = check_script.check(copied, sources)
    good, _ = check_script.check(clean, sources)
    longer, _ = check_script.check(long_title, sources)
    ok = len(bad) == 1 and bad[0].startswith("Line 3 copies") and not good and "over 60" in longer[0]
    return ok, "copied Odia line caught, clean script passed, 61-character title failed", "rewrite the line in your own words"


TESTS = [("Outlier maths", maths), ("Empty niche", empty_niche), ("Channel with under 10 videos", small_channel),
         ("Missing transcript", missing_transcript), ("Duplicate video", duplicate_video),
         ("Wrong date", wrong_date), ("Script copies a source line", copied_line)]


def main(argv):
    lines = [f"Date: {dt.date.today().isoformat()}", "Data source: made-up test data (not from YouTube)", "",
             "test | what happened | fix | result"]
    failed = 0
    for name, test in TESTS:
        try:
            ok, happened, fix = test()
        except Exception as e:
            ok, happened, fix = False, f"crashed: {type(e).__name__} {e}", "repair the script"
        failed += not ok
        lines.append(f"{name} | {happened} | {fix} | {'PASS' if ok else 'FAIL'}")
    text = "\n".join(lines) + "\n"
    print(text, end="")
    if argv:
        Path(argv[0]).mkdir(parents=True, exist_ok=True)
        (Path(argv[0]) / "stress_test.txt").write_text(text, encoding="utf-8")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
