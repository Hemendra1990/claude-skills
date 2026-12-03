"""Macro set: a 1:1 section of a Kalinga rekha-deul outer wall (bada) under a 0.45 m, nine-coat lime plaster skin.

    blender -b --factory-startup --python macro_set.py -- [out/macro.blend] [--rebake] [--preview DIR]

Axes: X along the wall, wall face toward -Y (camera side), Z up, ground z 0. Paga (projection) faces at y 0.
Stone: pabhaga 0-1.05, tala jangha 1.05-3.35 with a row of six niches (Shiva, Ganesha, Surya, Vishnu x3),
bandhana 3.35-3.85 (floral band), upara jangha 3.85-5.85, baranda 5.85-7.0.
Plaster (outer face y -0.45): static left strip with the hero broken edge (x -4.5) and a ledge (z 1.55),
static upper slab (z > ~4.1), and ~250 Voronoi chunks over the niche band that macro_shots.py animates.
Every plaster vertex carries a "rest" attribute (its world position at rest); the plaster shader colours the
nine strata by depth from it, so any broken face shows the coats. Control values (CTL_*) live in the materials
and are keyed by macro_shots.py.
"""
import math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.expanduser("~/.claude/skills/zackd-3d-shorts/scripts"))
sys.path.insert(0, os.path.expanduser("~/dharmapada-short/blender"))
import bpy, bmesh
from mathutils import Vector, Matrix, noise as mnoise
import zd_compat as zc
import world_kit as wk
import poses

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv and not argv[0].startswith("--") else os.path.join(HERE, "out", "macro.blend")
FIGS = os.path.join(HERE, "out", "macro_figs.blend")
REBAKE = "--rebake" in argv
ROOT = "/Users/hemendra/puri-jagannath-short"
BK = os.path.join(ROOT, "bk", "blend")
CHARS = os.path.expanduser("~/dharmapada-short/blender/out/chars.blend")
wk.set_assets(os.path.join(ROOT, "assets"))
HDRI = os.path.join(ROOT, "assets", "hdri")

# ---------------------------------------------------------------- layout
NICHE_X = [-3.3 + 1.45 * i for i in range(6)]
DEITY = ["shiva", "ganesha", "surya", "vishnu1", "vishnu2", "vishnu3"]
PHW, RW, RD = 0.60, 0.25, 0.18            # paga half width, recess width, recess depth
NW, NH, ZF, ND = 0.88, 1.64, 1.30, 0.52    # niche inner width, height, floor z, depth
Z_PAB, Z_JT, Z_BD, Z_UJ, Z_TOP = 1.05, 3.35, 3.85, 5.85, 7.0
WX0, WX1 = -7.5, 6.2
Y_OUT = -0.45                               # plaster outer face (nominal)
EDGE_X = -4.5                               # hero broken edge
LEDGE_X, LEDGE_Z = -5.05, 1.55
B_X0, B_X1, B_Z0, B_Z1 = -4.32, WX1, Z_PAB, 4.15
# strata: depth (m from outer face) where each coat starts; coat 9 runs into the stone
STRATA = [0.0, 0.035, 0.095, 0.135, 0.20, 0.245, 0.30, 0.34, 0.40]
STRATA_COL = ["#E4DFD3", "#B9B1A1", "#E9DFC6", "#A79F90", "#DDCDAA", "#9F9686", "#D8C6A0", "#B5AA95", "#C7AC82"]
DIRT_COL = "#4A3F33"
CRACK_O = (-3.35, 2.75)

random.seed(4111)


def col(name, parent=None):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    par = parent or bpy.context.scene.collection
    if c.name not in [x.name for x in par.children]:
        par.children.link(c)
    return c


def lin(h):
    return zc.hex_rgba(h)


# ---------------------------------------------------------------- node helper
class NB:
    def __init__(self, mat):
        self.m = mat
        self.nt = mat.node_tree
        self.n = self.nt.nodes
        self.l = self.nt.links

    def node(self, t, **kw):
        nd = self.n.new(t)
        for k, v in kw.items():
            setattr(nd, k, v)
        return nd

    def link(self, a, b):
        self.l.new(a, b)

    def _in(self, sock, v):
        if v is None:
            return
        if isinstance(v, (int, float)):
            sock.default_value = v
        elif isinstance(v, tuple):
            sock.default_value = v
        else:
            self.l.new(v, sock)

    def math(self, op, a, b=None, c=None, clamp=False):
        nd = self.n.new("ShaderNodeMath"); nd.operation = op; nd.use_clamp = clamp
        self._in(nd.inputs[0], a); self._in(nd.inputs[1], b)
        if c is not None:
            self._in(nd.inputs[2], c)
        return nd.outputs[0]

    def vmath(self, op, a, b=None, scale=None):
        nd = self.n.new("ShaderNodeVectorMath"); nd.operation = op
        self._in(nd.inputs[0], a); self._in(nd.inputs[1], b)
        if scale is not None:
            self._in(nd.inputs["Scale"], scale)
        out = nd.outputs["Value"] if op in ("DOT_PRODUCT", "LENGTH", "DISTANCE") else nd.outputs["Vector"]
        return out

    def mix(self, fac, a, b, blend="MIX", clamp=True):
        nd = self.n.new("ShaderNodeMix"); nd.data_type = "RGBA"; nd.blend_type = blend; nd.clamp_factor = clamp
        self._in(nd.inputs[0], fac); self._in(nd.inputs[6], a); self._in(nd.inputs[7], b)
        return nd.outputs[2]

    def fmix(self, fac, a, b):
        nd = self.n.new("ShaderNodeMix"); nd.data_type = "FLOAT"; nd.clamp_factor = True
        self._in(nd.inputs[0], fac); self._in(nd.inputs[2], a); self._in(nd.inputs[3], b)
        return nd.outputs[0]

    def maprange(self, v, a, b, c=0.0, d=1.0, interp="LINEAR", clamp=True):
        nd = self.n.new("ShaderNodeMapRange"); nd.interpolation_type = interp; nd.clamp = clamp
        self._in(nd.inputs["Value"], v)
        for k, x in (("From Min", a), ("From Max", b), ("To Min", c), ("To Max", d)):
            self._in(nd.inputs[k], x)
        return nd.outputs["Result"]

    def sep(self, v):
        nd = self.n.new("ShaderNodeSeparateXYZ"); self.l.new(v, nd.inputs[0]); return nd.outputs

    def comb(self, x, y, z=0.0):
        nd = self.n.new("ShaderNodeCombineXYZ")
        self._in(nd.inputs[0], x); self._in(nd.inputs[1], y); self._in(nd.inputs[2], z)
        return nd.outputs[0]

    def noise(self, vec, scale, detail=2.0, rough=0.5, dims="3D"):
        nd = self.n.new("ShaderNodeTexNoise"); nd.noise_dimensions = dims
        if vec is not None:
            self.l.new(vec, nd.inputs["Vector"])
        nd.inputs["Scale"].default_value = scale; nd.inputs["Detail"].default_value = detail
        nd.inputs["Roughness"].default_value = rough
        return nd

    def ctl(self, name, v=0.0):
        nd = self.n.new("ShaderNodeValue"); nd.name = nd.label = name; nd.outputs[0].default_value = v
        return nd.outputs[0]

    def img(self, image, vec, interp="Linear"):
        nd = self.n.new("ShaderNodeTexImage"); nd.image = image; nd.interpolation = interp
        if vec is not None:
            self.l.new(vec, nd.inputs["Vector"])
        return nd

    def rgb(self, h):
        nd = self.n.new("ShaderNodeRGB"); nd.outputs[0].default_value = lin(h); return nd.outputs[0]


def new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, NB(m)


def tri_project(nb, P, N, tex, kind, size):
    """World/rest-projected sample: upright faces use (along-face, z), level faces use (x, y)."""
    Ps, Ns = nb.sep(P), nb.sep(N)
    px, py, pz = Ps[0], Ps[1], Ps[2]
    nx, ny, nz = Ns[0], Ns[1], Ns[2]
    L = nb.math("SQRT", nb.math("ADD", nb.math("MULTIPLY", nx, nx), nb.math("ADD", nb.math("MULTIPLY", ny, ny), 1e-6)))
    u = nb.math("DIVIDE", nb.math("SUBTRACT", nb.math("MULTIPLY", nx, py), nb.math("MULTIPLY", ny, px)), L)
    k = 1.0 / size
    side = nb.comb(nb.math("MULTIPLY", u, k), nb.math("MULTIPLY", pz, k))
    top = nb.comb(nb.math("MULTIPLY", px, k), nb.math("MULTIPLY", py, k))
    w = nb.maprange(nb.math("ABSOLUTE", nz), 0.55, 0.75)
    im = wk.ph_img(tex, kind)
    a = nb.img(im, side).outputs["Color"]
    b = nb.img(im, top).outputs["Color"]
    return nb.mix(w, a, b)


