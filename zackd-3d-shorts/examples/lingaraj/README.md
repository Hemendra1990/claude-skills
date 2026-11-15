# Worked example: the Lingaraj short (as delivered, 2026-11-15)

"Why the British Had to Peek Over This Temple's Wall": 43.7 s, 22/24, motion gate passed. These are the build
files exactly as they rendered the delivered v3, copied from `~/lingaraj-short` so the next short can start
from them even if that folder goes. Paths inside are hard-coded to `~/lingaraj-short`: copy into the new
project and adapt. The generic parts already live in `scripts/world_kit.py` and `scripts/tools/`; prefer
those. Not copied: the assets (`blender/ph/tex`, `hdri`: re-fetch with `blender/ph/fetch.py` or
`scripts/tools/ph_fetch.py`), the .blend files, renders, voice and audio wavs, research notes.

## Commands in the order they ran

```bash
B=/Applications/Blender.app/Contents/MacOS/Blender
cd ~/NEW-short/blender
python3 ph/fetch.py                                    # CC0 textures 2k + sky 8k into ph/ (run inside ph/)
$B -b --python chars.py -- out/chars.blend             # cast (no --factory-startup: MPFB must load)
./build_sheet1.sh; ./build_sheet2.sh                   # cast sheets 1-2 for the approval gate; sheet3.py + compose_sheet3.py: in-world sheet
python3 checks.py                                      # head and body crops for the construction check
$B -b --python temple.py -- out/set.blend --preview preview   # set (uses look.py), with preview stills
$B -b out/set.blend --python short.py -- --stills 1,55,126 --pct 50   # stills at story frames
$B -b out/set.blend --python short.py -- --draft       # quarter-size draft, then ../draft_check.sh (motion gate)
$B -b out/set.blend --python short.py -- --save        # out/short.blend for the final render (or pack for Colab)
$B -b out/short.blend --python short.py -- --anim      # Mac render; ../chunk_motion.sh while it runs
cd .. && python3 audio/lingaraj_audio.py               # score + SFX + mix (-14 LUFS) from voice_vs/words.json
python3 finish.py                                      # grade, captions, end card, master + 720p share
```

## Files

| File | What it is |
|---|---|
| `SCRIPT.md`, `shots.md`, `YOUTUBE.md` | script with the fact table, shot plan (time, beat, line, picture, camera, light, sound), upload kit |
| `voice_vs/voice.txt`, `splice_tag.py` | narration; splicing the narrated end-card tag onto the voice (seed 512, -0.8 semitone) |
| `blender/vkit.py` | MPFB human kit (from `~/piplantri-short`): body, skin, hair, eyes, clothes geometry |
| `blender/chars.py`, `poses.py` | the 9 characters with fitted period costume; named poses |
| `blender/sheetlib.py`, `sheet1-3.py`, `compose*.py`, `checks.py`, `studio.py`, `run*.sh`, `build_sheet*.sh` | cast sheets and turnarounds for the approval gate |
| `blender/temple.py` | the set: temple from survey numbers, wall, 100 shrines, platform, lane, old town, trees, ground, haze |
| `blender/look.py` | v2 look: world-projected photo materials, cloud sky, painted houses, awnings, bunting (source of `world_kit`) |
| `blender/short.py` | the whole short as one camera: cast append, walk paths, poses, visibility, camera keys, light keys, props, off-screen hiding |
| `blender/clip_fix.py` | the aerial near-clip fix (now `world_kit.aerial_clip`) |
| `audio/` | original score instruments, SFX generators, DSP and the mix script; `cues.md` lists every cue |
| `grade/grade.py`, `finish.py` | finishing grade and the finish (now `scripts/tools/grade.py`, `finish_short.py`) |
| `chunk_motion.sh`, `draft_check.sh`, `render_range.py` | motion gate per render chunk, draft check, Colab JPEG render (now in `scripts/tools/`) |
