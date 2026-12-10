---
name: no-kevit-on-videos
description: "Owner does not want 'Kevit' on fact cards or anywhere in a video; end cards carry only TRUE FACT, the text and the source"
metadata:
  node_type: memory
  type: feedback
  originSessionId: d26cead6-1bd8-4f32-a7b8-fa4f9be5f116
  modified: 2026-12-10T08:10:07.519Z
---

Do not put "KEVIT" (or a channel-name tag) on fact cards or anywhere in a video.

**Why:** on the Whisky War end cards (2026-12-10) the owner wrote "Dont mention Kevit. why are you doing that?" The tag had been copied from the Ta Prohm card, where an earlier session added it on its own as a channel mark.

**How to apply:** end card = "TRUE FACT" title, the fact, a source line. Ta Prohm's `web/src/hero/endcard.js` still draws the tag, so do not copy it from there. See [[whisky-war-short]].
