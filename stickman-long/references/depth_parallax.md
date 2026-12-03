# Depth layers and the parallax camera

## depth_layers.py, step by step
1. Depth: DA-V2-Small (`depth-anything/Depth-Anything-V2-Small-hf`, transformers, MPS) on a <=1400 px copy, upsampled, normalised
   to disparity d in [0, 1] (1 = nearest) between the 0.5 and 99.5 percentiles.
2. Edge snap: two passes of `cv2.ximgproc.guidedFilter` with the picture as guide (r 12 eps 1e-3, then r 4 eps 2e-4). Without it
   the layer edges halo (fixed 2026-11-20, street awning edge).
3. Cuts: K-1 thresholds at depth quantiles, each slid to the emptiest histogram bin within +-10 bins (a real depth gap).
4. Layer k colour = picture with every nearer layer removed (mask dilated 9 px) and Telea-inpainted on a 700 px copy; alpha =
   smoothstep(t_k - 0.035, t_k + 0.035, d). Hard at depth jumps, wide and soft along floors and roads, so floors do not tear.
   L0 is opaque.
5. z per layer from its median disparity: 1/z linear in d between far_z 12 and near_z 3.
Outputs: `L*.png`, `depth.png`, `layers.json` (z, disparity range per layer), `preview_layers.jpg` (picture, depth, each layer on a
checkerboard), `grid.jpg` (0.1 grid for placing feet). `--layers 5` helps a scene with many separate depths; `--probe x,y` prints the
disparity and z at a point.

Venv: `~/.cache/depth-venv` (python 3.13, torch 2.15, transformers 5.23, opencv-contrib-python-headless 5.1). Rebuild with
`uv venv ~/.cache/depth-venv --python 3.13 && VIRTUAL_ENV=~/.cache/depth-venv uv pip install torch transformers opencv-contrib-python-headless scipy pillow numpy`.

## Camera (scene.tsx)
A layer point at rest position u (frame-widths) sits at X = u*z. Camera at (x, y, z) with lens zoom Z: u' = Z*(u*z - x)/(z_l - z).
So each layer is a CSS scale s = Z*z_l/(z_l - z) and translate tx = -Z*x/(z_l - z), ty = Z*y/(z_l - z). Stickmen use the same
transform at the z of the band under their feet, so they stay glued to their floor.

Moves (`cam.move`, `amt` scales, default ease in-out):
| move | what it does |
|---|---|
| hold | tiny drift + slight push (never fully still) |
| push / pull | dolly in / out 0.75 |
| right / left | truck 0.15 each way |
| rise / sink | pedestal with a little push |
| arcR / arcL | truck + push together (most "3D" looking) |
| follow | trucks with an actor (`follow: "<id>"`) |
| custom | `from` / `to` CamState {x, y, z, zoom, roll} |
`shake` 0-3 adds handheld/impact noise. Cover zoom is computed per shot over every layer so no frame edge ever shows.

## Failure modes and fixes
| Symptom | Cause | Fix |
|---|---|---|
| blurred band beside an object edge while moving | depth edge soft | guided filter present? fewer px of lateral move (`amt` 0.6) |
| smear strip at a frame edge | near layer slid inward | already handled by all-layer cover zoom; keep it |
| actor in front of a plant/bench that is nearer | same band | occluder matte (resolve writes `occ`); check `occ` exists |
| actor's legs cut by the floor | feet key on a nearer floor band than its body | move feet down a little or set `band` by hand |
| floor seam line while dollying | threshold crosses the floor | `--layers 3` for that image, or a lateral move instead of push |
| wires / poles vanish or double | thin features misdepthed | accept, or choose a set without wires |
