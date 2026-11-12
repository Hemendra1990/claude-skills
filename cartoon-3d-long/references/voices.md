# Voices: one narrator, a few characters, lip-sync

All voices come from VoiceStudio (`/Applications/VoiceStudio.app`, API on `localhost:3900`; check `curl localhost:3900/health` and ask
the user to open the app if it is down). Only our own synthetic voices: never clone a real person.

## Narrator
English default: the locked profile **"Shorts Narrator Bright Locked (EN)"**, id `ca2b8a4d`, seed 512. Hindi only when asked:
`6c838cac` (Deepak Locked, speed 0.85). Speed 0.95 gave 3.6-3.8 words a second on the hedge short. The producer has disliked slow
dialogue before, so stay at 3.3-3.8 words per second while speaking (voice_cast.py prints it). Narrator lines of 10+ words:
very short lines can come back as noise.

## Character voices (design once, lock, reuse)
A design voice re-rolls the speaker on every generation, so each character gets a locked clone:
```
PY=~/.cache/retention-short-venv/bin/python; S=~/.claude/skills/cartoon-3d-long/scripts
$PY $S/make_character_voice.py audition --name hume --instruct "male, middle-aged, low pitch, british accent" \
    --text "A wall of thorns, fourteen feet thick. Nothing will get through." --seeds 4
# play voices/hume/sample_*.wav to the producer (part of the approval gate), then
$PY $S/make_character_voice.py lock --name hume --seed 1042
```
`lock` writes `voices/cast.json`; add the narrator entry by hand: `"NARRATOR": {"profile": "ca2b8a4d", "seed": 512, "speed": 0.95}`.
Give characters clearly different pitch and accent from the narrator and each other (a deadpan animal low and slow, a boastful
officer brisk). Keep the profile ids in the video's notes and in memory so a series reuses the same voices.

## Recording the script
`script.txt`: one take per line, `SPEAKER: text` (no prefix = NARRATOR), `# CHAPTER n: title` between chapters. Numbers spelled as
words, hyphenated words unhyphenated, lines start on a strong word, questions rewritten as statements when a line pitches up.
```
$PY $S/voice_cast.py script.txt voices/cast.json voice
$PY $S/voice_cast.py script.txt voices/cast.json voice --only 12,40        # re-roll lines; --bump 2 for the next seed
```
It generates each line, squeezes pauses, checks the squeezed take word for word with Whisper (numbers ignored), retries drifting
lines with new seeds, levels every line to the same loudness, assembles (60 ms between narrator lines, 180 ms at a change of
speaker, 0.7 s between chapters), and flags any line more than 1.5 semitones off its speaker's median. Re-roll every flagged line.
Outputs: `voice.wav`, `stem_<SPEAKER>.wav`, `words.json` (with speaker), `lines.json`, `chapters.json`, `report.txt`.

## Lip-sync
`$PY $S/lipsync.py voice src/videos/<name>/mouth.json` writes one mouth value per frame per speaker. In story.ts:
`import MOUTH from "./mouth.json"; ... mouth: (MOUTH.speakers.HUME ?? [])[f] ?? 0` on that character's pose. The rig draws the
open mouth from 0..1 (`mouthRig`). Speakers face the camera during their line, and the camera holds them big enough for the mouth
to read (head at least 1/8 of frame height).

## The voice reel at the gate
Before the full script is recorded, the producer hears: the first 60 s in the narrator's voice and one audition line per character.
Film 8 reached its final render before anyone heard a voice and the producer disliked it; every shot was already timed to it.
