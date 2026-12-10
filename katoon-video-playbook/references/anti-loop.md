# Anti-loop rules for Antigravity (from 2026-11-24, binding)

A past build ran about 15 cycles and produced no video. These rules stop that.

## Budget
1. **Full-length draft early.** By your 3rd work cycle there must be a 480p (or half-scale) full-length draft with voice muxed,
   even with rough shots. Polish comes after a whole video exists.
2. **Three gate rounds maximum** on the review gate (`references/review-gate-30.md`): R1 half-scale draft, R2 after fixes, R3 final 2K.
3. **Stop rule:** gate30 >= 25/30 and no hard blocker -> stop and deliver. No "one more improvement".
4. **No-progress rule:** if a round does not raise the gate30 total and does not clear a blocker, stop after that round,
   deliver the best version and report what still fails. Do not start round 4 without the user.
5. **Same fault, same approach: two tries.** Then switch approach (simplify the shot, use a substitute asset, cut the move),
   or accept the miss if it is not a blocker.

## Logs (create once, append one line per event)
- `qa/LOOP_LOG.md`: `round | what changed | gate30 total | items gained/lost | next step`. Read it before every round.
  If your planned fix is already listed as tried twice, do not do it.
- `assets/SEARCHED.md`: every asset query and site. Never repeat a query. 3 failed searches -> substitute or procedural.

## Never redo
- Research, script wording (`voice.txt` is final), voice, cast approvals, questions the user already answered.
- A full re-render to fix one shot: re-render only the changed frame ranges, then re-run the whole gate on the new final file.
- Re-reading files you already read this run without a reason.

## Mistakes already made (do not repeat)
| Mistake | Rule |
|---|---|
| 15 cycles, no video | Full draft by cycle 3 (rule 1) |
| Independent reviewer conversation stalled with no file (Great Hedge) | Wait 20 min for `qa/visual_gate_review.md`. Stalled -> one new reviewer conversation. Stalled again -> self-review (point 30 = 0) and say so |
| REPORT.md listed different misses from the measured file | Paste the gate30 table verbatim |
| Whip pan under 12 frames counted as hard cuts | Whips >= 12 frames |
| Trimming walkers / slowing a pan dropped motion mean to 4.99 | Re-run `motion_check` after every shot edit |
| Foliage strobing across the lens (Great Hedge 38.9 s) | Nothing crosses the lens; check the flicker item |
| Flowers buried in a mound, cow off the path | `inside_check.py` per shot range, report JSON in `qa/` |
| Roofs blinking (coplanar z-fight, Puri) | No coplanar faces; flicker item on the final file |
| Orange, oversaturated grade to please the scorer | Natural daylight; accept saturation miss |
| Source tags inside the film | Sources on the end card only |
| Colab VMs left running | `cb.py down`, confirm `No active sessions found on server.` |
| Deleting files with `rm` | Never delete without the user's OK; move stale files to `*_stale/` |
| Colab job started without --ranges re-rendered the Mac's frames; slow Mac (75 s/f) held 2/3 of the final while Colab L4 did 17 s/f (Chenab, ~5 h lost) | Before the final: 5-frame speed test per machine (L4, and A100 with the user's OK), split frames by measured s/frame, explicit --ranges on every job, pull Colab frames every 20 min |
| 2K final on a 16 GB Mac + 1 Colab took too long | Final = 1080x1920 unless the user asks for 2K (passes gate30 height) |
| Primitive boxes / blob trees | Modelled assets; substitute after 3 searches, never a box |

## Report format at the end
Paths, duration, the gate30 table verbatim, rounds used (from LOOP_LOG.md), open misses, reviewer type.
