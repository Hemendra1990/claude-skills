# Sound (observed from stems of the five references)

| | References | Use here |
|---|---|---|
| Final loudness | -15.4 to -17.3 LUFS, range 3.5-4.5 LU, peak -0.1 to -1.3 dB | house master: -14 LUFS (Thanjavur mix), range 3-5 LU |
| Narrator | one deep male voice, median about 100-125 Hz, calm, 2.6-2.8 words/s, first word at 0.0 s | house narrator `ca2b8a4d` or the user's pick; ask engine and pace |
| Character voices | their own voices, by pitch: children 270-460 Hz, a shouting teen about 360 Hz, an old man 160-260 Hz, a major 78-109 Hz | one voice per speaking role; user picks by ear (A/B) before recording |
| Voice over bed | about 12-16 LU (stems leak; same method for all five) | 12 LU, matching our "BGM audible" rule |
| Bed | low and tonal: 70-81 % of its energy under 250 Hz, 79-87 % harmonic in four films (51 % in the gunfight film) | a drone or slow score that rises with the stakes, not a tune that competes |
| Bed onsets | 7-16 per 10 s | few effects on key actions; user rule 2026-11-23: do not add hits to fill a meter |
| Silence | none over 1 s except one 2.7 s music-only breath in one film | keep one breath before the last line if the story earns it |

Rules that follow:
- Effects belong to the picture's hard events: gunshot, door, lever, splash, fire burst, a crowd's gasp. One per beat at most.
- Under a spoken line, drop the bed 3-4 dB more; the lines are short and must not need captions to be understood.
- Own audio first: search `film-studio/scripts/audio_library.py` before making or downloading. Real recorded beds under
  vehicles and fire; credit Pixabay or Mixkit in YOUTUBE.md.
- Lip sync: mouths open on word groups in the references, not on phonemes. A three-shape mouth driven by the line's
  loudness envelope is enough at these shot sizes; hold the mouth closed outside the line.
