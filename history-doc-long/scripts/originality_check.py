"""originality_check.py - the anti-slop / YPP "inauthentic content" gate for long videos (Gate 7).

Checks a new video against the channel log of everything we published before:
  1. narration slop phrases (stock AI/YouTube cliches)                    FAIL if > 2 hits
  2. narration reuse: 8-word shingles shared with any earlier script      FAIL if > 4 %
  3. visual reuse: perceptual hashes (17x16 dHash, 1 frame / 4 s) near-equal  FAIL if > 3 % of sampled frames
     to frames of earlier videos
  4. title template: same opening pattern as 3+ of the last 5 titles      WARN
  5. style signature (narrator, grade, music source, look) identical to   WARN
     the previous upload
  6. YOUTUBE.md has sources, credits and an AI disclosure                 FAIL if missing

Usage:
  python originality_check.py check --title "..." --script doc.json --video out/FILM.mp4 --kit YOUTUBE.md \
         --style narrator=Grant,grade=cg,music=pd+elevenlabs,look=blender-realistic
  python originality_check.py add   --title "..." --script doc.json --video out/FILM.mp4 --style ... --url https://youtu.be/...
Log: ~/.claude/skills/history-doc-long/references/channel_log.json (hashes in channel_log_hashes/*.npy)
Python: ~/.cache/retention-short-venv/bin/python (numpy, PIL, ffmpeg on PATH)
"""
import argparse, json, os, re, subprocess, sys, tempfile, time
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(os.path.dirname(HERE), "references")
LOG = os.path.join(REF, "channel_log.json")
HDIR = os.path.join(REF, "channel_log_hashes")

SLOP = ["delve", "tapestry", "in a world where", "little did they know", "buckle up", "let's dive in", "dive into",
        "fast forward to", "but here's the twist", "here's the kicker", "stay tuned", "it's important to note",
        "a testament to", "nestled", "rich history", "intricate dance", "unravel", "embark on a journey",
        "the rest is history", "game-changer", "game changer", "you won't believe", "shocking truth",
        "secrets that will", "mind-blowing", "smash that like", "without further ado", "in today's video",
        "since the dawn of time", "throughout history, humans", "stands as a", "a beacon of", "ever-evolving",
        "realm of", "navigate the complexities", "plays a crucial role", "in conclusion", "let that sink in"]


def narration(path):
    if not path:
        return ""
    if path.endswith(".json"):
        d = json.load(open(path))
        out = []
        def walk(x):
            if isinstance(x, dict):
                for k, v in x.items():
                    if k in ("text", "narration", "vo") and isinstance(v, str):
                        out.append(v)
                    else:
                        walk(v)
            elif isinstance(x, list):
                for v in x:
                    walk(v)
        walk(d)
        return " ".join(out)
    return open(path).read()


def shingles(text, n=8):
    w = re.findall(r"[a-z0-9']+", text.lower())
    return set(" ".join(w[i:i + n]) for i in range(max(0, len(w) - n + 1)))


HS = 16          # 17x16 dHash = 256 bits (9x8 = 64 bits flagged act cards vs sea/parchment as duplicates, 2026-11-25)
NEAR = 20        # Hamming distance <= 20 of 256 bits counts as near-identical


def dhash_video(video, every=4.0):
    tmp = tempfile.mkdtemp()
    subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf", f"fps=1/{every},scale={HS + 1}:{HS}:flags=area,format=gray",
                    os.path.join(tmp, "%05d.png")], check=True)
    hs = []
    for f in sorted(os.listdir(tmp)):
        a = np.asarray(Image.open(os.path.join(tmp, f)), dtype=np.int16)
        if a.std() < 10:  # black / flat / low-detail frames (fades, cards, fog, blank paper) match everything; skip them
            os.remove(os.path.join(tmp, f)); continue
        bits = (a[:, 1:] > a[:, :-1]).flatten()
        hs.append(np.packbits(bits))
        os.remove(os.path.join(tmp, f))
    os.rmdir(tmp)
    return np.array(hs, dtype=np.uint8)