# ---------------------------------------------------------------- materials
def stone_mat(name, detail=None, detail_k=0.75, nrm=None, nrm_k=1.0, tint="#B8A890"):
    """One weathered khondalite look for wall, mouldings and statues (world-projected, AO-darkened recesses).
    detail / nrm: a statue's own UV base-colour (luminance kept as carved detail) and normal map."""
    m, nb = new_mat(name)
    p = nb.n["Principled BSDF"]
    geo = nb.node("ShaderNodeNewGeometry")
    P, N = geo.outputs["Position"], geo.outputs["Normal"]
    c1 = tri_project(nb, P, N, "sandstone_cracks", "diff", 1.6)
    c2 = tri_project(nb, P, N, "castle_wall_slates", "diff", 2.4)
    big = nb.noise(P, 0.45, 3.0, 0.55)
    col = nb.mix(nb.maprange(big.outputs["Fac"], 0.35, 0.7, 0.15, 0.55), c1, c2)
    hs = nb.node("ShaderNodeHueSaturation")
    hs.inputs["Saturation"].default_value = 0.38; hs.inputs["Value"].default_value = 1.05
    nb.link(col, hs.inputs["Color"]); col = hs.outputs["Color"]
    col = nb.mix(1.0, col, lin(tint), "MULTIPLY")
    # weathering patches: greyer/darker blotches and a little ochre
    patch = nb.noise(P, 1.3, 4.0, 0.6)
    col = nb.mix(nb.maprange(patch.outputs["Fac"], 0.45, 0.75, 0.0, 0.45), col, lin("#6E665C"), "MULTIPLY")
    och = nb.noise(P, 0.8, 2.0, 0.5)
    col = nb.mix(nb.maprange(och.outputs["Fac"], 0.55, 0.8, 0.0, 0.2), col, lin("#A88A62"), "MIX")
    if detail is not None:
        import numpy as np
        px = np.empty(detail.size[0] * detail.size[1] * 4, dtype=np.float32)
        detail.pixels.foreach_get(px)
        rgb = px.reshape(-1, 4)[:, :3]
        rgb = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
        mean = float((rgb @ np.array([0.2126, 0.7152, 0.0722])).mean())
        uv = nb.node("ShaderNodeUVMap"); uv.uv_map = "UVMap"
        t = nb.img(detail, uv.outputs["UV"])
        bw = nb.node("ShaderNodeRGBToBW"); nb.link(t.outputs["Color"], bw.inputs[0])
        g = nb.maprange(bw.outputs[0], 0.0, 2.0 * mean, 0.5, 1.4)
        dcol = nb.comb(g, g, g)
        col = nb.mix(detail_k, col, dcol, "MULTIPLY")
        detail_h = nb.maprange(bw.outputs[0], 0.0, 2.0 * mean, 0.0, 1.0)
    # ambient occlusion: recesses and niche backs go dark
    ao = nb.node("ShaderNodeAmbientOcclusion"); ao.samples = 8
    ao.inputs["Distance"].default_value = 0.35
    aof = nb.maprange(ao.outputs["AO"], 0.0, 1.0, 0.42, 1.0)
    aof = nb.math("POWER", aof, 1.3)
    col = nb.mix(1.0, col, nb.comb(aof, aof, aof), "MULTIPLY")
    # wetness: near the hero edge (spread keyed by CTL_swet) and general rain wetting (CTL_rainwet)
    Ps = nb.sep(P)
    sw = nb.ctl("CTL_swet", 0.0)
    edge_d = nb.math("SUBTRACT", EDGE_X + 0.02, Ps[0])            # distance left of the edge
    wet_e = nb.math("SUBTRACT", 1.0, nb.maprange(nb.math("SUBTRACT", edge_d, sw), -0.06, 0.04))
    wet_e = nb.math("MULTIPLY", wet_e, nb.maprange(Ps[2], 1.0, 1.15))
    wet_e = nb.math("MULTIPLY", wet_e, nb.maprange(Ps[0], EDGE_X - 0.9, EDGE_X - 0.6))
    wet_e = nb.math("MULTIPLY", wet_e, nb.maprange(sw, 0.0, 0.03))
    rw = nb.ctl("CTL_rainwet", 0.0)
    wn = nb.noise(P, 2.2, 3.0, 0.6)
    wet_r = nb.math("MULTIPLY", rw, nb.maprange(wn.outputs["Fac"], 0.35, 0.6, 0.45, 1.0))
    wet = nb.math("MAXIMUM", wet_e, wet_r)
    col = nb.mix(nb.math("MULTIPLY", wet, 0.5), col, nb.math("MULTIPLY", col, col), "MIX")  # darker + richer
    col = nb.mix(nb.math("MULTIPLY", wet, 0.25), col, lin("#000000"))
    nb.link(col, p.inputs["Base Color"])
    r = tri_project(nb, P, N, "sandstone_cracks", "rough", 1.6)
    rr = nb.math("ADD", nb.math("MULTIPLY", nb.sep(r)[0], 0.18), 0.8, clamp=True)
    nb.link(nb.fmix(wet, rr, 0.28), p.inputs["Roughness"])
    p.inputs["Specular IOR Level"].default_value = 0.22
    bump = nb.node("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.26; bump.inputs["Distance"].default_value = 0.02
    pit = nb.noise(P, 38.0, 2.0, 0.6)
    h = nb.math("ADD", nb.sep(c1)[0], nb.math("MULTIPLY", pit.outputs["Fac"], 0.2))
    if detail is not None and nrm is None:
        h = nb.math("ADD", h, nb.math("MULTIPLY", detail_h, 1.2))
        bump.inputs["Strength"].default_value = 0.4
        bump.inputs["Distance"].default_value = 0.008
    nb.link(h, bump.inputs["Height"])
    if nrm is not None:
        uv = nb.node("ShaderNodeUVMap"); uv.uv_map = "UVMap"
        t = nb.img(nrm, uv.outputs["UV"]); nrm.colorspace_settings.name = "Non-Color"
        nm = nb.node("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = nrm_k
        nb.link(t.outputs["Color"], nm.inputs["Color"])
        nb.link(nm.outputs["Normal"], bump.inputs["Normal"])
    nb.link(bump.outputs["Normal"], p.inputs["Normal"])
    return m


def plaster_mat():
    """Nine lime coats by depth from the outer face (rest.y - Y_OUT), with thin dirt lines between them, grey rain
    streaks on the outer skin, a travelling wet front (CTL_wet), running drips (CTL_drip), beads, and hairline cracks
    growing from CRACK_O out to radius CTL_crack."""
    m, nb = new_mat("Lime Plaster")
    p = nb.n["Principled BSDF"]
    at = nb.node("ShaderNodeAttribute"); at.attribute_type = "GEOMETRY"; at.attribute_name = "rest"
    R = at.outputs["Vector"]
    tc = nb.node("ShaderNodeTexCoord")
    No = tc.outputs["Normal"]                       # object-space normal = rest normal (chunks are never rotated at rest)
    Rs = nb.sep(R)
    rx, ry, rz = Rs[0], Rs[1], Rs[2]
    wav = nb.noise(R, 7.0, 2.0, 0.5)
    depth = nb.math("ADD", nb.math("SUBTRACT", ry, Y_OUT), nb.math("ADD", nb.math("MULTIPLY", wav.outputs["Fac"], 0.002), 0.0004))
    cw = nb.node("ShaderNodeAttribute"); cw.attribute_type = "GEOMETRY"; cw.attribute_name = "chunkw"
    wv2 = nb.noise(R, 3.5, 3.0, 0.55)
    depth = nb.math("ADD", depth, nb.math("MULTIPLY", cw.outputs["Fac"], nb.math("MULTIPLY", nb.math("SUBTRACT", wv2.outputs["Fac"], 0.5), 0.022)))
    # strata ramp over depth 0..0.6 m
    ramp = nb.node("ShaderNodeValToRGB")
    cr = ramp.color_ramp; cr.interpolation = "CONSTANT"
    D = 0.6
    stops = []
    for i, d0 in enumerate(STRATA):
        if i == 0:
            stops.append((0.0, STRATA_COL[0]))
        else:
            stops.append((d0 / D, STRATA_COL[i]))
    while len(cr.elements) < len(stops):          # elements.new() re-sorts: add all first, then fill in order
        cr.elements.new(0.999)
    for i, (pos, h) in enumerate(stops):
        cr.elements[i].position = pos
    for i, (pos, h) in enumerate(stops):
        cr.elements[i].color = lin(h)
    nb.link(nb.math("DIVIDE", depth, D), ramp.inputs["Fac"])
    col = ramp.outputs["Color"]
    # thin dark dirt lines at the end of each coat (math, not the ramp: EEVEE bakes ramps to ~256 texels)
    dirt = None
    for d0 in STRATA[1:]:
        ln = nb.math("MULTIPLY", nb.math("GREATER_THAN", depth, d0 - 0.0045), nb.math("LESS_THAN", depth, d0))
        dirt = ln if dirt is None else nb.math("MAXIMUM", dirt, ln)
    col = nb.mix(nb.math("MULTIPLY", cw.outputs["Fac"], 0.45), col, lin("#D3CABA"))
    col = nb.mix(nb.math("MULTIPLY", dirt, nb.math("SUBTRACT", 0.92, nb.math("MULTIPLY", cw.outputs["Fac"], 0.5))), col, lin(DIRT_COL))
    # texture detail (rest-projected), stronger on broken faces
    tdet = tri_project(nb, R, No, "white_rough_plaster", "diff", 0.9)
    tl = nb.sep(tdet)[0]
    col = nb.mix(1.0, col, nb.comb(*(nb.maprange(tl, 0.3, 0.9, 0.82, 1.08),) * 3), "MULTIPLY")
    grit = nb.node("ShaderNodeTexVoronoi"); grit.feature = "F1"
    nb.link(R, grit.inputs["Vector"]); grit.inputs["Scale"].default_value = 140.0
    gr = nb.maprange(grit.outputs["Distance"], 0.0, 0.22, 0.0, 1.0)
    inner = nb.maprange(depth, 0.02, 0.06)             # aggregate grains show only inside the coats
    col = nb.mix(nb.math("MULTIPLY", nb.math("SUBTRACT", 1.0, gr), nb.math("MULTIPLY", inner, 0.35)), col, lin("#8C8172"))
    # outer skin: grey rain streaks + dark stains
    skin = nb.math("SUBTRACT", 1.0, nb.maprange(depth, 0.004, 0.03))
    sv = nb.comb(nb.math("MULTIPLY", rx, 9.0), nb.math("MULTIPLY", rz, 0.35), nb.math("MULTIPLY", ry, 2.0))
    st = nb.noise(sv, 1.0, 5.0, 0.62)
    streak = nb.maprange(st.outputs["Fac"], 0.44, 0.70, 0.0, 0.85)
    hi = nb.maprange(rz, 1.2, 4.0, 0.6, 1.0)
    streak = nb.math("MULTIPLY", streak, hi)
    col = nb.mix(nb.math("MULTIPLY", streak, skin), col, lin("#7C766B"))
    stain = nb.noise(R, 0.9, 4.0, 0.65)
    sm = nb.maprange(stain.outputs["Fac"], 0.52, 0.72, 0.0, 0.7)
    col = nb.mix(nb.math("MULTIPLY", sm, skin), col, lin("#6A6458"), "MULTIPLY")
    damp = nb.maprange(rz, 1.05, 1.6, 0.35, 0.0)        # rising damp band at the foot
    col = nb.mix(nb.math("MULTIPLY", damp, skin), col, lin("#8E806A"), "MULTIPLY")
    # --- wet front
    W = nb.ctl("CTL_wet", -0.3)
    WA = nb.ctl("CTL_wetamt", 1.0)
    wn = nb.noise(R, 1.6, 7.0, 0.66)
    s = nb.math("ADD", nb.math("MULTIPLY", nb.maprange(nb.math("SUBTRACT", 3.9, rz), 0.0, 2.8), 0.62),
                nb.math("MULTIPLY", nb.maprange(depth, 0.0, 0.47), 0.38))
    s = nb.math("ADD", s, nb.math("MULTIPLY", nb.math("SUBTRACT", wn.outputs["Fac"], 0.5), 0.17))
    fv = nb.comb(nb.math("MULTIPLY", rx, 16.0), nb.math("MULTIPLY", rz, 0.8), nb.math("MULTIPLY", ry, 3.0))
    fing = nb.noise(fv, 1.0, 4.0, 0.6)
    s = nb.math("SUBTRACT", s, nb.maprange(fing.outputs["Fac"], 0.5, 0.75, 0.0, 0.2))
    wet = nb.maprange(nb.math("SUBTRACT", W, s), -0.012, 0.012, 0.0, 1.0, "SMOOTHSTEP")
    tide = nb.maprange(nb.math("ABSOLUTE", nb.math("SUBTRACT", nb.math("SUBTRACT", W, s), -0.02)), 0.0, 0.02, 1.0, 0.0)
    tide = nb.math("MULTIPLY", tide, nb.math("MULTIPLY", nb.maprange(W, -0.2, 0.0), nb.maprange(W, 1.1, 1.0)))
    wet = nb.math("MULTIPLY", wet, WA)
    # running drips on the skin (pattern slides down with CTL_drip)
    T = nb.ctl("CTL_drip", 0.0)
    dv = nb.comb(nb.math("MULTIPLY", rx, 55.0), nb.math("MULTIPLY", nb.math("ADD", rz, T), 1.4), 0.0)
    dn = nb.noise(dv, 1.0, 1.0, 0.5)
    drip = nb.maprange(dn.outputs["Fac"], 0.64, 0.72, 0.0, 1.0)
    drip = nb.math("MULTIPLY", drip, nb.math("MULTIPLY", skin, wet))
    # beads
    bv = nb.node("ShaderNodeTexVoronoi"); bv.feature = "F1"
    nb.link(R, bv.inputs["Vector"]); bv.inputs["Scale"].default_value = 70.0; bv.inputs["Randomness"].default_value = 0.9
    bead = nb.math("SUBTRACT", 1.0, nb.maprange(bv.outputs["Distance"], 0.0, 0.28))
    bsel = nb.maprange(nb.sep(bv.outputs["Color"])[0], 0.45, 0.5)
    bead = nb.math("MULTIPLY", nb.math("MULTIPLY", bead, bsel), nb.math("MULTIPLY", skin, wet))
    wcol = nb.math("MULTIPLY", col, col)
    wcol = nb.mix(0.4, col, wcol)
    wcol = nb.mix(1.0, wcol, lin("#9A9384"), "MULTIPLY")
    col = nb.mix(wet, col, wcol)
    col = nb.mix(nb.math("MULTIPLY", tide, 0.35), col, lin("#6E6352"), "MULTIPLY")
    col = nb.mix(nb.math("MULTIPLY", drip, 0.5), col, lin("#000000"))
    # hairline cracks around CRACK_O (grow with CTL_crack)
    C = nb.ctl("CTL_crack", 0.0)
    dxz = nb.math("SQRT", nb.math("ADD", nb.math("POWER", nb.math("SUBTRACT", rx, CRACK_O[0]), 2.0),
                                       nb.math("POWER", nb.math("SUBTRACT", rz, CRACK_O[1]), 2.0)))
    cm = nb.math("SUBTRACT", 1.0, nb.maprange(nb.math("SUBTRACT", dxz, C), -0.25, 0.0))
    warp = nb.noise(R, 3.0, 3.0, 0.6)
    cv = nb.vmath("ADD", R, nb.vmath("SCALE", warp.outputs["Color"], None, 0.18))
    vor = nb.node("ShaderNodeTexVoronoi"); vor.feature = "DISTANCE_TO_EDGE"
    nb.link(cv, vor.inputs["Vector"]); vor.inputs["Scale"].default_value = 4.5
    crack = nb.math("SUBTRACT", 1.0, nb.maprange(vor.outputs["Distance"], 0.0, 0.012))
    crack = nb.math("MULTIPLY", crack, nb.math("MULTIPLY", cm, skin))
    col = nb.mix(nb.math("MULTIPLY", crack, 0.85), col, lin("#1E1A15"))
    nb.link(col, p.inputs["Base Color"])
    rough = nb.fmix(wet, 0.86, 0.3)
    rough = nb.fmix(nb.math("MAXIMUM", drip, bead), rough, 0.06)
    nb.link(rough, p.inputs["Roughness"])
    p.inputs["Specular IOR Level"].default_value = 0.45
    # bump: plaster texture, lumps, beads (up), cracks (down)
    bump = nb.node("ShaderNodeBump")
    bump.inputs["Distance"].default_value = 0.01
    bump.inputs["Strength"].default_value = 0.55
    lump = nb.noise(R, 2.2, 3.0, 0.55)
    h = nb.math("ADD", nb.math("MULTIPLY", tl, 0.6), nb.math("MULTIPLY", lump.outputs["Fac"], 0.8))
    h = nb.math("ADD", h, nb.math("MULTIPLY", bead, 0.9))
    h = nb.math("SUBTRACT", h, nb.math("MULTIPLY", crack, 0.8))
    h = nb.math("ADD", h, nb.math("MULTIPLY", gr, nb.math("MULTIPLY", inner, 0.4)))
    nb.link(h, bump.inputs["Height"])
    nb.link(bump.outputs["Normal"], p.inputs["Normal"])
    return m


def ground_mat():
    return wk.photo("Macro Ground", "sandy_gravel_02", 2.2, "#B5A58E", bump=0.5, sat=0.75)


def rule_mat():
    """Folding wooden rule: pale yellow wood, black ticks every 1/5/10 cm along both edges (object X = cm scale)."""
    m, nb = new_mat("Rule Wood")
    p = nb.n["Principled BSDF"]
    tc = nb.node("ShaderNodeTexCoord")
    O = nb.sep(tc.outputs["Object"])
    u, v = O[0], O[1]
    wood = nb.noise(nb.comb(nb.math("MULTIPLY", u, 3.0), nb.math("MULTIPLY", v, 60.0), 0.0), 4.0, 4.0, 0.5)
    base = nb.mix(nb.maprange(wood.outputs["Fac"], 0.3, 0.7), lin("#E2BE6A"), lin("#C99A48"))
    e = nb.math("SUBTRACT", 0.0085, nb.math("ABSOLUTE", v))                 # distance in from either edge (width 17 mm)
    f1 = nb.math("FRACT", nb.math("ADD", nb.math("MULTIPLY", u, 100.0), 0.07))
    t1 = nb.math("MULTIPLY", nb.math("LESS_THAN", f1, 0.14), nb.math("LESS_THAN", e, 0.0035))
    f5 = nb.math("FRACT", nb.math("ADD", nb.math("MULTIPLY", u, 20.0), 0.014))
    t5 = nb.math("MULTIPLY", nb.math("LESS_THAN", f5, 0.028), nb.math("LESS_THAN", e, 0.0058))
    f10 = nb.math("FRACT", nb.math("ADD", nb.math("MULTIPLY", u, 10.0), 0.0085))
    t10 = nb.math("MULTIPLY", nb.math("LESS_THAN", f10, 0.017), nb.math("LESS_THAN", e, 0.0085))
    top = nb.math("GREATER_THAN", O[2], 0.0)
    tick = nb.math("MULTIPLY", nb.math("MAXIMUM", t1, nb.math("MAXIMUM", t5, t10)), top)
    col = nb.mix(tick, base, lin("#141210"))
    nb.link(col, p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.55
    return m


def flat(name, h, rough=0.7, emit=None):
    m, nb = new_mat(name)
    p = nb.n["Principled BSDF"]
    p.inputs["Base Color"].default_value = lin(h)
    p.inputs["Roughness"].default_value = rough
    return m


def dust_mat():
    """Soft lime-dust puff sprite: radial falloff x noise; opacity from the object's colour (keyed per puff)."""
    m, nb = new_mat("Dust Puff")
    m.surface_render_method = "BLENDED"
    m.use_backface_culling = False
    p = nb.n["Principled BSDF"]
    tc = nb.node("ShaderNodeTexCoord")
    uv = tc.outputs["UV"]
    d = nb.vmath("DISTANCE", uv, (0.5, 0.5, 0.0))
    fall = nb.maprange(d, 0.5, 0.05, 0.0, 1.0, "SMOOTHSTEP")
    nz = nb.noise(tc.outputs["Object"], 3.0, 4.0, 0.6)
    a = nb.math("MULTIPLY", fall, nb.maprange(nz.outputs["Fac"], 0.3, 0.75, 0.1, 0.7))
    oi = nb.node("ShaderNodeObjectInfo")
    a = nb.math("MULTIPLY", a, nb.sep(oi.outputs["Color"])[0])
    p.inputs["Base Color"].default_value = lin("#E9E1D2")
    p.inputs["Roughness"].default_value = 1.0
    nb.link(a, p.inputs["Alpha"])
    em = p.inputs.get("Emission Color")
    if em is not None:
        em.default_value = lin("#B8B0A4"); p.inputs["Emission Strength"].default_value = 0.25
    return m


def rain_mat():
    m, nb = new_mat("Rain Streak")
    m.surface_render_method = "BLENDED"
    out = nb.n["Material Output"]
    nb.n.remove(nb.n["Principled BSDF"])
    tr = nb.node("ShaderNodeBsdfTransparent")
    em = nb.node("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.78, 0.84, 0.92, 1)
    em.inputs["Strength"].default_value = 0.55
    glo = nb.node("ShaderNodeBsdfGlossy"); glo.inputs["Roughness"].default_value = 0.1
    add = nb.node("ShaderNodeAddShader"); nb.link(em.outputs[0], add.inputs[0]); nb.link(glo.outputs[0], add.inputs[1])
    mx = nb.node("ShaderNodeMixShader")
    rv = nb.ctl("CTL_rain", 0.0)
    nb.link(nb.math("MULTIPLY", rv, 0.2), mx.inputs[0])
    nb.link(tr.outputs[0], mx.inputs[1]); nb.link(add.outputs[0], mx.inputs[2])
    nb.link(mx.outputs[0], out.inputs[0])
    return m


def mote_mat():
    m, nb = new_mat("Dust Mote")
    p = nb.n["Principled BSDF"]
    p.inputs["Base Color"].default_value = lin("#FFF4DE")
    p.inputs["Emission Color"].default_value = lin("#FFE6B8")
    nb.link(nb.ctl("CTL_motes", 0.0), p.inputs["Emission Strength"])
    m.surface_render_method = "BLENDED"
    oi = nb.node("ShaderNodeObjectInfo")
    nb.link(nb.math("MULTIPLY", nb.ctl("CTL_motea", 0.0), 1.0), p.inputs["Alpha"])
    return m


# ---------------------------------------------------------------- mesh helpers
class MB:
    """Collects verts/faces into one bmesh (closed shells get normals recalculated)."""
    def __init__(self):
        self.bm = bmesh.new()

    def v(self, x, y, z):
        return self.bm.verts.new((x, y, z))

    def f(self, vs):
        try:
            return self.bm.faces.new(vs)
        except ValueError:
            return None

    def box(self, x0, x1, y0, y1, z0, z1):
        if x1 - x0 < 1e-5 or y1 - y0 < 1e-5 or z1 - z0 < 1e-5:
            return
        c = [self.v(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
        # index = x + 2y + 4z
        for q in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)):
            self.f([c[i] for i in q])

    def prism_x(self, x0, x1, prof):
        """prof: closed polygon of (y, z); extruded along X."""
        a = [self.v(x0, y, z) for y, z in prof]
        b = [self.v(x1, y, z) for y, z in prof]
        n = len(prof)
        for i in range(n):
            j = (i + 1) % n
            self.f([a[i], a[j], b[j], b[i]])
        self.f(a[::-1]); self.f(b)

    def obj(self, name, mat, collection, smooth=False):
        bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts, dist=1e-6)
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        me = bpy.data.meshes.new(name)
        self.bm.to_mesh(me); self.bm.free()
        for p in me.polygons:
            p.use_smooth = smooth
        if mat:
            me.materials.append(mat)
        ob = bpy.data.objects.new(name, me)
        collection.objects.link(ob)
        return ob


# ---------------------------------------------------------------- stone wall
def segments():
    s = [(WX0, NICHE_X[0] - PHW - RW, "corner", 0.0, None), (NICHE_X[0] - PHW - RW, NICHE_X[0] - PHW, "recess", RD, None)]
    for i, xc in enumerate(NICHE_X):
        s.append((xc - PHW, xc + PHW, "paga", 0.0, i))
        s.append((xc + PHW, xc + PHW + RW, "recess", RD, None))
    s.append((NICHE_X[-1] + PHW + RW, WX1, "corner", 0.0, None))
    return s


def profile(shape, yf, z0, z1, p, back=0.35):
    h = z1 - z0
    yb = yf + back
    if shape == "flat":
        return [(yb, z0), (yf - p, z0), (yf - p, z1), (yb, z1)]
    if shape == "kani":
        return [(yb, z0), (yf - p * 0.35, z0), (yf - p, z0 + 0.55 * h), (yf - p * 0.92, z0 + 0.7 * h), (yf - p * 0.3, z1), (yb, z1)]
    if shape == "kumbha":
        pts = [(yb, z0)]
        for i in range(13):
            t = i / 12.0
            pts.append((yf - p * (0.45 + 0.55 * math.sin(math.pi * t) ** 0.75), z0 + h * t))
        pts.append((yb, z1))
        return pts
    if shape == "khura":
        pts = [(yb, z0)]
        for i in range(9):
            t = i / 8.0
            pts.append((yf - p * (1.0 - 0.55 * t ** 1.6), z0 + h * t))
        pts.append((yb, z1))
        return pts
    if shape == "cornice":
        return [(yb, z0), (yf - p * 0.3, z0), (yf - p, z0 + 0.55 * h), (yf - p, z1), (yb, z1)]
    raise ValueError(shape)


PABHAGA = [(0.00, 0.24, 0.66, "khura"), (0.24, 0.52, 0.60, "kumbha"), (0.52, 0.64, 0.55, "flat"),
           (0.64, 0.82, 0.52, "kani"), (0.82, 1.05, 0.42, "flat")]
BANDHANA = [(3.35, 3.45, 0.08, "flat"), (3.45, 3.75, 0.02, "flat"), (3.75, 3.85, 0.12, "kani")]
BARANDA = [(5.85, 6.05, 0.12, "kani"), (6.05, 6.50, 0.06, "flat"), (6.50, 7.00, 0.22, "cornice")]


def stone_front(x, z):
    """Most-projecting stone y at (x, z) inside the plaster band (used for the plaster chunks' backs)."""
    y = 0.0
    for x0, x1, kind, fy, ni in segments():
        if x0 <= x <= x1:
            y = fy
            if kind == "recess" and 1.12 <= z <= 3.16:
                y = fy - 0.065
            if kind == "paga" and ni is not None:
                xc = NICHE_X[ni]
                if 0.43 <= abs(x - xc) <= 0.57 and ZF <= z <= 2.94:
                    y = -0.09
                if Z_PAB <= z <= ZF:
                    y = -0.07
                if 2.94 <= z <= Z_JT and abs(x - xc) <= 0.61:
                    y = -0.1
            break
    if Z_JT <= z <= Z_BD:
        y = min(y, -0.13)
    if z >= Z_UJ:
        y = min(y, -0.22)
    return y


def build_wall(C, stone):
    mb = MB()
    for x0, x1, kind, fy, ni in segments():
        # body
        if kind == "paga" and ni is not None:
            xc = NICHE_X[ni]
            a, b = xc - NW / 2, xc + NW / 2
            mb.box(x0, a, fy, 1.4, 0.0, Z_TOP)
            mb.box(b, x1, fy, 1.4, 0.0, Z_TOP)
            mb.box(a, b, fy, 1.4, 0.0, ZF)
            mb.box(a, b, fy, 1.4, ZF + NH, Z_TOP)
            mb.box(a, b, ND, 1.4, ZF, ZF + NH)
        else:
            mb.box(x0, x1, fy, 1.4, 0.0, Z_TOP)
        # horizontal mouldings follow the plan
        for z0, z1, pr, shp in PABHAGA + BANDHANA + BARANDA:
            mb.prism_x(x0, x1, profile(shp, fy, z0, z1, pr))
        if kind == "paga" and ni is not None:
            xc = NICHE_X[ni]
            # niche base mouldings and sill
            mb.box(xc - 0.6, xc + 0.6, -0.04, 0.3, Z_PAB, 1.12)
            mb.box(xc - 0.55, xc + 0.55, -0.02, 0.3, 1.12, 1.25)
            mb.prism_x(xc - 0.58, xc + 0.58, profile("kani", 0.0, 1.25, ZF, 0.07, 0.3))
            # pilasters (with base and capital blocks) and lozenge chains on their faces
            for sgn in (-1, 1):
                p0, p1 = sorted((xc + sgn * 0.44, xc + sgn * 0.565))
                mb.box(p0, p1, -0.07, 0.05, ZF, 2.94)
                mb.box(p0 - 0.008, p1 + 0.008, -0.095, 0.05, ZF, ZF + 0.1)
                mb.box(p0 - 0.008, p1 + 0.008, -0.095, 0.05, 2.82, 2.94)
                pc = (p0 + p1) / 2
                z = ZF + 0.18
                while z < 2.76:
                    s = 0.032
                    vs = [mb.v(pc, -0.07, z - s), mb.v(pc + s, -0.07, z), mb.v(pc, -0.07, z + s), mb.v(pc - s, -0.07, z),
                          mb.v(pc, -0.092, z)]
                    for i in range(4):
                        mb.f([vs[i], vs[(i + 1) % 4], vs[4]])
                    mb.f(vs[:4][::-1])
                    z += 0.11
            # lintel and stepped pidha pediment with a small ribbed crown
            mb.box(xc - 0.6, xc + 0.6, -0.1, 0.3, 2.94, 3.04)
            for k, (hw, z0, z1, pr) in enumerate(((0.53, 3.06, 3.14, 0.09), (0.43, 3.16, 3.23, 0.08), (0.33, 3.25, 3.31, 0.07))):
                mb.box(xc - hw, xc + hw, -pr, 0.3, z0, z1)
                mb.box(xc - hw + 0.04, xc + hw - 0.04, -pr + 0.03, 0.3, z1, z1 + 0.02)
            for k in range(12):
                a0 = 2 * math.pi * k / 12
                mb.box(xc + 0.11 * math.cos(a0) - 0.012, xc + 0.11 * math.cos(a0) + 0.012, -0.06 + 0.05 * (1 - abs(math.sin(a0))), 0.1, 3.31, 3.35)
        # rows of small carved lozenges on the kumbha and basanta
        for zc_, yoff in ((0.38, -0.605), (0.935, -0.425)):
            x = x0 + 0.1
            while x < x1 - 0.08:
                s = 0.04
                y = fy + yoff
                vs = [mb.v(x, y, zc_ - s), mb.v(x + s, y, zc_), mb.v(x, y, zc_ + s), mb.v(x - s, y, zc_), mb.v(x, y - 0.025, zc_)]
                for i in range(4):
                    mb.f([vs[i], vs[(i + 1) % 4], vs[4]])
                mb.f(vs[:4][::-1])
                x += 0.2
    return mb.obj("Bada Stone", stone, C)


def load_floral():
    with bpy.data.libraries.load(os.path.join(BK, "7a19dea3_Floral_Relief_Stone_Border.blend")) as (src, dst):
        dst.objects = ["Retopo_3DModel"]
    o = dst.objects[0]
    return o.data


def crop_mesh(me, xa, xb, name):
    bm = bmesh.new(); bm.from_mesh(me)
    g = bm.verts[:] + bm.edges[:] + bm.faces[:]
    r = bmesh.ops.bisect_plane(bm, geom=g, plane_co=(xa, 0, 0), plane_no=(-1, 0, 0), clear_outer=True)
    g = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=g, plane_co=(xb, 0, 0), plane_no=(1, 0, 0), clear_outer=True)
    # recentre on x
    for v in bm.verts:
        v.co.x -= (xa + xb) / 2
    out = bpy.data.meshes.new(name); bm.to_mesh(out); bm.free()
    return out


def place_band(me, name, C, mat, loc, scale, vertical=False):
    ob = bpy.data.objects.new(name, me)
    C.objects.link(ob)
    rx = Matrix.Rotation(math.radians(90), 4, "X")
    rot = (Matrix.Rotation(math.radians(90), 4, "Y") @ rx) if vertical else rx
    ob.matrix_world = Matrix.Translation(loc) @ rot @ Matrix.Diagonal((scale, scale, scale, 1.0))
    ob.data.materials.clear(); ob.data.materials.append(mat)
    return ob


def build_carving(C, floral_mat):
    fm = load_floral()
    for p in fm.polygons:
        p.use_smooth = True
    full = fm
    paga_piece = crop_mesh(fm, -0.6, 0.6, "Floral 1.2")
    sill_piece = crop_mesh(fm, -1.05, 1.05, "Floral sill")
    n = 0
    for x0, x1, kind, fy, ni in segments():
        if kind == "recess":
            place_band(full, "Floral V %d" % n, C, floral_mat, Vector(((x0 + x1) / 2 + 0.0, fy, 2.14 + 0.03)), 0.8, vertical=True)
        if kind == "paga":
            place_band(paga_piece, "Floral B %d" % n, C, floral_mat, Vector(((x0 + x1) / 2, -0.02, 3.6)), 1.0)
            xc = NICHE_X[ni]
            place_band(sill_piece, "Floral S %d" % n, C, floral_mat, Vector((xc, -0.02, 1.185)), 0.42)
        n += 1
    # exposed corner paga next to the hero edge: a vertical band and a sill band
    place_band(full, "Floral V corner", C, floral_mat, Vector((-4.97, 0.0, 2.30)), 0.8, vertical=True)
    place_band(paga_piece, "Floral B corner", C, floral_mat, Vector((-5.0, -0.02, 3.6)), 1.0)
    place_band(paga_piece, "Floral B corner2", C, floral_mat, Vector((-6.2, -0.02, 3.6)), 1.0)
    bpy.data.meshes.remove(fm) if fm.users == 0 else None


# ---------------------------------------------------------------- deities
def append_obj(path, name):
    with bpy.data.libraries.load(path) as (src, dst):
        dst.objects = [name]
    return dst.objects[0]


def fit_place(ob_or_bm, xc, z_floor, H, Wmax, Dmax, y_front=0.04, squash_y=1.0):
    """Scale uniformly (y additionally by squash_y) so the figure fits H x Wmax x Dmax, centre it in x at xc,
    put its lowest point on z_floor and its front at y_front."""
    me = ob_or_bm.data
    vs = [v.co for v in me.vertices]
    lo = Vector([min(v[i] for v in vs) for i in range(3)]); hi = Vector([max(v[i] for v in vs) for i in range(3)])
    size = hi - lo
    s = min(H / size.z, Wmax / size.x, Dmax / (size.y * squash_y))
    S = Matrix.Diagonal((s, s * squash_y, s, 1.0))
    c = Vector(((lo.x + hi.x) / 2, lo.y, lo.z))
    me.transform(Matrix.Translation(-c))
    me.transform(S)
    me.transform(Matrix.Translation((xc, y_front, z_floor)))
    ob_or_bm.matrix_world = Matrix.Identity(4)
    return s


def build_bk_deity(path, name, C, xc, H, mat_name, shared=None):
    ob = append_obj(path, name)
    ob.parent = None
    ob.matrix_world = Matrix.Identity(4)
    C.objects.link(ob)
    old = ob.data.materials[0]
    imgs = [n.image for n in old.node_tree.nodes if n.type == "TEX_IMAGE" and n.image]
    base = next((i for i in imgs if "Base" in i.name or "Ganesha" in i.name), None)
    nrm = next((i for i in imgs if "Normal" in i.name), None)
    if nrm is None and shared is not None:
        m = shared                                  # dense photoscan: geometry carries the carving, keep one stone tone
    else:
        m = stone_mat(mat_name, detail=base, detail_k=0.45, nrm=nrm, nrm_k=1.2, tint="#BCAC94")
    ob.data.materials.clear(); ob.data.materials.append(m)
    for p in ob.data.polygons:
        p.use_smooth = True
    s = fit_place(ob, xc, ZF, H, NW - 0.1, ND - 0.08, y_front=0.035, squash_y=0.8)
    return ob


# --- MPFB King -> stone Surya / Vishnu
SKIP = ("eyebrow", "eyelash", "teeth", "tongue", "mustache", "sword", "high-poly")
ARM_GROUPS = ("upperarm01", "upperarm02", "lowerarm01", "lowerarm02", "wrist", "finger", "metacarpal")
ARM_OBJS = ("armlet", "bangles")


def hand_frame(rig, side):
    s = ".L" if side == "L" else ".R"
    w = poses.head_of(rig, "wrist" + s)
    mcp = poses.head_of(rig, "finger3-1" + s)
    n = poses.palm_normal(rig, side)
    fwd = (mcp - w).normalized()
    centre = w + (mcp - w) * 0.75 + n * 0.035
    return {"wrist": w, "mcp": mcp, "n": n, "fwd": fwd, "c": centre}


def bake_king(ch, rig, pose_fn, arms_only=False):
    poses.reset(rig)
    pose_fn(rig)
    body = bpy.data.objects["King"]
    masks = [m for m in body.modifiers if m.type == "MASK"]
    for m in masks:
        m.show_viewport = m.show_render = not arms_only
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    hands = {s: hand_frame(rig, s) for s in ("L", "R")}
    bm = bmesh.new()
    for o in list(ch.all_objects):
        if o.type != "MESH" or o.hide_render or any(k in o.name.lower() for k in SKIP):
            continue
        if arms_only and o.name != "King" and not any(k in o.name for k in ARM_OBJS):
            continue
        ev = o.evaluated_get(dg)
        me = bpy.data.meshes.new_from_object(ev, depsgraph=dg)
        me.transform(o.matrix_world)
        tmp = bmesh.new(); tmp.from_mesh(me)
        if arms_only and o.name == "King":
            gi = {g.index for g in o.vertex_groups if any(g.name.startswith(a) for a in ARM_GROUPS)}
            body_g = o.vertex_groups["body"].index
            keep = set()
            for v in o.data.vertices:
                if not any(g.group == body_g and g.weight > 0.5 for g in v.groups):
                    continue
                w = sum(g.weight for g in v.groups if g.group in gi)
                if w >= 0.55:
                    keep.add(v.index)
            tmp.verts.ensure_lookup_table()
            if len(tmp.verts) == len(o.data.vertices):
                bmesh.ops.delete(tmp, geom=[v for v in tmp.verts if v.index not in keep], context="VERTS")
                edges = [e for e in tmp.edges if e.is_boundary]
                if edges:
                    bmesh.ops.holes_fill(tmp, edges=edges, sides=0)
            else:
                print("WARN arm extract: vertex count changed", len(tmp.verts), len(o.data.vertices))
        tmp.to_mesh(me); tmp.free()
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    for m in masks:
        m.show_viewport = m.show_render = True
    return bm, hands


def _cyl(bm, a, b, r1, r2=None, seg=10):
    a, b = Vector(a), Vector(b)
    d = b - a
    L = d.length
    q = Vector((0, 0, 1)).rotation_difference(d.normalized())
    M = Matrix.Translation((a + b) / 2) @ q.to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r1, radius2=r2 if r2 is not None else r1,
                          depth=L, matrix=M)


def _ellipsoid(bm, c, axes, radii, seg=10):
    """axes: 3 orthonormal vectors; radii along them."""
    M = Matrix((axes[0] * radii[0], axes[1] * radii[1], axes[2] * radii[2])).transposed().to_4x4()
    M.translation = Vector(c)
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(6, seg // 2), radius=1.0, matrix=M)


def _frame(n):
    n = Vector(n).normalized()
    t = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))
    a = n.cross(t).normalized()
    b = n.cross(a).normalized()
    return a, b, n


