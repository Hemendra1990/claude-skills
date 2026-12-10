#!/usr/bin/env python3
"""gate30.py - the 30-point review gate for a finished Short. PASS = score >= 25/30 AND no hard blocker.

usage:
  PY=~/.cache/retention-short-venv/bin/python
  $PY gate30.py FINAL_2K.mp4 --voice voice.txt --review qa/visual_gate_review.md \
      --inside qa/inside_*.json [--frames FRAMES_DIR] [--out qa/gate30.json]

Points (1 each):
  1-24  score_short.py house metrics (unchanged; 'voice pitch' usually MISSES on a male narrator)
  25    motion_check.py PASS (<= 45 % low seconds, mean >= 5)
  26    INTEGRITY  (HARD) 9:16, height >= 1920, 30 fps, 45-66 s, audio present, A/V drift <= 0.15 s,
                   no black stretch >= 0.25 s, full decode with 0 errors
  27    NARRATION  (HARD) ASR of the final file matches voice.txt (word similarity >= 0.90; < 0.80 = blocker)
  28    FLICKER    blink_scan on frames decoded from the FINAL file: no alternating runs
  29    GROUNDING  inside_check.py JSON report(s) present for every shot range, 0 issues (not run = 0 points)
  30    VISUAL     (HARD) review file header: VERDICT PASS, REVIEWER independent, BLOCKERS 0
                   (self-review PASS = 0 points but not a blocker; any BLOCKERS > 0 = blocker)
Exit 0 on PASS, 1 on FAIL. Writes the JSON verdict to --out.
"""
import argparse, glob, json, os, re, subprocess, sys, tempfile, difflib

PY = os.path.expanduser("~/.cache/retention-short-venv/bin/python")
RS = os.path.expanduser("~/.claude/skills/retention-story-short/scripts")
BLINK = os.path.expanduser("~/.claude/skills/zackd-3d-shorts/scripts/tools/blink_scan.py")
PASS_AT = 25


def run(cmd, timeout=3600):
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    return r.returncode, r.stdout + r.stderr


def probe(v):
    _, out = run(["ffprobe", "-v", "error", "-show_entries",
                  "stream=codec_type,width,height,r_frame_rate,duration:format=duration", "-of", "json", v])
    return json.loads(out[out.index("{"):])


def integrity(v):
    p = probe(v)
    vs = [s for s in p["streams"] if s["codec_type"] == "video"]
    au = [s for s in p["streams"] if s["codec_type"] == "audio"]
    notes, ok = [], True
    if not vs:
        return False, ["no video stream"]
    w, h = int(vs[0]["width"]), int(vs[0]["height"])
    n, d = vs[0]["r_frame_rate"].split("/")
    fps = float(n) / float(d)
    dur = float(p["format"]["duration"])
    checks = [(w * 16 == h * 9, f"aspect {w}x{h} not 9:16"), (h >= 1920, f"height {h} < 1920"),
              (abs(fps - 30) < 0.01, f"fps {fps:.3f} != 30"), (45 <= dur <= 66, f"duration {dur:.2f} s outside 45-66"),
              (bool(au), "no audio stream")]
    if au and vs[0].get("duration") and au[0].get("duration"):
        drift = abs(float(vs[0]["duration"]) - float(au[0]["duration"]))
        checks.append((drift <= 0.15, f"A/V drift {drift:.3f} s"))
    _, bl = run(["ffmpeg", "-hide_banner", "-i", v, "-vf", "blackdetect=d=0.25:pix_th=0.06", "-an", "-f", "null", "-"])
    blacks = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", bl)
    checks.append((not blacks, "black stretches at " + ", ".join(f"{a}-{b}s" for a, b in blacks)))
    _, er = run(["ffmpeg", "-v", "error", "-i", v, "-f", "null", "-"])
    checks.append((not er.strip(), "decode errors: " + er.strip()[:200]))
    for good, msg in checks:
        if not good:
            ok = False
            notes.append(msg)
    notes.insert(0, f"{w}x{h} {fps:.2f}fps {dur:.2f}s")
    return ok, notes


def words(t):
    return re.findall(r"[a-z0-9']+", t.lower().replace(",", ""))


def narration(v, voice_txt):
    from faster_whisper import WhisperModel
    m = WhisperModel("base", device="cpu", compute_type="int8")
    import numpy as np  # decode with ffmpeg: the venv's PyAV is newer than faster_whisper expects
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", v, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, timeout=600).stdout
    segs, _ = m.transcribe(np.frombuffer(pcm, np.float32), language="en", vad_filter=False)
    heard = " ".join(s.text for s in segs)
    ref = open(voice_txt).read()
    ref = re.sub(r"\[[^\]]*\]|<[^>]*>", " ", ref)  # drop pace/tag markup
    sim = difflib.SequenceMatcher(None, words(ref), words(heard)).ratio()
    return sim, heard


