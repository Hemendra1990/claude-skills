---
name: pressure-cooker-short
description: "Short \"Why Indians Cook in Whistles, Not Minutes\" (cooker whistles, Papin's 1682 bone supper, Hawkins silent-cooker complaint); v1 3D Blender cast REJECTED; v2 rebuilt in Howrah 2D style, open crowded lane, 2026-11-13"
metadata:
  node_type: memory
  type: project
  originSessionId: 02e24b3d-66ba-4b95-9130-0ef007f87229
  modified: 2026-11-12T20:53:00.287Z
---

User prompt 2026-11-12: "/cartoon-3d-short Please create video on "Why Indians xxx" ... My channel is declining now please make a better video which is trending now".
Topic from a YouTube scan: "Why Indians..." explainers pull millions; cooker-whistle Shorts 4.7-9.8M; no animated story on it.
Payoff fact: Hawkins' silent Futura cooker, customers complained "Seeti nahin bajtaa" (Open magazine 2010). 1682 supper from Evelyn's diary (Gutenberg #42081). Mike = invented friend.

v1 (3D Blender cast, kitchen interior) scored 22/24 but the user rejected it: "Don't use 3D characters. use same character as the video Howarah Bridge.
Open world color full crowded people. Indoor shots dont look good." v2 cast approved ("looks good. proceed"), plus "for each word we will be showing scenes".

v2 code: elephants-bees src/videos/cooker2 (layout.ts pure lane + balcony list, c2world.ts world, c2story.ts word-keyed camera/cast/badges, C2Short.tsx),
entry src/cooker2-entry.tsx (C2Short), scripts/cooker2-stills.mjs. Audio: ~/pressure-cooker-short/audio/cooker2_audio.py -> mix2.wav. Same voice/beats as v1.
DONE v2: ~/pressure-cooker-short/Why_Indians_Cook_in_Whistles_Not_Minutes_{2K,phone,share}.mp4, 22/24 (bed + pitch only), motion median 2.68, p90 5.6; v1 files renamed *_v1_*.

Lessons (v2):
- "Outdoor" is about what is behind the face: Amma's counter shots shot from the lane side showed her house wall and read as indoor. Shooting from the
  house side across the counter (cards always face camera) puts the crowded lane, shops, bunting and sky behind her. Open verandah platform, no roof, single-storey house so sky shows.
- One badge per key word (sets2 `badge` sprites, depthTest off) is a cheap way to give every word its own picture; check edges, several sat clipped at frame edges.
- score_short "% frames in real camera move" counts only uniform global shifts (affine RANSAC, >= 2 px/frame at 270 px, 15 fps).
  Orbits, parallax trucks past near objects, crane swoops and roll changes read as NO move; a big card moving with the camera breaks it too.
  Pans from a fixed camera position (look sweeping) and lateral trucks over far backgrounds count. Fixed 33.1 -> 38.5 by turning three stretches into pans.
- HueSaturation 0.2 (Howrah value) gave saturation 0.403 on this pastel lane; 0.32 gave 0.459 (band 0.431-0.544).
- Metallic recolours (metalness 1) render black without scene.environment; added RoomEnvironment PMREM at environmentIntensity 0.35.
- Crowd atlas canvas over 16384 px wide gets downscaled by WebGL: lay looks out in rows (one row per look, six pose columns).
- Beat names come from beats.json, check them: "dal2" did not exist ("daal2"), and every frame after it went black (NaN camera).
- Half-res draft (scale 0.5) renders the whole 55 s in about a minute here; iterate the scorer on it before the 45 min 2K.

Lessons (v1): asr venv in ~/.cache/retention-short-venv with av.open patch; make_voice gap 0.06 not 0.035; soften hook transients; HTML gauge beats a 3D sprite near an orbiting camera.

Related: [[shorts-3d-blender-cast]], [[howrah-bridge-short]], [[shorts-show-every-line]], [[shorts-crowded-background]], [[shorts-score-floor-22]], [[shorts-first-2-seconds]].
