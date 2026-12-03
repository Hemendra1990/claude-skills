# Study: five true-hero-story shorts of the reference channel (2026-11-27)

Private study. The channel name stays out of published work; its stories, scripts, characters and shots are never reused.

Grades: **observed** = measured or read this session. **inferred** = follows from observed data by stated reasoning.
**speculation** = plausible, no evidence.

## How it was done
- Source files: five mp4s the user supplied (four 720x1280, one 1080x1920). They are **24 fps** (23.976 or 24.0), not 30,
  so "every frame" means 11,514 native frames, all extracted at 360x640 and measured.
- Per frame: frame difference, sparse optical flow with a RANSAC similarity fit (camera move), colour stats, caption mask.
- Transitions: ffmpeg scene score, then every-frame strips at each candidate, read by eye.
- Beat logs: one analyst per video read 4 fps contact sheets plus every-frame strips at each transition
  (`references/shotlogs/*.md`, 190-230 lines each, frame indexes on every claim).
- Sound: Demucs stems (voice / everything else), EBU R128 loudness, pYIN pitch per line, faster-whisper large-v3-turbo words.
- Maker's own pages: channel page and studio site, read in the browser.

## The premise that was wrong
The request called these "3D environments" with "character rigging". They are not. **observed:** the maker's site labels
the work "AI FILM" and lists the tools: Midjourney, Seedream, ChatGPT and Nano Banana for images; ComfyUI, Seedance,
Minimax and Kling for video; Premiere and After Effects for the edit (Cinema 4D and Blender are also listed).
**observed in frames:** costume and prop drift inside what plays as one move (a jacket turns from green to yellow plaid, a
brake lever is three different objects, bandages move from upper arm to forearm), cloned crowd faces, a clock with three
hands, garbled in-world lettering ("SALCON", "BII / H'NTS"), captions that keep speech-recognition errors.
**inferred:** generated clips of roughly 2-15 s, style-locked by reference images, joined in an edit on hidden cuts, with
automatic captions. Which model made which shot, and how lips were synced, is **not established**.

So there is no rig to copy. What can be copied is everything a viewer actually receives: the story formula, the beat
rate, the camera grammar, the two-colour light, the inked flat look, the captions and the mix. That is what this skill holds.

## Per-video data (observed)
| | Medal | Burned | Killer | Orphans | Soldier |
|---|---|---|---|---|---|
| Views on 2026-11-27 | 382K | 27K | 1.8M | 658K | 25K |
| Seconds | 85.4 | 97.0 | 105.5 | 87.1 | 105.0 |
| Words (all speech) | 234 | 255 | 289 | 225 | 291 |
| Words per second of runtime | 2.74 | 2.63 | 2.74 | 2.58 | 2.77 |
| First word at | 0.0 s | 0.0 s | 0.0 s | 0.0 s | 0.0 s |
| Picture after last word | 0.52 s | 0.53 s | 0.43 s | ~2.9 s | 2.05 s |
| Pauses over 0.6 s | 1 | 0 | 0 | 4 | 1 |
| Lines spoken by characters | 6 | 6-7 | 3 | 2 | 4 |
| Beats (new compositions) | 51 | 65 | 70 | 48 | 61 |
| Beats per 10 s | 6.0 | 6.7 | 6.6 | 5.5 | 5.8 |
| Visible hard cuts | 7 | 8 | 14 | 9 | 11 |
| Hidden cuts | 7 | 13 +/-3 | 6 | 8 | 9 |
| Beats reached by camera move alone | 36 | 42 | 49 | 28 | 40 |
| Longest unbroken take | 14.2 s | 11.2 s | 14.3 s | 9.7 s | 11.8 s |
| Camera moving, % of frames | 71 | 66 | 74 | 76 | 72 |
| Longest still picture | 0.08 s | 0.04 s | 0.04 s | 0.50 s | 0.08 s |
| Mean brightness (0-1) | 0.40 | 0.37 | 0.41 | 0.48 | 0.41 |
| Mean saturation (0-1) | 0.45 | 0.46 | 0.45 | 0.38 | 0.34 |
| Ink-line pixels % | 3.1 | 1.7 | 2.0 | 2.3 | 0.9 |
| Flat-fill pixels % | 51 | 49 | 52 | 54 | 47 |
| Warm + cool share of coloured pixels % | 94 | 95 | 94 | 97 | 97 |
| Caption centre, % of height | 80.5 | 78.4 | 80.2 | 80.5 | 80.4 |
| Frames carrying a caption % | 93 | 93 | 88 | 87 | 93 |
| Mix loudness LUFS / range LU / peak dB | -17.2 / 3.8 / -0.9 | -16.6 / 4.1 / -0.7 | -17.3 / 3.5 / -1.3 | -16.7 / 3.5 / -1.3 | -15.4 / 4.5 / -0.1 |
| Voice stem LUFS | -20.5 | -20.0 | -20.6 | -19.9 | -18.8 |
| Bed stem LUFS (music + effects) | -34.1 | -34.3 | -33.8 | -36.3 | -31.0 |
| Bed energy under 250 Hz % | 73 | 71 | 70 | 70 | 81 |

