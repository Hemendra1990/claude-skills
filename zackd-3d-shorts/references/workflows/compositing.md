# Compositing

Only tutorial 1 uses the compositor, and its whole post-process is three nodes. Tutorial 2 uses none: frames go
from the render straight to the edit.

## Glow and lens distortion (tutorial 1, 2:22:56 to 2:25:17)

**Purpose.** Make the emissive arrows bloom, and add the slight lens distortion the reference short has
(said 2:24:26).

### Graph (obs 2:25:14, rechecked by the lead and by the consolidator)

```
Render Layers .Image -> Glare -> Lens Distortion -> Composite
                                                 -> Viewer
```

| Node | Setting | Value |
|---|---|---|
| Glare | Type | Fog Glow |
| Glare | Quality | High (was Medium) |
| Glare | Mix | 0.000 |
| Glare | Threshold | 1.000 |
| Glare | Size | 8 |
| Lens Distortion | Distortion | 0.030 |
| Lens Distortion | Dispersion | 0.030 |
| Lens Distortion | Fit | on |
| Lens Distortion | Projector, Jitter | off |
| Composite, Viewer | Use Alpha | on |

Also set: Render > Performance > Compositor device GPU (obs 2:21:11), and viewport shading > Compositor
"Always", so the result shows in the viewport (obs 2:25:02).

### Steps (obs)

1. Compositing workspace, tick Use Nodes.
2. Shift+A (said) > Glare, dropped on the link. Type Fog Glow, Quality High.
3. Shift+A > Lens Distortion after it.
4. Dispersion: tried 0.100, kept 0.030.
5. Distortion: tried 0.700 (the picture bulged into an ellipse), 0.1, 0.02, kept 0.030.
6. Tick Fit to remove the dark curved corners the distortion leaves.

### Why these values work

Threshold 1.000 means only pixels brighter than 1.0 glow. The arrows' emission is 2.7, the rest of the frame is
below 1, so the arrows bloom and nothing else does (inf from the two readings). To make something else glow,
give it emission above the threshold; do not lower the threshold, or the whole bright set blooms.

### Python (tested in 5.2.2)

```python
comp.glow_and_lens(scene)                                  # the tutorial's values
comp.glow_and_lens(scene, threshold=1.0, glare_size=0.5, distortion=0.03, dispersion=0.03, fit=True)
comp.clear(scene)                                          # no compositor, as in tutorial 2
```

### Expected result

Grid lines bow slightly toward the frame edges, with a faint colour fringe at the borders; emissive objects have
a soft halo. Measured on the demo at 540 x 960: with the Lens Distortion node on, grid lines near the bottom
move 14 to 21 px at the centre column and 8 to 11 px at the edge, about 2 % of the frame height. That is the
size of effect a coefficient of 0.03 should give, so the tutorial's value carries over to Blender 5.2 unchanged.

## Version differences (tested)

The compositor changed more than any other area between 4.3 and 5.2.

| | Blender 4.3 (tutorial) | Blender 5.2.2 |
|---|---|---|
| Where the tree lives | `scene.node_tree` | a node group assigned to `scene.compositing_node_group` |
| Output | Composite node | no Composite node; a Group Output with an Image socket on the group's interface |
| Glare settings | node properties (`glare_type`, `quality`, `threshold`, `size`, `mix`) | input sockets: `Type`, `Quality`, `Threshold`, `Size`, `Strength`, and more |
| Glare Size | an integer; 8 in the tutorial | a fraction from 0 to 1 |
| Lens Distortion | `use_fit`, `use_jitter`, `use_projector` properties; Distortion and Dispersion sockets | all sockets: `Distortion`, `Dispersion`, `Fit`, `Jitter`, `Type` |

**The Glare Size does not carry over as a number.** `glow_and_lens` uses 0.5 on 5.x. That is what I believe
Blender's own file conversion produces for an old size of 8 (each step halves, 9 being full size), but I could
not open a 4.3 file here to confirm it. Treat 0.5 as a starting point and match the glow by eye against
`demo/still_084.jpg` or your reference.

The 4.x branch of `glow_and_lens` follows the 4.3 API and has **not been run** (no 4.x Blender on this Mac).

## Common mistakes

- Distortion without Fit leaves dark curved corners (obs 2:25:06).
- Distortion set too high: 0.7 is unusable (obs 2:24:23).
- Judging the glow in a viewport with the compositor off. Set viewport Compositor to Always.
- Lowering the threshold to get more glow, which blooms the whole bright floor.
- Expecting the compositor to run in a still rendered from a script that never assigned the node group: check
  `scene.compositing_node_group` is set (5.x) or `scene.use_nodes` is on (4.x).