def ham(a, b):
    return np.unpackbits(np.bitwise_xor(a[:, None, :], b[None, :, :]), axis=2).sum(axis=2)


def opening(title):
    w = re.findall(r"[A-Za-z']+", title)
    return " ".join(w[:2]).lower()


def load_log():
    return json.load(open(LOG)) if os.path.exists(LOG) else {"videos": []}


def check(a):
    log = load_log()
    res = []
    text = narration(a.script)
    low = text.lower()
    hits = [p for p in SLOP if p in low]
    res.append(("FAIL" if len(hits) > 2 else ("WARN" if hits else "PASS"), "slop phrases", f"{len(hits)} {hits}"))
    sh = shingles(text)
    worst = (0.0, "")
    for v in log["videos"]:
        if v.get("script_text") and os.path.exists(v["script_text"]):
            o = len(sh & shingles(open(v["script_text"]).read())) / max(1, len(sh))
            worst = max(worst, (o, v["title"]))
    res.append(("FAIL" if worst[0] > 0.04 else "PASS", "narration reuse", f"{worst[0]*100:.1f}% vs {worst[1]!r}"))
    if a.video:
        hv = dhash_video(a.video)
        worstv = (0.0, "")
        for v in log["videos"]:
            hp = os.path.join(HDIR, v["id"] + ".npy")
            if os.path.exists(hp) and len(hv) and np.load(hp).shape[1] == hv.shape[1]:
                d = ham(hv, np.load(hp)).min(axis=1)
                worstv = max(worstv, ((d <= NEAR).mean(), v["title"]))
        res.append(("FAIL" if worstv[0] > 0.03 else "PASS", "visual reuse", f"{worstv[0]*100:.1f}% frames near-duplicate vs {worstv[1]!r} ({len(hv)} sampled)"))
    if a.title:
        last = [opening(v["title"]) for v in log["videos"][-5:]]
        n = last.count(opening(a.title))
        res.append(("WARN" if n >= 3 else "PASS", "title template", f"opening '{opening(a.title)}' used in {n} of last {len(last)}"))
    if a.style and log["videos"]:
        prev = log["videos"][-1].get("style", {})
        cur = dict(kv.split("=", 1) for kv in a.style.split(","))
        same = [k for k in cur if prev.get(k) == cur[k]]
        res.append(("WARN" if len(same) == len(cur) else "PASS", "style signature", f"same as last upload: {same}"))
    if a.kit:
        k = open(a.kit).read().lower() if os.path.exists(a.kit) else ""
        miss = [w for w in ("sources", "credit", "ai") if w not in k]
        res.append(("FAIL" if miss else "PASS", "kit disclosure", f"missing: {miss}" if miss else "sources, credits, AI disclosure present"))
    for r in res:
        print(f"{r[0]:4s}  {r[1]:18s} {r[2]}")
    bad = [r for r in res if r[0] == "FAIL"]
    print("RESULT", "FAIL" if bad else "PASS")
    return 1 if bad else 0


def add(a):
    log = load_log()
    os.makedirs(HDIR, exist_ok=True)
    vid = re.sub(r"[^a-z0-9]+", "-", a.title.lower()).strip("-")[:60]
    keep = os.path.join(HDIR, vid + ".txt")
    open(keep, "w").write(narration(a.script))
    if a.video:
        np.save(os.path.join(HDIR, vid + ".npy"), dhash_video(a.video))
    style = dict(kv.split("=", 1) for kv in a.style.split(",")) if a.style else {}
    log["videos"] = [v for v in log["videos"] if v["id"] != vid] + [
        {"id": vid, "title": a.title, "url": a.url, "date": time.strftime("%Y-%m-%d"), "script_text": keep, "style": style}]
    json.dump(log, open(LOG, "w"), indent=1)
    print("added", vid)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("cmd", choices=["check", "add"])
    for f in ("title", "script", "video", "kit", "style", "url"):
        p.add_argument("--" + f)
    a = p.parse_args()
    sys.exit(check(a) if a.cmd == "check" else add(a))
