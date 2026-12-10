# YouTube kit (Gate 1 drafts it, Gate 8 finishes it). File: `YOUTUBE.md` in the film folder.

Packaging decides whether anyone sees the film. Draft it BEFORE the script (Gate 1): if the film cannot be sold in one image
and one line, change the film, not the thumbnail.

## 1. Title (3 variants for the A/B test)
- Under 60 characters, the curiosity gap plus a concrete noun ("Why Britain Wouldn't Pay the Man Who Solved Longitude").
- Each variant is a different promise, not a reworded one: (a) conflict, (b) mystery/object, (c) stakes/number.
- Must be paid off by the film; the payoff of the title's question lands by the final act, and its first half by 5:00.
- Rotate openings across uploads (anti_slop.md): not every title starts with "Why".

## 2. Thumbnail (3 variants, matched to the 3 titles)
- Built from OUR render or archive image (not a generic AI picture): one subject filling 40-60 % of the frame, high contrast,
  readable at 160x90 px. 2-4 words max, never repeating the title. Leave the bottom-right corner clear (duration badge).
- Deliver `thumb_A.png`, `thumb_B.png`, `thumb_C.png` at 1280x720 (< 2 MB) plus the image-generator prompt if a generator was
  used for compositing, and a 168x94 preview sheet to check phone readability.
- Upload through Studio's A/B Testing (Test & Compare) so the winner is chosen by watch time, not by guess.

## 3. Description
1. Two hook lines (shown above "more"): the question and the stakes, no hashtags.
2. Chapters from `edl.json` (00:00 first, at least 3, each 10 s+). Chapter names are questions or promises, not "Introduction".
3. "Sources" (primary first, as in FACTS.md), "Image credits", "3D asset credits" (CREDITS.md), "Music and sound credits".
4. Disclosure: AI narration voice; any generated music, SFX or Flow shots; 3D reconstructions are interpretations.
5. Links: the playlist, the related Short.

## 4. Upload settings
- Tags: 5-10 specific ones (topic, person, object, place, era); they matter little, but spelling variants help.
- Category: Education. Language: English. Captions: upload the English SRT. Altered/synthetic content box: tick only if
  realistic generated footage of real events/people is shown.
- Playlist: the long-video series playlist + the topic playlist. Pinned comment: one question that invites an opinion, plus the
  sources link.
- End screen (last 20 s): the best next long video + subscribe. Cards: the related Short at its topic moment.
- Related Shorts: set the long video as "Related video" on every Short about the same subject.

## 5. After publishing (Gate 9)
- 48-72 h: CTR, AVD, retention curve (0:30, 2:00, 5:00, end), traffic sources, top geographies. Spawn `film-analyst` with the
  Studio numbers; append lessons to `references/RETENTION_LOG.md`.
- If CTR < 4 % after 2,000 impressions (our working threshold, not a YouTube rule), change the thumbnail (A/B) before touching the title.
- Run `originality_check.py add ...` so the next film is checked against this one.
