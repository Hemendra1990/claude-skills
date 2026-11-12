#!/usr/bin/env python3
"""Directing script: the parsed dialogue (untouched) interleaved with timed actions. "L" takes the next spoken line of the scene,
"L|text" splits that line into two takes before `text`, anything else is "@ seconds id: what happens"."""
import re
P = [l.rstrip("\n") for l in open("parsed/script.txt", encoding="utf8")]
scenes, cur = {}, None
for l in P:
    m = re.match(r"# SCENE (\d+): (.*)", l)
    if m: cur = int(m.group(1)); scenes[cur] = {"title": m.group(2), "lines": []}; continue
    if cur and re.match(r"^[A-Z][A-Z0-9_]*( \(.*?\))?: ", l): scenes[cur]["lines"].append(l)
PLAN = {
 1: ["2.6 open_bus: old bus rattles through paddy fields, low tracking shot", "1.5 open_in: inside, passengers dozing and chatting", "1.7 bark1: BARK BARK BARK, everybody jumps",
     "L", "L", "L", "L", "2.0 bark2: whine and a bark from the back, darkness under the last seat", "L", "1.2 hold_hand: Dadi takes his hand, push in on the dark under the seat",
     "L| ये जानने", "2.2 title: title over the village at sunrise"],
 2: ["3.2 vill_wide: Rampur wakes up: well, women with pots, cattle, children off to school", "2.2 vill_pack: Chintu stuffs his bag, Dadi ties parathas in a cloth",
     "L", "L", "L", "L|रास्ते में", "L", "0.8 vill_smile: Dadi smiles", "L", "1.4 vill_laugh: both laugh", "1.8 vill_walk: they set off down the lane"],
 3: ["2.8 stop_wide: the banyan bus stop: bench, chai stall, people with baskets, a farmer with his cycle", "2.2 stop_horn: PAA PAA PAA far away, heads turn",
     "3.0 stop_arrive: the bus arrives in a cloud of dust, board reads Rampur - Sonpur", "L", "L", "L", "1.3 stop_laugh: people laugh", "1.1 stop_door: Nandu swings the door open",
     "L", "1.4 stop_go: Chintu pulls Dadi toward the bus", "L", "L", "2.6 stop_board: everybody climbs in"],
 4: ["2.4 in_wide: inside: blue seats, grilled windows, Nandu comes down the aisle with tickets", "1.4 in_sit: Chintu takes the window, Dadi beside him",
     "L", "L", "L", "L", "L", "1.3 in_laugh: everyone laughs", "1.8 in_notice: Chintu looks back: a girl sits sadly with a red collar in her hands",
     "L", "L", "0.9 in_turn: Chintu turns round to her", "L", "L", "L", "L", "1.2 in_collar: she holds up the red collar", "L", "1.4 in_sad: Chintu's face falls"],
 5: ["2.4 go_start: Bhola starts the engine, the whole bus shakes", "2.4 go_move: the bus pulls away from the banyan", "3.6 go_fields: out of the window: paddy, a pond full of ducks, birds, farmers",
     "L", "L", "2.4 go_cart: a bullock cart ahead, the bus slows behind it", "L", "0.9 go_ramu: the cart driver looks back", "L", "1.2 go_laugh1: the bus laughs",
     "L", "1.2 go_laugh2: more laughing", "2.2 go_scratch: khrr khrr from somewhere behind, Chintu looks round", "L", "L", "L", "L", "1.6 go_pass: the bus overtakes the cart"],
 6: ["2.8 dh_arrive: the bus stops at a roadside dhaba: clay stove, chai boiling, men on a charpai", "L", "1.8 dh_off: Nandu and the passengers climb down",
     "L", "L", "L", "L", "1.1 dh_smile: smiles all round", "1.8 dh_whine: a soft whine from inside the bus, Chintu freezes", "L", "L", "L",
     "2.4 dh_search: Nandu climbs back in and looks under the seats", "L", "2.4 dh_prints: under the last seat: little muddy paw prints", "L", "1.1 dh_horn: Bhola honks",
     "L", "1.6 dh_board: everybody back on", "L"],
 7: ["2.8 br_clouds: clouds gather, the bus heads for a narrow bridge over a clear little river", "1.8 br_river: Chintu watches the river from the window", "L", "L",
     "2.0 br_goats: goats wander onto the road, Bhola brakes hard", "L", "1.4 br_herd: a goatherd comes running", "L", "0.8 br_peek: Nandu leans out", "L", "1.1 br_laugh: laughter",
     "2.0 br_bark: whine and BARK from the back, louder, something moves under the seat", "L", "1.5 br_munni: Munni spins round too"],
 8: ["2.0 rv_go: the goats clear, the bus rolls over the bridge", "1.5 rv_bump: DHADAAM, a pothole, everybody bounces", "2.4 rv_out: a small white-and-brown puppy tumbles out from under the back seat and stands in the aisle",
     "0.9 rv_gasp: gasps", "L", "L", "L", "L", "1.8 rv_walk: the puppy pads toward Munni", "L", "2.4 rv_run: he runs, she scoops him up", "L", "1.6 rv_hug: she hugs him, the bus smiles",
     "L", "L", "1.8 rv_laugh: the whole bus roars"],
 9: ["1.8 how_wide: Munni cuddles Sheru, Nandu and Chintu gather round", "L", "L", "L", "L", "L", "L", "1.4 how_laugh: laughter", "L", "1.4 how_pet: Chintu pets the puppy", "L", "1.4 how_smile: Chintu smiles"],
 10: ["3.0 rn_rain: light rain, a big branch lies across the road, the bus stops", "1.0 rn_horn: PON PON", "L", "L", "L", "2.4 rn_down: Bhola and the passengers climb down into the rain",
      "L", "3.2 rn_work: Chintu and the children drag away the small branches", "2.8 rn_heave: Nandu and Bhola heave the big branch aside", "L", "1.8 rn_clear: the road is clear",
      "L", "1.6 rn_back: Chintu climbs back in, pleased", "L", "L", "1.2 rn_smile: Dadi smiles"],
 11: ["3.2 tw_sun: the rain stops, sunbeams through the clouds, the bus rolls past villages and shops", "2.8 tw_pass: children on cycles, women selling vegetables, a temple, a chai stall",
      "L", "L", "L", "L", "L", "L", "L", "1.4 tw_play: at the back Munni and Sheru play", "L", "L", "1.4 tw_laugh: laughter", "2.4 tw_town: the little town ahead"],
 12: ["2.8 st_enter: the bus turns into Sonpur bus stand: buses, shops, rickshaws, a crowd", "1.4 st_stop: it wheezes to a stop", "L", "1.6 st_up: Chintu lifts his bag, Munni stands with Sheru in her arms",
      "L", "L", "L", "1.2 st_laugh: laughter", "2.4 st_down: Dadi and Chintu climb down", "1.1 st_look: Chintu looks back at the bus", "L", "L", "1.4 st_laugh2: Chintu laughs",
      "L|बल्कि", "3.0 st_leave: PAA PAA PAA, the bus pulls away", "4.5 end_card: end card"],
}
out = []
for n, sc in scenes.items():
    out.append(f"\n# SCENE {n}: {sc['title']}"); it = iter(sc["lines"])
    for p in PLAN[n]:
        if p == "L": out.append(next(it))
        elif p.startswith("L|"):
            l = next(it); head, text = l.split(": ", 1); i = text.index(p[2:]); out.append(f"{head}: {text[:i].strip()}"); out.append(f"{head}: {text[i:].strip()}")
        else: out.append("@ " + p)
    left = list(it); assert not left, (n, left)
open("script.txt", "w", encoding="utf8").write("\n".join(out).strip() + "\n")
acts = sum(float(l.split()[1]) for l in out if l.startswith("@")); lines = [l for l in out if l and l[0] not in "@#"]
print(len(lines), "takes,", round(acts, 1), "s of action")
