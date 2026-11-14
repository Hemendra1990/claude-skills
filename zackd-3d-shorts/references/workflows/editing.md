# Editing: what happens after Blender

Both tutorials leave Blender at this point and finish in CapCut desktop. This file records what they do. It is
the thinnest part of both tutorials: neither shows export settings in full, and neither treats sound with any
care.

**For this channel, the house pipeline outranks everything here.** Script and hook come from
`retention-story-short`; narration is the locked house narrator; sound comes from the channel's own library;
captions and scoring follow the short skills. Use this file to understand how the reference shorts are put
together, not as the way to finish ours.

## Tutorial 1 (2:29:37 to 2:35:15, obs unless marked)

1. **Script.** The narration text is shortened with a chat assistant.
2. **Voice.** The text is played in a cloud text-to-speech demo page (a "Chirp 3 HD" voice, speed 1.00, pitch
   0.00) and captured by screen recording.
3. **Assemble.** In CapCut, the rendered mp4 goes on the track above the recording. The voice is trimmed to the
   speech.
4. **Fit.** The voice ran 17 s 21 frames against 12 s 2 frames of picture, so the middle sentence was cut out.
   The picture was not extended.
5. **Captions.** Auto captions, then a caption template. Font after the template: a bold italic sans, size 17,
   white. Five captions result.
6. **Grade.** A filter (which one is hidden by a jump cut) and an adjustment layer with Saturation +17.
7. **Export.** 1080p, H.264, mp4, 30 fps.

No music and no sound effects are added on screen.

**What went wrong (obs).** A caption misheard a word. Deleting the reference clip also deleted the new caption
track, so the finished short's captions differ from the style set on screen. Saturation was remembered only at
the export dialog. The render was 24 fps and the project 30 fps.

**The lesson worth keeping (mine).** The voice was written and recorded after the animation and did not fit it.
Time the narration first and derive shot lengths from it.

## Tutorial 2 part 8 (5:54 to 11:40, obs unless marked)

1. **Convert.** Each shot's PNG folder becomes an mp4 in Blender's Video Sequencer (see `rendering.md`). Blender
   is used only as a converter here.
2. **Project.** New CapCut project, 30.00 fps, 9:16.
3. **Voice.** Text to speech with a library voice, generated in two halves because the tool refused the whole
   script at once. 33 s 21 frames.
4. **Assemble.** The seven clips in story order. Lengths (seconds:frames): 06:00, 05:00, 05:00, 05:00, about
   03:10, 11:10, 06:20. Total 42:10 before trimming, 41:21 finished.
5. **Cut voice to picture.** The narration is split at phrase ends and each piece is slid to the start of its
   shot; shots are trimmed to fit. Five voice pieces remain.
6. **Sound.** Library sound effects found by search (an engine sound at -15.1 dB is the one level shown), a
   music clip with volume keys under one shot, one visual effect added because a camera shake was forgotten in
   Blender (said 10:15).
7. **Finish.** Straight cuts, no transitions, no caption track. Export is never shown.

The music clip in that timeline carries the name of a commercial film song. Do not copy that choice.

## What the two edits have in common (inf from both)

- Straight cuts only. All movement is inside the shots.
- One narrator voice running the whole length, split so each phrase starts with its shot.
- Shots are trimmed to the voice, not the other way round, at the edit stage.
- The Blender renders arrive with their look finished. Grading in the editor is slight (a saturation lift) or
  absent.
- Total length: 12 s and 41 s.

## What is not in either tutorial (unk)

Caption styling in the finished shorts, sound design, music choice and mixing levels, loudness targets, hooks,
thumbnails, titles, and every export setting beyond resolution, codec and frame rate. For all of these, use the
channel's own skills and measurements.

## Handing a finished shot to the house pipeline (mine)

Each shot leaves this skill as `scene N.mp4`: 1080 x 1920, H.264, yuv420p, the project frame rate, no audio,
with a known frame count. Check each one with `ffprobe` before the edit, and keep the PNG sequences until the
short is published so a single frame can be re-rendered.
