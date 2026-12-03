# Google Flow backgrounds through Claude in Chrome (tested 2026-11-20)

Account: the user's Flow ULTRA. Load Chrome tools in one ToolSearch (tabs_context_mcp, navigate, computer, find, browser_batch,
tabs_create_mcp, tabs_close_mcp), open a new tab, close it at the end.

## Project and settings
1. `https://labs.google/fx/tools/flow` -> `find "New project button"` -> click. A "what's new" dialog may open: Escape does not
   close it; click the arrow until "Get started" is enabled, then click it.
2. Prompt bar chip (bottom, shows "Video · 720p ..." by default) -> **Image** -> **16:9** -> model **Nano Banana 2.1** (shows
   "Generating will use 0 credits") -> x1. Escape closes the menu. Nano Banana Pro / 2 Lite exist; check the credit line first.
3. Click the prompt box, type, click the arrow. Prompts queue: submit 4 back to back, then wait ~20-30 s.

## Style anchor (append to every background prompt so 50 images read as one film)
`Wide 16:9 background illustration for a stickman explainer video: <SET>, <TIME/LIGHT>, open floor space in the lower third for
characters, flat 2D cartoon style with clean dark outlines, bright saturated colours, strong depth with clear foreground, middle
ground and far background, no people, no animals, no text, no logos`
- Always "no people" (our rig is the cast). Ask for a foreground element on one side (plant, fern, bench): it gives the depth
  layers something to occlude and makes parallax read.
- Eye-level camera; it keeps the horizon near 0.5-0.62 so stickmen size sensibly.
- Animals or hero objects that are part of the set (the tiger) are fine: they get their own depth layer and parallax.

## Variants of one set = edits, not new prompts
Open the image (click it) -> "What do you want to change?" box -> e.g. "Remove the white stick figure man completely ... Turn the
scene into a moonlit night ... Keep the tiger, trees, ferns, framing and drawing style exactly the same. No people, no text."
Versions stack under the asset; the thumbnails across the top switch between images. Use edits for: night/rain/snow versions,
removing a drawn character (clean plate), a closer framing, an aftermath (broken, flooded, empty).

## Download 2K
In the image view: download icon (top right) -> menu "1K Original size / 2K Upscaled / 4K Upscaled". `find "2K Upscaled download
option"` returns the menuitem ref; click it. It upscales then downloads to ~/Downloads as `<Title>_<id>_2K.jpg` (2752x1536,
~2.5-3 MB). Move it straight into `F/flow/<name>.jpg` (`ls -t ~/Downloads | head`). A second click can download a duplicate copy
(`cmp` then delete the copy). Images carry C2PA provenance metadata and no visible watermark (Flow videos do show a small sparkle).

## Risks
- Uploading a local image opens a "Rights to use this image" agreement: needs the user's yes, so avoid uploads.
- Anti-automation: on 2026-11-19 Flow flagged "unusual activity... browser extensions" after 11 video generations. Images in
  batches of 4 with downloads between were fine on 2026-11-20 (5 generations). If the flag appears, stop and ask the user to retry.
- Omni 1.2 Flash video (Frames mode, start frame) costs 3 credits/s (720p): only for a few hero clips, with the user's OK on credits.
  Put a clip in plan.json as a background with `"video": "flow/clip.mp4"`; the camera then only zooms/pans it (no depth).
