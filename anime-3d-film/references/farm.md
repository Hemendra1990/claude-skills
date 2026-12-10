# Render farm: 2 Colab L4 + the Mac, balanced to the last frame

Measured on the Aakhri anime render (2026-11-21, 16,475 frames, 1920x1080, EEVEE 24 samples): an L4 running 3 jobs made
~30 frames/min, 17-30 depending on the shots; the Mac made ~8 frames/min (about 7 s a frame). Both VMs plus the Mac with the balancer took
09:05 → 13:32. Without the balancer, the slowest of the six jobs would have finished at ~14:20.

## Contents
1. Prepare (pack, farm.env, ranges)
2. Start
3. Watch and balance
4. Sweep, assemble, check seams, finish
5. Stop everything
6. Problems seen

## 1. Prepare

- **One build state for every machine.** The VMs render `film_packed.blend`; the Mac renders the unpacked `film.blend` that
  it was packed from. Rebuild → repack → push → restart every machine. Mixed builds give seams. Restarting the anime farm
  from scratch on the fixed build was the right call.
- **Pack** (and check that it is not a preview build; a `--preview` save is 44 % and the VMs would render 845x475 without any error):
  ```bash
  /Applications/Blender.app/Contents/MacOS/Blender -b blender/out/film.blend --python-expr "import bpy,sys; sys.path.insert(0,'$HOME/.claude/skills/zackd-3d-shorts/scripts'); import world_kit as wk; s=bpy.context.scene; assert s.render.resolution_percentage==100, 'preview build'; print('SAMPLES', s.eevee.taa_render_samples); print(wk.pack_for_colab('$PWD/colab_push/film_packed.blend'))"
  ```
  `world_kit.pack_for_colab(dst)` packs every image and saves an uncompressed copy. Put
  `film_packed.blend`, any side blend, and `colab_render.py` (`scripts/farm/colab_render.py`) in `$PUSH`.
  Check the md5 after pushing (farm_start.sh does).
- **Samples must match.** VMs use the blend's own `eevee.taa_render_samples`; the Mac's `render_range.py` takes samples
  as an argument. Read the blend's value and put it in `SAMPLES`.
- **farm.env:** copy `scripts/farm/farm.env.example` into the project and edit it. Every farm script reads it (`FARM_ENV`).
- **Ranges:** VM1 frames 0 .. ~46 %, VM2 the next ~46 %, the Mac the last ~8 % (its speed share). Split each VM range in three jobs.

## 2. Start

```bash
CB=~/.claude/skills/colab-blender/scripts/cb.py; F=~/.claude/skills/anime-3d-film/scripts/farm; BL=/Applications/Blender.app/Contents/MacOS/Blender
CB_SESSION=film1 python3 $CB up > colab_up1.log 2>&1 &   CB_SESSION=film2 python3 $CB up > colab_up2.log 2>&1 &
# when each log shows the setup line with "NVIDIA L4" (llvmpipe = software EEVEE: stop and rerun up):
$F/farm_start.sh film1 0 2532 2533 5065 5066 7599
$F/farm_start.sh film2 7600 10132 10133 12666 12667 15199
nohup caffeinate -i $BL -b blender/out/film.blend --python ~/.claude/skills/anime-3d-film/scripts/render_range.py -- frames_mac 100 24 15200 16474 > mac.log 2>&1 &
$F/keepalive.sh > keepalive.log 2>&1 &
```
Start rendering on a VM as soon as its push ends. A VM left idle after setup gets reclaimed. If a push fails with HTTP 500, the
VM setup never ran (`/content/_xfer` missing): run `cb.py up` again.

## 3. Watch and balance (both in the background; their exit is the wake-up)

