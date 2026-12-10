# platform_set.py - the hill-station platform of "आख़िरी ट्रेन": rainy night, tin canopy on cast-iron pillars, lamps, clock,
# station building, chai stall, benches, notice board, footbridge, narrow-gauge tracks, hills with town lights, fog, rain.
#   Blender -b --python platform_set.py -- out/platform.blend [--stills]
# Units: metres. X runs along the platform (+X = toward the footbridge and the platform's far end), +Y = toward the tracks,
# platform top at z = 0. Characters stand on z = 0.
import bpy, bmesh, math, os, sys, random
from mathutils import Vector, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); FILM = os.path.dirname(HERE)
SK = os.path.expanduser("~/.claude/skills/zackd-3d-shorts/scripts")
sys.path.insert(0, SK); sys.path.insert(0, SK + "/kits"); sys.path.insert(0, HERE)
import world_kit as wk
import storm_local as storm

V = Vector
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv and not argv[0].startswith("--") else os.path.join(HERE, "out", "platform.blend")
wk.set_assets(os.path.join(FILM, "assets"))
rnd = random.Random(7)

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
sc = bpy.context.scene
sc.render.fps = 30
COL = {}


def col(name):
    if name not in COL:
        c = bpy.data.collections.new(name); sc.collection.children.link(c); COL[name] = c
    return COL[name]


def link(ob, c):
    for u in list(ob.users_collection): u.objects.unlink(ob)
    col(c).objects.link(ob); return ob


def srgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (1.0,)


