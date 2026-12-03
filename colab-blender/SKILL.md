---
name: colab-blender
description: Run our Blender work (SDF creature kit, BlenderKit/GLB exports, Eevee or Cycles renders, toonstudio farm shots) on a Google Colab GPU VM instead of this 16 GB Mac, driven from the terminal through Google's official `colab` CLI. Same Blender version as the Mac, a headless Blender that answers bl.py's socket protocol on the VM, and push/pull of mirrored folders, so existing scripts run unchanged. Use whenever the user picks "Colab" for Blender on a new short, film or long film, says "run it on Colab", "use the cloud GPU", "my Mac is slow / out of RAM", or wants Blender renders or asset builds offloaded, even if they do not name this skill.
---

# Blender on Colab

> **Render output location (user rule 2026-12-01, date-wise):** every rendered file of a video made with this skill goes to `/Volumes/Learning/KevitChannel2DAnimation/Videos/<Shorts|Long>/<YYYY-MM-DD>/<slug>/` (`Shorts` for vertical shorts, `Long` for long videos and films; the date is the day the video is started, e.g. `Videos/Shorts/2026-12-01/moscow-church-pool/`). Inside it: `final/` (2K/1080p masters + phone/share copies), `thumb/` (thumbnails), `docs/` (YOUTUBE.md, SCRIPT.md, REPORT.md, CREDITS.md, cue sheet, scene graph), `drafts/` (540p drafts, previews, test encodes), `frames/` (PNG/frame sequences, stills, gate packs). This overrides any `out/`, `~/<slug>-short/out`, `renders/`, `stills/` or `frames/` path written elsewhere in this skill or its scripts (pass the Videos path as the output argument; Colab pulls land there too). The project folder keeps only sources (scripts, voice takes, audio stems, code, .blend, GLBs) and never renders. Never put renders on the system disk or the home folder. After delivery: copy the docs into `docs/`, then ask before deleting `drafts/`, `frames/` and any render left in the project folder; keep `final/`, `thumb/` and `docs/`.

Built 2026-11-13 at the user's request: "setup our workspace in google colab for faster generation of the blender
assets and minimise the pressure in my local machine". Account: hemendra7011@gmail.com, Colab **Pro+**
(987 compute units on 2026-11-13). The `colab` CLI (google-colab-cli 0.8.0, `uv tool install google-colab-cli`) is
signed in once with the OAuth token in the macOS keychain. If a call says it is not signed in, ask the user to run
`colab sessions` in their own Terminal and paste the code back. Never handle the code yourself.

## Ask first: Colab or this Mac?

**User rule (2026-11-13):** for every new short, film or long film, ask where Blender runs, Colab or local, in the first reply
and before any Blender work. Put it in the same message as any other opening question. Skip it when the request already says.
Recommend Colab when the work is heavy: many creatures, BlenderKit exports, Eevee/Cycles frames, or other jobs running on the Mac.
Recommend local when the work is live in the open Blender (MCP socket, `bl.py --step` with view3d, the user watching the
viewport) or when Blender use is tiny.

## Measured (2026-11-13, same scene, 1920x1080, smoke.py)

| Machine | Cycles 128 spp, warm frame | Eevee 32 spp, warm frame | CPUs / RAM | Cost |
|---|---|---|---|---|
| Mac M5 (Metal) | 13.6 s | 3.7 s | 10 / 16 GB, shared with everything | free, but the Mac is busy |
| Colab **L4** (default) | **8.9 s** | **0.6 s** | 12 / 53 GB | ~1.9 CU/hr |
| Colab T4 | 44.9 s | 3.2 s | 2 / 12.7 GB | ~1.15 CU/hr |

The T4 is slower than the Mac at Cycles, so do not use it. A100/H100 cost far more, so ask before using them.
Himalaya ibex end to end on an L4 (SDF → rig → UV → bake → GLB): 39 s. The GLB matched the local one (199,807 triangles, 13 joints);
only the UV packing of tiny islands differed, and each texture matches its own UVs.

## Commands (`scripts/cb.py`, session `kevit-blender`, env `CB_SESSION` to change)

```bash
CB=~/.claude/skills/colab-blender/scripts/cb.py
python3 $CB up                     # new L4 VM (or reuse), Blender = local version, NVIDIA EGL, bl_server on :9876   (~1.5-5 min)
python3 $CB push ~/my-short/blender --exclude glb out prev   # mirrored to the SAME absolute path on the VM
python3 $CB serve /Users/hemendra/my-short/blender/cast.blend   # VM Blender server with that file open
python3 $CB py ~/my-short/blender/make_creature.py ibex       # runs ON the VM; its bl.py calls hit the VM Blender
python3 $CB bl -c "import bpy; print(len(bpy.data.objects))"  # one call into the VM Blender (same as bl.py)
python3 $CB sh "blender -b shot.blend --python /content/_cb/cb_gpu.py -o //frames/#### -a" --cwd /Users/hemendra/x
python3 $CB job assets "blender -b --python town.py -- out" --cwd /Users/hemendra/x   # ANY job over ~1 min: detached + followed, survives drops
python3 $CB bg farm "cd /x && python3 render_all.py"; python3 $CB log farm -f   # same, start now and follow later
python3 $CB pull /Users/hemendra/my-short/blender --only "glb/*.glb" "out/*_col.png"   # only files new since the push
python3 $CB sh "blender -b --python /content/_cb/still_glb.py -- IN.glb /content/check/x.png"  # quick look at a GLB
python3 $CB down                   # STOP the VM when the batch is done (idle VMs bill until reclaimed)
```

