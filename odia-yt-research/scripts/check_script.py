#!/usr/bin/env python3
"""Fail a script file if a title is over 60 characters or 6 words in a row come from a source.

Usage: check_script.py <research folder> [script files...]   (default: script*.txt in the folder)
Works for Odia. Spacing is ignored, because Odia auto captions often split one word into two.
Exit code 0 = passed, 1 = failed, 2 = could not check.
"""
import re
import sys
import unicodedata
from pathlib import Path

import regex

from outliers import load

RUN = 6
MAX_TITLE = 60
WORD = regex.compile(r"[\p{L}\p{M}\p{N}]+")
LETTER = regex.compile(r"\X")  # one letter as the eye sees it
TITLE = re.compile(r"^[\s>#*\-]*TITLE(?:\s*\d+)?\s*\**\s*[:：]\s*(.+)$", re.I)


def words(text):
    text = unicodedata.normalize("NFC", text).replace("‌", "").replace("‍", "")
    return WORD.findall(text.casefold())


def load_sources(folder):
    """Transcripts as one unbroken string each, plus the ids that had no transcript."""
    texts, missing = {}, []
    for path in sorted((folder / "raw" / "transcripts").glob("*.json")):
        data = load(path)
        if data.get("status") != "ok":
            missing.append(path.stem)
            continue
        spoken = re.sub(r"\[[^\]]*\]", " ", " ".join(s["text"] for s in data["snippets"]))
        texts[path.stem] = "".join(words(spoken))
    return {k: v for k, v in texts.items() if v}, missing


def copied_runs(script_text, sources):
    """[(line number, copied words, source id)] for every stretch of RUN or more words."""
    tokens = [(w, n) for n, line in enumerate(script_text.splitlines(), 1) for w in words(line)]
    hits = []  # [first word, last word, source]
    for i in range(len(tokens) - RUN + 1):
        probe = "".join(w for w, _ in tokens[i:i + RUN])
        source = next((name for name, text in sources.items() if probe in text), None)
        if not source:
            continue
        if hits and hits[-1][2] == source and i <= hits[-1][1] + 1:
            hits[-1][1] = i + RUN - 1
        else:
            hits.append([i, i + RUN - 1, source])
    return [(tokens[a][1], " ".join(w for w, _ in tokens[a:b + 1]), s) for a, b, s in hits]


def titles(script_text):
    found = (TITLE.match(line) for line in script_text.splitlines())
    return [m.group(1).strip().strip("*\"'“”").strip() for m in found if m]


def check(script_text, sources, source_titles=()):
    """Return (problems, title report)."""
    problems, report = [], []
    known = {"".join(words(t)) for t in source_titles}
    found = titles(script_text)
    if not found:
        problems.append("No title lines found. Write each as 'TITLE: ...' on its own line.")
    for t in found:
        report.append(f"title {len(t)} characters ({len(LETTER.findall(t))} visible letters): {t}")
        if len(t) > MAX_TITLE:
            problems.append(f"Title is {len(t)} characters, over {MAX_TITLE}: {t}")
        if "".join(words(t)) in known:
            problems.append(f"Title is copied from a source video: {t}")
    for line, text, source in copied_runs(script_text, sources):
        problems.append(f"Line {line} copies {RUN}+ words from video {source}: {text}")
    return problems, report


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    folder = Path(argv[0])
    files = [Path(f) for f in argv[1:]] or sorted(folder.glob("script*.txt"))
    sources, missing = load_sources(folder)
    if not files or not sources:
        print(f"CANNOT CHECK: {len(files)} script files, {len(sources)} source transcripts in {folder}.")
        return 2
    source_titles = [v.get("title", "") for v in load(folder / "raw" / "videos.json", [])]
    failed = 0
    for path in files:
        problems, report = check(path.read_text(encoding="utf-8"), sources, source_titles)
        failed += bool(problems)
        print(f"{'FAIL' if problems else 'PASS'}  {path.name}  (compared with {len(sources)} transcripts)")
        for line in report + [f"PROBLEM: {p}" for p in problems]:
            print(f"      {line}")
    if missing:
        print(f"Not checked (no transcript): {', '.join(missing)}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
