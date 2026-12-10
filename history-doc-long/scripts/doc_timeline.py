#!/usr/bin/env python3
"""doc.json + recorded beat durations -> edl.json (absolute times for VO, shots, overlays, acts, chapters, sound cues).

usage: doc_timeline.py doc.json VOICE_DIR [-o edl.json] [--wpm 160]
VOICE_DIR holds beats.json ({beat_id: {"wav": path, "dur": s}}) from doc_voice.py. Beats with no recording yet are
estimated from --wpm (so the timeline and an animatic can be built before any credits are spent).

Rules applied (references/doc_craft.md):
- each act with "card" gets an auto act card (hold 4.0 s) and dips to/from black at its edges
- beat length = lead + VO + gap, or "hold" for VO-free beats
- a beat with "shots": [] keeps the previous shot running (long holds over several beats)
- shot "w" weights split the beat; "dur" fixes seconds; transitions overlap the boundary symmetrically
"""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import doclib as L

CARD_HOLD = 4.0
ACT_DIP = 1.2
DEF_DISSOLVE = 0.75


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("doc"); ap.add_argument("voice_dir", nargs="?")
    ap.add_argument("-o", default=None); ap.add_argument("--wpm", type=float, default=160.0)
    a = ap.parse_args()
    doc = L.load(a.doc)
    beats_rec = {}
    if a.voice_dir and os.path.exists(os.path.join(a.voice_dir, "beats.json")):
        beats_rec = json.load(open(os.path.join(a.voice_dir, "beats.json")))
    fps = doc["fps"]
    t = 0.0
    E = {"fps": fps, "w": doc["w"], "h": doc["h"], "title": doc.get("title"), "vo": [], "shots": [], "overlays": [],
         "acts": [], "beats": [], "chapters": [], "music": [], "estimated": []}
    cur = None  # current shot dict (open-ended)

    def close_shot(t_end):
        nonlocal cur
        if cur is not None:
            cur["t1"] = round(t_end, 4)
            E["shots"].append(cur); cur = None

    def open_shot(sh, t0, beat_id, act_first):
        nonlocal cur
        s = dict(sh); s["t0"] = round(t0, 4); s["beat"] = beat_id
        s.setdefault("tin", {"kind": "dip", "d": ACT_DIP} if act_first else {"kind": "dissolve" if s.get("kind", "still") in ("still", "doc", "map") else "cut", "d": DEF_DISSOLVE})
        if isinstance(s["tin"], str): s["tin"] = {"kind": s["tin"], "d": ACT_DIP if s["tin"] == "dip" else (DEF_DISSOLVE if s["tin"] == "dissolve" else 0)}
        if s["tin"]["kind"] == "cut": s["tin"]["d"] = 0.0
        for k in ("src",):
            if k in s and isinstance(s[k], str): s[k] = L.rpath(doc, s[k])
        if "layers" in s:
            s["layers"] = [dict(l, src=L.rpath(doc, l["src"])) for l in s["layers"]]
        cur = s

    for ai, act in enumerate(doc["acts"]):
        a0 = t
        beats = list(act["beats"])
        if act.get("card"):
            beats.insert(0, {"id": f"{act['id']}_card", "hold": act.get("card_hold", CARD_HOLD),
                             "shots": [{"kind": "card", "style": "act", "text": act.get("title", ""), "sub": act["card"]}],
                             "amb": act.get("card_amb"), "sfx": act.get("card_sfx", [])})
        first = True
        for b in beats:
            bid = b["id"]
            text = b.get("text", "").strip()
            dfl = doc.get("defaults", {})
            lead = b.get("lead", dfl.get("lead", 0.35) if text else 0.0)
            gap = b.get("gap", dfl.get("gap", 0.45) if text else 0.0)
            if text:
                rec = beats_rec.get(bid)
                if rec: vo = rec["dur"]; wav = rec["wav"]
                else:
                    vo = len(L.words(text)) / a.wpm * 60.0 + 0.25 * max(0, len(L.sentences(text)) - 1); wav = None
                    E["estimated"].append(bid)
                dur = lead + vo + gap
                E["vo"].append({"beat": bid, "speaker": b.get("speaker", "narrator"), "wav": wav, "t": round(t + lead, 4),
                                "dur": round(vo, 4), "text": text, "est": wav is None})
            else:
                dur = float(b.get("hold", 3.0)); vo = 0.0
            b0, b1 = t, t + dur
            E["beats"].append({"id": bid, "act": act["id"], "t0": round(b0, 4), "t1": round(b1, 4),
                               "vo_t0": round(b0 + lead, 4) if text else None, "vo_t1": round(b0 + lead + vo, 4) if text else None,
                               "speaker": b.get("speaker", "narrator") if text else None, "text": text,
                               "amb": b.get("amb"), "sfx": b.get("sfx", []), "music": b.get("music"), "src_ids": b.get("src", [])})
            shots = b.get("shots")
            if shots:  # split beat among its shots
                fixed = sum(s.get("dur", 0) for s in shots)
                wsum = sum(s.get("w", 1.0) for s in shots if "dur" not in s) or 1.0
                rest = max(0.0, dur - fixed); tt = b0
                for si, sh in enumerate(shots):
                    d = sh["dur"] if "dur" in sh else rest * sh.get("w", 1.0) / wsum
                    close_shot(tt)
                    open_shot(sh, tt, bid, first and si == 0)
                    tt += d
            elif cur is None:
                raise SystemExit(f"beat {bid}: no shot to continue")
            # overlays
            if b.get("super"):
                s = b["super"] if isinstance(b["super"], dict) else {"text": b["super"]}
                st = b0 + s.get("at", 0.6); E["overlays"].append({"kind": "super", "text": s["text"], "t0": round(st, 3), "t1": round(st + s.get("dur", 4.5), 3)})
            if b.get("cite"):
                c = b["cite"] if isinstance(b["cite"], dict) else {"text": b["cite"]}
                st = b0 + c.get("at", 0.3); E["overlays"].append({"kind": "cite", "text": c["text"], "t0": round(st, 3), "t1": round(min(b1, st + max(c.get("dur", dur - 0.6), 3.5)), 3)})
            if b.get("quote_text"):
                E["overlays"].append({"kind": "quote", "text": b["quote_text"], "t0": round(b0 + lead, 3), "t1": round(b1 - 0.2, 3)})
            if b.get("music"):
                m = b["music"] if isinstance(b["music"], dict) else {"cue": b["music"]}
                E["music"].append(dict(m, t=round(b0 + m.get("at", 0.0), 3)))
            t = b1; first = False
        close_shot(t)
        E["acts"].append({"id": act["id"], "title": act.get("title"), "card": act.get("card"), "t0": round(a0, 4), "t1": round(t, 4), "motif": act.get("motif")})
        if act.get("chapter", act.get("title")):
            E["chapters"].append({"t": round(a0, 2), "title": act.get("chapter", act.get("title"))})
    E["dur"] = round(t, 4)
    if not E["chapters"] or E["chapters"][0]["t"] > 0:     # YouTube chapters must start at 00:00 (rule 32)
        E["chapters"].insert(0, {"t": 0.0, "title": doc.get("cold_chapter", "Introduction")})
    # tags: RECONSTRUCTION etc. shown on the first 4 s of a tagged shot
    for s in E["shots"]:
        if s.get("tag"):
            E["overlays"].append({"kind": "tag", "text": s["tag"], "t0": round(s["t0"] + 0.4, 3), "t1": round(min(s["t1"], s["t0"] + 4.4), 3)})
    # dissolve/dip out = next shot's tin
    for i, s in enumerate(E["shots"]):
        s["tout"] = E["shots"][i + 1]["tin"] if i + 1 < len(E["shots"]) else {"kind": "dip", "d": ACT_DIP * 1.5}
    out = a.o or os.path.join(os.path.dirname(os.path.abspath(a.doc)), "edl.json")
    json.dump(E, open(out, "w"), indent=1)
    m, s = divmod(E["dur"], 60)
    print(f"edl -> {out}: {E['dur']:.1f} s ({int(m)}:{s:04.1f}), {len(E['shots'])} shots, {len(E['vo'])} VO beats ({len(E['estimated'])} estimated), {len(E['acts'])} acts")
    for c in E["chapters"]:
        print(f"  chapter {int(c['t'] // 60):02d}:{int(c['t'] % 60):02d} {c['title']}")


if __name__ == "__main__":
    main()