def flicker(v, frames_dir):
    tmp = None
    if not frames_dir:
        tmp = tempfile.mkdtemp(prefix="gate30_")
        run(["ffmpeg", "-v", "error", "-i", v, "-vf", "scale=360:-2", "-q:v", "4", os.path.join(tmp, "%05d.jpg")])
        frames_dir = tmp
    _, out = run([PY, BLINK, frames_dir])
    ok = out.count("runs: none") >= 2
    return ok, out.strip().splitlines()[-2:], tmp


def grounding(paths):
    files = sorted({f for p in paths for f in glob.glob(p)})
    if not files:
        return False, ["no inside_check report given (not run = 0 points)"]
    bad = []
    for f in files:
        try:
            n = len(json.load(open(f)).get("issues", []))
        except Exception as e:
            n = f"unreadable ({e})"
        if n:
            bad.append(f"{os.path.basename(f)}: {n} issues")
    return not bad, bad or [f"{len(files)} report(s), 0 issues"]


def visual(path):
    if not path or not os.path.exists(path):
        return 0, True, ["review file missing"]
    head = open(path).read(2000)
    g = lambda k: (re.search(rf"^{k}:\s*(\S+)", head, re.M | re.I) or [None, ""])[1].lower()
    verdict, who, blockers = g("VERDICT"), g("REVIEWER"), g("BLOCKERS")
    try:
        nb = int(blockers)
    except ValueError:
        return 0, True, [f"header unreadable: VERDICT={verdict!r} REVIEWER={who!r} BLOCKERS={blockers!r}"]
    blocker = nb > 0 or verdict != "pass"
    pt = int(verdict == "pass" and who == "independent" and nb == 0)
    return pt, blocker, [f"verdict {verdict}, reviewer {who}, blockers {nb}"]


def safe(fn, *args, fallback):
    try:
        return fn(*args)
    except Exception as e:  # a broken tool scores 0; it never stops the gate
        return fallback(f"{type(e).__name__}: {e}"[:200])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--voice", required=True)
    ap.add_argument("--review")
    ap.add_argument("--inside", nargs="*", default=[])
    ap.add_argument("--frames")
    ap.add_argument("--out")
    a = ap.parse_args()
    R, hard = [], []

    _, out = run([PY, os.path.join(RS, "score_short.py"), a.video])
    m = re.search(r"score (\d+)/(\d+)", out)
    house = int(m.group(1)) if m else 0
    misses = re.findall(r"MISS\s+(.+?)\s{2,}", out)
    R.append(("1-24 house score_short", house, 24, f"{house}/24 misses: {', '.join(misses) or 'none'}"))

    _, out = run([PY, os.path.join(RS, "motion_check.py"), a.video])
    line = out.strip().splitlines()[-2] if out.strip() else "no output"
    R.append(("25 motion_check", int(line.startswith("PASS")), 1, line))

    ok, notes = safe(integrity, a.video, fallback=lambda e: (False, ["crashed " + e]))
    R.append(("26 integrity (HARD)", int(ok), 1, "; ".join(notes)))
    ok or hard.append("26 integrity")

    sim, heard = safe(narration, a.video, a.voice, fallback=lambda e: (0.0, "crashed " + e))
    R.append(("27 narration (HARD)", int(sim >= 0.90), 1, f"word similarity {sim:.3f} (>= 0.90)"))
    sim >= 0.80 or hard.append("27 narration")

    ok, notes, tmp = safe(flicker, a.video, a.frames, fallback=lambda e: (False, ["crashed " + e], None))
    R.append(("28 flicker", int(ok), 1, " | ".join(notes)))

    ok, notes = grounding(a.inside)
    R.append(("29 grounding", int(ok), 1, "; ".join(notes)))

    pt, blk, notes = visual(a.review)
    R.append(("30 visual (HARD)", pt, 1, "; ".join(notes)))
    blk and hard.append("30 visual")

    total = sum(r[1] for r in R)
    passed = total >= PASS_AT and not hard
    print(f"\n{os.path.basename(a.video)}  GATE30 {total}/30  -> {'PASS' if passed else 'FAIL'}"
          f"  (needs >= {PASS_AT} and no hard blocker)")
    for name, got, mx, note in R:
        print(f"  {got:>2}/{mx:<2} {name:26} {note}")
    if hard:
        print("  HARD BLOCKERS: " + ", ".join(hard))
    if a.out:
        json.dump({"video": a.video, "total": total, "pass": passed, "hard_blockers": hard,
                   "items": [dict(zip(("item", "got", "max", "note"), r)) for r in R], "asr": heard},
                  open(a.out, "w"), indent=1)
    if tmp:
        print(f"  (decoded frames left in {tmp}; delete only with the user's OK)")
    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
