---
name: film-studio
description: Long-form film system - retention-long-video and film-studio skills, 24 film-* agents, any audience; our 10-min films hold 53-59 s; HardToonz study; targets unproven
metadata:
  type: project
---

Goal, stated by the user 2026-11-05: long videos of any kind, not only children's. Their 10-minute videos average 53-59 s viewed (8.8-9.8 %), which is hurting channel growth. They named six likely causes: slow opening, weak hook, slow storytelling, predictable storyline, unnecessary scenes, thumbnail/title mismatch.

Our audit agreed with those causes but is not proof: in the first 30 s we change picture 3-4 times against 16 at the reference, Smile opens on sunrise and title with trouble at 1:25, Ramu's title lands at 29 s, Football has 32 s and 79 s shots, film 7 had no thumbnail, and made-for-kids disables notifications. No Studio retention graph has been seen yet, and audience geography and language are unknown, so English may itself cause exits.

The reference (HardToonz, Hindi teen slapstick, 4.97M subs) was assumed to be a children's channel by the user; the skills translate technique and reject content. Study of 20 videos: about 30 picture changes/min vs our 7-8, speech 94 % vs our 60-90 %, camera barely moves (8 %), voice variety already matches ours. Film scores on the 15-check scale: Ramu 10, Smile 8, Pixelpur 5. Kids' band 12-20 changes/min is a design decision, not proven (Lillard & Peterson 2011 found fast cartoons hurt 4-year-olds' executive function right after). Kids/family/general bands in `long_bands.json` are judgement calls until real Studio data exists.

`film-studio` (renamed from kids-film-studio) runs 11 stages with a maker and reviewer agent each, plus film-retention-doctor and film-analyst (`~/.claude/agents/film-*.md`, source in the skill's agents/, re-run scripts/install_agents.sh after edits). Default engine `vector-3d` (Remotion + three.js + bold vector cast); `toonstudio` for Kevit and Ramu series. Family is the default audience. Hindi is the default master language for this channel (user answer 2026-11-05). Gates: story+script, cast, 480p draft. Voices are recorded at the animatic as a guide because estimated timing always fails.

First film through it: [[legally-dead-film]].

**Why:** the user's growth problem is exits in the first minute, so the first minute outranks everything else in a film.
**How to apply:** start any long film from film-studio; write title and thumbnail before the story; run `plan_check.py <plan> family` before rendering; ask for the Studio retention graph after each publish and retune bands from it. Mixing audiences on one channel may confuse recommendations, so raise it if the mix widens. Related: [[kevit-channel-films]], [[ramu-jungle-film]], [[more-than-a-smile-film]], [[character-approval-gate]].