def chakra(bm, c, R=0.1):
    """Discus standing in the XZ plane (facing -Y): rim torus, hub, 8 spokes, 16 small flame points."""
    c = Vector(c)
    nU, nV = 28, 7
    r = 0.014
    rings = []
    for i in range(nU):
        a = 2 * math.pi * i / nU
        ca = Vector((math.cos(a), 0, math.sin(a)))
        ring = []
        for j in range(nV):
            b = 2 * math.pi * j / nV
            p = c + ca * (R + r * math.cos(b)) + Vector((0, r * math.sin(b), 0))
            ring.append(bm.verts.new(p))
        rings.append(ring)
    for i in range(nU):
        for j in range(nV):
            a = rings[i][j]; b = rings[(i + 1) % nU][j]; cc = rings[(i + 1) % nU][(j + 1) % nV]; d = rings[i][(j + 1) % nV]
            bm.faces.new((a, b, cc, d))
    _ellipsoid(bm, c, (Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))), (0.03, 0.02, 0.03))
    for k in range(8):
        a = 2 * math.pi * k / 8
        d = Vector((math.cos(a), 0, math.sin(a)))
        _cyl(bm, c + d * 0.02, c + d * (R - 0.008), 0.0065, seg=6)
    for k in range(16):
        a = 2 * math.pi * (k + 0.5) / 16
        d = Vector((math.cos(a), 0, math.sin(a)))
        _cyl(bm, c + d * (R + 0.008), c + d * (R + 0.034), 0.011, 0.0, seg=6)


