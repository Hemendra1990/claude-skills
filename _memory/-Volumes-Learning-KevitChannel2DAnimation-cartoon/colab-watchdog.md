---
name: colab-watchdog
description: "User rule 2026-11-20: check Colab VMs regularly during renders, they hang; run a stall/hang watchdog, never a passive wait"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 0186fbbd-fe3a-4fec-8eb5-9d9b6b2e4512
  modified: 2026-11-20T08:31:36.790Z
---

User 2026-11-20 (Thanjavur short): "please check Colab VMs regularly as it hangs in between and our video generation is taking longer than usual".

Seen the same day: `cb.py up` printed "Session READY" and then hung 13 min; a `cb.py sh` watcher hung ~25 min after the VM had finished;
the earlier passive "wait until N frames" loop never noticed either.

**Why:** hidden Colab client hangs, not render speed, were adding the long idle gaps that made shorts take 8+ h.
**How to apply:** wrap every cb.py call in `timeout` (60 s for sh, 600 s for push); during a render run a watchdog that checks
every ~3 min (live Blender count, frame count on VM + Mac) and exits on DONE / STALL (no new frames for 2 checks) / HANG
(VM query fails twice) / jobs gone, so the session is woken. Template: ~/thanjavur-short/watchdog.sh. Rebalance Mac vs Colab with
0-byte placeholder files once you see per-machine speed. Same day, v3 render: the push folder still held the previous round's pulled frames, so `cb.py push` re-uploaded them and
colab_render.py (no-overwrite) skipped ~800 stale frames; the watchdog said DONE in 15 min. Render every round into a NEW
frames folder outside the pushed folder, and count only frames newer than the pushed .blend (`find -newer`).
Related: [[colab-blender-workspace]], [[thanjavur-short]].

2026-11-21 (Aakhri film overnight, 16,475 frames): this Pro+ account keeps ~2 L4 VMs; starting a 3rd got two VMs reclaimed
within the hour. VMs are ALSO reclaimed when their kernel sees no execution for ~25 min even while detached renders run:
run keepalive.sh (a trivial cb.py sh every 3 min per VM, separate from the download loop). One pull loop per VM (a shared
loop stalls on slow pulls). Placeholders (0-byte files) hand ranges between machines; pull only 100-frame groups complete
on one VM, then final_sweep.sh pulls split groups into a temp dir and copies only files > 20 KB. Never count waiters with
`pgrep -fc 'while pgrep'` inside a command that contains that text (it counts itself). Templates: ~/aakhri-train-film/
farm_job.sh, farm_start.sh, farm_watch.sh, keepalive.sh, final_sweep.sh, assemble.sh.

Farm balancer (Aakhri anime, 2026-11-21): ~/aakhri-train-film/anime_balance.py. Every 150 s it asks each VM for its running job ranges + missing
frames; an idle Mac or free VM slot takes the tail of the job with the longest ETA, reserved on the owner VM with empty placeholder files
(no-overwrite renders skip them; same-VM steals need no reservation). It also pulls 100-frame groups split across machines (the watcher
only pulls groups one VM holds whole) via --to temp and copies only files > 20 KB, so placeholders never overwrite frames.
Lesson: `timeout python3 cb.py ...` kills cb.py but leaves its `colab exec` child alive; nine piled up over 90 min and VM2 calls began
failing (Mac sat idle 5 min). Reap `colab exec` older than 15 min every tick.

2026-11-26 (Trident short), two render traps on Colab:
1. `blender -b X.blend -s A -e B -a` with timeline-marker cameras rendered two whole shots from the WRONG camera:
   - T6 frames 1047-1161 and T8 frames 1260-1327; T8 came out sky over a black, missing sea;
   - local `stills.py` renders of the same frames (explicit `sc.camera` + `frame_set`) were right.
   - Fix: render per frame with the marker camera set explicitly (`~/trident-short/blender/fixjob/render_frames.py` + `job.sh`), always with `-y`.
   - Check: correlate rendered frames with the build stills (90x160 grey) and re-render any shot below about 0.9.
2. `pkill -f 'bash -c blender...'` inside `cb.py sh` killed its own shell. Kill by PID via awk on `$2=="blender"` (`fixjob/killr.sh`).
3. A push's unpack hung after all parts had arrived. Fix: `cat push_N.* | tar -xzf - -C DIR`, then check md5.
4. Longwa village (2026-11-26): about 35 s a frame on an L4, with the GPU at 5 % and Blender at 110 % CPU.
   - Cause: single-threaded scene evaluation of 170k GN ground-cover instances with wind sway, plus 600+ houses.
   - Check: `nvidia-smi` plus `top`, mid-frame, before choosing a fix.
   - Fix: run 3-4 Blender processes per VM on disjoint ranges (12 CPUs, 53 GB RAM, about 11 GB RAM and 5.4 GB VRAM each).
   - Better: keep heavy ground cover static (wind in the shader, not in GN) so it is not re-evaluated every frame.
5. CORRECTION 2026-11-26: the Longwa village cost was NOT CPU. Profiling `frame_set` vs `render()` showed 0.5 s vs 37 s at 32 spp (4 spp: 10 s).
   - The cost was shadow casting by 170k scattered grass/tree instances. `visible_shadow=False` on the scatter plus 16 spp gave 13.5 s.
   - Freezing the GN wind gave nothing, and nvidia-smi's 5 % reading was misleading.
   - Running 3-4 Blender processes per VM (about 11 GB each) got BOTH VMs reclaimed. Use at most 2.
