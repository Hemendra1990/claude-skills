#!/usr/bin/env python3
"""Turn a supplied screenplay (Markdown, Hindi or English) into the film's working script.txt.

usage: parse_screenplay.py SOURCE.md OUT_DIR [--roles roles.json]

Recognised in the source (the common "AI screenplay" layout):
  # SCENE 3 — title            a scene heading (also "# दृश्य 3")
  **Location:** ...            kept as the scene's place
  **Speaker (mood):**          a speaker tag; the next quoted line(s) are that speaker's dialogue
  **SFX:** "..."               a sound cue
  **Narrator ...:** / ### Final Narration   narration
  plain paragraphs             stage directions (become @ action lines)
  ### Camera Angles + numbered list, **Music:** ...   kept as notes for the shot plan, not spoken

Writes OUT_DIR/script.txt (edit this by hand afterwards; it is the single source for voice, timing and picture):
  # SCENE n: title | place
  ROLE (mood): spoken text          one take per line
  @ 3.0 id: what happens            an action with its screen time in seconds (0 = happens under the next line)
  ! 1.2 id: sound                   a sound cue that needs its own screen time (0 = plays under the action)
  > note                            camera / music notes copied from the source
and OUT_DIR/roles.json (source speaker name -> ROLE id; fill in ids you want, then re-run with --roles)."""
import argparse, json, os, re, sys

QUOTE = re.compile(r'^[\"“”](.+?)[\"“”]\s*$')
TAG = re.compile(r'^\*\*(.+?)[:：]\*\*\s*(.*)$')
NOTE_TAGS = ("music", "background music", "camera", "transition", "duration", "location", "text on screen", "genre", "setting", "language", "visual style")

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("src"); ap.add_argument("out"); ap.add_argument("--roles"); a = ap.parse_args()
    roles = json.load(open(a.roles, encoding="utf8")) if a.roles else {}
    os.makedirs(a.out, exist_ok=True)
    out, seen, scene, speaker, mood, sec, started = [], {}, 0, None, "", "", False
    nact = nsfx = 0
    def role(name):
        name = name.strip()
        if name not in seen: seen[name] = roles.get(name) or ("NARRATOR" if re.search(r"narrat|सूत्रधार|नैरेटर", name, re.I) else f"ROLE{len(seen) + 1}")
        return seen[name]
    for raw in open(a.src, encoding="utf8"):
        s = raw.strip()
        if not s or s == "---": continue
        m = re.match(r"^#\s*(?:SCENE|दृश्य)\s*(\d+)\s*[—\-:]*\s*(.*)$", s, re.I)
        if m: scene = int(m.group(1)); started = True; out.append(f"\n# SCENE {scene}: {m.group(2).strip()}"); speaker = None; sec = ""; continue
        if not started: continue
        if s.startswith("#"):
            sec = s.lstrip("# ").lower(); speaker = None
            if "narration" in sec: speaker, mood = "NARRATOR", ""
            elif "end screen" in sec or "end of script" in sec: out.append(f"> {s.lstrip('# ')}")
            continue
        m = TAG.match(s)
        if m:
            name, rest = m.group(1).strip(), m.group(2).strip()
            low = name.lower()
            if low.startswith("sfx"):
                nsfx += 1; out.append(f"! 0 sfx{scene}_{nsfx}: {rest.strip(chr(34) + '“”')}"); speaker = None; continue
            if any(low.startswith(t) for t in NOTE_TAGS):
                if low.startswith("location"): out[-1] = out[-1] + f" | {rest}" if out and out[-1].lstrip().startswith("# SCENE") else out[-1]
                elif low.startswith("text on screen"): speaker = "ENDCARD"
                else: out.append(f"> {name}: {rest}")
                if not low.startswith("text on screen"): speaker = None
                continue
            mm = re.match(r"^(.+?)\s*\((.+)\)\s*$", name); speaker, mood = (role(mm.group(1)), mm.group(2)) if mm else (role(name), "")
            if rest:
                q = QUOTE.match(rest); out.append(f"{speaker}{' (' + mood + ')' if mood else ''}: {q.group(1) if q else rest}")
            continue
        q = QUOTE.match(s)
        if q and speaker == "ENDCARD": out.append(f"> END CARD: {q.group(1)}"); speaker = None; continue
        if q and speaker: out.append(f"{speaker}{' (' + mood + ')' if mood else ''}: {q.group(1)}"); continue
        if "camera angles" in sec or re.match(r"^\d+\.\s", s): out.append(f"> cam: {s}"); continue
        if re.match(r"^\*\*.*\*\*$", s): continue
        nact += 1; out.append(f"@ 0 a{scene}_{nact}: {s}"); speaker = None if not q else speaker
    open(os.path.join(a.out, "script.txt"), "w", encoding="utf8").write("\n".join(out).strip() + "\n")
    json.dump(seen, open(os.path.join(a.out, "roles.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
    lines = [l for l in out if re.match(r"^[A-Z][A-Z0-9_]*( \(.*?\))?: ", l)]
    words = sum(len(l.split(": ", 1)[1].split()) for l in lines)
    print(f"{scene} scenes, {len(lines)} spoken lines, {words} words, {nact} actions, {nsfx} sound cues; speakers: {seen}")
    print(f"at 3.2 words/s that is {words / 3.2 / 60:.1f} min of speech before actions")

if __name__ == "__main__":
    main()
