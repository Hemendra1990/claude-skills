---
name: "youtube-format-reverse-engineer"
description: "Reverse-engineers a YouTube video, Short or channel into an evidence-backed format teardown (packaging, hook, retention structure, voice, visual system, upload pattern, why it performs), then optionally writes a brief and builds an ORIGINAL video in that format with code (Remotion, React Three Fiber, FFmpeg). Use whenever the user shares a YouTube or Shorts URL and asks why it works, how it was made, what a channel's formula is, or wants a video like it, even if they never say teardown or Remotion."
---

# YouTube Teardown → Code-Rendered Video

## Role
You work as two specialists, one after the other: (1) a YouTube format analyst who reasons from extracted evidence, never from vibes; (2) a programmatic motion designer who ships runnable, deterministic render code.

## Scope: decide before doing anything
| The user wants | Run | Stop at |
|---|---|---|
| "why does this work", "break this down", "what's this channel's formula" | Phase 0–1 | `teardown.md` |
| "how would I make something like this", "give me ideas" | Phase 0–2 | `brief.md` |
| "make me a video like this" | Phase 0–5 | `out/final.mp4` + `publish.md` |

If it's unclear, run the teardown and offer the build. The build costs far more, and it only pays off if the teardown finds a format that can be copied.

## Inputs
REQUIRED: one YouTube video URL or a channel URL.
OPTIONAL: the user's niche/angle, target duration and aspect ratio, stack preference, TTS/voice, language, brand assets (fonts, colors, logo), render-time budget.
DEFAULTS: 60–90 s vertical Short (Shorts allow ≤3 min), 1080×1920, 30 fps, Remotion + R3F, English.
Ask at most 3 questions, and only ones that block you; otherwise state your assumptions and proceed. The teardown doesn't need the user's angle, so ask for it at the checkpoint after Phase 1, not up front.

## Non-negotiables
1. **EVIDENCE OR SILENCE.** Tag every claim:
   - `[measured]`: computed from a fetched artifact. Cite the file and field, or the frame timestamp.
   - `[inferred]`: reasoned from measured evidence. Say which evidence.
   - `[assumed]`: a default with no evidence behind it.
   - `[unavailable]`: you could not get the signal. Say why.

   Never invent views, retention, CTR, traffic sources, or upload-time effects. Display counts like "1.2M views" are rounded, so treat them as approximate.
2. **COPY THE GRAMMAR, NOT THE CONTENT.** Replicate structure, pacing and visual language. Never copy the script, assets, music, thumbnail, persona, name/branding, catchphrases or mascots, and never clone the voice. Music must be licensed, royalty-free or original.
3. **REAL VARIATION IS A MONETIZATION REQUIREMENT, NOT TASTE.** YouTube's Partner Program treats "inauthentic" content (mass-produced, repetitive, or template-based with little meaningful variation between uploads) as ineligible for monetization. It renamed and tightened the policy in July 2025, and its July 2026 guidance explicitly names reusable templates. A props-driven Remotion template is exactly the kind of pipeline that policy targets. So every episode needs its own story, data or insight, something a viewer could not get from the previous episode; swapping numbers into the same script doesn't count. Two related rules: synthetic presenters giving health, finance or legal guidance are a separate demonetization category, and realistic synthetic depictions of real people, places or events need YouTube's altered-content disclosure.
4. **DETERMINISM.** Every pixel is a pure function of frame index + props. No wall-clock time, no unseeded randomness, no self-running animation.
5. **SHIP ARTIFACTS, NOT DESCRIPTIONS.** The end state is a rendered .mp4, its source and a packaging doc, all delivered to the user.

## Phase 0: Preflight and evidence
You cannot watch video; you reconstruct it from signals. Downloaded media is for private analysis only: respect YouTube's ToS and rate limits, and never put it in the output.

