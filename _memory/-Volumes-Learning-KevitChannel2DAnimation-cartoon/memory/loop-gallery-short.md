---
name: loop-gallery-short
description: "Short \"The Roller Coaster You Paid to Watch\" (1901 Coney Island Loop the Loop gallery + round vs clothoid loops), started 2026-11-08 after declining an exact copy of a Ricks Clips short; at cast gate"
metadata:
  node_type: memory
  type: project
  originSessionId: 54564248-b634-4f62-b91c-d64b8208001e
  modified: 2026-11-08T04:27:59.185Z
---

2026-11-08 the user asked for an EXACT copy (script + style) of Ricks Clips "This Shape Saved Roller Coasters" (4.7M views/1 day). Declined: copying is reuploading another creator's work and the skill forbids it. Offered an original on the same true mechanism; user said "please try this".

Angle chosen to avoid the clone pile (5+ same-title re-uploads within 24 h): the 1901 Loop the Loop sold gallery tickets to watch, because inspectors allowed one car at a time (Francis & Francis 2003; Denson 2011). Backstory 1895 Flip Flap circle, whiplash; payoff = today's hour-long queue. Twelve-g claim NOT used (disputed). Stengel named, not depicted. Reference video was never watched.

Folder ~/clothoid-loop-short (SCRIPT.md facts, voice.txt lint clean ~248 words, characters/ sheets). Code elephants-bees src/videos/loop (people.ts, LoopSheet comp). Next after approval: retention-story-short steps 6-10.

Lesson from self-review: a hand "to the neck" at [148,226] lands on the eye; [75,217] reads as neck. Bowler/boater brims at y~120 hide brows (drawn at cy-80); lift hats ~30 units.

Related: [[retention-story-short-skill]], [[character-approval-gate]].

2026-11-08 user feedback on the sheets: "his world looks stunning, ours is very bad". Diagnosis: our three.js toon worlds fake light with painted textures; his read as real lit 3D (soft shadows, glow in corners, emissive lamps, haze, bevelled props, low wide lens). Switched this short's world to Blender Eevee + 2D cast as PNG cards (src/videos/loop/LoopSprite.tsx + scripts/loop-sprites.mjs export transparent 1200x2000 cards). Scene ~/clothoid-loop-short/blender/scene.py, post.py (bloom/sat/vignette), test frame look/new_world_test_1080x1920.jpg.
Gotchas: an Eevee 5.2 WORLD volume blacks out every surface (use a volume box, density ~0.0025); colour ramp elements re-sort on .new() so set ends first; magick here has no fonts (no labels).
Remaining gap vs his frames: thin dark outlines on world geometry, cleaner and more saturated colour, denser props. Waiting for user's verdict on direction.
Then user: "still not able to match that. He has used threeJs I believe". Rebuilt in three.js (elephants-bees src/videos/loop/LoopWorld.tsx, comp LoopWorld, 1.5 s per 1080 still): recipe read off zoomed reference frames = PBR MeshStandard + real sun shadow (PCFSoft 4096) + hemisphere fill, N8AO occlusion (n8ao pkg, needs ts-expect-error), InkPass recoloured dark navy #20183A at 2.8 px near / 1.5 far, emissive bulbs + mipmap bloom (threshold 0.95), AgX tone map, saturation +0.22, contrast +0.12, overlay noise 0.06, vignette, gradient sky dome on NOINK, fog, cast cards with MeshDepthMaterial alpha so they cast shadows. Far closer to the reference than the old toon worlds or the Blender test. Test frame look/threejs_world_test_1080x1920.jpg.

DONE 2026-11-08: ~/clothoid-loop-short/The_Roller_Coaster_You_Paid_to_Watch_2K.mp4 (61.7 s, -14 LUFS) + _phone.mp4, score 21/24 (misses voice over bed by BGM rule, pitch, voice brightness). Full 2K render ~25 min. Code comp LoopShort (world.ts three places on one boardwalk: LTL x0, FF x48 force view + circle->teardrop morph, MOD x-55 queue; story.ts word-keyed KEYS/castAt/carsAt/lightAt).
Gotchas: makeTrack u covers lead-in + loop + lead-out, so the loop's bottom is NOT u 0.92 (circle H8 lead 8: loop spans u 0.2-0.8); signTex must shrink text to fit; captions at 66.5 % cover faces unless the camera looks slightly BELOW head height; diagonal supports through a loop read as a cage, put supports outside/behind.
