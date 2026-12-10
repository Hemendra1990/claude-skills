# doc.json format

Paths are relative to the doc.json folder (or absolute, `~` allowed).

```json
{
  "title": "Why Britain's Oldest Floating Warship Was Made in India",
  "question": "Why was the Royal Navy's oldest surviving warship afloat built in Bombay, by an Indian?",
  "fps": 24, "w": 1920, "h": 1080,
  "cold_chapter": "Introduction",
  "voices": {
    "narrator": {"voice_id": "...", "stability": 0.5, "tempo": 1.0, "maxpause": 0.35},
    "reader":   {"voice_id": "...", "stability": 0.4}
  },
  "pronounce": {"Jamsetjee": "Jam-shed-jee"},          // replaced in the text sent to TTS only
  "asr_alias": {"jamshedji": "jamsetjee"},             // spellings Scribe may return
  "must_not_say": ["sank (in|during) (the )?battle", "HMS Asia"],   // regexes plan_check blocks
  "acts": [
    {"id": "cold", "beats": [ ... ]},                   // no "card" -> cold open
    {"id": "1", "card": "PART ONE", "title": "THE TEAK COAST", "chapter": "The teak coast", "motif": "bombay",
     "card_amb": "harbour", "card_sfx": ["boom@0.2"],
     "beats": [ ... ]}
  ]
}
```

## Beat

```json
{"id": "a1_3",
 "speaker": "narrator",                    // or "reader" (quotes) - any key of "voices"
 "text": "Bombay, 1736. ...",              // what is said and checked; "" or absent = VO-free beat
 "say": "...",                             // optional TTS-only text (e.g. spelled-out numbers)
 "src": ["F1.1a", "F1.3c"],                // fact ids in research/FACTS.md (required for narrator beats)
 "nosrc": true,                            // only for lines with no factual claim ("But that was not the end.")
 "lead": 0.35, "gap": 0.45,                // silence before / after the VO inside the beat (s)
 "hold": 9.0,                              // length of a VO-free beat (s)
 "shots": [ SHOT, ... ],                   // split the beat by "w" (weights) or "dur" (s); [] or absent = previous shot continues
 "super": "BOMBAY, INDIA, 1736"  |  {"text": "...", "at": 0.6, "dur": 4.5},
 "cite": "Journal of the Royal Asiatic Society, 1860" | {"text": "...", "at": 0.3, "dur": 6},
 "quote_text": "“This ship was built by a damned black fellow. A.D. 1800.”",
 "music": "bombay_theme" | {"cue": "bombay_theme", "at": 0, "gain": -2, "fade_in": 3, "start": 0} | {"cue": "stop"},
 "amb": "harbour" | "harbour:-4" | "none",  // persists to later beats until changed
 "sfx": ["adze@1.2", "boom@0.0:-6", {"s": "bell", "at": 3.1, "g": -4}]
}
```

## Shot

| kind | fields |
|---|---|
| `still` | `src`, `move` (push, pull, pan_l, pan_r, tilt_u, tilt_d, hold, none, or `{"from":[cx,cy,z],"to":[cx,cy,z]}`), `focus` [x,y] (0-1, where a push ends), `amt` (zoom, default 0.15), `fit: "contain"` (portrait on a blurred copy), `crop` [x0,y0,x1,y1], `layers` [{src RGBA, p}], `look` (archive / cg / none), `ease` (io / lin / in / out) |
| `doc` | as still, on a paper background (`paper: false` = blurred copy) |
| `seq` | `src` folder of PNG/JPG frames (or a glob), `in` (first frame), `seq_fps`, `speed`, optional `move` (pushes on top), `look` default cg |
| `video` | `src` mp4, `in_s` (seconds), otherwise as seq |
| `map` | see `scripts/mapkit.py` docstring: `view`, `route`, `route_u`, `labels`, `counter`, `style` (parchment / night) |
| `card` | `style` act / date / title, `text`, `sub` |
| `black` | nothing |

Common shot fields: `w` or `dur`, `tin` ("cut", "dissolve", "dip", or `{"kind":..., "d": s}`). The default is a
dissolve of 0.75 s between stills, maps and docs, and a cut into seq/video. The first shot of an act dips from black.
`tag`: "Reconstruction" shows the tag for the shot's first 4 s.

A beat's shots are split in order. A shot keeps running across later beats that have no `shots`, which is how a 15 s
CG hold sits under three narration beats.
