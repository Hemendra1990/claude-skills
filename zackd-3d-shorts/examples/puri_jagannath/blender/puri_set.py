"""Puri set: Jagannath temple (user's Meshy GLB) with a removable lime-plaster shell on the main tower, town, sky.

    blender -b --factory-startup --python puri_set.py -- out/set.blend [--preview DIR] [--pct 40] [--front Z]

Axes: X east (Lion Gate), Y north, Z up, ground z 0. Sea to the south (-Y).
"""
import math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.expanduser("~/.claude/skills/zackd-3d-shorts/scripts"))
sys.path.insert(0, HERE)
import bpy, bmesh
from mathutils import Vector, Matrix
import zd_compat as zc
import world_kit as wk
import temple_kit as tk
import town_kit as tw
import sea_kit as sk

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv and not argv[0].startswith("--") else os.path.join(HERE, "out", "set.blend")
def opt(k, d=None):
    return argv[argv.index(k) + 1] if k in argv else d

ROOT = os.path.expanduser("~/puri-jagannath-short")
wk.set_assets(os.path.join(ROOT, "assets"))
TEX = os.path.join(ROOT, "assets", "tex")
random.seed(1975)


def col(name, parent=None):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    par = parent or bpy.context.scene.collection
    if c.name not in [x.name for x in par.children]:
        par.children.link(c)
    return c


def sun_lamp(name, elev, azim, energy=4.2, color=(1.0, 0.93, 0.82), angle=1.2):
    """azim: compass bearing the light COMES FROM (0 = north, 90 = east)."""
    d = bpy.data.lights.new(name, "SUN"); d.energy = energy; d.color = color; d.angle = math.radians(angle)
    o = bpy.data.objects.new(name, d); bpy.context.scene.collection.objects.link(o)
    # sun direction vector pointing from the light toward the scene
    a, e = math.radians(azim), math.radians(elev)
    to_sun = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))
    o.rotation_euler = (-to_sun).to_track_quat("-Z", "Y").to_euler()
    return o


def horizon_rgb(sc):
    """Average colour of the sky image's horizon band (rows just above the middle), times the world's camera strength."""
    import numpy as np
    env = [n for n in sc.world.node_tree.nodes if n.type == "TEX_ENVIRONMENT"][0].image
    w, h = env.size
    px = np.array(env.pixels[:]).reshape(h, w, 4)
    band = px[int(h * 0.50):int(h * 0.53), :, :3].reshape(-1, 3)
    c = band.mean(0)
    return tuple(float(v) for v in c)