- **Mirrored paths.** Push extracts to the same absolute path on the VM (the VM runs as root), so scripts with hard-coded
  `/Users/hemendra/...` paths (blender_build.py, export.py) need no edits.
- **Pull is safe by default.** It brings back only files created or changed on the VM since that folder's push. Use `--to DIR`
  so results land beside the originals instead of over them, then copy across what you want. `--all` pulls everything.
- **Cycles on the GPU.** Blender preferences do not carry into `blender -b`, so pass `--python /content/_cb/cb_gpu.py`
  before `-a`/`-f` (OptiX). The bl_server turns the GPU on for itself.
- **Python packages on the VM:** trimesh, scipy, scikit-image, pillow, numpy (vm_setup). Add others with `cb.py sh "pip install x"`.

## Gotchas found while building it (all fixed in the scripts)

- **Eevee was running in software.** Colab ships `libEGL_nvidia` in `/usr/lib64-nvidia` but registers only Mesa with glvnd, so
  Eevee silently used llvmpipe (141 s a frame). vm_setup writes `/usr/share/glvnd/egl_vendor.d/10_nvidia.json`. The
  setup line prints `"gl": "NVIDIA L4/PCIe/SSE2"`; if it says llvmpipe, Eevee is slow again.
- **A silent `sh` loses its websocket** ("RuntimeError: Connection was lost", 2026-11-13: two Blender builds piped through grep
  printed nothing for minutes and died). Use `cb.py job` for anything longer than a minute: it runs detached with `setsid nohup`,
  writes the exit code to `/content/_logs/NAME.rc` and polls the log, retrying a dropped poll.
- **The `colab exec` client can hang** after the kernel has finished, because it missed the idle message. cb.py wraps every
  snippet so it prints `__CB_RC__=N` last, then stops reading and kills the client. Keep that wrapper.
- `pkill -f bl_server.py` inside the start command kills its own shell, because the pattern is in its command line. Use the PID file.
- Do not name a helper `gpu.py`: Blender has a built-in `gpu` module, so the helper is `cb_gpu.py`.
- **Idle VMs get reclaimed.** An idle T4 was gone within about 25 minutes, along with everything in `/content`. Pull results
  as soon as a job ends, and run `cb.py up` again before the next batch (Blender reinstalls in ~45 s).
- **Push sends its 40 MB parts 6 at a time** (2026-11-14; `CB_PUSH_JOBS` to change), 6-9 MB/s instead of ~1.5, with a 900 s timeout and 3 tries per part:
  a single stuck upload had hung a push for 2 hours. A 1.5 GB set now reaches a fresh VM in 4-9 minutes.
- **A VM that waits idle after setup gets reclaimed** (2026-11-14: a G4 and an L4, ready but never given work, were gone within 2 hours).
  Start rendering on a VM the moment its push ends. A render farm should download each finished chunk at once, so a lost VM costs one chunk.
- **Push everything the render reads.** Pushing a project with `--exclude ./out` left out `out/timeline.json`, so every chunk failed in seconds.
- **The `colab exec` client can hang on a finished `job`** (14 minutes on 2026-11-14). In a farm, kill any `colab exec` older than about
  twice a chunk's time; `cb.py job` then polls again and reads the result.
- **`colab sessions` can list `[?]` assignments with no local name**, which `colab stop` cannot reach. Stop one by its endpoint with the CLI's
  own Python: `~/.local/share/uv/tools/google-colab-cli/bin/python -c "from colab_cli.common import state; state.client.unassign('ENDPOINT')"`.
- **Transfers are slow, about 2 MB/s each way per upload.** `colab upload` sends base64 through the Jupyter contents API (162 MB took 81 s).
  Push sources and .blend files once and pull only the outputs. Big downloads (Poly Haven, Blender releases, pip) should run
  on the VM itself, where the network is fast.
- BlenderKit is not set up on the VM: it needs the user's API key, and we never type keys. Download BlenderKit assets on the Mac
  as usual and push the .blend, or have the user add the key themselves.
- `colab ssh` returns `Permission denied (publickey)` for this account. cb.py does not need ssh.
- Never run `colab repl`, `colab auth` or `colab drivemount` from an agent (they need a TTY).
- **Before you finish, run `colab sessions`** and `colab stop -s NAME` anything still listed. On 2026-11-13 an L4 `kevit-blender` was
  listed as active at delivery although it had been stopped hours earlier; a forgotten L4 bills ~1.9 CU/hr.

## Files

| File | Runs on | What |
|---|---|---|
| `scripts/cb.py` | Mac | the CLI above (stdlib only, wraps `colab`) |
| `scripts/vm_setup.py` | VM kernel | Blender install (version from the Mac), apt libraries, EGL vendor, pip packages; idempotent |
| `scripts/bl_server.py` | VM Blender | JSON socket server on 127.0.0.1:9876, same protocol as the MCP addon (`execute_code`, `get_scene_info`, `ping`) |
| `scripts/cb_gpu.py` | VM Blender | `enable_gpu()` for Cycles (OptiX → CUDA → Metal); as a `--python` script it sets every scene to GPU |
| `scripts/smoke.py` | either | the benchmark above (`-- cycles|eevee OUT`) |
| `scripts/gl_probe.py`, `still_glb.py` | VM Blender | GL renderer check; one Eevee still of a GLB |