def shankha(bm, base, axis, L=0.17):
    """Conch upright along `axis`: a spiralled body of revolution."""
    base = Vector(base); a, b, n = _frame(axis)
    nU, nV = 22, 18
    rows = []
    for i in range(nV + 1):
        t = i / nV
        rr = 0.05 * (math.sin(math.pi * min(1.0, t * 1.15) ** 0.75) ** 0.9) + 0.004
        row = []
        for j in range(nU):
            th = 2 * math.pi * j / nU
            ridge = 0.009 * max(0.0, math.cos(th - t * 5 * math.pi)) ** 6 * (1.0 - t)
            rad = rr + ridge
            row.append(bm.verts.new(base + n * (t * L) + a * (math.cos(th) * rad) + b * (math.sin(th) * rad * 0.85)))
        rows.append(row)
    for i in range(nV):
        for j in range(nU):
            bm.faces.new((rows[i][j], rows[i][(j + 1) % nU], rows[i + 1][(j + 1) % nU], rows[i + 1][j]))
    bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1])


def gada(bm, p_head, p_end, R=0.065):
    p_head, p_end = Vector(p_head), Vector(p_end)
    d = (p_end - p_head).normalized()
    _cyl(bm, p_head + d * R * 0.7, p_end, 0.016, 0.013, seg=10)
    a, b, n = _frame(d)
    nU, nV = 24, 12
    rows = []
    for i in range(nV + 1):
        t = i / nV
        th0 = math.pi * t
        row = []
        for j in range(nU):
            ph = 2 * math.pi * j / nU
            rad = R * math.sin(th0) * (1.0 + 0.1 * math.cos(8 * ph))
            row.append(bm.verts.new(p_head + n * (-R * math.cos(th0)) + a * (math.cos(ph) * rad) + b * (math.sin(ph) * rad)))
        rows.append(row)
    for i in range(nV):
        for j in range(nU):
            bm.faces.new((rows[i][j], rows[i][(j + 1) % nU], rows[i + 1][(j + 1) % nU], rows[i + 1][j]))
    _ellipsoid(bm, p_end + d * 0.01, (a, b, n), (0.022, 0.022, 0.016), seg=8)


