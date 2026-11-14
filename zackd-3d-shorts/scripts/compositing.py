"""Compositor finish: glow plus slight lens distortion.

Tutorial 1's whole post-process is three nodes (read at 2:25:14, Blender 4.3.1):

    Render Layers -> Glare -> Lens Distortion -> Composite (and Viewer)

    Glare            Fog Glow, quality High, Mix 0.000, Threshold 1.000, Size 8
    Lens Distortion  Distortion 0.030, Dispersion 0.030, Fit on, Projector off, Jitter off

Only pixels brighter than 1.0 glow, which is why the arrows' emission is set to 2.7: they bloom and the rest of
the frame does not. Fit hides the dark curved corners that distortion leaves. Tutorial 2 uses no compositor.

Blender 5.x moved the compositor from scene.node_tree to a node group on the scene, turned the Glare and Lens
Distortion properties into input sockets, and removed the Composite node in favour of a Group Output. This file
handles both. The 5.x path is tested; the 4.x path follows the 4.3 API and has not been run here.
"""
import bpy
import zd_compat as zc


def _set_socket(node, name, value):
    if name in node.inputs:
        try:
            node.inputs[name].default_value = value
            return True
        except (TypeError, ValueError):
            return False
    return False


def glow_and_lens(scene=None, threshold=1.0, glare_size=0.5, quality="High", distortion=0.03, dispersion=0.03,
                  fit=True, legacy_size=8):
    """Build the Glare + Lens Distortion tree on the scene. Returns the node tree.

    glare_size   Blender 5.x: a 0 to 1 fraction of the image. The tutorial's "Size 8" is the 4.x integer scale and
                 does not carry over as a number. 0.5 is the value I believe Blender's own file conversion gives for
                 an old size of 8 (each step halves, with 9 as full size); I could not check that against a 4.3 file
                 here, so compare the glow by eye and adjust.
    legacy_size  used only on Blender 4.x, where Size is an integer from 6 to 9.
    """
    scene = scene or bpy.context.scene
    scene.use_nodes = True

    if hasattr(scene, "compositing_node_group"):                 # Blender 5.x
        nt = bpy.data.node_groups.new("ZD Glow and Lens", "CompositorNodeTree")
        scene.compositing_node_group = nt
        rl = nt.nodes.new("CompositorNodeRLayers")
        glare = nt.nodes.new("CompositorNodeGlare")
        lens = nt.nodes.new("CompositorNodeLensdist")
        out = nt.nodes.new("NodeGroupOutput")
        nt.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        results = {
            "Glare Type": _set_socket(glare, "Type", "Fog Glow"),
            "Glare Quality": _set_socket(glare, "Quality", quality),
            "Glare Threshold": _set_socket(glare, "Threshold", threshold),
            "Glare Size": _set_socket(glare, "Size", glare_size),
            "Lens Distortion": _set_socket(lens, "Distortion", distortion),
            "Lens Dispersion": _set_socket(lens, "Dispersion", dispersion),
            "Lens Fit": _set_socket(lens, "Fit", fit),
        }
        _set_socket(lens, "Jitter", False)
        missing = [k for k, ok in results.items() if not ok]
        if missing:
            raise zc.ZDError("compositor sockets not found in this Blender version: %s" % missing)
        nt.links.new(rl.outputs["Image"], glare.inputs["Image"])
        nt.links.new(glare.outputs["Image"], lens.inputs["Image"])
        nt.links.new(lens.outputs["Image"], out.inputs[0])
        viewer = nt.nodes.new("CompositorNodeViewer")
        nt.links.new(lens.outputs["Image"], viewer.inputs[0])
    else:                                                        # Blender 4.x
        nt = scene.node_tree
        for n in list(nt.nodes):
            nt.nodes.remove(n)
        rl = nt.nodes.new("CompositorNodeRLayers")
        glare = nt.nodes.new("CompositorNodeGlare")
        glare.glare_type = "FOG_GLOW"
        glare.quality = quality.upper()
        glare.mix = 0.0
        glare.threshold = threshold
        glare.size = legacy_size
        lens = nt.nodes.new("CompositorNodeLensdist")
        lens.use_fit, lens.use_jitter, lens.use_projector = fit, False, False
        lens.inputs["Distortion"].default_value = distortion
        lens.inputs["Dispersion"].default_value = dispersion
        comp = nt.nodes.new("CompositorNodeComposite")
        viewer = nt.nodes.new("CompositorNodeViewer")
        nt.links.new(rl.outputs["Image"], glare.inputs["Image"])
        nt.links.new(glare.outputs["Image"], lens.inputs["Image"])
        nt.links.new(lens.outputs["Image"], comp.inputs["Image"])
        nt.links.new(lens.outputs["Image"], viewer.inputs["Image"])

    for i, n in enumerate((rl, glare, lens)):
        n.location = (i * 260, 0)
    if hasattr(scene.render, "compositor_device"):
        try:
            scene.render.compositor_device = "GPU"      # tutorial 1 sets the compositor device to GPU (2:21:11)
        except TypeError:
            pass
    return nt


def clear(scene=None):
    """Remove the compositor tree so renders come out untouched (tutorial 2's shots)."""
    scene = scene or bpy.context.scene
    if hasattr(scene, "compositing_node_group"):
        scene.compositing_node_group = None
    else:
        scene.use_nodes = False
    return scene