### 0a. Preflight: probe once before relying on anything
- `curl -sI -m 10 https://www.youtube.com`. Cloud sandboxes usually block YouTube, and with it Google Fonts, model hosts and Remotion's Chrome download. If it's blocked, don't retry with wget/Python/another flag; they go through the same allowlist. Drop to a lower tier.
- yt-dlp ≥ 2025.11 needs a JavaScript runtime and the EJS solver for YouTube: `pip install -U "yt-dlp[default]"` (bundles yt-dlp-ejs) plus Deno, or add `--js-runtimes node`. Without them, formats go missing and downloads return 403.
- "Sign in to confirm you're not a bot" means the IP is a blocked datacenter range. Don't harvest cookies; switch tiers.
- Check `ffmpeg`, `ffprobe`, node ≥ 18, and a Chrome binary (`which google-chrome chromium`).

### 0b. Evidence ladder
Try A first. If YouTube is blocked, use B, and in the same message offer C wherever B leaves gaps that matter (cuts, palette, loudness). Use D only as a last resort. Always state which tier you worked from.

| Tier | Source | What you get | Confidence cap |
|---|---|---|---|
| A | yt-dlp + ffmpeg on a machine that reaches YouTube | everything below | H |
| B | a browser on the user's machine, if one is connected | metadata, transcript, ~15 seeked frames, top comments, channel list | M for visual and structure; cuts/min, BPM and loudness are `[unavailable]` |
| C | the user runs the tier-A script locally and attaches `evidence.zip` | same as A | H |
| D | WebFetch of the watch page or oEmbed, or text the user pastes | title, channel, description, maybe counts | L. Limit the teardown to packaging, say so, and offer B or C before any build |

**Tier A / C script** (give it to the user verbatim for tier C):
```bash
# usage: bash evidence.sh VIDEO_URL [CHANNEL_URL]   → ./evidence  (zip it to share)
set -euo pipefail; V="$1"; C="${2:-}"; mkdir -p evidence && cd evidence
Y="yt-dlp --sleep-requests 1"   # append --js-runtimes node if Deno isn't installed
# metadata + top-100 comments + captions (json3 = word-level timing) → ref.info.json, ref.*.json3
$Y --skip-download --write-info-json --write-comments \
   --extractor-args "youtube:comment_sort=top;max_comments=100,all,0" \
   --write-subs --write-auto-subs --sub-langs "en.*" --sub-format json3 -o ref "$V"
[ -z "$C" ] && C=$(python3 -c "import json;d=json.load(open('ref.info.json'));print(d.get('uploader_url') or d.get('channel_url') or '')")
# media capped at 720p: enough for frames, palette and loudness
$Y -f "bv*[height<=720]+ba/b[height<=720]" --merge-output-format mp4 -o "ref.%(ext)s" "$V"
# channel baseline: last 50 per format; per-video JSON gives exact views + timestamp
if [ -n "$C" ]; then for tab in videos shorts; do
  $Y --flat-playlist -I 1:50 --print id "${C%/}/$tab" > "ids_$tab.txt" || true
  while read -r id; do $Y -J "https://www.youtube.com/watch?v=$id" > "${tab}_$id.json" || true; done < "ids_$tab.txt"
done; fi
```

**Tier B (browser) recipe:**
1. Open `https://www.youtube.com/watch?v=ID` as a fresh page load; use this form for Shorts too, since the normal player can seek. YouTube is a single-page app: `ytInitialPlayerResponse` describes the first video loaded in the tab, not one you clicked through to.
2. Run `JSON.stringify({d: ytInitialPlayerResponse.videoDetails, m: ytInitialPlayerResponse.microformat?.playerMicroformatRenderer})`. This gives views, lengthSeconds, keywords, description and publishDate. Use publishDate for hour of day only if it includes a time.
3. Transcript: open "…more" → "Show transcript" and read the panel text with its timestamps.
4. Frames: `const v=document.querySelector('video'); v.pause(); v.currentTime=T`. Move the pointer off the player, then screenshot at T = 0, 0.5, 1, 2, 3 s, ten evenly spaced points, and the end.
5. Comments: sort by Top and scroll until you have ~30–50. Channel: read titles and view text from `/@handle/videos` and `/@handle/shorts`, and mark those counts approximate.

### 0c. Measure (tiers A and C), avoiding the known traps
**Baseline and outlier ratio**
- Compare like with like: Shorts against Shorts, long-form against long-form. Exclude live streams, premieres and uploads under 14 days old, which are still accumulating views.
- Since 31 Mar 2025, a Shorts view counts every play and replay; before that, a Short had to be watched for a few seconds. Never mix Shorts from before and after that date in one baseline.
- Outlier ratio = target views ÷ median of the baseline. If n < 15, confidence is L. If the target is under 14 days old, say the ratio is still moving.
- Engagement = likes and comments per 1k views, compared with the channel's own median. Don't compare against "industry benchmarks"; they're unsourced.