def lotus(bm, c, up=(0, 0, 1), R=0.085, open_=0.55, face=(0, -1, 0)):
    """Half-open stone lotus: 2 rings of 8 pointed petals around a seed pod, opening around `up`."""
    c = Vector(c); a, b, n = _frame(up)
    for ring, (cnt, rr, tilt) in enumerate(((8, R, 0.25 + 0.6 * open_), (8, R * 0.75, 0.12 + 0.35 * open_))):
        for k in range(cnt):
            ph = 2 * math.pi * (k + 0.5 * ring) / cnt
            radial = a * math.cos(ph) + b * math.sin(ph)
            pd = (n * math.cos(tilt) + radial * math.sin(tilt)).normalized()
            side = n.cross(pd).normalized() if n.cross(pd).length > 1e-4 else a
            thick = pd.cross(side).normalized()
            _ellipsoid(bm, c + pd * rr * 0.55 + radial * 0.012, (side, thick, pd), (rr * 0.28, rr * 0.09, rr * 0.55), seg=10)
    _cyl(bm, c - n * 0.012, c + n * R * 0.35, R * 0.22, R * 0.26, seg=12)
    _ellipsoid(bm, c - n * R * 0.1, (a, b, n), (R * 0.5, R * 0.5, R * 0.28), seg=12)


def P_base(rig, sway=0.0):
    poses.relaxed(rig, out=8.0, bend=10.0, legs=0.5)
    if sway:
        poses.spine(rig, side=sway, fwd=1.0)
        poses.head(rig, tilt=-sway * 1.1, nod=4.0)
    else:
        poses.head(rig, nod=3.0)


def make_pose(sway, arms):
    def fn(rig):
        P_base(rig, sway)
        for side, (up, lo, palm, cu) in arms.items():
            poses.arm(rig, side, up, lo, palm=palm)
            poses.curl(rig, side, cu, thumb=min(45, cu * 0.6))
    return fn


# hand poses (directions written for the LEFT limb)
RAISED = ((0.86, 0.14, 0.30), (0.08, 0.02, 1.0), (0, -1, 0.0), 55)
VARADA = ((0.22, -0.04, -0.97), (0.14, -0.55, -0.82), (0, -1, 0.15), 8)
ON_MACE = ((0.32, 0.02, -0.95), (0.20, -0.20, -0.96), (-1, 0, 0), 75)
HOLD_FWD = ((0.18, -0.12, -0.97), (0.06, -0.88, -0.45), (0, 0, 1), 55)
SURYA = ((0.30, -0.10, -0.95), (0.14, -0.30, 0.94), (-0.6, -0.8, 0), 80)

FIG = {
    # name: sway, lower arms {side: pose}, upper arms {side: pose} or None, attributes [(hand_key, kind)]
    "surya": (0.0, {"L": SURYA, "R": SURYA}, None, [("A.L", "lotus_up"), ("A.R", "lotus_up")]),
    "vishnu1": (6.0, {"L": ON_MACE, "R": VARADA}, {"L": RAISED, "R": RAISED},
                [("A.L", "mace_down"), ("B.R", "chakra"), ("B.L", "conch")]),
    "vishnu2": (-6.0, {"L": HOLD_FWD, "R": HOLD_FWD}, {"L": RAISED, "R": RAISED},
                [("A.R", "lotus_hand"), ("A.L", "conch_hand"), ("B.R", "mace_up"), ("B.L", "chakra")]),
    "vishnu3": (5.0, {"L": HOLD_FWD, "R": ON_MACE}, {"L": RAISED, "R": RAISED},
                [("A.R", "mace_down"), ("A.L", "lotus_hand"), ("B.R", "conch"), ("B.L", "chakra")]),
}


