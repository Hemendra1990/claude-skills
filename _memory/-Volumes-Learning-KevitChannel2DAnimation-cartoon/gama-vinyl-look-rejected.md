---
name: gama-vinyl-look-rejected
description: "2026-12-02 user rejected finished Gama short (vinyl-chibi three.js): fake roads/cars, bare arena, few camera moves, words not shown, synth-only sound, bad characters"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 7a2fd8d6-41e1-42f0-8035-666e5b65b63e
  modified: 2026-12-02T03:50:16.973Z
---

User on Gama short (23/24 scorer, motion PASS, vinyl-chibi cast in three.js world): "environment is not good, the road and cars are not real looking. Missing the details of the fighting arena. Very less camera movement and word by word scene shown, as per the dialogue the voice is not matching. only smooth sound. characters are looking bad. environment is very bad."

**Why:** the scorer and motion gate passed but the look failed; the user had approved the cast sheet, yet the cast looked bad in the moving film. Audio was all synthesised (synth crowd, synth whoosh, own march), no real recorded sound. Builder had squeezed voice pauses to 0.07 s.

**How to apply:** passing gates does not mean the look is accepted. Vinyl-chibi in a procedural three.js world is not good enough for period/real places; environments need real-looking assets (real vehicles, detailed venues). Use real recorded SFX for crowds/fights ([[shorts-real-sfx]]), keep the expressive pauses, and show each phrase literally with camera moves. Related: [[people-vs-foreigners-batch]], [[moscow-church-pool-short]], [[shorts-show-every-line]].

User decision after rejection: upgrade three.js (not Unreal/Blender), Gama first as look gate, then same for Ramanujan + Sikdar. Measured: re-recording Victor v4 at stability 0.0 vs 0.35 gave the same pitch range (17.5 vs 17.2 st) and loudness spread, so re-recording with a lower stability does not make the voice livelier; fix the sound bed and keep the pauses instead.
Lookdev v1 (real Sketchfab horses/carriage/Model T, Poly Haven PBR, N8AO, detailed arena, natural-proportion doll cast) sent 2026-12-02; user then picked the Bhopal 3D stickman cast ([[stickman-3d-cast-approved]]) over the improved doll cast. Stickman lookdev in progress.
Stickman look APPROVED 2026-12-02 ('Yes, approved') on Gama lookdev_stick (Bhopal stickman + Sketchfab/Poly Haven world, N8AO, filmic grade). Same look then sent to Ramanujan + Sikdar builders (lookdev first).