def flat(name, hexc, rough=0.6, metal=0.0, emit=0.0, ehex=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = srgb(hexc); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = srgb(ehex or hexc); b.inputs["Emission Strength"].default_value = emit
    return m


def wet(m, rough_mul=0.35, darken=0.7):
    """Rain-soaked: darker albedo, low roughness (wet sheen that catches the lamps)."""
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    for inp, f in (("Roughness", rough_mul),):
        s = b.inputs[inp]
        if s.links:
            mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; mm.inputs[1].default_value = f
            nt.links.new(s.links[0].from_socket, mm.inputs[0]); nt.links.new(mm.outputs[0], s)
        else:
            s.default_value *= f
    s = b.inputs["Base Color"]
    if s.links:
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1.0
        mx.inputs[7].default_value = (darken, darken, darken, 1)
        nt.links.new(s.links[0].from_socket, mx.inputs[6]); nt.links.new(mx.outputs[2], s)
    return m


def box(name, size, loc, mat, c, rot=(0, 0, 0)):
    ob = wk.box(name, size, loc, mat)
    for v in ob.data.vertices:              # every call in this file gives the box CENTRE; wk.box puts its base there
        v.co.z -= size[2] / 2.0
    ob.rotation_euler = rot
    return link(ob, c)


def cyl(name, r, h, loc, mat, c, seg=24, r2=None, rot=(0, 0, 0)):
    b = bmesh.new(); bmesh.ops.create_cone(b, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    me = bpy.data.meshes.new(name); b.to_mesh(me); b.free()
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); ob.location = loc; ob.rotation_euler = rot; me.materials.append(mat)
    col(c).objects.link(ob); return ob


def mesh_from(name, verts, faces, mat, c, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    for p in me.polygons: p.use_smooth = smooth
    ob = bpy.data.objects.new(name, me); me.materials.append(mat); col(c).objects.link(ob); return ob


def array_x(ob, count, step):
    a = ob.modifiers.new("arr", "ARRAY"); a.count = count; a.use_relative_offset = False; a.use_constant_offset = True
    a.constant_offset_displace = (step, 0, 0); return ob


# ------------------------------------------------------------------ materials
M = {}
M["platform"] = wet(wk.photo("platform", "concrete_tiles", 1.6, tint="#b9b3a8", sat=0.6), 0.42, 0.62)
M["edge"] = wet(wk.photo("edge", "brushed_concrete", 2.0, tint="#a39d92", sat=0.5), 0.5, 0.7)
M["line"] = wet(flat("line_paint", "#d8cf9a", 0.5), 0.5, 0.85)
M["ballast"] = wet(wk.photo("ballast", "gravel", 1.2, tint="#4c4843", sat=0.45), 0.7, 0.75)
M["sleeper"] = wet(wk.photo("sleeper", "dark_wooden_planks", 1.0, tint="#6e6156", sat=0.6), 0.6, 0.75)
M["rail"] = flat("rail", "#8c8a86", 0.18, metal=1.0)
M["iron"] = wet(wk.photo("iron", "rusty_metal_02", 1.0, tint="#4f5a55", sat=0.55), 0.6, 0.8)        # painted cast iron, green-grey
M["roof"] = wet(wk.photo("roof", "rusty_corrugated_iron", 2.0, tint="#a08f80", sat=0.6), 0.6, 0.75)
M["valance"] = wet(flat("valance", "#8f7f63", 0.75), 0.7, 0.85)
M["wall"] = wet(wk.photo("wall", "damaged_plaster", 3.0, tint="#e0b15e", sat=0.75), 0.75, 0.82)       # station ochre
M["trim"] = wet(flat("trim", "#6b2626", 0.6), 0.7, 0.9)                                                 # railway maroon
M["door"] = wet(wk.photo("door", "dark_wooden_planks", 1.2, tint="#5a4434", sat=0.6), 0.7, 0.85)
M["window_lit"] = flat("window_lit", "#ffcf8a", 0.3, emit=3.0, ehex="#ffbe6a")
M["window_dark"] = flat("window_dark", "#14181c", 0.08, metal=0.2)
M["bench_wood"] = wet(wk.photo("bench", "dark_wooden_planks", 0.8, tint="#8a5f3d", sat=0.7), 0.6, 0.8)
M["hill"] = wk.photo("hill", "rock_wall_08", 30.0, tint="#1f2b22", sat=0.5, val=0.35)
M["glass_warm"] = flat("lamp_glass", "#ffd79a", 0.2, emit=12.0, ehex="#ffb25c")
M["town"] = flat("town_light", "#ffcc88", 0.5, emit=25.0, ehex="#ffbb66")
M["red_signal"] = flat("signal_red", "#ff2a1a", 0.3, emit=40.0, ehex="#ff2a10")
M["clockface"] = flat("clock_face", "#efe9dc", 0.4, emit=0.6, ehex="#fff4dc")
M["black"] = flat("black_paint", "#101010", 0.4)
M["kettle"] = flat("kettle", "#b8b4ad", 0.25, metal=1.0)
M["tarp"] = wet(flat("tarp", "#2f5d8a", 0.55), 0.6, 0.85)
M["puddle"] = flat("puddle", "#0b0d10", 0.02)
M["paper"] = flat("paper", "#cfc6ad", 0.8)

# ------------------------------------------------------------------ platform, tracks
PX0, PX1 = -45.0, 45.0
PY0, PY1 = -3.6, 2.9          # back (building side) to front edge
RAIL_Z = -0.965                # rail top -0.76: Indian high-level platform, 0.76 m above rail (standard-gauge stock)
box("platform", (PX1 - PX0, PY1 - PY0, 1.05), ((PX0 + PX1) / 2, (PY0 + PY1) / 2, -0.525), M["platform"], "SET")
box("platform_coping", (PX1 - PX0, 0.35, 0.08), ((PX0 + PX1) / 2, PY1 - 0.175, 0.005), M["edge"], "SET")
box("edge_line", (PX1 - PX0, 0.12, 0.006), ((PX0 + PX1) / 2, PY1 - 0.45, 0.003), M["line"], "SET")
# the platform's last line: a painted white bar across the platform at the far end, then the ramp into fog
box("end_line", (0.16, PY1 - PY0, 0.006), (PX1 - 2.0, (PY0 + PY1) / 2, 0.003), flat("end_line", "#e9e6dd", 0.45), "SET")
ramp = mesh_from("end_ramp", [(PX1, PY0, 0), (PX1, PY1, 0), (PX1 + 6, PY1, RAIL_Z), (PX1 + 6, PY0, RAIL_Z)], [(0, 1, 2, 3)], M["platform"], "SET")
box("trackbed", (400, 30, 0.4), (0, 15.0, RAIL_Z - 0.2), M["ballast"], "SET")
for ty in (4.72, 10.0):        # two standard-gauge lines (1435 mm); line 1 at 4.72 so the 3.57 m GP7 clears the platform edge (2.9)
    s = box("sleepers_%d" % ty, (0.24, 2.6, 0.14), (-120, ty, RAIL_Z + 0.07), M["sleeper"], "SET"); array_x(s, 400, 0.65)
    for d in (-0.7175, 0.7175):
        box("rail_%d_%d" % (ty, d * 1000), (240, 0.07, 0.065), (0, ty + d, RAIL_Z + 0.1725), M["rail"], "SET")

# ------------------------------------------------------------------ canopy: pillars, brackets, roof, valance
PILLAR_Y = -0.45; RZ_EDGE, RZ_RIDGE = 3.35, 3.85; CX0, CX1 = -33.0, 33.0
CXR = 15.5          # the canopy ends before the footbridge stairs (x 16.2-25.8 climb to a deck at z 5.7)
pillars = []
for i, x in enumerate(range(int(CX0) + 3, int(CXR), 6)):
    p = cyl("pillar_%02d" % i, 0.085, 3.6, (x, PILLAR_Y, 1.8), M["iron"], "CANOPY", seg=20)
    cyl("pillar_base_%02d" % i, 0.16, 0.35, (x, PILLAR_Y, 0.175), M["iron"], "CANOPY", seg=8)
    cyl("pillar_cap_%02d" % i, 0.13, 0.12, (x, PILLAR_Y, 3.25), M["iron"], "CANOPY", seg=20, r2=0.18)
    for sd, yend in ((-1, PY0 - 0.5), (1, PY1 - 0.45)):     # transverse rafter under each roof side + spandrel arc into it
        zr = RZ_RIDGE - 0.12 - (RZ_RIDGE - RZ_EDGE) * 1.25 / abs(yend - PILLAR_Y)
        box("rafter_%02d_%d" % (i, sd), (0.07, abs(yend - PILLAR_Y), 0.12), (x, (PILLAR_Y + yend) / 2, (RZ_RIDGE + RZ_EDGE) / 2 - 0.1), M["iron"], "CANOPY",
            rot=(-sd * math.atan2(RZ_RIDGE - RZ_EDGE, abs(yend - PILLAR_Y)), 0, 0))
        pts = [(x, PILLAR_Y + sd * (1.25 - 1.15 * math.cos(a)), 2.55 + (zr - 2.55) * math.sin(a)) for a in [k * (math.pi / 2) / 12 for k in range(13)]]
        cu = bpy.data.curves.new("br", "CURVE"); cu.dimensions = "3D"; sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
        for k, q in enumerate(pts): sp.points[k].co = (*q, 1)
        cu.bevel_depth = 0.035; cu.bevel_resolution = 2
        ob = bpy.data.objects.new("bracket_%02d_%d" % (i, sd), cu); ob.data.materials.append(M["iron"]); col("CANOPY").objects.link(ob)
    pillars.append(p)
box("beam_ridge", (CXR - CX0, 0.12, 0.2), ((CX0 + CXR) / 2, PILLAR_Y, 3.35), M["iron"], "CANOPY")
for sd, y1 in ((-1, PY0 - 0.5), (1, PY1 - 0.45)):
    yy = [PILLAR_Y, y1]; zz = [RZ_RIDGE, RZ_EDGE]
    v = [(CX0, yy[0], zz[0]), (CXR, yy[0], zz[0]), (CXR, yy[1], zz[1]), (CX0, yy[1], zz[1])]
    roof = mesh_from("roof_%d" % sd, v, [(0, 1, 2, 3)], M["roof"], "CANOPY")
    so = roof.modifiers.new("t", "SOLIDIFY"); so.thickness = 0.03
    # valance: sawtooth boards along the roof edge (the classic Indian railway canopy fringe)
    n = int((CXR - CX0) / 0.18); verts, faces = [], []
    for k in range(n + 1):
        x = CX0 + k * 0.18
        verts += [(x, y1, RZ_EDGE + 0.02), (x, y1, RZ_EDGE - 0.32 - (0.1 if k % 2 == 0 else 0.0))]
    for k in range(n):
        a = 2 * k; faces.append((a, a + 2, a + 3, a + 1))
    val = mesh_from("valance_%d" % sd, verts, faces, M["valance"], "CANOPY")
    so = val.modifiers.new("t", "SOLIDIFY"); so.thickness = 0.025

# ------------------------------------------------------------------ lamps (hanging lanterns under the canopy) + lights
LAMPS = []
for i, x in enumerate(range(int(CX0) + 6, int(CX1), 6)):
    y = 1.3 if i % 2 == 0 else -2.3
    cyl("lamp_rod_%02d" % i, 0.008, 0.55, (x, y, 3.25), M["black"], "LAMPS", seg=6)
    if x > CXR:                                        # past the canopy: a cast-iron lamp post instead of a hanging rod
        cyl("lamp_post_%02d" % i, 0.05, 3.3, (x, y, 1.65), M["iron"], "LAMPS", seg=12)
        cyl("lamp_post_base_%02d" % i, 0.12, 0.3, (x, y, 0.15), M["iron"], "LAMPS", seg=8)
    box("lamp_cage_%02d" % i, (0.22, 0.22, 0.3), (x, y, 2.85), M["black"], "LAMPS")
    g = box("lamp_glass_%02d" % i, (0.17, 0.17, 0.24), (x, y, 2.85), M["glass_warm"], "LAMPS")
    ld = bpy.data.lights.new("lamp_%02d" % i, "POINT"); ld.energy = 140; ld.color = (1.0, 0.72, 0.42); ld.shadow_soft_size = 0.08
    ld.use_shadow = abs(x) <= 12                       # shadows only near the action (render cost)
    lo = bpy.data.objects.new("lampL_%02d" % i, ld); lo.location = (x, y, 2.72); col("LAMPS").objects.link(lo)
    LAMPS.append(lo)

# ------------------------------------------------------------------ station clock (double face, hands keyable)
CLK_X = 3.0                                        # hangs from the ridge beam between pillars 05 and 06 (not on a pillar)
cyl("clock_rod", 0.012, 0.5, (CLK_X, PILLAR_Y, 3.1), M["black"], "PROPS", seg=6)
for sd in (-1, 1):
    face = cyl("clock_face_%d" % sd, 0.32, 0.04, (CLK_X, PILLAR_Y + sd * 0.06, 2.6), M["clockface"], "PROPS", seg=48, rot=(math.pi / 2, 0, 0))
    cyl("clock_rim_%d" % sd, 0.345, 0.05, (CLK_X, PILLAR_Y + sd * 0.055, 2.6), M["black"], "PROPS", seg=48, rot=(math.pi / 2, 0, 0))
    for h in range(12):
        a = h * math.pi / 6
        box("tick_%d_%d" % (sd, h), (0.025, 0.004, 0.07), (CLK_X + 0.25 * math.sin(a), PILLAR_Y + sd * 0.085, 2.6 + 0.25 * math.cos(a)), M["black"], "PROPS", rot=(0, a, 0))
    for nm, L, w in (("hour", 0.15, 0.022), ("minute", 0.24, 0.014)):
        piv = bpy.data.objects.new("clock_%s_%d" % (nm, sd), None); piv.location = (CLK_X, PILLAR_Y + sd * 0.09, 2.6); col("PROPS").objects.link(piv)
        hand = box("clock_%s_hand_%d" % (nm, sd), (w, 0.004, L), (0, 0, L / 2 - 0.02), M["black"], "PROPS"); hand.parent = piv
def set_clock(hh, mm, frame=None):
    """10:58 -> hour 10 + 58/60; angles clockwise seen from -Y (rotation about +Y, negative = clockwise for the -Y face)."""
    for sd in (-1, 1):
        for nm, ang in (("hour", (hh % 12 + mm / 60) / 12 * 2 * math.pi), ("minute", mm / 60 * 2 * math.pi)):
            piv = bpy.data.objects["clock_%s_%d" % (nm, sd)]; piv.rotation_euler = (0, ang * (1 if sd < 0 else -1), 0)
            if frame is not None: piv.keyframe_insert("rotation_euler", frame=frame)
set_clock(10, 58)

# ------------------------------------------------------------------ station building (behind the platform)
BY = PY0 - 0.05; BX0, BX1 = -20.0, 20.0
box("bldg_wall", (BX1 - BX0, 0.3, 4.4), (0, BY - 0.15, 2.2), M["wall"], "BUILDING")
box("bldg_plinth", (BX1 - BX0, 0.34, 0.5), (0, BY - 0.15, 0.25), M["trim"], "BUILDING")
box("bldg_cornice", (BX1 - BX0 + 0.3, 0.5, 0.18), (0, BY - 0.1, 4.45), M["trim"], "BUILDING")
box("bldg_body", (BX1 - BX0, 9.0, 4.6), (0, BY - 4.8, 2.3), M["wall"], "BUILDING")
box("bldg_roof", (BX1 - BX0 + 1.0, 9.8, 0.25), (0, BY - 4.8, 4.75), M["roof"], "BUILDING")
WINDOWS = {}
for i, x in enumerate([-16, -11, -4, 3, 9, 15]):
    kind = "door" if i in (2, 4) else "window"
    if kind == "door":
        box("door_%d" % i, (1.1, 0.08, 2.3), (x, BY + 0.02, 1.15), M["door"], "BUILDING")
        box("door_frame_%d" % i, (1.35, 0.06, 2.5), (x, BY + 0.0, 1.25), M["trim"], "BUILDING")
    else:
        lit = i in (1, 3)
        box("win_frame_%d" % i, (1.4, 0.06, 1.6), (x, BY + 0.0, 1.9), M["trim"], "BUILDING")
        WINDOWS[i] = box("win_%d" % i, (1.2, 0.08, 1.4), (x, BY + 0.02, 1.9), M["window_lit"] if lit else M["window_dark"], "BUILDING")
        for b in range(5):
            box("win_bar_%d_%d" % (i, b), (0.02, 0.1, 1.4), (x - 0.5 + b * 0.25, BY + 0.06, 1.9), M["black"], "BUILDING")
        if lit:
            ld = bpy.data.lights.new("winL_%d" % i, "AREA"); ld.energy = 60; ld.size = 1.2; ld.color = (1.0, 0.75, 0.45); ld.use_shadow = False
            lo = bpy.data.objects.new("winL_%d" % i, ld); lo.location = (x, BY + 0.3, 1.9); lo.rotation_euler = (-math.pi / 2, 0, 0); col("BUILDING").objects.link(lo)
# ticket window (station master's room = lit window at x=-11) and the notice board with the old newspaper at x=6
box("notice_frame", (1.5, 0.06, 1.1), (6.0, BY + 0.03, 1.75), M["door"], "PROPS")
NOTICE = box("notice_paper", (1.3, 0.07, 0.9), (6.0, BY + 0.04, 1.75), M["paper"], "PROPS")
for k in range(4):
    box("notice_pin_%d" % k, (0.03, 0.08, 0.03), (5.4 + 1.2 * (k % 2), BY + 0.06, 1.37 + 0.76 * (k // 2)), M["trim"], "PROPS")

# ------------------------------------------------------------------ benches
for i, x in enumerate([-22, -15, -7.5, 1.5, 11, 18]):
    y = PY0 + 0.55
    for k in range(4):
        box("bench_%d_slat%d" % (i, k), (1.8, 0.09, 0.03), (x, y + 0.05 + k * 0.1, 0.45), M["bench_wood"], "PROPS")
    for k in range(3):
        box("bench_%d_back%d" % (i, k), (1.8, 0.03, 0.08), (x, y - 0.04, 0.6 + k * 0.12), M["bench_wood"], "PROPS", rot=(-0.15, 0, 0))
    for sx in (-0.8, 0.8):
        box("bench_%d_leg%d" % (i, sx * 10), (0.05, 0.42, 0.45), (x + sx, y + 0.18, 0.225), M["iron"], "PROPS")

# ------------------------------------------------------------------ Mohan's chai stall
SX, SY = -12.5, PY0 + 0.9
box("stall_counter", (2.2, 0.8, 1.0), (SX, SY, 0.5), M["door"], "STALL")
box("stall_top", (2.3, 0.9, 0.05), (SX, SY, 1.02), M["iron"], "STALL")
for sx in (-1.05, 1.05):
    box("stall_post_%d" % (sx * 10), (0.06, 0.06, 2.2), (SX + sx, SY - 0.35, 1.1), M["door"], "STALL")
box("stall_tarp", (2.6, 1.4, 0.03), (SX, SY + 0.05, 2.25), M["tarp"], "STALL", rot=(0.18, 0, 0))
cyl("kettle", 0.11, 0.24, (SX - 0.4, SY, 1.17), M["kettle"], "STALL", seg=20, r2=0.07)
cyl("stove", 0.16, 0.1, (SX - 0.4, SY, 1.08), M["black"], "STALL", seg=16)
for k in range(6):
    cyl("glass_%d" % k, 0.03, 0.09, (SX + 0.2 + 0.09 * k, SY + 0.15, 1.09), flat("glass_%d" % k, "#d8d2c4", 0.1), "STALL", seg=12)
ld = bpy.data.lights.new("stove_glow", "POINT"); ld.energy = 25; ld.color = (1.0, 0.45, 0.15); ld.shadow_soft_size = 0.2; ld.use_shadow = False
lo = bpy.data.objects.new("stove_glow", ld); lo.location = (SX - 0.4, SY, 1.2); col("STALL").objects.link(lo)

# ------------------------------------------------------------------ footbridge over the tracks (stairs down onto the platform)
FX = 27.0; FZ = 5.6
box("fob_deck", (2.2, 17.0, 0.2), (FX, 6.0, FZ), M["iron"], "FOB")
for sd in (-1, 1):
    box("fob_rail_%d" % sd, (0.08, 17.0, 1.1), (FX + sd * 1.05, 6.0, FZ + 0.65), M["iron"], "FOB")
    for k in range(18):
        box("fob_truss_%d_%d" % (sd, k), (0.06, 0.06, 1.3), (FX + sd * 1.05, -2.5 + k, FZ + 0.6), M["iron"], "FOB", rot=(0.6 * (1 if k % 2 else -1), 0, 0))
    for yy in (-2.4, 14.4):
        box("fob_col_%d_%d" % (sd, yy), (0.18, 0.18, FZ + RAIL_Z * -1 + 0.3), (FX + sd * 1.0, yy, FZ / 2 - 0.2), M["iron"], "FOB")
steps = 26
for k in range(steps):           # stairs from the platform (x 17..26) up to the deck
    x = FX - 1.2 - (steps - k) * 0.36; z = (k + 1) * FZ / steps
    box("fob_step_%02d" % k, (0.36, 1.5, 0.07), (x, -2.4, z - 0.035), M["iron"], "FOB")
for sd in (-0.75, 0.75):
    a = V((FX - 1.2 - steps * 0.36, -2.4 + sd, 0.9)); b = V((FX - 1.2, -2.4 + sd, FZ + 0.9))
    box("fob_hand_%d" % (sd * 10), ((b - a).length, 0.05, 0.05), ((a + b) / 2), M["iron"], "FOB", rot=(0, -math.atan2(b.z - a.z, b.x - a.x), 0))
DIYA_SPOT = V((FX - 1.05, 9.4, FZ + 1.2))       # where Meera sets the diya on the railing, straight above the near line

# ------------------------------------------------------------------ signal at the platform end + hills with town lights
cyl("signal_post", 0.07, 5.0, (PX1 + 8, 3.0, 2.0), M["iron"], "SET", seg=12)
cyl("signal_lamp", 0.1, 0.06, (PX1 + 8, 2.88, 4.2), M["red_signal"], "SET", seg=20, rot=(math.pi / 2, 0, 0))
# terrain both sides: big rough slopes, plus hill-town lights scattered across the far slope
def hill(name, y0, y1, z1, side):
    nx, ny = 40, 20; verts, faces = [], []
    for j in range(ny + 1):
        t = j / ny; y = y0 + (y1 - y0) * t
        for i in range(nx + 1):
            x = -400 + 800 * i / nx
            z = (RAIL_Z - 0.3) + z1 * (t ** 1.4) * (0.75 + 0.25 * math.sin(x / 37.0 + side) + 0.12 * math.sin(x / 11.0))
            verts.append((x, y, z))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i; faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    return mesh_from(name, verts, faces, M["hill"], "HILLS", smooth=True)
hill("hill_far", 16.0, 520.0, 230.0, 0.0)
hill("hill_back", -14.0, -480.0, 200.0, 1.7)
far = bpy.data.objects["hill_far"]
mw = far.matrix_world; tv = far.data.vertices
for k in range(420):             # town lights: small glowing windows clustered on the far slope
    cx = rnd.uniform(-260, 260); cy = rnd.uniform(90, 430)
    for m in range(rnd.randint(1, 5)):
        x, y = cx + rnd.uniform(-9, 9), cy + rnd.uniform(-6, 6)
        t = (y - 16.0) / (520.0 - 16.0); z = (RAIL_Z - 0.3) + 230.0 * (t ** 1.4) * (0.75 + 0.25 * math.sin(x / 37.0) + 0.12 * math.sin(x / 11.0))
        box("town_%d_%d" % (k, m), (0.9, 0.3, 0.6), (x, y - 0.6, z + 1.2), M["town"], "TOWN")

# ------------------------------------------------------------------ puddles (mirror-flat water) + planar probes for the reflection twist
PUDDLES = [(-6.0, 0.9, 1.6, 0.9), (2.5, 1.6, 2.4, 1.0), (8.5, -0.6, 1.2, 0.8), (-17, 1.2, 1.4, 0.7), (14, 1.4, 1.8, 0.9)]
for i, (x, y, rx, ry) in enumerate(PUDDLES):
    n = 40; verts = [(x + rx * math.cos(2 * math.pi * k / n) * (1 + 0.15 * math.sin(3 * k)), y + ry * math.sin(2 * math.pi * k / n) * (1 + 0.12 * math.cos(5 * k)), 0.006) for k in range(n)]
    mesh_from("puddle_%d" % i, verts, [tuple(range(n))], M["puddle"], "PUDDLES")
# one planar probe over the whole platform floor (EEVEE: screen trace + plane probe + hide_probe_plane on Arjun = no Arjun in any reflection)
pr = bpy.data.lightprobes.new("floor_probe", "PLANE"); pro = bpy.data.objects.new("floor_probe", pr)
pro.location = (0, (PY0 + PY1) / 2, 0.008); pro.scale = ((PX1 - PX0) / 2, (PY1 - PY0) / 2, 1); col("PROBES").objects.link(pro)

# ------------------------------------------------------------------ fog volume (lamp halos) + pine silhouettes on the hills
fm = bpy.data.materials.new("fog"); fm.use_nodes = True; fn = fm.node_tree.nodes
fn.remove(fn["Principled BSDF"]); pv = fn.new("ShaderNodeVolumePrincipled"); pv.inputs["Density"].default_value = 0.009
pv.inputs["Color"].default_value = (0.72, 0.78, 0.86, 1); pv.inputs["Anisotropy"].default_value = 0.55
fm.node_tree.links.new(pv.outputs[0], fn["Material Output"].inputs["Volume"])
box("fog_volume", (140, 46, 14), (0, 4, 5.5), fm, "FOG")
pine_m = flat("pine", "#0e1712", 0.9)
def pine(name, x, y, z, h):
    t = cyl(name + "_t", 0.12 * h / 8, h * 0.25, (x, y, z + h * 0.12), flat("bark", "#1a1410", 0.9), "PINES", seg=6)
    for k in range(3):
        cyl(name + "_c%d" % k, h * (0.22 - 0.05 * k), h * 0.42, (x, y, z + h * (0.32 + 0.2 * k)), pine_m, "PINES", seg=8, r2=0.0)
for hn, y0, y1, z1, sd in (("hill_far", 16.0, 520.0, 230.0, 0.0), ("hill_back", -14.0, -480.0, 200.0, 1.7)):
    for k in range(260):
        x = rnd.uniform(-300, 300); t = rnd.uniform(0.02, 0.45); y = y0 + (y1 - y0) * t
        z = (RAIL_Z - 0.3) + z1 * (t ** 1.4) * (0.75 + 0.25 * math.sin(x / 37.0 + sd) + 0.12 * math.sin(x / 11.0))
        pine("pine_%s_%d" % (hn, k), x, y, z, rnd.uniform(9, 17))

# ------------------------------------------------------------------ world: storm night sky, moon, rain, haze, EEVEE settings
storm.eevee(sc, 24)
sc.eevee.ray_tracing_method = "SCREEN"
try:
    sc.view_settings.look = "AgX - Medium High Contrast"
except TypeError:
    pass
o = storm.ctl(); o["flash"] = 0.0; o["dawn"] = 0.0; o["rain"] = 1.0
storm.world(sc, os.path.join(FILM, "assets", "hdri", "kloppenheim_02_puresky_4k.hdr"))
L = storm.lights(sc)
for nm in ("Flash Sun", "Dawn Sun"):
    L[nm].data.use_shadow = False
# darker night: lamps and windows carry the light, the sky and moon only outline the hills
moon = L["Moon"].data
if moon.animation_data: moon.animation_data.drivers.remove(moon.animation_data.drivers[0])
moon.energy = 0.55
for n in sc.world.node_tree.nodes:
    if n.type == "BACKGROUND":
        st = n.inputs["Strength"]
        if st.links:
            mm = sc.world.node_tree.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; mm.inputs[1].default_value = 0.3
            sc.world.node_tree.links.new(st.links[0].from_socket, mm.inputs[0]); sc.world.node_tree.links.new(mm.outputs[0], st)
        else:
            st.default_value *= 0.3
try:
    sc.eevee.shadow_pool_size = "1024"
except Exception as e:
    print("shadow pool", e)
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.render.film_transparent = False

# camera for previews (shots add their own)
cd = bpy.data.cameras.new("Preview Cam"); cd.lens = 32; cd.clip_start = 0.05; cd.clip_end = 3000
cam = bpy.data.objects.new("Preview Cam", cd); sc.collection.objects.link(cam); sc.camera = cam
storm.rain(cam)
storm.finish(sc, horizon=(0.010, 0.013, 0.021), haze_start=20.0, haze_depth=420.0, haze=0.9)

bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SET SAVED", OUT, len(bpy.data.objects), "objects")

if "--stills" in argv:
    SHOTS = {"wide_down": ((-14, 1.9, 1.65), (12, -0.3, 1.3), 24), "low_puddle": ((-2.0, 2.4, 0.35), (6, -0.5, 1.0), 28),
             "fob_aerial": ((30, -4.5, 7.2), (0, 2.0, 0.5), 30), "from_tracks": ((4, 9.0, 1.2), (4, -2.0, 1.6), 26)}
    for nm, (loc, look, lens) in SHOTS.items():
        cam.location = loc; cam.rotation_euler = (V(look) - V(loc)).to_track_quat("-Z", "Y").to_euler(); cd.lens = lens
        sc.render.filepath = os.path.join(HERE, "out", "set_stills", nm + ".png"); bpy.ops.render.render(write_still=True)
        print("STILL", nm)