def add_attribute(bm, kind, h):
    w, mcp, n, fwd, c = h["wrist"], h["mcp"], h["n"], h["fwd"], h["c"]
    if kind == "chakra":
        chakra(bm, mcp + Vector((0, -0.02, 0.13)), 0.1)
    elif kind == "conch":
        shankha(bm, c + Vector((0, -0.03, -0.03)), (0, -0.15, 1.0), 0.18)
    elif kind == "mace_up":
        gada(bm, c + Vector((0, -0.02, 0.32)), c + Vector((0, -0.02, -0.22)))
    elif kind == "mace_down":
        gada(bm, Vector((c.x, c.y - 0.01, 0.075)), c + Vector((0, -0.01, 0.07)), R=0.075)
    elif kind == "lotus_up":
        top = c + Vector((0.0, -0.02, 0.17))
        _cyl(bm, c + Vector((0, 0, -0.05)), top, 0.008, seg=8)
        lotus(bm, top, (0.0, -0.35, 1.0), R=0.095, open_=0.85)
    elif kind == "lotus_hand":
        top = c + n * 0.03 + Vector((0, 0, 0.07))
        _cyl(bm, c, top, 0.007, seg=8)
        lotus(bm, top, (0, -0.2, 1.0), R=0.07, open_=0.5)
    elif kind == "conch_hand":
        shankha(bm, c + n * 0.02 + Vector((0, 0, -0.02)), (0.15, -0.2, 1.0), 0.15)


def bake_figures():
    """Bake the four stone figures from the approved MPFB King into out/macro_figs.blend (collection FIGS)."""
    with bpy.data.libraries.load(CHARS) as (src, dst):
        dst.collections = ["CH_King"]
    ch = dst.collections[0]
    bpy.context.scene.collection.children.link(ch)
    rig = bpy.data.objects["King.rig"]
    rig.location = (0, 0, 0)
    for o in ch.all_objects:
        for m in getattr(o, "modifiers", []):
            if m.type in ("SUBSURF", "PARTICLE_SYSTEM"):
                try:
                    m.show_render = m.show_viewport = False
                except AttributeError:
                    pass
    out = bpy.data.collections.new("FIGS")
    for name, (sway, lower, upper, attrs) in FIG.items():
        bmA, hA = bake_king(ch, rig, make_pose(sway, lower))
        hands = {"A.L": hA["L"], "A.R": hA["R"]}
        if upper:
            bmB, hB = bake_king(ch, rig, make_pose(sway, upper), arms_only=True)
            bmesh.ops.translate(bmB, verts=bmB.verts, vec=(0, 0.025, 0))
            for s in ("L", "R"):
                for k in ("wrist", "mcp", "c"):
                    hB[s][k] = hB[s][k] + Vector((0, 0.025, 0))
            hands.update({"B.L": hB["L"], "B.R": hB["R"]})
            me = bpy.data.meshes.new("tmpB"); bmB.to_mesh(me); bmB.free()
            bmA.from_mesh(me); bpy.data.meshes.remove(me)
        for hk, kind in attrs:
            add_attribute(bmA, kind, hands[hk])
        me = bpy.data.meshes.new("FIG " + name)
        bmA.to_mesh(me); bmA.free()
        for p in me.polygons:
            p.use_smooth = True
        me.materials.clear()
        ob = bpy.data.objects.new("FIG " + name, me)
        out.objects.link(ob)
        print("BAKED", name, len(me.polygons))
    bpy.data.libraries.write(FIGS, {out}, fake_user=True)
    for o in list(ch.all_objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(ch)
    for o in list(out.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(out)


def build_deities(C, stone_fig):
    if REBAKE or not os.path.isfile(FIGS):
        bake_figures()
    obs = {}
    obs["shiva"] = build_bk_deity(os.path.join(BK, "45c7f51a_Lord_Shiva_Meditating_Weathere.blend"), "budda_ready.001", C,
                                  NICHE_X[0], 1.16, "Stone Shiva")
    obs["ganesha"] = build_bk_deity(os.path.join(BK, "bd564515_Black_Stone_Ganesha_Statue.blend"), "Black Stone Ganesha Statue", C,
                                    NICHE_X[1], 1.16, "Stone Ganesha", shared=stone_fig)
    with bpy.data.libraries.load(FIGS) as (src, dst):
        dst.objects = [n for n in src.objects if n.startswith("FIG ")]
    mb = MB()
    for o in dst.objects:
        key = o.name.replace("FIG ", "").split(".")[0]
        i = DEITY.index(key)
        xc = NICHE_X[i]
        C.objects.link(o)
        o.data.materials.clear(); o.data.materials.append(stone_fig)
        ped = 0.1
        fit_place(o, xc, ZF + ped, NH - ped - 0.1, NW - 0.08, ND - 0.14, y_front=0.06)
        # lotus pedestal and a halo disc on the niche back behind the head
        mb.box(xc - 0.3, xc + 0.3, 0.03, ND, ZF, ZF + ped)
        mb.box(xc - 0.27, xc + 0.27, 0.015, ND, ZF + 0.03, ZF + ped - 0.025)
        vs = [v.co for v in o.data.vertices if abs(v.co.x - xc) < 0.08]
        zt = max(v.z for v in vs)
        hz = zt - 0.15
        bm = mb.bm
        for r, th, yy in ((0.2, 0.02, ND - 0.02), (0.15, 0.015, ND - 0.04)):
            M = Matrix.Translation((xc, yy, hz)) @ Matrix.Rotation(math.radians(90), 4, "X")
            bmesh.ops.create_cone(bm, cap_ends=True, segments=40, radius1=r, radius2=r, depth=th, matrix=M)
        for k in range(20):
            a = 2 * math.pi * k / 20
            _ellipsoid(bm, (xc + math.cos(a) * 0.205, ND - 0.035, hz + math.sin(a) * 0.205),
                       (Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a))), Vector((0, 1, 0))),
                       (0.03, 0.016, 0.012), seg=8)
        obs[key] = o
    mb.obj("Pedestals Halos", stone_fig, C, smooth=True)
    return obs


# ---------------------------------------------------------------- plaster
def lumps(x, z):
    v = 0.011 * mnoise.noise(Vector((x * 0.8, 3.1, z * 0.8)))
    v += 0.005 * mnoise.noise(Vector((x * 2.7, 7.3, z * 2.7)))
    # gentle sinks over the hidden niches and recesses (the skin remembers the forms underneath)
    for xc in NICHE_X:
        if abs(x - xc) < 0.5 and ZF < z < ZF + NH:
            v += 0.008 * math.cos((x - xc) / 0.5 * math.pi / 2) * math.sin((z - ZF) / NH * math.pi)
    return v


def y_out(x, z):
    return Y_OUT + lumps(x, z)


def rough_off(s, depth, k, seed=0.0, amp=0.022):
    """Break-edge offset (m, positive = into the plaster) along arc length s, at a depth, for coat k."""
    v = amp * mnoise.noise(Vector((s * 3.2, depth * 5.0, seed)))
    v += amp * 0.45 * mnoise.noise(Vector((s * 13.0, depth * 18.0, seed + 5.0)))
    v += 0.012 * mnoise.noise(Vector((s * 31.0, depth * 40.0, seed + 2.0)))
    # outer coats spalled back in patches (shows the coats as steps)
    sp = max(0.0, mnoise.noise(Vector((s * 2.1, 0.5, seed + 17.0))) + 0.1)
    v += 0.05 * sp * max(0.0, 1.0 - depth / 0.22)
    v += 0.0035 * mnoise.noise(Vector((s * 1.7, k * 2.3, seed + 11.0))) + 0.0015 * ((k * 7) % 3 - 1)
    return v


def store_rest(me):
    a = me.attributes.get("rest") or me.attributes.new("rest", "FLOAT_VECTOR", "POINT")
    a.data.foreach_set("vector", [c for v in me.vertices for c in v.co])


def set_front_normals(me, front_test):
    """Smooth custom normals on the outer skin from the lumps gradient (no facets at chunk seams)."""
    me.update()
    out = []
    for poly in me.polygons:
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            if front_test(poly):
                e = 0.01
                dx = (lumps(v.x + e, v.z) - lumps(v.x - e, v.z)) / (2 * e)
                dz = (lumps(v.x, v.z + e) - lumps(v.x, v.z - e)) / (2 * e)
                n = Vector((dx, -1.0, dz)).normalized()
            else:
                n = poly.normal.copy()
            out.append(n)
    for p in me.polygons:
        p.use_smooth = True
    try:
        me.normals_split_custom_set(out)
    except Exception as ex:
        print("custom normals failed", ex)


def poly_resample(pts, step):
    out = []
    for i in range(len(pts) - 1):
        a, b = Vector(pts[i]), Vector(pts[i + 1])
        n = max(1, int((b - a).length / step))
        for k in range(n):
            out.append(a.lerp(b, k / n))
    return out


def layered_piece(name, outline, C, mat, back_y=0.20):
    """Static plaster in nine coats with a rough, stepped break edge.
    outline: list of (polyline [(x, z)...], rough(bool), step) in order around the region (closed)."""
    # inward direction: polygon orientation from signed area
    ring = []
    for pts, mode, step in outline:
        seg = poly_resample(pts, step)
        for p in seg:
            ring.append((p, mode))
    area = 0.0
    for i in range(len(ring)):
        a, b = ring[i][0], ring[(i + 1) % len(ring)][0]
        area += a.x * b.y - b.x * a.y
    ccw = area > 0
    # arc length and inward normals
    sarc, acc = [], 0.0
    for i in range(len(ring)):
        sarc.append(acc)
        acc += (ring[(i + 1) % len(ring)][0] - ring[i][0]).length
    nrm = []
    for i in range(len(ring)):
        a, b = ring[i - 1][0], ring[(i + 1) % len(ring)][0]
        t = (b - a).normalized()
        n = Vector((-t.y, t.x)) if ccw else Vector((t.y, -t.x))   # left of travel when CCW = inward
        nrm.append(n)
    depths = [d + (0.0015 if i else 0.0) for i, d in enumerate(STRATA)] + [Y_OUT * -1.0 + back_y]   # coat planes sit 1.5 mm inside each coat (clear of the dirt line)
    bm = bmesh.new()
    for k in range(9):
        d0, d1 = depths[k], depths[k + 1]
        layer = []
        for dd in (d0, d1):
            row = []
            for i, (p, mode) in enumerate(ring):
                off = 0.0
                if mode == "free":                        # visible break: rough both ways, stepped per coat
                    off = rough_off(sarc[i], dd, k)
                elif mode == "out":                       # faces the chunks: only grow outward (overlap, no gap)
                    off = -0.006 - abs(rough_off(sarc[i], dd, k))
                q = p + nrm[i] * off
                y = (y_out(q.x, q.y) if (k == 0 and dd == d0) else Y_OUT + dd)
                row.append(bm.verts.new((q.x, y, q.y)))
            layer.append(row)
        n = len(ring)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((layer[0][i], layer[0][j], layer[1][j], layer[1][i]))
        f0 = bm.faces.new(layer[0]); f1 = bm.faces.new(layer[1][::-1])
        bmesh.ops.triangulate(bm, faces=[f0, f1], quad_method="BEAUTY", ngon_method="BEAUTY")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(mat)
    store_rest(me)
    set_front_normals(me, lambda poly: poly.normal.y < -0.9 and me.vertices[poly.vertices[0]].co.y < Y_OUT + 0.02)
    ob = bpy.data.objects.new(name, me); C.objects.link(ob)
    return ob


