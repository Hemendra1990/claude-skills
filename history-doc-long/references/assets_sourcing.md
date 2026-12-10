# 3D assets: where to get them and how to clear them (doc-environment-artist, doc-mechanism-artist)

Order: search free sources first, build in Blender what does not exist, Meshy/Flow only when nothing else works.
Scripts in `scripts/assets/` (set `PROJ=~/<topic>-long` first):

| Source | Licence to accept | Script / route |
|---|---|---|
| Sketchfab (downloadable) | CC0, CC BY, CC BY-SA | `sf_find.py research/sf.json "query" ...` then `sf_get.py assets/sketchfab UID ...` (token `SKETCHFAB_API_TOKEN` in `cartoon/.env`, never printed). If the API refuses, try the Objaverse mirror route (kedarnath-short `tools/objv_dl.py`). |
| Poly Haven | CC0 (models, HDRIs, textures) | `ph_dl.py name ...` ; textures via zackd `ph_fetch.py` |
| BlenderKit (free) | Royalty Free, CC0 | `bk_find.py bk/bk_search.json "query"` then `bk_dl.py id8 ...` |
| Smithsonian Open Access 3D | CC0 | 3d.si.edu, download glTF/OBJ by hand or curl |
| NASA 3D Resources | Public domain (NASA media guidelines) | nasa3d.arc.nasa.gov / github.com/nasa/NASA-3D-Resources |
| Museum scans on Sketchfab (British Museum, Smithsonian, etc.) | only if the model page says CC0 or CC BY | check each page |
| Quaternius, Kenney, Poly Pizza | CC0 | low-poly props and animals (stylised; use for background only) |
| Fab free / Unreal Marketplace free | read the Fab Standard Licence per item | only if the licence allows video use |

**Reject:** NC (non-commercial: we plan to monetize), ND (no derivatives: exploding, recolouring or re-lighting is a derivative),
"editorial use only", unknown or missing licence, ripped game assets, anything with a brand logo we do not own.

## Record every asset (`CREDITS.md`, also pasted into the YouTube description)
`asset | source URL | author | licence | changes made (re-lit, exploded, retextured) | used in shots`
CC BY / CC BY-SA need the author's name, the title, the licence name and link, and a note of changes.

## Accuracy before beauty
- For a real historical object, collect 4-10 reference photos and any plans (museum pages, public-domain drawings) into
  `research/refs/<object>/` before modelling or choosing an asset. A pretty model of the wrong ship is worse than a plain right one.
- Scale: measure the real object (FACTS.md) and scale the asset to metres; check against a 1.75 m human proxy.
- Clean imports: apply scale, fix normals, merge by distance, unique material names, check the polycount (decimate background
  props; render one test frame of the heaviest shot on the target machine before committing to a set).
- Mechanisms for exploded views must be separate objects per part. If a downloaded model is one merged mesh, separate by loose
  parts or rebuild the part in Blender.

## Music and SFX (free first)
1. Our own library: `python3 ~/.claude/skills/film-studio/scripts/audio_library.py <words>`.
2. Free/PD libraries: Musopen (PD recordings), Free Music Archive (CC BY only), Freesound (CC0 / CC BY), Pixabay audio
   (Pixabay licence; credit authors), BBC Sound Effects (RemArc licence is personal/educational only: do NOT use on a monetized channel).
3. Only if nothing fits: generate. ElevenLabs Music/SFX (costly: about 12.5 credits per second of music) or Google Flow
   (Veo clips carry generated audio: extract it with ffmpeg). Disclose generated audio in the description.