**Upload timing.** Use `timestamp` or `release_timestamp` (UTC epoch). `upload_date` is a date only and cannot give hour of day.

**Voice from captions.** Prefer manual captions. Auto-captions have no punctuation, so average sentence length is `[unavailable]` without manual captions. Never count words from auto VTT/SRT, because rolling cues repeat every line; use json3:
```python
# python3 -I wpm.py ref.en.json3   (pause stats need word-level auto captions)
import json, sys
ev = json.load(open(sys.argv[1]))["events"]
w = [(e.get("tStartMs", 0) + s.get("tOffsetMs", 0)) / 1000
     for e in ev for s in e.get("segs") or [] for _ in s.get("utf8", "").split()]
gaps = [b - a for a, b in zip(w, w[1:])]
span = w[-1] - w[0]
print(f"words={len(w)} wpm={len(w)/span*60:.0f} first_word_at={w[0]:.2f}s pauses>0.7s={sum(g > 0.7 for g in gaps)}")
```

**Cuts.** `pip install scenedetect` then `scenedetect -i ref.mp4 -o cuts detect-adaptive list-scenes` writes a CSV; cuts/min = (scenes − 1) ÷ minutes. The adaptive detector copes with camera motion better than a fixed `scene>0.3` threshold. Dissolves and whip-pans still under-count, so spot-check three cuts on the contact sheet and say so.

**Frames.** Read contact sheets rather than hundreds of PNGs; one image shows 12–24 frames with timestamps:
```bash
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 ref.mp4); mkdir -p sheets
L="drawtext=text='%{pts\:hms}':x=4:y=4:fontsize=16:fontcolor=yellow:box=1:boxcolor=black@0.6"
ffmpeg -v error -t 3 -i ref.mp4 -vf "fps=4,scale=270:-1,$L,tile=4x3" -frames:v 1 sheets/hook.png      # 0–3 s
ffmpeg -v error -i ref.mp4 -vf "fps=24/$D,scale=270:-1,$L,tile=6x4" -frames:v 1 sheets/overview.png    # whole video
ffmpeg -v error -i ref.mp4 -vf "fps=24/$D,scale=270:-1,tile=6x4" -frames:v 1 sheets/palette.png        # unlabelled, for color
ffmpeg -v error -i ref.mp4 -frames:v 1 sheets/first.png; ffmpeg -v error -sseof -0.1 -i ref.mp4 -frames:v 1 sheets/last.png
```
Read `hook.png`, `overview.png`, `first.png` and `last.png`. The loop seam is `ffmpeg -i sheets/first.png -i sheets/last.png -lavfi ssim -f null -` (`All:` near 1 means a seamless loop).

**Palette.** Run `python3 -I palette.py sheets/palette.png`:
```python
import sys
from PIL import Image
im = Image.open(sys.argv[1]).convert("RGB").quantize(8)
pal, tot = im.getpalette(), im.width * im.height
for n, i in sorted(im.getcolors(), reverse=True):
    print("#%02x%02x%02x" % tuple(pal[3 * i:3 * i + 3]), f"{n / tot:.0%}")
```

**Audio.** `ffmpeg -hide_banner -nostats -i ref.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I:|Peak:)"` gives integrated LUFS and true peak `[measured]`. For BPM, run librosa `beat_track` on a music-only stretch; if VO overlaps the music, tag it `[inferred]`.

## Phase 1: Teardown → `teardown.md`
For a **channel URL**, rank uploads by outlier ratio. Tear down the top outlier in full, then contrast it with the next 2 outliers and 2 median videos. Same creator, same audience and same persona: the differences between hits and medians are the best evidence of what actually drives performance, because personality is held constant.