def build_static_plaster(C, mat):
    # left piece: ledge (z 1.05-1.55, x -5.05..-4.5) + vertical strip x -4.5..-4.28 up to the top
    xr = -4.29
    right = [(xr + 0.03 * abs(mnoise.noise(Vector((z * 2.0, 1.7, 0.0)))), z) for z in [Z_PAB + i * 0.05 for i in range(int((B_Z1 - Z_PAB) / 0.05) + 1)]]
    outline = [
        ([(xr, Z_PAB), (LEDGE_X, Z_PAB)], "flat", 0.2),
        ([(LEDGE_X, Z_PAB), (LEDGE_X, LEDGE_Z)], "free", 0.012),
        ([(LEDGE_X, LEDGE_Z), (EDGE_X - 0.04, LEDGE_Z + 0.01), (EDGE_X, LEDGE_Z + 0.06)], "free", 0.01),
        ([(EDGE_X, LEDGE_Z + 0.06), (EDGE_X, 4.6)], "free", 0.01),
        ([(EDGE_X, 4.6), (EDGE_X, Z_TOP)], "free", 0.04),
        ([(EDGE_X, Z_TOP), (xr, Z_TOP)], "flat", 0.3),
        ([(xr, Z_TOP), (xr, B_Z1 + 0.15)], "flat", 0.3),
        ([(p[0], p[1]) for p in reversed(right)], "out", 0.03),
    ]
    left = layered_piece("Plaster Edge", outline, C, mat)
    # upper slab: x -4.32..WX1, bottom ragged edge at ~3.95-4.13 (always below the chunks' top 4.15)
    xs = [B_X0 + i * 0.03 for i in range(int((WX1 - B_X0) / 0.03) + 1)]
    bottom = [(x, B_Z1 - 0.02 - 0.16 * abs(mnoise.noise(Vector((x * 0.9, 4.2, 0.0)))) - 0.04 * abs(mnoise.noise(Vector((x * 4.0, 9.1, 0.0))))) for x in xs]
    outline = [
        (bottom, "out", 0.03),
        ([(WX1, bottom[-1][1]), (WX1, Z_TOP)], "flat", 0.3),
        ([(WX1, Z_TOP), (B_X0, Z_TOP)], "flat", 0.3),
        ([(B_X0, Z_TOP), (B_X0, bottom[0][1])], "flat", 0.3),
    ]
    up = layered_piece("Plaster Upper", outline, C, mat)
    return left, up


def poisson(x0, x1, z0, z1, rfun, tries=40000, seed=7):
    rnd = random.Random(seed)
    pts = []
    for _ in range(tries):
        x, z = rnd.uniform(x0, x1), rnd.uniform(z0, z1)
        r = rfun(x, z)
        ok = True
        for (px, pz, pr) in pts:
            if (px - x) ** 2 + (pz - z) ** 2 < (0.5 * (r + pr)) ** 2:
                ok = False; break
        if ok:
            pts.append((x, z, r))
    return pts


def chunk_radius(x, z):
    if x < -2.45:
        return 0.30
    if x < -1.6:
        return 0.30 + (x + 2.45) / 0.85 * 0.06
    return 0.36


