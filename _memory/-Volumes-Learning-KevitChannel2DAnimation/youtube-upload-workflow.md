---
name: youtube-upload-workflow
description: How Kevit videos get uploaded to YouTube Studio via Chrome (10 MB file_upload cap workaround) and the settings/gotchas to apply
metadata:
  node_type: memory
  type: reference
  originSessionId: 94bb02fb-c6c2-480a-be23-fc0c75fd39ab
  modified: 2026-11-02T10:20:28.670Z
---

Upload via claude-in-chrome on studio.youtube.com (channel UC9nNGrq-u77JbPIpaTxZM_A, upload URL `.../videos/upload?d=ud`).

- `file_upload` is capped at 10 MB, so split the mp4 (`split -b 9000000 -a 3`), inject a hidden `<input type=file id=kv_chunk>` with a change listener that pushes into `window.kvParts`, upload every part into it (parallel calls work), rebuild a `File` from the sorted parts, check SHA-1 against `shasum`, then set it on `input[name=Filedata]` via `DataTransfer` and dispatch `change`.
- Fill title/description with `execCommand('insertText')` in the two contenteditable `#textbox` elements. Thumbnail goes through the hidden thumbnail file input (png, 1 MB is fine).
- Radios: `VIDEO_MADE_FOR_KIDS_MFK`, `VIDEO_PAID_PRODUCT_PLACEMENT_NO`, `VIDEO_HAS_ALTERED_CONTENT_NO`. Click `#next-button` three times to reach Visibility.
- Gotchas: Visibility defaults to PUBLIC in the dialog even though the header says "saved as private". Set PRIVATE explicitly. Channel default tags (odia vlog, baby, bhubaneswar) and default language Odia get applied, so clear the tags and set video language plus title/description language to Hindi on the Details page.
- YouTube chapter times must be recomputed from the EDL scene starts after each re-edit, because `yt_description.txt` goes stale.
- Hindi SRT upload through Languages > Upload manual did not register on 2 Nov 2026 (YouTube's auto-draft captions stayed). Not solved.

**Why:** the first upload took many steps to work out. **How to apply:** reuse the sequence for Episode 2 onward. See [[series-kevit-football]].