Channel on 2026-11-27: 20.6K subscribers, 11 shorts listed, views 25K to 1.8M, median 382K. The two biggest (1.8M, 1.7M)
are a revenge story and a "he fed his own killers" story; the two smallest of the five studied are the two war/fire
tragedies. Five to eleven videos cannot rank topics: **speculation** only.

## Findings ledger
| Claim | Grade | Evidence | What would change it |
|---|---|---|---|
| A new composition every 1.5-1.8 s | observed | 48-70 beats, five logs | a different beat definition |
| Two thirds of beats arrive by camera move, not by cut | observed | 60-71 % in five logs | hidden stitches inside moves counted as cuts |
| Visible cuts are rare (0.8-1.3 per 10 s) and mark a new place, a time jump or a new speaker | observed | five logs | |
| Scene joins hide in a whip, a foreground wipe, a flash, or a push into something that fills the frame | observed | 6-13 per video, frame indexes in the logs | full-resolution check of the smear frames |
| The camera almost never rests | observed | moving on 66-76 % of frames, longest still 0.04-0.50 s, 0-2 % dead seconds | a tracker with a different threshold; compare only with this tool |
| The picture shows the spoken noun or verb, usually a few frames early | observed | 13/14, 16/18, 14/15, 19/23 phrases literal | |
| A character line always shows the speaker, face readable, within 0-8 frames; no listener reaction shots | observed | all 21 spoken lines in the logs | |
| The lead's head design never changes; costume changes mark chapters | observed | soldier and killer logs | |
| Two-colour scheme: peach-orange light against blue-violet shade, never grey shadows | observed | 94-97 % of coloured pixels in the two families; five logs | our two test shorts also score 95-99 %, so this check alone does not prove the look |
| Characters: flat fills, thin even black line, hatch ticks, one shadow tone; backgrounds softer, with depth blur | observed | full-resolution stills | |
| Narrator is one deep male voice, about 100-125 Hz median | observed | pYIN on the voice stem; stems leak, so +/-10 Hz | |
| Characters have their own voices | observed by pitch | spoken lines 160-460 Hz (children, shouting) and 78-109 Hz (the major) against the narrator | nobody listened; pitch only |
| Voice sits 12-16 LU over the bed | observed, approximate | stems; Demucs leaks, same path for all five | |
| The bed is low and tonal: a drone or slow score, 70-81 % of its energy under 250 Hz | observed | band split of the bed stem | |
| Hook formula (person mid-act, present tense, a number by sentence two) | observed | 5 of 5 transcripts; `zelva_lint.py` passes 4 of 4 tagged transcripts | |
| The format causes the views | **not established** | no retention curves, 5 videos | Studio data from our own uploads |

## What did not survive, or stays open
- **"30 fps":** the files are 24 fps.
- **"3D with rigs":** see above.
- **A caption per word:** cards hold 1-4 words (mean about 2.5); only very short lines get one word.
- **Title cards:** one video shows two small text lines for 2.7 s; the other four have no text but captions. No end cards,
  no fades, no call to action in any of the five.
- **Lip sync quality:** mouths open on word groups; frame accuracy could not be judged at this resolution.
- **Hit versus miss inside the five:** not analysed; n is too small.
- **Soldier video numbers** come from a log whose analyst stopped at the usage limit right after writing it; the file is
  complete (nine sections) but had no hand-back check.

## What our own-3D look test showed (2026-11-27)
`references/lookdev/reference_vs_ours.jpg`: reference frame, our medium shot, our close-up. Built with
`scripts/lookdev_test.py` in Blender 5.2.2 EEVEE, 7 s per 540x960 frame on this Mac.
- **Works:** flat fills, even black ink line, hard-edged peach sun patches on a blue-violet room, warm rim on shoulders.
- **Does not match yet:** the character. An MPFB human with big-head, wide-chest scaling reads as an inked cartoon, but
  not as the reference's caricature (no blush, no stubble, realistic eyes, face lost in shade). Hatch ticks read as
  blotches at scale 70. Nothing here has been animated. No full short has been built with this skill.