def build_chunks(C, mat, crust_col):
    rnd = random.Random(23)
    seeds = poisson(B_X0, B_X1, B_Z0, B_Z1, chunk_radius)
    S3 = [Vector((x, -0.22 + rnd.uniform(-0.07, 0.07), z)) for x, z, r in seeds]
    print("chunk seeds", len(S3))
    obs = []
    for i, s in enumerate(S3):
        R = 0.75
        x0, x1 = max(B_X0, s.x - R), min(B_X1, s.x + R)
        z0, z1 = max(B_Z0, s.z - R), min(B_Z1, s.z + R)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            v.co.x = x0 if v.co.x < 0 else x1
            v.co.y = Y_OUT if v.co.y < 0 else 0.30
            v.co.z = z0 if v.co.z < 0 else z1
        nb = [t for t in S3 if t is not s and (t - s).length < 2 * R]
        for t in nb:
            mid = (s + t) / 2
            no = (t - s).normalized()
            g = bm.verts[:] + bm.edges[:] + bm.faces[:]
            res = bmesh.ops.bisect_plane(bm, geom=g, plane_co=mid, plane_no=no, clear_outer=True)
            cut = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
            if cut:
                bmesh.ops.contextual_create(bm, geom=cut)
            if not bm.verts:
                break
        if len(bm.verts) < 4:
            bm.free(); continue
        # back: the most projecting stone under the chunk's footprint
        xs = [v.co.x for v in bm.verts]; zs = [v.co.z for v in bm.verts]
        yb = 0.30
        for a in range(6):
            for b in range(6):
                xx = min(xs) + (max(xs) - min(xs)) * a / 5
                zz = min(zs) + (max(zs) - min(zs)) * b / 5
                yb = min(yb, stone_front(xx, zz))
        yb -= 0.006
        g = bm.verts[:] + bm.edges[:] + bm.faces[:]
        res = bmesh.ops.bisect_plane(bm, geom=g, plane_co=(0, yb, 0), plane_no=(0, 1, 0), clear_outer=True)
        cut = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        if cut:
            bmesh.ops.contextual_create(bm, geom=cut)
        # uniform stone under it and not over a niche -> maybe leave a 5 cm crust of the inner coats behind
        ys = [stone_front(min(xs) + (max(xs) - min(xs)) * a / 5, min(zs) + (max(zs) - min(zs)) * b / 5) for a in range(6) for b in range(6)]
        over_niche = any(max(xs) > xc - NW / 2 - 0.05 and min(xs) < xc + NW / 2 + 0.05 and max(zs) > ZF - 0.05 and min(zs) < ZF + NH + 0.05
                         for xc in NICHE_X)
        if max(ys) - min(ys) < 0.015 and not over_niche and rnd.random() < 0.55:
            yc = yb - rnd.uniform(0.035, 0.06)
            cb = bm.copy()
            g = cb.verts[:] + cb.edges[:] + cb.faces[:]
            res = bmesh.ops.bisect_plane(cb, geom=g, plane_co=(0, yc, 0), plane_no=(0, -1, 0), clear_outer=True)
            cut = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
            if cut:
                bmesh.ops.contextual_create(cb, geom=cut)
            if len(cb.verts) >= 4:
                cx = sum(v.co.x for v in cb.verts) / len(cb.verts); cz = sum(v.co.z for v in cb.verts) / len(cb.verts)
                sh = rnd.uniform(0.62, 0.9)
                for v in cb.verts:
                    v.co.x = cx + (v.co.x - cx) * sh; v.co.z = cz + (v.co.z - cz) * sh
                bmesh.ops.recalc_face_normals(cb, faces=cb.faces)
                cme = bpy.data.meshes.new("Crust %03d" % i); cb.to_mesh(cme)
                store_rest(cme)
                cme.materials.append(mat)
                cob = bpy.data.objects.new("Crust %03d" % i, cme)
                crust_col.objects.link(cob)
            cb.free()
            g = bm.verts[:] + bm.edges[:] + bm.faces[:]
            res = bmesh.ops.bisect_plane(bm, geom=g, plane_co=(0, yc, 0), plane_no=(0, 1, 0), clear_outer=True)
            cut = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
            if cut:
                bmesh.ops.contextual_create(bm, geom=cut)
            yb = yc
        # outer skin lumps
        for v in bm.verts:
            if abs(v.co.y - Y_OUT) < 1e-5:
                v.co.y = y_out(v.co.x, v.co.z)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3 and f.normal.y < -0.9],
                              quad_method="BEAUTY", ngon_method="BEAUTY")
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        xs2 = [v.co.x for v in bm.verts]; zs2 = [v.co.z for v in bm.verts]
        bounds = (min(xs2), max(xs2), min(zs2), max(zs2))
        cov = -1
        for ni, xc in enumerate(NICHE_X):
            if bounds[1] > xc - NW / 2 - 0.03 and bounds[0] < xc + NW / 2 + 0.03 and bounds[3] > ZF - 0.02 and bounds[2] < ZF + NH + 0.03:
                cov = ni
        # split by depth into flakes: outer coats / middle coats / inner coats
        cuts = [Y_OUT + 0.15, Y_OUT + 0.30]
        pieces = []
        rest = bm
        for k, yc in enumerate(cuts + [None]):
            if yc is None or yc >= yb - 0.04:
                pieces.append((k, rest, yb)); break
            front = rest.copy()
            g = front.verts[:] + front.edges[:] + front.faces[:]
            r1 = bmesh.ops.bisect_plane(front, geom=g, plane_co=(0, yc, 0), plane_no=(0, 1, 0), clear_outer=True)
            cut = [e for e in r1["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
            if cut:
                bmesh.ops.contextual_create(front, geom=cut)
            g = rest.verts[:] + rest.edges[:] + rest.faces[:]
            r2 = bmesh.ops.bisect_plane(rest, geom=g, plane_co=(0, yc, 0), plane_no=(0, -1, 0), clear_outer=True)
            cut = [e for e in r2["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
            if cut:
                bmesh.ops.contextual_create(rest, geom=cut)
            pieces.append((k, front, yc))
        for k, pbm, yback_k in pieces:
            if len(pbm.verts) < 4:
                pbm.free(); continue
            bmesh.ops.recalc_face_normals(pbm, faces=pbm.faces)
            nm = "Chunk %03d.%d" % (i, k)
            me = bpy.data.meshes.new(nm)
            pbm.to_mesh(me); pbm.free()
            store_rest(me)
            cw = me.attributes.new("chunkw", "FLOAT", "POINT")
            cw.data.foreach_set("value", [1.0] * len(me.vertices))
            set_front_normals(me, lambda poly, me=me: poly.normal.y < -0.85 and me.vertices[poly.vertices[0]].co.y < Y_OUT + 0.03)
            c = sum((v.co for v in me.vertices), Vector()) / len(me.vertices)
            me.transform(Matrix.Translation(-c))
            me.materials.append(mat)
            ob = bpy.data.objects.new(nm, me)
            ob.location = c
            C.objects.link(ob)
            ob["bx0"], ob["bx1"], ob["bz0"], ob["bz1"] = bounds
            ob["yback"] = yback_k
            ob["ystone"] = yb
            ob["layer"] = k
            ob["cid"] = i
            ob["covers"] = cov
            obs.append(ob)
    # remnants: chunks that never fall (clinging at the top band and against the left strip); one decision per chunk
    decided = {}
    for ob in obs:
        if ob["cid"] in decided:
            ob["remnant"] = decided[ob["cid"]]
            continue
        rem = False
        if ob["covers"] < 0:
            p = 0.0
            if ob["bz1"] > B_Z1 - 0.02:          # touching the upper slab
                p = 0.55
            elif ob["bx0"] < B_X0 + 0.02:        # against the left strip
                p = 0.6
            rem = rnd.random() < p
        ob["remnant"] = int(rem)
        decided[ob["cid"]] = int(rem)
    return obs


# ---------------------------------------------------------------- props, dust, rain
def build_rule(C, mat):
    """Folding rule: 4 x 20 cm leaves laid straight from the stone face outward across the ledge, the rest folded
    back on top. Object X runs along the scale in metres (0 at the stone)."""
    mb = MB()
    w, t = 0.017, 0.003
    for k in range(3):
        x0, x1 = k * 0.2 + 0.0008, (k + 1) * 0.2 - 0.0008
        mb.box(x0, x1, -w / 2, w / 2, 0.0, t)
    # the remaining leaves folded back on top of the first one
    mb.box(0.0012, 0.2 - 0.0012, -w / 2, w / 2, t + 0.0002, 2 * t)
    mb.box(0.0012, 0.2 - 0.0012, -w / 2, w / 2, 2 * t + 0.0002, 3 * t)
    ob = mb.obj("Folding Rule", mat, C)
    brass = flat("Rule Brass", "#B08A3C", 0.35)
    bm = bmesh.new()
    for x in (0.2, 0.4):
        for yy in (-0.004, 0.004):
            bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.0022, radius2=0.0022, depth=0.0008,
                                  matrix=Matrix.Translation((x, yy, t + 0.0004)))
    me = bpy.data.meshes.new("Rule Rivets"); bm.to_mesh(me); bm.free(); me.materials.append(brass)
    rv = bpy.data.objects.new("Rule Rivets", me); C.objects.link(rv); rv.parent = ob
    # numbers
    numbers = []
    fcol = flat("Rule Ink", "#151210", 0.5)
    for cm in range(10, 60, 10):
        cu = bpy.data.curves.new("n%d" % cm, "FONT")
        cu.body = str(cm)
        cu.size = 0.0085
        cu.align_x = "CENTER"; cu.align_y = "CENTER"
        tob = bpy.data.objects.new("RuleNum %d" % cm, cu)
        C.objects.link(tob)
        tob.parent = ob
        tob.location = (cm / 100.0 - 0.009, 0.0, t + 0.0002)
        cu.materials.append(fcol)
        numbers.append(tob)
    return ob, numbers


def build_dust(C, mat, n=70, seed=5):
    """A pool of dust-puff objects (each a cluster of soft sprites facing -Y); macro_shots keys where/when."""
    rnd = random.Random(seed)
    pool = []
    for i in range(n):
        bm = bmesh.new()
        uv = bm.loops.layers.uv.new("UVMap")
        for k in range(14):
            c = Vector((rnd.gauss(0, 0.16), rnd.gauss(0, 0.08), rnd.gauss(0, 0.12)))
            s = rnd.uniform(0.18, 0.40)
            a = rnd.uniform(0, math.pi)
            ca, sa = math.cos(a) * s, math.sin(a) * s
            vs = [bm.verts.new(c + Vector((ca * dx - sa * dz, 0, sa * dx + ca * dz))) for dx, dz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            f = bm.faces.new(vs)
            for lp, uvv in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
                lp[uv].uv = uvv
        me = bpy.data.meshes.new("Puff %02d" % i); bm.to_mesh(me); bm.free()
        me.materials.append(mat)
        ob = bpy.data.objects.new("Puff %02d" % i, me)
        C.objects.link(ob)
        ob.visible_shadow = False
        ob.color = (0, 0, 0, 1)
        ob.hide_render = True
        ob.location = (0, -2, -5)
        pool.append(ob)
    return pool


def build_motes(C, mat, n=900, seed=9):
    rnd = random.Random(seed)
    bm = bmesh.new()
    for i in range(n):
        c = Vector((rnd.uniform(-5.0, 5.5), rnd.uniform(-3.0, -0.3), rnd.uniform(0.4, 4.4)))
        r = rnd.uniform(0.0012, 0.0028)
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r, matrix=Matrix.Translation(c))
    me = bpy.data.meshes.new("Motes"); bm.to_mesh(me); bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new("Dust Motes", me)
    C.objects.link(ob)
    ob.visible_shadow = False
    return ob


def build_rain(C, mat, box=(5.0, 5.0, 7.0), density=2600.0):
    """Rain streaks in a box (moved with the camera by macro_shots): GN points in a cube, falling 0.28 m a frame."""
    me = bpy.data.meshes.new("rain_src")
    ob = bpy.data.objects.new("Rain", me)
    C.objects.link(ob)
    gn = bpy.data.node_groups.new("Macro Rain GN", "GeometryNodeTree")
    gn.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    gn.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    g, gl = gn.nodes, gn.links
    gout = g.new("NodeGroupOutput")
    grid = g.new("GeometryNodeMeshGrid")
    grid.inputs["Size X"].default_value = box[0]; grid.inputs["Size Y"].default_value = box[1]
    grid.inputs["Vertices X"].default_value = 2; grid.inputs["Vertices Y"].default_value = 2
    dist = g.new("GeometryNodeDistributePointsOnFaces")
    dist.inputs["Density"].default_value = density / (box[0] * box[1])
    gl.new(grid.outputs["Mesh"], dist.inputs["Mesh"])
    rv = g.new("FunctionNodeRandomValue"); rv.data_type = "FLOAT"
    for inp in rv.inputs:                     # 5.2: one Min/Max pair typed by data_type; 4.x: Min_001/Max_001 are the floats
        if inp.type == "VALUE" and inp.name == "Min":
            inp.default_value = -box[2] / 2
        elif inp.type == "VALUE" and inp.name == "Max":
            inp.default_value = box[2] / 2
    tm = g.new("GeometryNodeInputSceneTime")
    fall = g.new("ShaderNodeMath"); fall.operation = "MULTIPLY"; fall.inputs[1].default_value = -0.28
    gl.new(tm.outputs["Frame"], fall.inputs[0])
    addz = g.new("ShaderNodeMath"); addz.operation = "ADD"
    gl.new(rv.outputs[0], addz.inputs[0]); gl.new(fall.outputs[0], addz.inputs[1])
    wrap = g.new("ShaderNodeMath"); wrap.operation = "WRAP"
    wrap.inputs[1].default_value = box[2] / 2; wrap.inputs[2].default_value = -box[2] / 2
    gl.new(addz.outputs[0], wrap.inputs[0])
    off = g.new("ShaderNodeCombineXYZ"); gl.new(wrap.outputs[0], off.inputs["Z"])
    setp = g.new("GeometryNodeSetPosition")
    gl.new(dist.outputs["Points"], setp.inputs["Geometry"]); gl.new(off.outputs[0], setp.inputs["Offset"])
    streak = g.new("GeometryNodeMeshCylinder"); streak.inputs["Vertices"].default_value = 4
    streak.inputs["Radius"].default_value = 0.0015; streak.inputs["Depth"].default_value = 0.30
    inst = g.new("GeometryNodeInstanceOnPoints")
    gl.new(setp.outputs[0], inst.inputs["Points"]); gl.new(streak.outputs["Mesh"], inst.inputs["Instance"])
    rot = g.new("ShaderNodeCombineXYZ"); rot.inputs["X"].default_value = math.radians(-8); rot.inputs["Y"].default_value = math.radians(5)
    gl.new(rot.outputs[0], inst.inputs["Rotation"])
    smat = g.new("GeometryNodeSetMaterial"); smat.inputs["Material"].default_value = mat
    gl.new(inst.outputs[0], smat.inputs["Geometry"])
    gl.new(smat.outputs[0], gout.inputs[0])
    mod = ob.modifiers.new("Rain", "NODES"); mod.node_group = gn
    ob.visible_shadow = False
    return ob


# ---------------------------------------------------------------- world and lights
def build_world(sc):
    w = bpy.data.worlds.new("Macro Sky")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    coord = nt.nodes.new("ShaderNodeTexCoord")
    envs = []
    for f, rz in (("kloppenheim_06_puresky_4k.hdr", 200.0), ("overcast_soil_puresky_4k.hdr", 0.0)):
        mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, math.radians(rz))
        nt.links.new(coord.outputs["Generated"], mp.inputs["Vector"])
        e = nt.nodes.new("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(os.path.join(HDRI, f), check_existing=True)
        nt.links.new(mp.outputs["Vector"], e.inputs["Vector"])
        envs.append(e)
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    v = nt.nodes.new("ShaderNodeValue"); v.name = v.label = "CTL_overcast"; v.outputs[0].default_value = 0.0
    nt.links.new(v.outputs[0], mx.inputs[0]); nt.links.new(envs[0].outputs["Color"], mx.inputs[6]); nt.links.new(envs[1].outputs["Color"], mx.inputs[7])
    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = "RGBA"; tint.blend_type = "MULTIPLY"; tint.inputs[0].default_value = 1.0
    tc = nt.nodes.new("ShaderNodeRGB"); tc.name = tc.label = "CTL_skytint"; tc.outputs[0].default_value = (1, 1, 1, 1)
    nt.links.new(mx.outputs[2], tint.inputs[6]); nt.links.new(tc.outputs[0], tint.inputs[7])
    s = nt.nodes.new("ShaderNodeValue"); s.name = s.label = "CTL_sky"; s.outputs[0].default_value = 0.6
    nt.links.new(tint.outputs[2], bg.inputs["Color"]); nt.links.new(s.outputs[0], bg.inputs["Strength"])
    w.sun_threshold = 1.0e4
    return w


def build_lights(C):
    d = bpy.data.lights.new("Macro Sun", "SUN"); d.energy = 4.0; d.color = (1.0, 0.8, 0.6); d.angle = math.radians(1.2)
    sun = bpy.data.objects.new("Macro Sun", d); C.objects.link(sun)
    sun.rotation_euler = Vector((0.82, 0.42, -0.38)).to_track_quat("Z", "Y").to_euler()   # placeholder, keyed in shots
    f = bpy.data.lights.new("Macro Fill", "AREA"); f.energy = 400.0; f.size = 6.0; f.color = (0.75, 0.84, 1.0)
    f.use_shadow = False
    fill = bpy.data.objects.new("Macro Fill", f); C.objects.link(fill)
    fill.location = (3.0, -8.0, 4.0)
    fill.rotation_euler = (Vector((0.0, 0.0, 2.0)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    return sun, fill


def build_ground(C):
    gm = ground_mat()
    mb = MB()
    # a gridded ground (no single huge face) out to 25 m, plus a far skirt
    n = 40
    x0, x1, y0, y1 = -20.0, 20.0, -22.0, 1.0
    vs = [[mb.v(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / n, 0.0) for j in range(n + 1)] for i in range(n + 1)]
    for i in range(n):
        for j in range(n):
            mb.f([vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]])
    ob = mb.obj("Macro Ground", gm, C)
    return ob


# ---------------------------------------------------------------- main
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = "Macro"
    CW = col("WALL"); CD = col("DEITIES"); CP = col("PLASTER"); CC = col("PLASTER_CHUNKS"); CX = col("FX"); CL = col("LIGHTS")
    stone = stone_mat("Khondalite")
    floral_m = stone
    stone_fig = stone_mat("Khondalite Figure", tint="#BCAC94")
    plaster = plaster_mat()
    build_wall(CW, stone)
    build_carving(CW, floral_m)
    build_deities(CD, stone_fig)
    left, up = build_static_plaster(CP, plaster)
    chunks = build_chunks(CC, plaster, CP)
    print("chunks", len(chunks), "remnants", sum(o["remnant"] for o in chunks))
    rule, nums = build_rule(CX, rule_mat())
    build_dust(CX, dust_mat())
    build_motes(CX, mote_mat())
    build_rain(CX, rain_mat())
    build_ground(CW)
    build_world(sc)
    build_lights(CL)
    # place the rule on the ledge top: zero end against the stone face, running out over the plaster face
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    rx = -4.78
    zmax = 0.0
    for k in range(26):
        y = -0.002 - k * 0.018
        for dx in (-0.008, 0.0, 0.008):
            hit, loc, *_ = sc.ray_cast(dg, Vector((rx + dx, y, 2.4)), Vector((0, 0, -1)))
            if hit and loc.z > zmax and loc.z < 1.75:
                zmax = loc.z
    rule.location = (rx, -0.001, zmax + 0.0008)
    rule.rotation_euler = (0, 0, math.radians(-90))     # object +X -> world -Y (out of the wall)
    rule["ledge_z"] = zmax
    print("rule on ledge at z", zmax)
    sc.frame_start, sc.frame_end = 1014, 1466
    sc.render.fps = 30
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
    print("SAVED", OUT)


main()
