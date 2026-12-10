#!/usr/bin/env python3
"""Check doc.json (and edl.json if given) against the documentary rules in references/doc_craft.md.
FAIL = must fix before recording/rendering; WARN = judgement call, say why in the plan if kept.

usage: doc_plan_check.py doc.json [edl.json] [--facts FACTS.md]
"""
import argparse, json, os, re, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import doclib as L

res = []


def out(level, msg): res.append((level, msg))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("doc"); ap.add_argument("edl", nargs="?"); ap.add_argument("--facts")
    a = ap.parse_args(); doc = L.load(a.doc)
    acts = doc["acts"]
    cold = [x for x in acts if not x.get("card")]
    main_acts = [x for x in acts if x.get("card")]
    # ---- structure
    if not doc.get("question"): out("FAIL", "no driving 'question' (rule 1)")
    if not (4 <= len(main_acts) <= 5): out("WARN", f"{len(main_acts)} acts with cards; rule 4 wants 4-5")
    if not acts or acts[0].get("card"): out("FAIL", "first act must be a card-less cold open (rule 3)")
    beats = [(act, b) for act in acts for b in act["beats"]]
    vo = [(act, b) for act, b in beats if b.get("text", "").strip()]
    words_total = sum(len(L.words(b["text"])) for _, b in vo)
    # ---- narration
    sl = []
    for act, b in vo:
        for s in L.sentences(b["text"]):
            n = len(L.words(s)); sl.append(n)
            if n > 25 and b.get("speaker", "narrator") == "narrator": out("FAIL", f"{b['id']}: sentence of {n} words (>25, rule 10): {s[:70]}")
    if sl:
        avg = statistics.mean(sl)
        out("OK" if 10 <= avg <= 17 else "WARN", f"narration sentences avg {avg:.1f} words (rule 10: 12-16)")
    quotes = [b for _, b in vo if b.get("speaker", "narrator") != "narrator"]
    if len(quotes) < 3: out("FAIL", f"{len(quotes)} primary-source quotes read by a second voice (rule 13: >= 3)")
    for q in quotes:
        if not q.get("cite"): out("FAIL", f"{q['id']}: quote without on-screen citation (rules 13, 37)")
    # sources
    nosrc = [b["id"] for _, b in vo if b.get("speaker", "narrator") == "narrator" and not b.get("src") and not b.get("nosrc")]
    if nosrc: out("FAIL", f"{len(nosrc)} narration beats without fact ids 'src' (rule 37): {', '.join(nosrc[:12])}")
    if a.facts and os.path.exists(a.facts):
        ftxt = open(a.facts).read()
        def found(i):
            i = str(i)
            if i.isdigit(): return re.search(rf"^\| {i} \|", ftxt, re.M) is not None   # numbered table rows
            return i in ftxt
        miss = sorted({str(s) for _, b in vo for s in b.get("src", []) if not found(s)})
        if miss: out("FAIL", f"fact ids not found in {os.path.basename(a.facts)}: {', '.join(miss[:15])}")
    banned = doc.get("must_not_say", [])
    for _, b in vo:
        for p in banned:
            if re.search(p, b["text"], re.I): out("FAIL", f"{b['id']}: matches must_not_say /{p}/")
    # ---- picture plan
    prev_move = None; reco_untagged = []
    for act, b in beats:
        for sh in b.get("shots") or []:
            k = sh.get("kind", "still")
            if k in ("still", "doc"):
                mv = sh.get("move", "push"); mv = json.dumps(mv) if isinstance(mv, dict) else mv
                if mv == prev_move and mv != "hold": out("WARN", f"{b['id']}: same move '{mv}' on consecutive stills (rule 16)")
                prev_move = mv
            else:
                prev_move = None
            if k in ("seq", "video") and sh.get("reconstruction", True) and not sh.get("tag"):
                reco_untagged.append(b["id"])
    if reco_untagged: out("WARN", f"CG shots without a RECONSTRUCTION tag (rule 35; tag first appearance per sequence): {', '.join(sorted(set(reco_untagged))[:12])}")
    # ---- timing (needs edl)
    if a.edl:
        E = json.load(open(a.edl)); dur = E["dur"]
        wpm = words_total / (dur / 60)
        out("OK" if 110 <= wpm <= 130 else "WARN", f"runtime {dur / 60:.1f} min, {words_total} words = {wpm:.0f} words per runtime minute (rule 7: 115-125)")
        vo_s = sum(v["dur"] for v in E["vo"]); cov = vo_s / dur
        out("OK" if 0.62 <= cov <= 0.82 else "WARN", f"VO covers {cov * 100:.0f}% of runtime (rule 8: 65-80%)")
        # gaps >= 3 s between VO
        vs = sorted(E["vo"], key=lambda v: v["t"]); gaps = [vs[i + 1]["t"] - (vs[i]["t"] + vs[i]["dur"]) for i in range(len(vs) - 1)]
        big = sum(1 for g in gaps if g >= 3.0); need = int(6 * dur / 600)
        out("OK" if big >= need else "WARN", f"{big} VO gaps >= 3 s (rule 8: >= {need} for this length)")
        if vs and vs[0]["t"] > 1.5: out("FAIL", f"first word at {vs[0]['t']:.2f} s (rule 3: by 1.5 s)")
        c_end = E["acts"][1]["t0"] if len(E["acts"]) > 1 else dur
        out("OK" if 20 <= c_end <= 45 else "WARN", f"cold open {c_end:.1f} s (rule 3: 20-40 s)")
        # shot lengths
        sd = [s["t1"] - s["t0"] for s in E["shots"] if s.get("kind") != "card"]
        med = statistics.median(sd)
        out("OK" if 5 <= med <= 10 else "WARN", f"median shot {med:.1f} s over {len(sd)} shots (rule 20: 6-9 s)")
        for s in E["shots"]:
            d = s["t1"] - s["t0"]; k = s.get("kind", "still")
            if k == "still" and d > 14: out("WARN", f"{s['beat']}: still held {d:.1f} s (rule 15: 6-12 s)")
            if k == "doc" and d > 22: out("WARN", f"{s['beat']}: document/quote held {d:.1f} s (rule 13: quotes 8-25 s)")
            if k in ("still", "doc") and d < 3: out("WARN", f"{s['beat']}: still only {d:.1f} s")
        for o in E["overlays"]:
            if o["kind"] in ("super", "cite") and o["t1"] - o["t0"] < 3.5: out("FAIL", f"{o['kind']} '{o['text'][:30]}' on screen {o['t1'] - o['t0']:.1f} s (< 3.5 s, rule 23)")
        # act lengths
        al = [(x["id"], x["t1"] - x["t0"]) for x in E["acts"]]
        out("OK", "acts: " + ", ".join(f"{i} {d / 60:.1f}m" for i, d in al))
        if E.get("estimated"): out("WARN", f"{len(E['estimated'])} beats timed by estimate (not recorded yet)")
    else:
        est = words_total / 160 * 60
        out("OK", f"{words_total} words; at 160 wpm VO alone = {est / 60:.1f} min; rule 7 runtime target = {words_total / 120:.1f} min")
    order = {"FAIL": 0, "WARN": 1, "OK": 2}
    for lv, m in sorted(res, key=lambda r: order[r[0]]): print(f"{lv:4s} {m}")
    nf = sum(1 for r in res if r[0] == "FAIL")
    print(f"\n{nf} FAIL, {sum(1 for r in res if r[0] == 'WARN')} WARN")
    sys.exit(1 if nf else 0)


if __name__ == "__main__":
    main()