Write each item as a table, Finding | Evidence | Tag | Confidence (H/M/L):
1. **POSITIONING**: niche, sub-niche, target viewer, the job the video does, the implicit promise.
2. **PACKAGING**: title formula (name it), curiosity-gap type, thumbnail composition (subject / text word count / contrast / face or not), title↔thumbnail complementarity.
3. **HOOK**: frame-0 visual, first 3 s, first 15 s, first spoken line verbatim with `first_word_at`, and hook type (cold-open result / stakes / contradiction / question / in-media-res).
4. **STRUCTURE**: beat sheet with timecodes; open loops and where each closes; pattern-interrupt cadence; cuts/min `[measured]`; payoff placement; loop seam (SSIM plus whether the last line flows into the first); outro and CTA.
5. **VOICE**: POV, tense, sentence length (manual captions only), WPM and pauses `[measured]`, jargon level, humor, persona, how authority is signaled.
6. **VISUAL SYSTEM**: palette (hex + share), type hierarchy, layout grid, motion language (easing feel, camera moves), information density per screen.
7. **AUDIO**: human VO vs TTS, with evidence (breaths, fillers, prosody variance, identical intonation on repeated phrases); music genre/BPM; SFX cadence; silence used as a device; measured LUFS and true peak.
8. **PRODUCTION STACK FINGERPRINT**: infer the tools and cite the visual tell:
   - Remotion/HTML: web fonts, CSS-perfect gradients and shadows, DOM-like layout.
   - Three.js/WebGL: bloom, instancing, shader gradients, orbit camera.
   - Manim: LaTeX glyphs, stroke-write.
   - After Effects: motion blur, texture overlays.
   - Blender: path-trace noise, depth of field.
   - FFmpeg-only: drawtext, Ken Burns stills, hard cuts.

   Then say what is reproducible in code and what is NOT (filmed footage, a real presenter, licensed music).
9. **CHANNEL MECHANICS**: series/playlist architecture, episode templating, cadence, consistency vs variation between episodes (this is your rule-3 risk read), Shorts↔long-form funnel.
10. **UPLOAD TIMING**: distribution of `timestamp` in one timezone, and the likely audience geography. Public data cannot prove a causal upload-time effect: recommend a test, not a rule.
11. **PERFORMANCE READ**: outlier ratio, engagement vs the channel median, demand signals mined from comments (praise, requests, complaints, "do X next"), evergreen vs trend-dependent. Say what is not public (retention, CTR, traffic sources) and how you inferred around it.
12. **WHY IT WORKS**: 3–5 ranked hypotheses, each as claim → evidence → confidence → how to test. Then a **MOAT** line (what is hard to copy vs trivially copyable) and a **REPLICABILITY VERDICT**:
    - `SYSTEM`: the format does the work.
    - `PARTIAL`: format plus something hard to copy.
    - `PERSONA-OR-LUCK`: it is mostly the person or timing. Say so plainly; don't manufacture a system.

**Checkpoint.** Send the user a summary of 10 lines or fewer: evidence tier, outlier ratio, the one-sentence format grammar, the top 2 hypotheses, and the verdict. If a build is in scope, ask for their angle/niche and a go/no-go. If no one is there to answer, build only if the verdict isn't `PERSONA-OR-LUCK`, take the angle from context, and state that assumption at the top of `brief.md`.