def build():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    sc = bpy.context.scene
    T = col("TEMPLE")
    ctl = bpy.data.objects.new("Plaster Ctl", None); sc.collection.objects.link(ctl)
    ctl["front"] = float(opt("--front", 200.0))          # world z of the reveal front: >= tower top = fully plastered
    ctl.location = (tk.VIM.x, tk.VIM.y, 0)
    temple = tk.import_temple(T)
    tk.stone_detail(temple, tex_diff=os.path.join(TEX, "sandstone_cracks_diff.jpg"))
    # user 2026-11-17 "very warm": the Meshy stone reads rust-orange; pull it toward Puri's grey-brown khondalite
    for m in temple.data.materials:
        if not (m and m.use_nodes):
            continue
        nt_ = m.node_tree; pr_ = next((n for n in nt_.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if pr_ is None or not pr_.inputs["Base Color"].links:
            continue
        s_ = pr_.inputs["Base Color"].links[0].from_socket
        hs_ = nt_.nodes.new("ShaderNodeHueSaturation"); hs_.inputs["Saturation"].default_value = 0.72; hs_.inputs["Hue"].default_value = 0.505
        nt_.links.new(s_, hs_.inputs["Color"]); nt_.links.new(hs_.outputs[0], pr_.inputs["Base Color"])
    tk.replace_flags(temple, T, wk)
    pm = tk.plaster_material("T Lime Plaster", ctl, tex_diff=os.path.join(TEX, "white_rough_plaster_diff.jpg"))
    shell = tk.plaster_shell_v2(temple, T, pm, offset=float(opt("--push",0.68)), sig_th=float(opt("--sth",1.0)), sig_z=float(opt("--sz",1.0)), z1=45.6)
    SCF = col("SCAFFOLD")
    bam = wk.photo("T Bamboo", "rough_plaster_broken", 1.0, "#B89A62", bump=0.3, sat=0.7)
    plank = wk.photo("T Plank", "castle_wall_slates", 1.5, "#8A6A48", bump=0.3, sat=0.6)
    tk.scaffold(SCF, bam, plank, shell=shell)
    G = col("GROUND")
    gm = wk.photo("G Town Ground", "sandy_gravel_02", 4.0, "#CFC6B6", bump=0.4, sat=0.5)   # was #C9B8A0 sat 0.8: orange
    # beyond the town (~650 m from the temple): green paddy and coconut-grove ground, blended by distance
    nt = gm.node_tree; pr = nt.nodes["Principled BSDF"]
    src = pr.inputs["Base Color"].links[0].from_socket
    geo = nt.nodes.new("ShaderNodeNewGeometry"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Position"], sep.inputs[0])
    ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"
    cxy = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(sep.outputs["X"], cxy.inputs["X"]); nt.links.new(sep.outputs["Y"], cxy.inputs["Y"])
    nt.links.new(cxy.outputs[0], ln.inputs[0])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.004; nt.links.new(geo.outputs["Position"], nz.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 560.0; mr.inputs["From Max"].default_value = 760.0
    nt.links.new(ln.outputs["Value"], mr.inputs["Value"])
    fields = nt.nodes.new("ShaderNodeValToRGB")
    fields.color_ramp.elements[0].color = (0.16, 0.24, 0.07, 1); fields.color_ramp.elements[1].color = (0.30, 0.36, 0.12, 1)
    fields.color_ramp.elements.new(0.5).color = (0.22, 0.30, 0.09, 1)
    nt.links.new(nz.outputs["Fac"], fields.inputs[0])
    mulf = nt.nodes.new("ShaderNodeMix"); mulf.data_type = "RGBA"; mulf.blend_type = "MULTIPLY"; mulf.inputs[0].default_value = 0.85
    nt.links.new(fields.outputs[0], mulf.inputs[6]); nt.links.new(src, mulf.inputs[7])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    ym = nt.nodes.new("ShaderNodeMapRange"); ym.inputs["From Min"].default_value = -640.0; ym.inputs["From Max"].default_value = -420.0
    nt.links.new(sep.outputs["Y"], ym.inputs["Value"])
    gmul = nt.nodes.new("ShaderNodeMath"); gmul.operation = "MULTIPLY"
    nt.links.new(mr.outputs["Result"], gmul.inputs[0]); nt.links.new(ym.outputs["Result"], gmul.inputs[1])
    nt.links.new(gmul.outputs[0], mx.inputs[0]); nt.links.new(src, mx.inputs[6]); nt.links.new(fields.outputs[0], mx.inputs[7])
    nt.links.new(mx.outputs[2], pr.inputs["Base Color"])
    tw.land(gm, G)
    if "--notown" not in argv:
        TR = col("TREES"); trees = tw.tree_protos(TR)
        TW = col("TOWN"); tw.town(TW, trees=trees)
        tw.far_trees(TR, trees)
        PL = col("PALMS"); tw.palms(PL, tw.palm_protos(PL))
        SE = col("SEA"); sk.near_ocean(SE); sk.far_sea(SE); sk.beach(SE)
        BO = col("BOATS"); sk.fishing_boats(BO)
        SH = col("SHIPS"); tw.ships(SH)
        road = wk.box("G Bada Danda", (tw.DANDA_X1 - tw.COMP[1] + 10, tw.DANDA_HW * 2, 0.06), ((tw.DANDA_X1 + tw.COMP[1]) / 2, 0, 0.0),
                      wk.photo("G Danda", "sandy_gravel_02", 3.0, "#D6CEC2", bump=0.4, sat=0.5, val=1.15), G)
        ring = wk.photo("G Ring Street", "sandy_gravel_02", 3.0, "#DCD3C5", bump=0.4, sat=0.5)   # was sat 1: orange
        x0, x1, y0, y1 = tw.COMP
        wk.box("G Ring", (x1 - x0 + 28, y1 - y0 + 28, 0.04), ((x0 + x1) / 2, (y0 + y1) / 2, 0.0), ring, G)
    sky = opt("--sky", "kloofendal_48d_partly_cloudy_puresky_8k")
    wk.hdri_world(sc, os.path.join(ROOT, "assets/hdri/%s.hdr" % sky), strength=1.0, light=float(opt("--skylight", 0.42)), rot_z_deg=float(opt("--skyrot", 0)))
    sun_lamp("Sun", float(opt("--sunel", 22)), float(opt("--sunaz", 115)), energy=float(opt("--sunE", 5.5)), color=(1.0, 0.82, 0.62))
    hz = horizon_rgb(sc)
    # below the horizon the sky image shows a pale band under the far geometry's edge: paint it the haze colour
    wn = sc.world.node_tree
    bgn = wn.nodes["Background"]; srcc = bgn.inputs["Color"].links[0].from_socket
    tcw = wn.nodes.new("ShaderNodeTexCoord"); sepw = wn.nodes.new("ShaderNodeSeparateXYZ"); wn.links.new(tcw.outputs["Generated"], sepw.inputs[0])
    mrw = wn.nodes.new("ShaderNodeMapRange"); mrw.inputs["From Min"].default_value = 0.004; mrw.inputs["From Max"].default_value = -0.004
    wn.links.new(sepw.outputs["Z"], mrw.inputs["Value"])
    mxw = wn.nodes.new("ShaderNodeMix"); mxw.data_type = "RGBA"
    wn.links.new(mrw.outputs["Result"], mxw.inputs[0]); wn.links.new(srcc, mxw.inputs[6]); mxw.inputs[7].default_value = (*hz, 1)
    wn.links.new(mxw.outputs[2], bgn.inputs["Color"])
    wk.haze(sc, hz, start=120.0, depth=float(opt("--hazed", 4600.0)), strength=float(opt("--haze", 0.8)), mist_erode=5)   # was 1.2, no erode: white tree outlines
    # palm leaves: crisp alpha (no half-transparent sky-mixed fringe) and no backlit translucency glow (read white)
    for m_ in bpy.data.materials:
        if not (m_.use_nodes and (m_.name.startswith("MI_MWPalmTree_Canopy") or m_.name == "Coconut Palm leaves")):
            continue
        nt_ = m_.node_tree
        for n_ in list(nt_.nodes):
            for i_ in n_.inputs:
                if i_.name == "Alpha" and i_.is_linked and not n_.get("clipped"):
                    g_ = nt_.nodes.new("ShaderNodeMath"); g_.operation = "GREATER_THAN"; g_.inputs[1].default_value = 0.5
                    nt_.links.new(i_.links[0].from_socket, g_.inputs[0]); nt_.links.new(g_.outputs[0], i_); n_["clipped"] = 1
                if i_.name == "Translucency" and i_.is_linked and n_.type == "GROUP":
                    nt_.links.remove(i_.links[0])
                    try:
                        i_.default_value = (0, 0, 0, 1)
                    except Exception:
                        i_.default_value = 0.0
    fm = bpy.data.materials.new("G Far Horizon"); fm.use_nodes = True
    em = fm.node_tree.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (*hz, 1); em.inputs[1].default_value = 1.0
    fm.node_tree.links.new(em.outputs[0], fm.node_tree.nodes["Material Output"].inputs[0])
    for o in bpy.data.objects:
        if o.name.startswith("G Land Far"):
            o.data.materials.clear(); o.data.materials.append(fm)
    # far surfaces fade into the horizon colour with view distance (beyond the mist depth the haze treats them as
    # sky and leaves them untouched: that drew a dark seam at the horizon in v1)
    for mname in ("S Bay of Bengal Far", "S Beach Sand", "G Town Ground"):
        m = bpy.data.materials.get(mname)
        if m is None:
            continue
        nt = m.node_tree; out = nt.nodes["Material Output"]
        src = out.inputs["Surface"].links[0].from_socket
        cd = nt.nodes.new("ShaderNodeCameraData")
        mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 2600.0; mr.inputs["From Max"].default_value = 9000.0
        nt.links.new(cd.outputs["View Distance"], mr.inputs["Value"])
        em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*hz, 1); em.inputs["Strength"].default_value = 1.0
        ms = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(mr.outputs["Result"], ms.inputs[0]); nt.links.new(src, ms.inputs[1]); nt.links.new(em.outputs[0], ms.inputs[2])
        nt.links.new(ms.outputs[0], out.inputs["Surface"])
    print("HORIZON", hz)
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Medium High Contrast"     # Punchy oversaturated (user: "very warm")
    except Exception:
        pass
    return temple, shell, ctl


def preview(outdir, pct):
    sc = bpy.context.scene
    os.makedirs(outdir, exist_ok=True)
    wk.render_2k(sc, os.path.join(outdir, "x"), samples=16)
    sc.render.resolution_percentage = pct
    sc.render.use_overwrite = True; sc.render.use_placeholder = False
    sc.render.image_settings.file_format = "JPEG"
    cd = bpy.data.cameras.new("PrevCam"); cd.lens = 30; cd.clip_end = 6000
    cam = bpy.data.objects.new("PrevCam", cd); sc.collection.objects.link(cam); sc.camera = cam
    V = tk.VIM
    views = {
        "aerial_se": (Vector((150, -170, 95)), Vector((0, 0, 25))),
        "aerial_hi": (Vector((420, -520, 260)), Vector((0, -60, 10))),
        "sea_ship": (Vector((-150, -1310, 6)), Vector((-60, -200, 30))),
        "danda": (Vector((210, -6, 9)), Vector((0, 0, 30))),
        "sea_ship2": (Vector((-330, -1330, 9)), Vector((-120, -500, 40))),
        "gate_low": (Vector((95, -18, 3)), Vector((10, 0, 28))),
        "tower_mid": (Vector((V.x + 28, V.y - 46, 30)), Vector((V.x, V.y, 34))),
        "tower_close": (Vector((V.x + 8, V.y - 24, 24)), Vector((V.x, V.y, 22))),
        "scaf": (Vector((V.x + 22, V.y - 30, 18)), Vector((V.x, V.y, 26))),
        "top": (Vector((V.x + 16, V.y - 18, 62)), Vector((V.x, V.y, 63))),
    }
    ctl = bpy.data.objects["Plaster Ctl"]
    only = opt("--views"); fronts = [(200.0, "white"), (36.0, "mid"), (-5.0, "stone")]
    if opt("--fronts"): fronts = [(float(f), "f%s" % f) for f in opt("--fronts").split(",")]
    for front, tag in fronts:
        ctl["front"] = front
        for k, (loc, at) in views.items():
            if only and k not in only.split(","):
                continue
            cam.location = loc
            cam.rotation_euler = (at - loc).to_track_quat("-Z", "Y").to_euler()
            sc.render.filepath = os.path.join(outdir, "%s_%s.jpg" % (k, tag))
            bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    build()
    if "--preview" in argv:
        preview(opt("--preview"), int(opt("--pct", 30)))
    if "--nosave" not in argv:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT))
