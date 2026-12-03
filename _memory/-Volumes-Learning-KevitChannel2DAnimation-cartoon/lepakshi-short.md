---
name: lepakshi-short
description: "Short \"Why This Indian Temple Pillar Never Touches the Ground\" (Lepakshi hanging pillar, zackd-3d-shorts, Blender + BlenderKit), started 2026-11-16; Colab L4, voice 0.875"
metadata:
  node_type: memory
  type: project
  originSessionId: dc5816cc-3791-4eba-bfcc-8f983d3cc25c
  modified: 2026-11-16T04:08:10.038Z
---

User 2026-11-16 pasted a brief (Lepakshi Veerabhadra temple hanging pillar, British engineer story, "counterbalance" twist) and said
"/zackd-3d-shorts ... generate this 60s video. Please use blender and blendkit to download the assets."
Answers: Blender on Colab L4; voice default 0.875. User also mentioned "another sheet" from channel analytics, then withdrew it ("leave this sheet thing").

- Folder `~/lepakshi-short` (bk/, blender/, voice_vs/, audio/, cast/, research/, qa/).
- Meshy balance 16 credits on 2026-11-16: too few for a multi-image monument (35), so the temple hall is built in Blender with BlenderKit/Poly Haven assets.
- BlenderKit has no Indian temple/mandapa/gopuram/Nandi model; useful free ones: granite photoscans (b04188e5, 4a84bf9a, 7edbca97, 09e7ea41),
  floral relief borders (23d19734, 5b3061cd), Shiva/Ganesha stone statues (df20ba06, b31e95f5), crowbar 63002ee2, sledgehammer 655fe894,
  hurricane lantern 7bd42a4a, brass Nilavilakku lamp 0ffb1eb6, palms 4a6c48f7/f9c65ca8. Direct download without the add-on: u2 example bk_dl.py.

**Why:** next "Why + India" architecture short; the user's top performers are architecture secrets and British-vs-Indian-builder stories.
**How to apply:** fact-check the brief's claims (British engineer, "counterbalance") before scripting; cast gate still required. Related: [[lingaraj-short]], [[dharmapada-short]], [[zackd-3d-shorts-skill]].

**Research verdict (2026-11-16, research/RESEARCH.md, Kelsall quote verified by me in Indian Antiquary II p.199):** brief's title false
(pillar rests on one corner); "Hamilton"/1902/1910 unsupported (1872 Manual of the Bellary District already records locals blaming an
unnamed engineer "some thirty years ago"); "counterbalance" has no source. New angle: the 1872 British manual called the cloth test
"the trick", listed TWO pillars, gap "about half an inch". Script + fact table in SCRIPT.md; voice 52.27 s (line 03 seed 777).
Recommended title "Why the British Called India's Hanging Pillar a Trick" (asked at the gate).
- Build: look.py (granite photo + speckle + AO, CC0 mural crops from Commons on beams), pillar.py (composite + hanging notched pillar),
  hall.py (8x8 grid, dance floor, eave, lotus), dravida.py + exterior.py (hill, compound, village, hills, haze), set.py, props.py,
  timing.py, short.py (eras today/1530/1840/1872 by visibility). Set builds on Colab VM session `lepakshi` (~8 min); Mac swap was full.
- Colab gotcha this run: cb.py job/bg clients hang often; launch with cb.py sh "(setsid nohup bash script.sh > /content/_logs/x.log 2>&1 &)"
  and check the log. Two idle L4 VMs from the U-2 session (kevit-blender, kevit-blender2) were still up and billing.
- Cast (agent, chars.py + ckit.py, out/chars.blend): Visitor, Guide, Priest, Engineer (1840s), Worker1/2, Sthapati, TouristM/W, Boy, Mason.
- 2026-11-16 ~11:40 user: "lepakshi characters look good" = cast approved (after fix round: engineer stock, priest cloth, newspaper, shirt).
  Title not answered yet; using recommended "Why the British Called India's Hanging Pillar a Trick". The kevit-blender VMs were NOT idle
  (U-2 session pulling frames4) - never stop another session's VMs.
