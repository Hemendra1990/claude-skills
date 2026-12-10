#!/usr/bin/env python3
"""lint_story.py <project>: check docs/story.json before any voice or staging. Exit 1 on errors."""
import collections, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import KINDS, project, spoken_text, voice_of, has_word

P, story, cfg, args = project(sys.argv)
errors, warns = [], []
film_js = open(os.path.join(P, "web", "src", "film.js")).read()
sets = set(re.findall(r"\b(\w+)\s*(?::\s*\w+\.\w+)?\s*,", re.search(r"export const SETS = \{(.*?)\n\};", film_js, re.S).group(1) + ","))
looks = set(re.findall(r"^\s{2}(\w+): L\(", open(os.path.join(P, "web", "src", "cast", "looks.js")).read(), re.M))
music = json.load(open(os.path.join(P, "docs", "sound.json")))

if story.get("lang") not in ("or", "hi", "en"):
    errors.append('story "lang" must be or, hi or en')
for who, c in story.get("cast", {}).items():
    if not voice_of(story, cfg, who):
        errors.append(f"cast {who}: no voice (name one from the library voices.json, or give {{voice, pitch, stability}})")
    if not who.startswith("narrator") and c.get("look") not in looks and who != "reader":
        errors.append(f"cast {who}: look {c.get('look')!r} is not in web/src/cast/looks.js")

ids = collections.Counter(s["id"] for s in story["scenes"])
errors += [f"duplicate scene id {i}" for i, n in ids.items() if n > 1]
talk_time = total_time = run = longest_run = 0.0
dialogue = 0
for s in story["scenes"]:
    sid, kind = s["id"], s.get("kind")
    if not re.fullmatch(r"[A-Za-z0-9]+", sid):
        errors.append(f"{sid}: scene ids are letters and digits only (shot ids are <scene>_<n>)")
    if kind not in KINDS:
        errors.append(f"{sid}: kind must be one of {sorted(KINDS)}")
        continue
    if not s.get("shots"):
        errors.append(f"{sid}: no shots")
    for n, sh in enumerate(s.get("shots", []), 1):
        tag = f"{sid}_{n}"
        if sh.get("set") not in sets:
            errors.append(f"{tag}: unknown set {sh.get('set')!r} (known: {', '.join(sorted(sets))})")
        if not sh.get("see"):
            errors.append(f'{tag}: "see" is empty: say what the viewer sees, matching the line')
        if not sh.get("action"):
            errors.append(f'{tag}: "action" is empty: someone or something must act (a still picture is a slideshow)')
        if str(sh.get("set", "")).startswith("map") and not re.search(r"army|column|march|boat|ship|rider|horse|elephant|cart|palanquin|messenger|walk|sail|mov|travel", sh.get("action", ""), re.I):
            errors.append(f"{tag}: map shot without a travelling object; name what moves across it")
        for h in sh.get("hits", []):
            if h["s"] not in music["sfx"]:
                errors.append(f"{tag}: unknown sfx {h['s']}")
    wrong = []   # wrong types would crash the checks below or print "[object Object]" on screen
    if "super" in s and not isinstance(s["super"], str):
        wrong.append('"super" is one string, e.g. "Puri, Odisha, 1467"')
    if "cite" in s and not (isinstance(s["cite"], dict) and isinstance(s["cite"].get("text"), str)):
        wrong.append('"cite" is {"text": ..., "source": ...}')
    wrong += [f'"{f}" must be a string' for f in ("text", "say", "title", "card", "chapter", "mood") if f in s and not isinstance(s[f], str)]
    wrong += [f'"{f}" is seconds, a number' for f in ("dur", "hold") if f in s and not isinstance(s[f], (int, float))]
    if "refs" in s and not (isinstance(s["refs"], list) and 1 <= len(s["refs"]) <= 5 and all(isinstance(x, str) and len(x) <= 190 for x in s["refs"])):
        wrong.append('"refs" is 1-5 strings of at most 190 characters (one references page)')
    if s.get("refs") and s.get("dur", 4.2) < 3 + 2 * len(s["refs"]):
        wrong.append(f'a references page with {len(s["refs"])} entries needs "dur" of at least {3 + 2 * len(s["refs"])} s to be read')
    if not all(isinstance(e, str) for e in s.get("sfx", [])):
        wrong.append('"sfx" is a list like ["war_drum@0.5"]')
    if kind in ("narration", "dialogue") and "text" not in s:
        wrong.append('"text" is missing')
    if wrong:
        errors += [f"{sid}: {w}" for w in wrong]
        continue
    for key, field in (("music", "music"), ("amb", "amb")):
        v = s.get(field)
        name = v.get("cue") if isinstance(v, dict) else v
        if name and name not in ("stop", "none") and name.split(":")[0] not in music[key]:
            errors.append(f"{sid}: unknown {field} {name}")
    for e in s.get("sfx", []):
        if e.split("@")[0] not in music["sfx"]:
            errors.append(f"{sid}: unknown sfx {e}")
    if kind in ("narration", "dialogue"):
        who = s.get("who", "narrator")
        if who not in story["cast"]:
            errors.append(f"{sid}: speaker {who!r} is not in cast")
        for w in story.get("watch", []):
            for bad in w["reject"]:
                for label, text in (("caption", s["text"]), ("spoken text", spoken_text(story, s))):
                    if has_word(text, bad):
                        errors.append(f"{sid}: {label} has {bad}; spell it {w['say']}")
        words = len(s["text"].split())
        secs = words * 0.42 + 0.6
        total_time += secs
        if kind == "dialogue":
            dialogue += 1
            talk_time += secs
            run = 0
            if words > 16:
                warns.append(f"{sid}: dialogue line is {words} words; people speak shorter")
        else:
            run += secs
            longest_run = max(longest_run, run)
            for sent in re.split(r"[।.?!]", s["text"]):
                if len(sent.split()) > 28:
                    warns.append(f"{sid}: narration sentence is {len(sent.split())} words")
            if re.search(r"[0-9୦-୯०-९]{3,}", spoken_text(story, s)):
                warns.append(f'{sid}: a number goes to the voice as digits; add it to "pronounce" in words')
    elif kind == "song":
        if not os.path.exists(s.get("audio", "")):
            errors.append(f"{sid}: song \"audio\" file not found")
        lyr = s.get("lines", [])
        if not lyr or not all(isinstance(x.get("text"), str) and x.get("t1", 0) > x.get("t", 0) >= 0 for x in lyr):
            errors.append(f'{sid}: song "lines" is a list of {{"t", "t1", "text"}} in seconds from the start of the song')
        ats = [sh.get("at") for sh in s.get("shots", [])]
        if None in ats or ats != sorted(ats) or (ats and ats[0] != 0):
            errors.append(f'{sid}: every song shot needs "at" (seconds into the song), rising from 0')
        total_time += s.get("dur", 90)
    else:
        total_time += s.get("dur", 6.0)

if total_time and talk_time / total_time < 0.15:
    warns.append(f"characters speak only {100 * talk_time / total_time:.0f} % of the time; aim for 20 % or more")
if longest_run > 50:
    warns.append(f"{longest_run:.0f} s of narration with no character speaking; add a line (target under 45 s)")
for w in warns:
    print("warn ", w)
for e in errors:
    print("ERROR", e)
print(f"{len(story['scenes'])} scenes, {dialogue} dialogue lines, about {total_time / 60:.1f} min; {len(errors)} errors, {len(warns)} warnings")
sys.exit(1 if errors else 0)