```bash
FARM_ENV=farm.env $F/farm_watch.sh > watch.log 2>&1          # pulls every 100-frame group one VM holds whole; DONE / STALL / HANG
FARM_ENV=farm.env python3 $F/balance.py                       # log: balance.log
```
`balance.py` runs every 150 s:
- **Queries each VM** for its running job ranges, the missing frames in each job, and the real frames it holds.
- **Fills a free VM slot** (fewer than 3 jobs) with the second half of the job that has the longest time left, on either VM. A tail
  taken from the other VM is reserved there with empty placeholder files (Blender's no-overwrite skips them). On the same VM
  no reservation is needed, because the older job skips frames the newer one has already written.
- **Gives an idle Mac work:** the tail of the slowest job, sized so both finish together (`k = left × mac_rate / (job_rate + mac_rate)`).
- **Pulls split groups.** A 100-frame group divided between machines is pulled once every frame exists somewhere, into
  a temp folder, and only files over 20 KB are copied across.
- **Reaps** `colab exec` clients older than 15 min. `timeout python3 cb.py ...` kills cb.py but leaves its child running;
  nine piled up over 90 minutes and VM2 calls began failing.
- **Exits 0** when every frame is local and nothing is running. Frames that no machine holds at the end are rendered on the Mac.

Status for the user: `tail -3 watch.log; tail -4 balance.log; ls $MAC_OUT | wc -l`. Report frames done per machine,
the percentage, and an ETA from the measured rates. The user asks often during long renders.

## 4. Sweep, assemble, check seams, finish

```bash
FARM_ENV=farm.env $F/final_sweep.sh              # only when something is still missing after balance.py/watch exit
FARM_ENV=farm.env $F/assemble.sh                 # symlinks in $FINAL, "missing 0 frames", decode check
~/.cache/depth-venv/bin/python -I $F/seam_check.py final_frames frames_mac   # every Mac/VM switch vs its neighbours
python3 ~/.claude/skills/anime-3d-film/scripts/finish.py final_frames audio/mix.wav film_1080p.mp4 --sat 1.22 \
        --grade "9120-9870:eq=saturation=0.35:brightness=-0.02,colorbalance=bs=0.10:bm=0.06,vignette=PI/4.5"
```
A seam flagged LOOK is either a real cut that falls on a range boundary (Aakhri 5066: a cut from the stairs to Arjun's
close-up) or a render mismatch; look at the two frames. Then check: ffprobe (1920x1080, 30 fps, frame count, duration = the realistic
or animatic cut's), a scan for black and frozen stretches (`blackdetect` with pix_th 0.10, because TV-range black is 16/255, plus `freezedetect`), a 24-frame contact
sheet to look at (`fps=1/23,scale=384:216,tile=6x4`), and the retention scorer.

## 5. Stop everything (the VMs bill until stopped)

```bash
for s in film1 film2; do CB_SESSION=$s timeout 120 python3 $CB down; done
pkill -f '[k]eepalive.sh'; pkill -f '[b]alance.py'; ps -eo pid,command | grep '[c]olab exec' | awk '{print $1}' | xargs -r kill
colab sessions        # must say no active sessions
```
Stop the VMs only after `assemble.sh` says "missing 0 frames": frames still on a VM are lost when it stops.

## 6. Problems seen

| Symptom | Cause | Fix |
|---|---|---|
| Mac idle for minutes, "reserve failed" in balance.log | stale `colab exec` clients blocking the VM kernel | the balancer reaps them now; to clear by hand, kill `colab exec` processes older than 15 min |
| A group never arrives although every frame is rendered | it is split between machines (the watcher only pulls whole groups) | balance.py split-group pulls, or final_sweep.sh |
| Placeholder (0 bytes) overwrote a real frame | pulled a group straight into the frames folder from the VM holding placeholders | always pull split groups `--to` a temp folder, copy files > 20 KB only |
| Frames between two scenes hold the previous picture | `cuts()` ended a scene's last shot too early | fixed in shotlib.cuts (see film-engine.md) |
| `pgrep -fc` "illegal option" in a Mac wait loop | macOS pgrep has no -c | `pgrep -f ... | wc -l` |
| A whole VM's jobs fail in seconds | something the render reads was not pushed | push everything the .blend reads; pack images; check the md5 |
| ffmpeg fails on a 67 % render | odd frame height (723) | scale to an even size (`scale=1280:720`) |
