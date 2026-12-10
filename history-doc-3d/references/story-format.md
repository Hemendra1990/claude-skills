# docs/story.json

One file drives voice, timeline, captions, sound and shot ids. The demo in the template is a working example.

```json
{
  "title": "…",
  "lang": "or",
  "tags": { "dramatized": "ନାଟ୍ୟ ରୂପାନ୍ତର", "reconstruction": "ପୁନଃନିର୍ମାଣ" },
  "cast": {
    "narrator": { "voice": "narrator" },
    "aja":  { "name": "ଅଜା", "color": "#8A3B22", "look": "aja", "voice": "aja", "present": true },
    "king": { "name": "…", "color": "#C8341F", "look": "gajapati", "voice": { "voice": "<id>", "pitch": 1.0, "stability": 0.42 } }
  },
  "pronounce": { "୧୪୬୭": "ଚଉଦ ଶହ ସତଷଠି" },
  "watch": [ { "say": "ଅଜା", "reject": ["ଆଜା"] } ],
  "scenes": [ … ]
}
```

- `lang`: `or`, `hi` or `en`.
- `cast.<id>.voice`: a role name from the library `voices.json`, or an inline object. `look`: a key in `cast/looks.js`.
  `present: true` = a modern-day speaker, so no dramatisation tag.
- `pronounce`: replaced in the spoken text only. Put every year and unusual abbreviation here.
- `watch`: words that must never be written or heard.

## Scenes

| kind | fields |
|---|---|
| `card` | `card` ("ଭାଗ ୧"), `title`, `dur` (4.2), `chapter` (first scene only) |
| `narration` | `text`; optional `who` ("reader" for quotations), `cite: {text, source}` |
| `dialogue` | `who`, `text`, `mood` (amazed, mocking, puzzled, warm, knowing, whisper, laughing, angry, sad) |
| `breath` | `dur`: picture and sound only |

Optional on any scene (all times are seconds):
- `say`: spoken text that differs from the caption. `voice_mood`. `hold`: extra time after the line.
- `super`: **one string** for the place card, e.g. `"ପୁରୀ, ଓଡ଼ିଶା · ୧୪୬୭"`.
- `music`: `"march_theme"`, `"stop"`, or `{"cue", "at", "gain", "fade_in", "start"}` (`at` from scene start, `start` skips
  into the track, `gain` dB). `march_theme` opens very quietly for 5 s: add `"start": 5` when it must hit at once.
- `amb`: `"temple_crowd"` or `"none"`; persists until changed.
- `sfx`: `["war_drum@0.5"]` = 0.5 s after the scene starts; `"war_drum@0.5:-6"` also lowers it 6 dB.

Every scene has `shots`:

```json
{ "set": "veranda_today", "see": "Mili asks Aja", "action": "Mili points; Aja turns to her", "share": 1.0,
  "hits": [ { "s": "broom_sweep", "at": 0.3, "g": -5 } ] }
```

- `id` of a scene: letters and digits (S001). Shot ids become `S001_1`, `S001_2`, in order.
- `see`: what the viewer sees, matching the words. `action`: what moves or acts. Both are required.
- `share`: how the scene's time splits between its shots.
- `hits`: sounds for actions visible in that shot; `at` is seconds from the shot's start, `g` is dB.

## Writing targets
- 2.5-9 s per shot. Narration sentences under 28 words, dialogue lines under 16.
- About 0.42 s per Odia word plus 0.6 s per line.
- Sound beds for the whole film: `Library/doc3d/sound/sound.json` lists the music, ambience and effects there are. Add new
  files to `docs/sound.json` of the project (generate with ElevenLabs Music or SFX only if nothing fits, and disclose).

## References page (end of every film)
A `card` scene with `refs` draws a readable source list over its shot instead of a big title:
`{"id":"S900","kind":"card","title":"ସୂତ୍ର","refs":["Author, \"Title\", Publication, year", "..."],"dur":12,"shots":[...]}`
1 to 5 entries per card, `dur` at least 3 + 2 x entries. Use two cards (S900, S901) when there are more sources.

## Song scene (kind "song")
A finished recording played as one scene (a message song before the references). Fields: `audio` (the song file),
`vocals` (separated singing, e.g. `demucs --two-stems vocals`, used for lip tracks), `lufs` (default -14),
`lines`: `[{"t", "t1", "text", "who", "say"?}]` in seconds from the start of the song, and shots with `at`
(seconds into the song, rising from 0). Captions are the lyric lines; `say` spells out digits for the mouth shapes.
Time the lines locally (faster-whisper on the vocals stem) when the owner does not want a cloud service on the song.
Check the singer's pitch before deciding who mouths it: a man must not mouth a woman's voice.
