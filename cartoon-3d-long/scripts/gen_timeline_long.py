#!/usr/bin/env python3
"""Word-anchored beats, captions and chapter frames for a long video. Re-run after every new voice take.
usage: gen_timeline_long.py VOICEDIR beats.txt OUTDIR [--fps 30] [--tail 0.4]
beats.txt  one beat per line in speaking order:  key: phrase | alternative phrase   (# comments allowed)
           Whisper may write digits ("14,000"), so give a digit alternative for numbers.
writes OUTDIR/beats.json {key: frame, ..., total}, captions.json [{f, e, t, speaker}], chapters.json [{chapter, f}]
Captions for 16:9 are short phrases (up to 5 words or 2.2 s, broken at punctuation), in the script's own spelling where the
line's word count matches the ASR."""
import argparse, json, os, re, sys

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("voicedir"); ap.add_argument("beats"); ap.add_argument("outdir"); ap.add_argument("--fps", type=int, default=30); ap.add_argument("--tail", type=float, default=0.4)
    a = ap.parse_args(); F = a.fps
    W = json.load(open(os.path.join(a.voicedir, "words.json"))); L = json.load(open(os.path.join(a.voicedir, "lines.json")))
    tok = lambda s: re.sub(r"[^a-z0-9']", "", s.lower())
    toks = [tok(w["word"]) for w in W]
    out, cur = {}, 0
    for raw in open(a.beats, encoding="utf8"):
        s = raw.split("#")[0].strip()
        if not s: continue
        key, alts = s.split(":", 1); found = None
        for ph in [x.strip() for x in alts.split("|")]:
            p = [tok(x) for x in ph.split() if tok(x)]
            for i in range(cur, len(toks)):
                if toks[i:i + len(p)] == p: found = i; break
            if found is not None: break
        if found is None: sys.exit(f"beat not found: {key.strip()} {alts.strip()} after: {' '.join(toks[cur:cur + 12])}")
        out[key.strip()] = round(W[found]["start"] * F); cur = found
    total = round((W[-1]["end"] + a.tail) * F); out["total"] = total
    # captions in the script's spelling when counts match
    wd = []
    for it in L:
        g = [w for w in W if w["line"] == it["i"]]; sw = it["text"].split()
        src = [(sw[k], g[k]["start"], g[k]["speaker"]) for k in range(len(g))] if len(sw) == len(g) else [(w["word"], w["start"], w["speaker"]) for w in g]
        wd += [(t, round(s * F), sp) for t, s, sp in src]
    caps, buf = [], []
    for k, (t, f, sp) in enumerate(wd):
        buf.append((t, f, sp)); nxt = wd[k + 1] if k + 1 < len(wd) else None
        brk = re.search(r"[.,?!;:]$", t) or len(buf) >= 5 or nxt is None or nxt[2] != sp or (nxt[1] - buf[0][1]) > 2.2 * F
        if brk: caps.append({"f": buf[0][1], "t": " ".join(x[0] for x in buf), "speaker": sp}); buf = []
    for k, c in enumerate(caps): c["e"] = min(caps[k + 1]["f"] if k + 1 < len(caps) else total, c["f"] + int(3.0 * F))
    chapters = [{"chapter": c["chapter"], "f": round(c["start"] * F)} for c in json.load(open(os.path.join(a.voicedir, "chapters.json")))]
    os.makedirs(a.outdir, exist_ok=True)
    for name, obj in (("beats", out), ("captions", caps), ("chapters", chapters)): json.dump(obj, open(os.path.join(a.outdir, f"{name}.json"), "w"))
    print(f"total {total} frames = {total / F / 60:.2f} min, {len(out) - 1} beats, {len(caps)} captions, {len(chapters)} chapters")

if __name__ == "__main__":
    main()
