# How history documentaries are made: craft notes for our long-form skill

This is research for an 8-15 min YouTube history documentary. The toolkit is ElevenLabs narration, Blender 3D reconstructions, public-domain paintings, maps and photos with Ken Burns moves, and motion graphics. The first film is HMS Trincomalee, built in Bombay in 1817 by the Wadia shipbuilders. Compiled 2026-11-22.

**Labels:**
- **[src]**: from a page that was fetched and read.
- **[snippet]**: from a search-engine summary of the page, which was not opened in full. These are weaker.
- **[measured]**: our own measurement this session (section 0).
- **[convention]**: craft convention (unsourced). This is our judgement.

---

## 0. Our measurements (benchmark set)

No published average shot length (ASL), narration density or loudness figure for history documentaries turned up. Stephen Follows reports only that documentaries have the fewest shots of any genre, 491 per film on average, with no seconds-per-shot figure ([src](https://stephenfollows.com/many-shots-average-movie/)). So we measured the first 15 minutes of 7 videos (the whole video when shorter).

Method:
- **Words per minute and voice-over (VO) density.** From YouTube captions. For auto captions, word onsets are merged into speech spans, and a gap over 1.0 s counts as non-VO. For hand-made captions only the word count is reliable, because caption boxes stay on screen through pauses.
- **Shots.** ffmpeg scene detection at threshold 0.3, then a check by eye on contact sheets of 1 frame every 2 s for the first 120 s. Scene detection undercounts dissolves by about 2x on painting-led films, and cannot split continuous map moves.
- **Loudness.** ffmpeg `ebur128`, integrated over YouTube's delivered audio.

| Video (full length) | WPM over runtime | WPM while speaking | VO density | First word | Median shot / ASL | Loudness I / LRA |
|---|---|---|---|---|---|---|
| HISTORY, "Greatest Unsolved Mysteries Ever" (48 min, interviews + B-roll) | 131 | 166 | 79% | 0.3 s | 3.6 s / 4.4 s | -24.0 LUFS / 3.9 LU |
| Timeline, "Bismarck's Final 24 Hours" (47 min, TV doc: veterans + archive + CG) | 105 | 177 | 59% | 7.3 s | 3.2 s / 5.6 s | -22.6 / 7.9 |
| Ken Burns, *The Civil War* ep. 1 (upload, 99 min) | no captions | – | – | – | 8.8 s / 17.0 s | -22.5 / 8.3 |
| Fall of Civilizations, "Roman Britain" (64 min) | 137 (manual captions) | – | – | 9.4 s | 7.7 s / 9.8 s | -17.6 / 5.1 |
| Epic History, "Napoleon's Greatest Gamble" (27 min, paintings + CG + maps) | 100 | 166 | 60% | 1.4 s | about 8-10 s by eye (detector misses dissolves) | -10.9 / 3.2 |
| Kings and Generals, "Operation Barbarossa" (66 min, animated maps) | 176 | 189 | 93% | 11.4 s | continuous map moves | -17.3 / 3.2 |
| Armchair Historian, "China's War Against India, 1962" (12 min, animation) | 153 | 158 | 97% | 0.4 s | 7.6 s / 10.7 s | -15.9 / 2.0 |

Notes on the table:
- All measurements cover the first 15 min of each video, or the whole video when shorter.
- "VO density" is the share of runtime inside speech with pauses under 1 s. It needs auto captions.
- Loudness is YouTube's served file. YouTube turns loud files down at playback and never turns quiet ones up.

What the set shows:
- **Narration runs at 158-189 wpm while speaking in all 5 videos with auto captions.** TV-style films (Timeline, Epic History) get breathing room by *stopping* the narrator, about 40% of the runtime without VO, not by slowing the voice. YouTube map channels talk for more than 90% of the runtime.
- **There are two shot-length families.** Interview and B-roll TV (HISTORY, Timeline) has a median of 3-4 s. Still, painting and CG films (Burns, Fall of Civilizations, Epic History) have a median of about 8-9 s per image, each image moving.
- **Openings of the measured films:**
  - Burns: a ~25 s hold on one present-day landscape (cannon silhouette at sunset).
  - Fall of Civilizations: a faceless close-up of a hand writing with a quill, then the manuscript with the translated poem as on-screen text.
  - Timeline: a ticking timestamp card ("May 26th 1941 05:59:57"), then a CG battleship at sea.
  - Epic History: a CG ship at sea, then a full-screen "FEBRUARY 1815" card.
- **Epic History is the benchmark closest to our film.** Its two most-viewed of its last 60 uploads are "3D Guide to an 18th century Ship-of-the-Line" (53 min, 8.6M views) and "Nelson's Battles in 3D: The Nile" (30 min, 3.7M) [measured: yt-dlp channel listing]. Trincomalee is a sailing frigate of exactly that era.

---

## 1. Story structure

**Cold open.** "Commercial television documentaries usually begin with a short scene known as a pre-title tease" ([snippet, Billinge, *Practical Guide to Editing Documentary*](https://www.taylorfrancis.com/chapters/mono/10.4324/9781315233123-2/starting-edit-sam-billinge)). Every measured film opens on its hero subject or a dated moment, not a logo, except Burns's 4 s company card [measured].

**Act breaks.** These are a legacy of commercial breaks.
- A CNN one-hour history series was planned as 6 acts around the break points, about 30 script pages an hour. Its writer: "I always want an act to end strong, but I also want to begin an act strong" ([src, Script Magazine](https://scriptmag.com/filmmaking/documentaries-use-scripts-too)).
- Unscripted TV names the parts: the "act out" is the climax before a break, the "act in" is the first scene after it, and a "reset/recap" is a quick VO run to re-orient viewers ([snippet, ProVideo Coalition](https://www.provideocoalition.com/the-reality-of-unscripted-television-editing/)).
- Breaks "typically coincide with mini-cliffhangers or turning points" ([snippet, Fiveable](https://fiveable.me/tv-studies/unit-12/narrative-techniques-specific-television/study-guide/h3bwm2Ncw9paOl3j)).
- YouTube has no breaks, but every act-out is still a moment where a viewer might leave. Keep the act-outs and drop recaps, except one 1-line reset after the midpoint [convention].

**The driving question.** Bernard's *Documentary Storytelling* frames structure as "a series of questions, or a hypothesis" shaped into "a compelling beginning, an unexpected middle, a satisfying end." It also says three acts are not required ([snippet, IDA review](https://documentary.org/node/34719)). Ours: *why does Britain's oldest floating warship carry Indian teak and an Indian builder's name?* [convention].

**Act proportions.** "The three acts should not be equal in length… the second act should be the most substantive… and the third act the shortest" ([snippet, Open Book Publishers](https://books.openbookpublishers.com/10.11647/obp.0255/ch20.xhtml)).

**Character-led history.** Burns tempered the third-person narration with "a chorus of first-person voices": letters, diaries and telegrams. The first-person voice "says that those events occurred to… real people" ([snippet, NEH Humanities](https://www.neh.gov/humanities/2015/septemberoctober/feature/the-civil-war-ken-burns-reinvented-the-television-history-d)). Our lead is the Wadia master builder (Jamsetjee Bomanjee), and the ship is the second character [convention].

**One organising theme.** On Burns's *The American Revolution* (2025), episode 1 was organised around one word, "Unity," which decided what to cut. The opening was rebuilt only after 3-4 episodes were assembled ([src, Art of the Cut](https://borisfx.com/blog/aotc/art-of-the-cut-the-american-revolution/)). So write the cold open last.

**Chronological, bookend or three-act.**
- War and empire channels run strictly chronological, with a persistent date box (Kings and Generals) or date cards (Epic History) [measured].
- HISTORY's segment opens on a 2007 discovery, then goes to the deep past: a bookend [measured].
- For Trincomalee, use a bookend. Hartlepool today, then Bombay 1815-17, the voyage, the reserve years and the rename to *Foudroyant*, then back to Hartlepool [convention].

**Ending.** Return to the opening image, now understood differently. Give one emotional fact, then one present-day line, with no summary [convention]. Burns's editor reports scenes that "open or close on voice alone," with the music stripped ([src](https://borisfx.com/blog/aotc/art-of-the-cut-the-american-revolution/)).

---

## 2. Narration writing

**Rate and density.**
- Videomaker times narration at "130 words = 60 seconds" ([src](https://www.videomaker.com/article/f8/1798-narration-writing/)). Voices.com prices work at 150 wpm ([snippet](https://www.voices.com/tools/workload_calculator)).
- The measured films speak at about 150-190 wpm while talking, which gives about 100-175 wpm over the runtime [measured].
- **Budget about 115-125 words per minute of runtime,** so 12 min is about 1,450 words. This is inferred: about 166 wpm while speaking times about 70% VO density, midway between the two families.

**Breathing room.**
- Hold narration "at least four or five seconds into each scene" and leave a "four or five second cushion at the end" ([src, Videomaker](https://www.videomaker.com/article/f8/1798-narration-writing/)).
- Timeline and Epic History have 14-31 silences longer than 3 s in 15 min, the longest 14-23 s [measured].
- Burns asked for "breathing room" in the opening ([src](https://borisfx.com/blog/aotc/art-of-the-cut-the-american-revolution/)).

**Sentences.**
- "Keep your sentences short." "Use contractions liberally." "Don't be afraid of silence" ([src](https://www.videomaker.com/article/f8/1798-narration-writing/)).
- Write VO "a bit short of the time limit," because stretching is easier than cutting (same source).

**Show, then tell.**
- The picture shows what happens and the narrator says why ([snippet, Videomaker](https://www.videomaker.com/article/f5/7356-writing-effective-narration/)).
- Burns's editor picked images "to add a layer beyond the narration, not to illustrate it 'see and say' style." A tar-and-feathering scene was held on "a dripping icicle" ([src](https://borisfx.com/blog/aotc/art-of-the-cut-the-american-revolution/)).

**Tense.** No broadcaster rule was found.
- The historical present suits "a scene or moment and an individual acting in it," but switching tense disorients ([snippet, jsomers](https://jsomers.net/blog/historical-present)).
- A BBC critic notes presenters using the past tense for the overview and the present for scenes ([snippet, inkl](https://inkl.com/news/i-love-history-programmes-but-there-s-one-trend-that-makes-my-blood-boil)).

**Primary-source readings.**
- *The Civil War* used more than 40 actors reading period writings against David McCullough's narration ([snippet, NEH](https://www.neh.gov/humanities/2015/septemberoctober/feature/the-civil-war-ken-burns-reinvented-the-television-history-d)). Burns calls the narrator-and-voices interplay "a kind of breathing" (same source).
- Fall of Civilizations credits readers in Arabic and in reconstructed ancient Egyptian ([snippet, Apple Podcasts](https://podcasts.apple.com/us/podcast/id1449884495)). It shows the poem's translated text on screen over the manuscript [measured].

**No expert interviews.** Fall of Civilizations, Kings and Generals and Epic History use none in the measured segments. Their authority comes from the narrator, primary-source readings, document crops and maps [measured]. Burns's editor puts an expert on camera only when they talk "for 20 seconds straight," or for a line the audience must carry forward ([src](https://borisfx.com/blog/aotc/art-of-the-cut-the-american-revolution/)). For us, that slot becomes a **document insert**: a crop of the real ledger, plan or letter, read in a second voice, with the source on screen [convention].

---

## 3. Camera language

**Ken Burns moves.**
- Burns treats a still "in much the same way that a filmmaker would a long shot": medium shot, close-up, pan, tilt, reveal. "You tilt down from a face and find out that there's a gun stuck in a waistband."
- Moves should be "slow and deliberate" and reveal "something new," sometimes stopping so viewers can "drink it in."
- He rejects "moving in and out" as "the seasickness of imagery": "any movement… if it doesn't have meaning, it doesn't have a place."
- Source for all three: ([src, Poynter](https://www.poynter.org/news/meaning-motion-ken-burns-and-his-effect)).
- In practice the move rests on whoever the narrator names. It can open close on one figure and widen to reveal the next ([src, Wikipedia](https://en.wikipedia.org/wiki/Ken_Burns_effect)).
- Measured holds: Burns about 10-14 s per still in the opening, Epic History about 8-10 s per painting. Epic splits hero paintings into **parallax layers** (2.5D) rather than flat zooms [measured: contact sheets]. Scale change per move is not sourced; we use 10-25% with eased curves [convention].

**No photographs before 1840: our exact situation.** For *The American Revolution*, with "no archival, no photos," the team used maps, reenactments and paintings. It also commissioned new images because period portraits of Native and Black Americans were caricatures ([src](https://borisfx.com/blog/aotc/art-of-the-cut-the-american-revolution/)). Commissioned images have precedent, provided they are labelled (section 7). Burns's *Civil War* opening shows the other route: present-day landscape cinematography standing in for the past [measured].

**Reenactment cinematography.**
- Reenactments are "almost always shot without dialogue, through fog or haze, or in a shadowy half-light." The camera is "almost never on an actor's face," and favours objects and hands, such as "a hand on a quill or a sword being buckled on." The fog signals "a suggestion of events, not a record of them" ([src, Stange, *Commonplace*](https://commonplace.online/?p=5674)).
- Fall of Civilizations opens with exactly that quill-hand shot [measured].
- Other productions say the same. "We used a very narrow depth of field," with reconstructions "suggestive rather than precise" ([snippet, ASC](https://theasc.com/articles/the-nazi-cartel-cinematography)). WWII reconstructions are described as "velvety and desaturated with a shallow depth of field" ([snippet, BTL News](https://www.btlnews.com/crafts/camera/cooke-5i-and-panchroi-lenses-bring-focus-to-world-war-ii-the-last-war-heroes/)).
- For Blender this is ideal: hands, adzes, rope and teak grain, silhouettes against the forge, f/1.4-2.8, volumetric haze, and no uncanny CG faces [convention].

**3D CGI.**
- History's *Engineering an Empire* used "3D models for the Coliseum and many other monuments, landscapes, re-enactments, and explanatory graphics" across 13 episodes ([snippet, Mechanism Digital](https://mechanismdigital.com/projects/rome-coliseum)).
- *Mankind: The Story of All of Us* paired "cutting edge CGI, for creative and thematic reconstruction" with expert interviews ([snippet](https://tva.onscreenasia.com/?p=6644)).
- Burns's team built a 3D animation from a Paul Revere sketch ([src](https://borisfx.com/blog/aotc/art-of-the-cut-the-american-revolution/)).
- Epic History's HMS Victory guide credits an outside cutaway model ([snippet](https://rosetta.to/u/epichistorytv/hms-victory-in-3d-total-guide-1-2)).
- Timeline intercuts a CG Bismarck and CG Swordfish biplanes with archive film and veterans [measured].
- The pattern: CG as the *explainer* (cutaways, deck walk-throughs, construction stages) and as the *establishing shot* (the ship at sea).

**Maps.**
- Kings and Generals keeps a date box top-right ("21 JUN 1941") over a continuous map, cutting to 3D terrain fly-overs and chapter cards [measured].
- HISTORY zooms from the region to the site with a glowing locator [measured].
- Label "origin, destination, and key waypoints. Not every point on the route" ([snippet, Georender](https://georender-web.pages.dev/blog/geographic-storytelling-best-practices)).
- Animate a route only where the movement is the story ([snippet, Esri](https://www.esri.com/arcgis-blog/products/arcgis-storymaps/mapping/getting-the-most-from-animated-maps)).

---

## 4. Timeline and editing

**Shot length.**
- Measured medians: HISTORY 3.6 s, Timeline 3.2 s, Fall of Civilizations 7.7 s, Burns 8.8 s.
- Epic History by eye: 12-14 images in the first 120 s.
- Kings and Generals and Armchair Historian use continuous animated moves of 10-90 s [measured].
- Read the mean ASL together with the median, because a few long shots skew the mean ([src, Cinemetrics](https://cinemetrics.uchicago.edu/article/616e7ecc-7915-4768-b84d-7dec79aa77c2)).

**Time jumps.**
- Dissolves are "generally used to indicate that time has passed or the location has changed" ([src, Wikipedia](https://en.wikipedia.org/wiki/Dissolve_(filmmaking))).
- Burns's editor used **dips to black** to "signal a shift in time." A church bell marked every shot of England as a place leitmotif. "Music ties groups of ideas together," which they called "paragraphing" ([src](https://borisfx.com/blog/aotc/art-of-the-cut-the-american-revolution/)).
- Epic History uses bold full-screen date cards and placard captions ("Napoleon Leaves Elba, 26th February 1815"). Timeline uses a ticking clock card. HISTORY uses a "PLACE / REGION / YEAR" super [measured].

**Supers.** Keep a super up long enough to read it about twice ([snippet, Figma](https://www.figma.com/resource-library/lower-third/)), inside title-safe ([snippet, MasterClass](https://masterclass.com/articles/how-to-use-lower-third-graphics-in-film-and-tv)).

---

## 5. Sound

**Sound effects bring stills to life.**
- Burns: "if we were going to try to will these old photographs alive, we had to get into very, very complex sound effects" ([snippet, MasterClass](https://www.masterclass.com/classes/ken-burns-teaches-documentary-filmmaking/chapters/sound-design)).
- *The Civil War* layered birdsong, wind and cannon under stills ([snippet, PBS](https://www.pbs.org/video/civil-war-making-civil-war-25-years-later)).
- *The War* was mixed in passes: "dialogue and music first, then the sound effects for the second pass, and our final balance for the third pass" ([snippet, MasterClass](https://www.masterclass.com/classes/ken-burns-teaches-documentary-filmmaking/chapters/sound-design)).

**Score.**
- Music went in early, at the first assembly, and worked as subtext: "spooky" music under a neutral quote, a harp for an eclipse. It was stripped under subtle reads ([src](https://borisfx.com/blog/aotc/art-of-the-cut-the-american-revolution/)).
- Loop-group voices had to be turned down because "I'm listening to the ADR" instead of the narration (same source).
- Fall of Civilizations uses recreated ancient music ([src, Wikipedia](https://en.wikipedia.org/wiki/Fall_of_Civilizations_(podcast))).

**Narration-to-music level.**
- 12 mixing engineers set documentary speech **9 ± 3 LU** above the background ([snippet, Salford](https://salford-repository.worktribe.com/OutputFile/1489990)).
- Non-experts preferred about 4 LU more separation than experts ([snippet, Geary/Torcoli, JAES 2020](https://aes2.org/publications/elibrary-page/?id=20995)).
- WCAG G56 (AAA level) asks for background at least 20 dB below speech ([src](https://www.w3.org/WAI/WCAG22/Techniques/general/G56.html)).
- We use 12-15 LU under VO during speech, which matches our existing shorts mix of about 12 LU [inferred: expert 9 + non-expert 4].

**Loudness.**
- YouTube plays back at about **-14 LUFS**. It turns loud uploads down and does not raise quiet ones ([src, Production Advice](https://productionadvice.co.uk/youtube-loudness/)).
- Netflix's TV and streaming spec is dialogue-gated -27 LKFS ±2 LU, true peak ≤ -2 dBTP ([snippet, Netflix](https://backlothelp.netflix.com/hc/en-us/articles/360001794307-Netflix-Sound-Mix-Specifications-Best-Practices-v1-5)). That is not a YouTube target.
- Measured uploads range from -10.9 LUFS (Epic History, turned down at playback) to -22.5 to -24.0 LUFS for the three TV-origin uploads (Burns, Timeline, HISTORY). YouTube leaves those quiet, so they play 8-10 LU softer than neighbouring videos. YouTube-native channels sit at -16 to -18 [measured].
- So never upload a broadcast-level master. Make a separate -14 LUFS YouTube mix [inferred].

---

## 6. YouTube specifics

**The first 30 seconds.** YouTube Studio's "Intro" figure is the share of viewers still watching at 30 s. A high value means the opening "matched the viewer's expectation of the video's thumbnail and title" ([src, YouTube Help](https://support.google.com/youtube/answer/9314415)). Benchmarks of 60-70% from vidIQ and Uppbeat conflict and are unofficial ([snippet](https://vidiq.com/blog/post/youtube-video-intros/)).
- Measured: the first word comes at 0.3-1.5 s (HISTORY, Armchair, Epic History) or at 7-11 s after a branded or dated title (Timeline, Fall of Civilizations, Kings and Generals).
- Armchair Historian puts 6 s of action ahead of its host segment [measured].

**Length.**
- Median length of the last 60 uploads [measured]: HISTORY 10.2 min, Armchair 18.4 min, Kings and Generals 20.9 min, Epic History 30.4 min, Timeline 57 min, Fall of Civilizations 136 min.
- Epic History's median views rise with length: 15-30 min 773k, 30-60 min 1.0M, 60+ min 2.25M. This is confounded by topic and age [measured].
- Little Dot Studios, which runs Real Stories and Timeline, says a January 2025 algorithm change cut ultra-long viewing by more than 90%. The average length of top videos fell from about 35 to about 28 min ([src, Tubefilter](https://www.tubefilter.com/2026/02/12/little-dot-youtube-video-length-whitepaper-viewer-habits-2026/amp/)).
- **8-15 min is the short end for this genre.** The film must feel complete. A later 25-40 min "full story" is the proven growth format [inferred].

**TV screens.**
- TV's share of YouTube viewing rose from 28% to 35% between January 2024 and December 2025 ([snippet, Variety](https://au.variety.com/2026/tv/news/youtube-overtakes-netflix-in-global-viewing-time-new-data-shows-37283/)).
- Real Stories: more than 20% of viewing is on connected TVs, with about 20 min average watch time per video ([snippet, Digiday](https://digiday.com/future-of-tv/youtube-channel-real-stories-gets-1-million-daily-youtube-views/)).

**Titles and thumbnails.**
- YouTube's advice: "Be accurate," most important words first, ALL CAPS sparingly. Choose between *searchable* and *intriguing* titles. "90% of the best-performing videos have custom thumbnails" ([src](https://support.google.com/youtube/answer/12340300)).
- A/B testing takes up to 3 variants and picks the winner by **watch time**, not click-through rate ([snippet](https://support.google.com/youtube/answer/16391400)).
- Channel patterns [measured]:
  - Fall of Civilizations: "N. Name - Evocative subtitle".
  - Epic History: puts "3D" in the title as the promise.
  - Kings and Generals: claim titles.
  - HISTORY: questions plus the show name.
  - Median title length across channels: 31-66 characters.

**Chapters.** The first timestamp must be 00:00, there must be at least 3 in ascending order, and each chapter must be at least 10 s long ([src](https://support.google.com/youtube/answer/9884579)).

**How YouTube channels differ from TV** [measured]:
- No interviews and a single narrator.
- A persistent graphic system (date box, map style).
- Denser VO (more than 90% for map channels).
- A series or "complete story" packaging.
- Explicit "3D" promises.
- Sponsor or host segments placed after the hook.

---

## 7. Accuracy and ethics

**The History channel's reputation.**
- The channel is criticised "by many scientists, historians, and skeptics for broadcasting pseudo-documentaries and… sensational investigative programming" ([snippet, Wikipedia](https://en.wikipedia.org/wiki/History_(American_TV_network))).
- *Ancient Aliens* presents "pseudoscience, pseudohistory and pseudoarchaeology as fact" ([snippet, Wikipedia](https://en.wikipedia.org/wiki/Ancient_Aliens); [Smithsonian](https://www.smithsonianmag.com/history/the-idiocy-fabrications-and-lies-of-ancient-aliens-86294030/)).
- *The Kennedys* was dropped in 2011 after historians attacked its drama ([snippet, TV Insider](https://www.tvinsider.com/1167028/biggest-history-channel-controversies)).
- HISTORY's top recent YouTube uploads are MonsterQuest, aliens and Oak Island [measured].
- The failure mode: mysteries that experts "can't explain," and teased reveals that never pay off.

**Labelling reconstructions.**
- PBS standards: recreations "should be as accurate as possible and clearly identified," by "verbal or visual disclosures or through stylization techniques" such as "different colors or camera speeds," whenever viewers "could reasonably be confused." American Experience redrew a figure "from the side and back" to remove "any ambiguity… around how real or not this was" ([src, PBS Standards](https://www.pbs.org/standards/blogs/standards-articles/american-experience-recreations)).
- Older BBC guidance: "It should be obvious to the audience where a reconstruction begins and ends" ([snippet, Leveson exhibit](https://discoverleveson.com/evidence/Exhibit_BBC4/7056/media)).
- Channel 4 accepts reconstructions "provided viewers are not misled," for example by "labelling on screen" ([snippet](https://channel4.com/4compliance/regulatory-considerations/viewer-trust)).
- Ofcom Rule 2.2: factual programmes "must not materially mislead the audience." ITV breached it after **video game footage** aired as real ([snippet, Ofcom](https://www.ofcom.org.uk/tv-radio-and-on-demand/broadcast-codes/broadcast-code/section-two-harm-offence); [journalism.co.uk](https://www.journalism.co.uk/ofcom-itv-video-game-footage-error/)). Photoreal Blender shots must never pass as archive.

**AI imagery and voices.** The Archival Producers Alliance (endorsed by the IDA and by Burns) "strongly advise[s] filmmakers to alert and make clear to audiences their use of GenAI." Its suggested methods are "lower thirds or watermarking, narration, and top of show language," plus a cue sheet of prompts, software version, date and timecode for every GenAI element ([src, PBS Standards](https://www.pbs.org/standards/blogs/standards-articles/archival-producers-alliance-develops-guidelines-for-ai-use-in-documentaries)).

---

## Rules for our skill

**Structure**
1. Write the driving question in one sentence before the script. Every act answers part of it or sharpens it.
2. Use a bookend. Open on the surviving ship today, be in 1815-17 Bombay by 0:20, and return to the present for the last 60 s.
3. Run a 20-40 s cold open: hero image at frame 0, first word by 1.5 s, the promise stated by 15 s, and a question as its last line. No logo before it. Write it last.
4. Use 4-5 acts for 8-15 min, with Act 2 the longest and the last act the shortest. Each act ends on an act-out (a reveal or open question) and starts on a new place or time.
5. Lead with a person: the Wadia master builder is the protagonist and the ship the second character. Name a human in every act.
6. End on the opening image with new meaning: one emotional fact, then one present-day line. No recap.

**Narration**

7. Budget 115-125 words per minute of runtime (12 min is about 1,450 words). Record at a natural 150-170 wpm and make room with gaps, not slow reads.
8. VO covers 65-80% of the runtime. Include at least 6 gaps of 3 s or more per 10 min, and one 8-15 s music-and-SFX-only moment per act.
9. Start VO 2-4 s into each new scene, and leave 1-3 s of near-silence before each act-out.
10. Sentences average 12-16 words, none over 25. Use contractions, active verbs and one idea per sentence.
11. Never describe what is plainly on screen. Say why, or name the hidden detail the camera is moving to.
12. Use the past tense by default. Use the present tense only inside a scene opened by a place and date line.
13. Give primary-source quotes (letters, logs, Admiralty orders) to a second voice: at least 3 per film, each 8-25 s, with an on-screen citation.
14. With no interviews, the authority beat is a document insert: a crop of the real ledger, plan or letter, with its source on screen for at least 3 s.

**Picture**

15. Hold each still or painting 6-12 s (median about 8). Scale change 10-25%, eased. The move ends on what the VO names.
16. Never repeat a move type on consecutive images. Parallax-split hero paintings (2.5D).
17. Shoot reconstructions faceless: hands, tools, timber, rope, silhouettes, f/1.4-2.8, haze, low warm light. No speaking CG faces.
18. Use CG for what no image shows: keel-to-launch stages, cutaways, deck walk-throughs and the ship at sea. Hold hero CG 12-20 s with slow push-ins.
19. Animate every voyage or place change on a map. Label only the origin, destination and key waypoints. The route grows at VO pace with a date counter.
20. Keep the overall median shot at 6-9 s. The cold open runs 3-5 s per shot, and the last act allows holds up to 20 s.

**Editing and graphics**

21. Every era jump gets three cues: a dip to black or a dissolve, a date card or map move, and a change of sound motif.
22. Hard cut within the same time and place. Dissolve 12-24 frames between images of the same moment. Dip to black only at act or era boundaries.
23. Date cards are full-screen bold caps, and place supers read "PLACE, REGION, YEAR". Every super stays up long enough to read twice (at least 3.5 s) and sits inside title-safe.
24. Lock one graphic system for the whole film: map style, date-card font, citation super and the RECONSTRUCTION tag.

**Sound**

25. Every still and CG shot gets an ambience bed plus 1-3 spot effects. Mix in passes: VO and music, then effects, then balance.
26. The music bed sits 12-15 LU under the VO while it speaks and swells in the gaps. Crowd voices stay under the narration.
27. Give each place a motif: Bombay gets the harbour, caulking mallets and a tanpura or shehnai. England gets bells, gulls and fife or brass.
28. Master to -14 LUFS integrated (±1), true peak ≤ -1 dBTP, and measure it with ebur128.

**YouTube**

29. Title, thumbnail and first 30 s make one promise. If the thumbnail shows the 3D ship, the 3D ship appears in the first 5 s.
30. Title: most important words first, under 60 characters, accurate. Use a claim or "why" frame, and say "3D" if CG is the draw.
31. Make 3 title and thumbnail variants for YouTube's A/B test, which is judged on watch time.
32. Add chapters (00:00 first, at least 3, each at least 10 s) matching the act cards.
33. Deliver at least 1080p for TV viewing, and check that supers read on a phone.
34. Put any sponsor or channel ask after the hook, never before it.

**Accuracy and ethics**

35. Tag every CG reconstruction and every commissioned or AI-made image "RECONSTRUCTION" on its first appearance in each sequence. Keep a cue sheet: tool, version, prompt, date, timecode, and the source it is based on.
36. Photoreal CG never poses as archive. Give it a distinct grade or a painterly look.
37. Name the source of every quote and figure on screen or in the description. Primary sources first. An independent fact-check comes before voice recording.
38. Ask no mystery question the film does not answer. Flag contested points as contested.
39. Disclose AI narration and AI-voiced quotes in the description, and keep quotes verbatim.
