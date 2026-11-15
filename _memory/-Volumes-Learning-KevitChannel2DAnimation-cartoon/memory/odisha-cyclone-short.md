---
name: odisha-cyclone-short
description: "Short \"Why the Sea Walked Into Odisha\" (1999 Odisha super cyclone, storm surge, Konark flooded, 2013 Phailin payoff); user asked slower voice + Blender assets; cast approved and DONE 2K 21/24 (3 rule-forced misses) 2026-11-13"
metadata:
  node_type: memory
  type: project
  originSessionId: 02e24b3d-66ba-4b95-9130-0ef007f87229
  modified: 2026-11-13T02:11:47.071Z
---

User prompt 2026-11-13: short on the 1999 Odisha super cyclone, "make the voice just slower", thunder/wind assets, black clouds, people and animals
in floodwater, lightning, Konark "drowned", open on an aerial of the cyclone eye, then landfall, then impact; "try to use blender 3D assets".
Cast approved with "yes" the same day (Howrah-style 2D cast: fisherman with gamchha + checked lungi, mother in red ikat sari, granny, grandpa
with shawl, boy, girl, 2013 rescuer in orange helmet with megaphone, volunteer; cow, buffalo, goat, calf).

Premise corrections told to the user: Konark temple flooded ~1.5 m (Tribune, 16 Jan 2000) but survived; town under water six days
(Wikipedia); official wind 260 km/h, voice says "more than 250". Played straight: no jokes, no named real people, no bodies.
Facts and sources: ~/odisha-cyclone-short/SCRIPT.md. Voice: ca2b8a4d seed 512 speed 0.76 gap 0.08 (cooker was 0.875) = 83.0 s, 3.1 w/s;
"Odisha" read as "Odessa" unless spelled "Oh-dee-sha"; Phailin as "Pie-lin".

DONE 2026-11-13: ~/odisha-cyclone-short/Why_the_Sea_Walked_Into_Odisha_{2K,phone,share}.mp4, 80.7 s, 21/24 (misses: duration, bed, pitch,
all forced by user rules), motion 5.12 / 31 %, short_qa clean; share copy sent. User verdict not in yet.

Code: elephants-bees src/videos/cyclone (cast.ts from cooker2 + lungi/gamchha/ikat/dots/shawl/megaphone, cow() now does buffalo/goat/calf;
CySheet.tsx), entry src/cyclone-entry.tsx, scripts/cyclone-sheets.mjs (PUBDIR env for an empty public dir). BlenderKit GLBs (Vanji boat,
bent coconut palm, palm, rural brick house, fallen tree, trunk with roots) exported by ~/odisha-cyclone-short/blender/export_cy.py into
public/cyclone/kit. Real photo: SeaWiFS 29 Oct 1999 (public domain) public/cyclone/ref/real.jpg.

World/story/comp: src/videos/cyclone/cyworld.ts (map + spiral cyclone with eye-sea disc and dated storm track at MX; village at origin with
snap-able procedural palms, thatched huts with jhoti motifs and flying roofs, two-storey pucca houses, 2013 shelter on pillars, siren tower, 800
instanced shelters + 23 pins; Bhubaneswar avenue at BX with ten falling trees; Konark = konark short's buildKonark at KX with its own lights,
my storm sky; rain streak box, lightning tube bolts, scud deck, wind debris, flood water shader with level/front/broom mound, floating wreckage,
birds, drone puffs; giant jhadu broom), cystory.ts (word-keyed, 8 cloud wipes), CyShort.tsx. Audio ~/odisha-cyclone-short/audio/cyclone_audio.py.

Lessons (scorer and motion gate on a storm short):
- Lightning white flashes counted as hard cuts (34). Fix: overlay 0.05, hemi +0.9, sky +0.45, 10-frame envelope, bolt opacity ramps.
  Wipes into or out of the bright map need a lighter cloud (brightness 0.78) and 17-18 frames each side.
- Storm greys: HueSaturation 0.5, contrast 0.34, brightness 0.07, vignette 0.66 took saturation 0.383 -> 0.485 and value range into band.
- Surface detail/lines: water needs fine ripple fbm (0.9 x 2.8 per m) + wind-streak foam + floating wreckage (on the ink layer);
  the cyclone needs convective texture + soft emboss (strong emboss on value noise looks like camo); map gets a lat/long grid, roads,
  rivers and the storm track with dated stops.
- Motion gate: shader-only spin of the cyclone did not register; rotating the cyclone mesh (0.45 rad/s) did. Dense debris box near
  the camera, birds, drone puffs and running villagers took mean subject motion 4.68 -> 5.11.
- Speed 0.76 with line gap 0.08 left 0.17 s gaps at line ends (scorer counts > 0.15); gap 0.04 fixed it.
- Duration 80.7 s misses the scorer's 65 s band; forced by the lifted cap plus the slower voice the user asked for.

Gotchas: the shell is zsh, so `/dev/tcp` checks always fail; test the Blender socket with lsof or python. Skill make_voice.py had a stale
ASR_PY path; the cooker copy (~/pressure-cooker-short/voice_vs/make_voice.py, retention venv + av.open patch) works.

Related: [[howrah-bridge-short]], [[konark-short]], [[pressure-cooker-short]], [[shorts-show-every-line]], [[blender-blenderkit-pipeline]].
