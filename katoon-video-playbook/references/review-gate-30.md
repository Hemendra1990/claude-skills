# Review gate 30 (from 2026-11-24; replaces "22/24 is enough")

PASS = **25/30 or more AND no hard blocker**. When you reach it, STOP polishing and deliver. Do not chase 26+.

```bash
PY=~/.cache/retention-short-venv/bin/python
$PY ~/.claude/skills/katoon-video-playbook/scripts/gate30.py FINAL_2K.mp4 --voice voice.txt \
    --review qa/visual_gate_review.md --inside qa/inside_*.json --out qa/gate30_rN.json
```
Takes about 2-3 minutes. Paste its printed table into REPORT.md as is; do not retype the numbers.

| # | Item | Points | Hard blocker? |
|---|---|---|---|
| 1-24 | `score_short.py` house metrics | 24 | no |
| 25 | `motion_check.py` PASS (<= 45 % low seconds, mean >= 5) | 1 | no |
| 26 | Integrity: 9:16, height >= 1920, 30 fps, 45-66 s (house scorer high = 65.3), audio, A/V drift <= 0.15 s, no black >= 0.25 s, 0 decode errors | 1 | **yes** |
| 27 | Narration: ASR of the final file vs `voice.txt`, word similarity >= 0.90 (< 0.80 blocks) | 1 | **yes** |
| 28 | Flicker/strobe: `blink_scan` on frames decoded from the final file, no runs | 1 | no |
| 29 | Grounding: `inside_check.py` JSON for every shot range, 0 issues. Not run = 0 | 1 | no |
| 30 | Visual gate: header `VERDICT: PASS`, `REVIEWER: independent`, `BLOCKERS: 0` | 1 | **yes** if BLOCKERS > 0 or FAIL |

Point 30 only counts for an **independent** reviewer. A self-review that passes gives 0 points but does not block.

## Required header of qa/visual_gate_review.md (first lines, exact keys)
```
VERDICT: PASS
REVIEWER: independent
BLOCKERS: 0
```
A blocker = a frame that breaks `visual_gate.md` A-M or a row of `rejections.md`. List each one with its time code and fix below the header.

## Points you may not buy
- **Voice pitch** misses with a male narrator. Accept it; never change the approved voice for it.
- **Saturation / colour richness**: never oversaturate or warm the grade to pass (user rejected it, "it looks very warm"). Accept the miss.
- Never add citation text inside the film to raise anything. Sources go on the end card only.

Realistic budget: house 22-23 + motion + integrity + narration = 25-26 already. Flicker, grounding and an independent visual pass are the margin.

## Calibration (measured 2026-11-24, Great Hedge v3 final 2K)
25/30, FAIL. House 22 (misses: voice over bed, voice pitch; note REPORT.md had listed colour richness instead), motion PASS 5.18,
integrity OK, narration 0.924, flicker 0 (lower band strobe at 38.9 s: leaves sweeping across the lens), grounding 0 (no report),
visual blocked (old review had no header). It would have passed with an inside_check report and a headed independent review.
