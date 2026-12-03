# plan.json

Times in seconds; positions as fractions of the frame. Full working example: `templates/example_plan.json` (the 20 s proof).

```json
{
 "fps": 30, "width": 1920, "height": 1080, "target_min": 8,
 "backgrounds": {
  "street": {"horizon": 0.6, "actorTint": [1.0, 0.94, 0.84]},          // layers read from F/layers/street/
  "street_night": {"horizon": 0.6, "actorTint": [0.62, 0.74, 0.92]},
  "hero1": {"video": "flow/hero1.mp4"}                                   // optional Flow clip, no depth
 },
 "cast": {"ravi": {"shirt": "#3D7DF2", "hat": "cap", "hatColor": "#E8413C", "scale": 1.1}},
 "music": [{"file": "/abs/path/theme.wav", "start": 0, "end": 120, "gain": 0}],
 "shots": [
  {"id": "s001", "start": 0, "end": 2.2, "bg": "street", "line": "This is Ravi.",
   "cam": {"move": "arcR", "amt": 1, "shake": 0},
   "actors": [{"id": "ravi", "keys": [
      {"t": 0, "x": 0.16, "y": 0.9, "pose": "walk", "expr": "happy"},
      {"t": 2.2, "x": 0.46, "y": 0.88, "pose": "wave", "expr": "happy", "dir": -1}]}],
   "fx": ["dust"], "trans": "cut",
   "amb": "/abs/path/birds.wav", "sfx": [{"t": 0.1, "file": "/abs/path/footsteps.wav", "gain": -8}]}
 ]
}
```
- `trans`: cut (default), whip (7-frame blur slide), flash (white), fade (from black; use at chapter / time jumps).
- `fx`: rain snow dust leaves embers sparkle bubbles (deterministic, parallaxed).
- `grade`: optional CSS filter string for the whole shot.
- Shots must tile the timeline (check: no gaps/overlaps), none over 8 s, 10+ shots per first 30 s, <=25 % `hold`.
- Files written by resolve into props.json: per background `dir` + `layers`; per key `band` + `z`; per track `occ`; plus
  `frames`, `captions` (captions.json), `chapters` (titles from script.txt), `mouth` (mouth.json) when present.
