---
name: picture-matches-line-show-event-scale
description: "Each line's picture must show literally what the words say; festivals/wars at real scale (crowds, armies); sacred subjects shown as their idols when owner asks"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 659d0aaa-fa99-43cc-9d0b-b43afc766dfd
  modified: 2026-12-08T09:03:58.163Z
---

2026-12-08, Juggernaut (Puri Rath Yatra) short built by another agent, owner rejected it: "broom not clearly visible", "camera position is wrong", "show envoys coming to Puri when the dialogue plays 'her father's envoys…'", "show the war in aerial view with large soldiers, elephants and horses", "king brooms on Ratha Yatra, so show lots of people and 3 raths and idols on them", "make sure the environment is in 3D", princess must be a character riding a traditional Odisha marriage vehicle (palki) with motion.

**Why:** the earlier version passed every automated gate (24/24 score, motion pass) yet showed an empty plaza, a tiny broom, envoys standing still, 30 soldiers on sand and a glow instead of the deities. Gates do not check whether the picture says what the narration says.

**How to apply:** before building, write for each line "what the viewer must see" (the verb + the subject + the place) and frame that subject large and unblocked (no pillars, no backs over faces, hero prop fully in frame). Festivals get dense instanced crowds; battles get aerial shots of full armies with elephants and cavalry. For Odia/Jagannath topics the owner wants Jagannath, Balabhadra, Subhadra shown as their idols on the chariots. Real-3D world rule also applies: [[real-3d-world-stylised-cast-only]]. Rework code: `elephants-bees/src/videos/juggernaut/world/{crowd,town,idols,real}.ts`. Related: [[cinematic-camera-3d-sets]], [[shorts-new-places-camera]].
