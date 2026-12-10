"""demo_sheet.py - kit smoke test: one caricature lead, 6 heads + two hands + texture swatches.
python3 demo_sheet.py out.png   (draws at 1x design, renders at 2x)
Use it as the pattern for a real lead: one function per head expression, reseeded per part."""
import sys, math
sys.path.insert(0, __import__("os").path.dirname(__file__))
from inkkit import *


def head(ox, oy, mood="neutral", drop=0.0, name="demo"):
    s = f"{name}.head"  # same seed every expression -> skull never shimmers
    jd = drop * 26  # jaw drop moves chin + jowls + moustache bottom
    skull = [(ox, oy - 150), (ox + 95, oy - 120), (ox + 120, oy - 30), (ox + 112, oy + 50), (ox + 80, oy + 105 + jd),
             (ox, oy + 128 + jd), (ox - 82, oy + 104 + jd), (ox - 115, oy + 45), (ox - 118, oy - 40), (ox - 85, oy - 125)]
    out = [blob(skull, PAL["skin"], s, w=4.6)]
    # shade where the brow ridge + jowl throw shadow, light on cheekbone fat
    out.append(clip(shade([(ox + 30, oy - 160), (ox + 140, oy - 160), (ox + 140, oy + 140 + jd), (ox + 60, oy + 140 + jd),
                           (ox + 85, oy + 20)], PAL["skin_dk"], s + ".sh")
                    + shade([(ox - 80, oy - 5), (ox - 45, oy - 15), (ox - 40, oy + 15), (ox - 78, oy + 22)], PAL["skin_lt"], s + ".lt"),
                    skull, f"c{abs(hash(mood))%9999}"))
    # hair: a black barbed cap
    hair = [(ox - 95, oy - 110), (ox - 40, oy - 168), (ox + 50, oy - 165), (ox + 105, oy - 105), (ox + 70, oy - 128), (ox, oy - 135),
            (ox - 60, oy - 125)]
    out.append(blob(hair, INK, s + ".hair", w=3))
    out.append(fur([(ox - 95, oy - 110), (ox - 60, oy - 125), (ox, oy - 135), (ox + 70, oy - 128), (ox + 105, oy - 105)], 8, 8, s + ".hf"))
    # ears
    for sd in (-1, 1):
        out.append(blob([(ox + sd * 112, oy - 30), (ox + sd * 136, oy - 40), (ox + sd * 140, oy + 5), (ox + sd * 116, oy + 18)],
                        PAL["skin"] if sd < 0 else PAL["skin_dk"], f"{s}.ear{sd}", w=3.6))
    # features crowded in the middle; long nose
    out.append(eye(ox - 30, oy - 22, 15, s + ".eL", mood, side=1))
    out.append(eye(ox + 32, oy - 24, 15, s + ".eR", mood, side=-1))
    if mood not in ("shock", "blink"):
        out.append(bags(ox - 30, oy - 22, 13, 2, s + ".bL") + bags(ox + 32, oy - 24, 13, 2, s + ".bR"))
    bm = "neutral" if mood == "blink" else mood
    out.append(brow(ox - 30, oy - 50, 40, s + ".bwL", bm, 1) + brow(ox + 32, oy - 52, 40, s + ".bwR", bm, -1))
    nose = [(ox - 4, oy - 30), (ox + 14, oy + 10), (ox + 30, oy + 40), (ox + 12, oy + 52), (ox - 14, oy + 46), (ox - 10, oy + 20)]
    out.append(blob(nose, PAL["skin"], s + ".nose", w=4))
    out.append(shade([(ox + 10, oy + 8), (ox + 28, oy + 40), (ox + 12, oy + 50)], PAL["skin_dk"], s + ".nsh"))
    out.append(nostrils(ox + 6, oy + 46, 26, s + ".nos", flare=mood == "anger"))
    # nose-to-jowl folds + pores
    out.append(fine([(ox - 30, oy + 36), (ox - 46, oy + 70), (ox - 44, oy + 96 + jd)], 2.6, s + ".fL"))
    out.append(fine([(ox + 40, oy + 36), (ox + 56, oy + 70), (ox + 52, oy + 96 + jd)], 2.6, s + ".fR"))
    out.append(dots((ox - 90, oy + 10, ox + 90, oy + 100), 26, 1.2, s + ".pores"))
    out.append(stubble((ox - 70, oy + 80 + jd, ox + 70, oy + 120 + jd), 50, s + ".stub"))
    out.append(fine([(ox - 30, oy + 122 + jd), (ox, oy + 132 + jd), (ox + 30, oy + 122 + jd)], 2.4, s + ".chin2"))
    mm = {"blink": "neutral"}.get(mood, mood)
    out.append(mouth(ox + 4, oy + 82 + jd * .6, 62, s + ".mouth", mm, drop, gold=(2,)))
    out.append(moustache(ox + 6, oy + 66, 100, s + ".tache", curl=.5 if mood != "grief" else .1))
    return "".join(out)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "demo_sheet.png"
    d = Doc(1500, 1100, PAL["pale"])
    moods = [("neutral", 0), ("blink", 0), ("anger", .5), ("smug", 0), ("joy", .4), ("shock", 1.0)]
    for i, (m, dr) in enumerate(moods):
        d.add(head(150 + (i % 3) * 300 + (i // 3) * 0, 230 + (i // 3) * 360, m, dr))
    d.add(hand(1020, 260, 1.4, "demo.handL", lit=True, pose="open", ring=PAL["gold"]))
    d.add(hand(1250, 260, 1.4, "demo.handR", lit=False, pose="fist", flip=-1))
    d.add(blob([(950, 450), (1450, 450), (1450, 640), (950, 640)], "#b9b3a6", "sw.stone", w=4) + masonry((950, 450, 1450, 640), 4, "sw.mas"))
    d.add(blob([(950, 680), (1200, 680), (1200, 860), (950, 860)], "#a8693a", "sw.wood", w=4) + planks((950, 680, 1200, 860), 4, "sw.pl"))
    d.add(blob([(1220, 680), (1450, 680), (1450, 860), (1220, 860)], PAL["blue"], "sw.cloth", w=4)
          + scroll(1270, 730, 14, seed="sw.s1") + scroll(1380, 800, 14, seed="sw.s2", flip=-1) + medallion(1400, 720, 16, "sw.md"))
    d.add(blob([(950, 900), (1450, 900), (1450, 1060), (950, 1060)], PAL["pale"], "sw.wool", w=4)
          + dashrow([(970, 930), (1430, 930)], 9, 7, 70, 2, "sw.dr", rows=7, row_gap=17) + glint(1420, 1040, 14))
    d.save(out, 1.0)
    print(out)