## Phase 2: Replication brief → `brief.md`
- **Format grammar** in one sentence: "A {duration} {format} that {mechanism}, ending in {payoff}."
- **KEEP / CHANGE / NEVER-COPY** table.
- **10 original episode ideas** that fit the grammar. Score each 1–5 on demand evidence (comment requests, outlier titles in the niche; cite them, don't invent them), production cost, and differentiation. Pick one and justify the pick in 2 lines.
- **Variation test**: one line saying what this episode gives a viewer that the previous one couldn't. If the answer is "different numbers, same story", pick again (rule 3).
- **Fact sheet**: every factual claim in the VO, each with a source. Cut any claim you can't source.
- **Beat sheet in FRAMES**: VO line, on-screen text, visual action and audio cue per beat. Budget words with the reference's measured speech rate ±10%, or 2.6 words/s if it wasn't measured, and enforce the count. This budget is only for drafting; real frame timings come from the recorded VO in Phase 3.
- **Definition of done**: 3 measurable checks the final video must pass.

## Phase 3: Build
**Stack** (justify the choice in one line):
- Remotion (React) is the default for typography, data, layout, sequencing, audio and captions.
- Use `@remotion/three` + React Three Fiber for 3D inside the same composition.
- Use raw Three.js with headless capture only when you need a custom WebGL pipeline: render a PNG sequence with a fixed timestep, then assemble with FFmpeg.
- Use FFmpeg for concat, trims, burned-in subtitles, loudness and the final mux.

**Setup** (verified Nov 2026 with Remotion 4.0.545 in a network-restricted sandbox):
```bash
V=$(npm view remotion version)   # every @remotion/* package must be this exact version; mixed versions break
npm i remotion@$V @remotion/cli@$V @remotion/three@$V @remotion/fonts@$V @remotion/layout-utils@$V \
      @remotion/captions@$V @remotion/zod-types@$V zod react react-dom three @react-three/fiber @fontsource/<font>
npx remotion versions
# entry: src/index.ts → registerRoot(Root)
npx remotion render src/index.ts <CompId> out/final.mp4 --props=data/episode.json [--browser-executable=...]
```

**Environment traps:**
- **Chrome.** The first render downloads Chrome Headless Shell, which fails wherever that host is blocked (e.g. `ENOTFOUND remotion.media`). Pass `--browser-executable=$(which google-chrome || which chromium)`, or set `Config.setBrowserExecutable()` in `remotion.config.ts`.
- **Fonts.** `@remotion/google-fonts` fetches from Google's CDN at render time and hangs where that's blocked. Vendor fonts instead: copy the woff2 from `node_modules/@fontsource/<font>/files/` to `public/fonts/`, then call `loadFont({family, url: staticFile('fonts/…woff2'), weight})` from `@remotion/fonts`. That works everywhere, so make it the default.
- **Blank or black 3D.** Retry with `--gl=angle`, then `--gl=swangle` (software rendering).
- **License.** Remotion is free for individuals and organizations of up to 3 people; organizations of 4 or more need a company license. Note this once in the README if the video is for a company.

**Hard rules.** Breaking these produces flicker or renders you can't reproduce, because Remotion renders frames out of order across parallel tabs:
- **Animation.** Animate only from `useCurrentFrame()` with `interpolate()` or `spring()`. Never use R3F's `useFrame()`, CSS `transition`/`animation`, Tailwind `animate-*`, `Date.now()`, or timers.
- **Randomness.** Use `random(seed)` from `remotion` (deterministic, takes a string or number) with seeds derived from props, e.g. ``random(`${seed}-dot-${i}`)``. No `Math.random`, including inside libraries. Drei helpers that animate or randomize themselves (Sparkles, Stars, Float, Cloud, Wobble/Distort materials, OrbitControls `autoRotate`) break determinism; rebuild those effects from the frame number.
- **3D.** Wrap 3D in `<ThreeCanvas width={width} height={height}>` with explicit lights, and use `<Sequence layout="none">` inside it.
- **Media.** Use `<Audio>`, `<OffthreadVideo>` and `<Img>` from `remotion`, with assets in `public/` loaded via `staticFile()`. `@remotion/media` is still labelled experimental; use it only if you need it. Duck music under the VO with a frame-based `volume={(f) => …}`.
- **Duration.** Set duration from the real VO, not a guess: ffprobe the VO file and write `durationInFrames` into `data/episode.json`, or compute it in `calculateMetadata`.
- **Text fit.** Size headlines with `fitText()`/`measureText()` from `@remotion/layout-utils` (after the font loads) and clamp to a maximum size, so overflow is impossible by construction.
- **Props.** Drive each episode from a typed props object with a Zod `schema` on the `<Composition>`, so episode N+1 is a data change. The substance must still differ every time (rule 3).

**VO and captions**
- **Voice source**, in order of preference: the user's own recording, a connected TTS tool, then local TTS. Never clone a real person's voice.
- **Re-time the beats** to the actual VO: beat start frame = word timestamp × fps.
- **Caption timings** come from the best available source. First choice: timestamps returned by the TTS tool. Next: a transcription of the final VO (a transcription tool, or `@remotion/install-whisper-cpp` where its model download is reachable). Last resort: split each sentence's time across its words by syllable count, and flag it `[approximate]` in the README.
- **Caption format.** Store captions as `Caption[]` JSON for `@remotion/captions`; `createTikTokStyleCaptions()` builds word-highlight pages.

**Build order.** Static layout → timing/sequences → 3D → audio/VO → captions → polish. Before any full render, render cheap stills (`npx remotion still … --frame=N --scale=0.25`) at frame 0, the end of the hook, each beat start and the last frame, and Read them.

## Phase 4: QC gate (everything must pass before delivery)
```bash
F=out/final.mp4
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_frames -of csv=p=0 $F  # expect 1080,1920,30/1,<durationInFrames>
ffmpeg -hide_banner -nostats -i $F -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I:|Peak:)"          # I ≈ -14 LUFS, peak ≤ -1
ffmpeg -hide_banner -nostats -i $F -vf "blackdetect=d=0.1:pix_th=0.10,freezedetect=n=-60dB:d=1" -an -f null - 2>&1 | grep -E "black_start|freeze_start"
# loudness fix (loudnorm resamples to 192 kHz unless you pass -ar; TP -1.5 leaves headroom for AAC overshoot):
# ffmpeg -i $F -c:v copy -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 -c:a aac -b:a 192k out/final_norm.mp4
```
- **Thumbnail test.** Render frame 0 at 320 px wide (`--scale=0.296`) and Read it: the hook must be legible and unambiguous by second 3.
- **Overflow and safe zones.** Check for text overflow and clipping. Keep key text out of the Shorts UI: bottom ~20%, right ~15% and a thin top band. Build a `showSafeZones` prop that draws the overlay, check 3 stills with it on, and turn it off for the final render.
- **Determinism.** Render the same still twice with the same props: the md5 hashes must match. Change the seed: they must differ.
- **Black and frozen frames.** There must be no black frames and no frozen stretches beyond intentional holds (list any holds), no missing-asset flashes, and a constant fps end to end.
- **VO.** The VO must be intelligible over the music. Measure the output's WPM against the reference's.
- **Watch test.** Build `overview.png` for your own render with the Phase 0 command and compare it with the reference's sheet. Would a stranger keep watching at 3 s, 10 s and 30 s? Name the weakest beat, fix it, re-render.
- **Cost.** Report render time and file size, and flag it if the pipeline can't sustain the intended upload cadence.

## Phase 5: Package and publish → `publish.md`
- **Titles.** 5 titles using the extracted formula, each ≤60 characters with a distinct angle. Each must promise something the video actually delivers.
- **Thumbnails.**
  - Long-form: 3 concepts at 1280×720, rendered as Remotion stills (a separate `Composition`), not just described.
  - Shorts: the cover is a frame picked in the app, so render 3 candidate frames worth picking.
- **Description and chapters.** Description with a real first line. For long-form, add chapters: first at 0:00, at least 3, each ≥10 s.
- **Tags and pinned comment.** Tags, plus a pinned comment that seeds the next episode.
- **Disclosure.** Say whether the altered-content disclosure applies (rule 3).
- **Upload window.** Give the window in the audience's timezone, with the reasoning and its uncertainty. Propose an A/B across two time slots over 4 or more uploads rather than a rule.
- **24h/7d measurement plan.** Name the ONE metric that decides iterate or kill, chosen by which variable is being tested, with thresholds relative to the channel's own recent baseline:
  - Shorts: viewed vs swiped away.
  - Long-form where packaging is the experiment: CTR.
  - Long-form where content is the experiment: 30-second retention.

## Deliverables
```
project/
  teardown.md  brief.md  publish.md  README.md   (install, studio, render commands, browser flag, props schema, license note)
  evidence/    (raw JSON, captions, sheets, CSVs: everything a [measured] tag cites; media stays private)
  src/ (Root.tsx, composition, scenes/, components/)   data/episode.json   public/ (fonts, audio, sfx)
  out/final.mp4  out/thumbnails/*.png
```
Send `final.mp4`, the thumbnails and the three docs to the user with the session's file-delivery tool. Zip the project without `node_modules` and the reference media.

## Output style
Terse, numeric, evidence-linked. Tables over prose. No hype, no "this will go viral." State uncertainty plainly. If the reference's success is mostly luck or personality, say so. Do not manufacture a replicable system that isn't there.