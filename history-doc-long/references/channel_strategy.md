# Channel strategy (from the 2026-11-24/25 review with the owner)

Read this before Gate 0 of any long video. Update the dated sections when YouTube Studio numbers change.

## Where the channel stands (YouTube Studio, read 2026-11-24)
- Channel "Whyalaya" (was Katoon, id UCJr802HvLYNZTKzLHQIgsxw). 1,786 subscribers. 66 Shorts + 1 long video.
- Views took off on 10 Nov 2026: 41K a day, a peak of 6.65 lakh on 17 Nov, then about 2-3.7 lakh a day.
  The 28-day total of 43 lakh is the whole 90-day total. Watch time 30.8K h (almost all Shorts).
- Audience: 74.7 % India, 4.9 % US, 1.7 % UK. 80 % male, mostly 18-44. 96-97 % new viewers, 0 % regular
  viewers, 0.3 % of watch time from subscribers, about 1 new subscriber per 2,500 views. **Nothing brings viewers back.**
- Hits are India place + British/king/legend twist Shorts (Irula 8.3L, Howrah 7.2L, Dharmapada 5.0L, Lingaraj 2.7L,
  Puri 2.2L, Trincomalee Short 2.1L). Science-led and non-India Shorts stay under 25K.
  The hit rate fell as uploads went to 3-5 a day: Nov 16-17 gave 3 of 7 over 1 lakh; Nov 19-23 gave 1 of 15 (median about 20K).
- **Not monetized.** Earn page (data as of 19 Nov): fan-funding tier needs 500 subs + 3 uploads + 3M Shorts views
  (or 3,000 watch hours) in 90 days; the ads tier needs 1,000 subs + 10M Shorts views in 90 days or 4,000 watch hours.
  The channel had 1.7M qualified Shorts views and 0 qualified watch hours. Estimate: fan-funding tier near the end of Nov 2026;
  the ads tier needs about 1.5-3 lakh views a day held into Jan 2027.
- YPP review risk: the July 2025 "inauthentic content" rule (mass-produced or repetitive videos are not monetized; AI is
  allowed). Our risks: duplicate topics (two Kedarnath boulder Shorts on 23 Nov), one title template, a high posting rate.

## The first long video (HMS Trincomalee, yq0-86YELOw, published 23 Nov 2026)
- 40 h in: 167 views, 1.0K impressions, CTR 3.8 %, AVD 2:25 (20 %). Retention 62 % at 0:30, 43 % at 2:57, 30 % at 4:57,
  then flat at 30 % to the end. **The leak is the first 5 minutes; whoever reaches minute 5 finishes.**
- Diagnosis: a weak small-figure thumbnail, a title copied from the Short (no new promise), and an audience that only watches Shorts.
- Fixes done 2026-11-24: new title "Why This Indian-Built Warship Outlived the British Empire"; new thumbnail (big face of the Parsi
  builder, "STILL AFLOAT", 1817, crumbling empire map), swapped directly with no A/B test, so title and thumbnail effects are mixed;
  related-video links from the Trincomalee, Dharmapada and Irula Shorts. Howrah still links to the Viking Short (owner to decide).

## Decisions for long videos (owner, 2026-11-25)
1. **Audience: USA, UK and other non-India countries.** English, Western reference points, a British or American narrator.
2. **Target: average view duration of 5:00 or more** (about 38-42 % of a 12-14 minute film).
3. **Topic by demand.** "Give me a video idea for long form" means: spawn `doc-topic-scout` (Gate 0). No topic by gut feel.
4. **Blender for environments.** Sets are built in Blender (Colab L4 + Mac); assets from Sketchfab, Poly Haven, BlenderKit,
   Smithsonian and other free sources, with licences checked.
5. **Camera and storytelling come first.** Specialist agents: cinematographer, environment artist, mechanism (exploded-view)
   artist, story architect, packaging lead and an independent originality reviewer.
6. **Exploded views** whenever the narration describes how a thing works or what it is made of.
7. **No AI slop, no repetition.** Every video passes the originality gate (`originality_check.py` + reviewer) so the channel
   respects the YPP "inauthentic content" rule. Rules only: published videos are left alone.
8. **Google Flow only when necessary** (300 credits per film at most, user rule 2026-11-23): shots Blender cannot do in time.
   Music and SFX: free libraries first; generate (Flow / ElevenLabs) only when nothing suitable is free.
9. **Packaging is the most important deliverable:** a full YouTube kit (title variants, thumbnails, description, chapters,
   tags, pinned comment, end screen, cards, playlist) is a gate, not an afterthought.
10. Voice: ElevenLabs; if ElevenLabs fails, VoiceStudio (engine=omnivoice). Blender host: Colab L4 + Mac.

## What was rejected and why
- Starting a new "Post-Mortem" tech channel (another chat's idea): its key numbers (OutlierKit 3.1 %, TubeMind niche scores)
  could not be verified, and the same topics are already covered by big channels (Fireship, freeCodeCamp). Test any new
  niche inside the existing channel first.
- Odia-language videos: Odisha topics already win in English; narrating in Odia would shrink the audience.
- Deleting weak Shorts: they still count toward YPP; deleting them would push monetization back.

## Open questions (decide with data)
- **One channel or two?** 75 % of today's viewers are in India and watch Shorts. YouTube first tests a new long video on
  the channel's existing audience, so Western long docs may start slowly here. Re-check after 3 long videos: if US/UK stays
  under 25 % of long-video views, consider a separate channel for Western long-form. This is a one-way door; ask the owner.
- Does the new Trincomalee packaging lift CTR above 3.8 %? Re-check 48-72 h after 24 Nov.
- Shorts Series and playlists: 7 playlists created 2026-11-25 (Odisha, British in India, Temples, Palaces & Forts,
  Bridges/Trains/Roads, Animals, Weird Science). Watch whether "returning viewers" rises above 0 %.

## Disk
- 2026-11-25: render leftovers from the week of 17-24 Nov deleted (89.5 GB freed; log in `~/claude-cleanup-logs/`).
  Final masters, scripts, voices, .blend sets and models were kept. Clean leftovers again after each published film.
