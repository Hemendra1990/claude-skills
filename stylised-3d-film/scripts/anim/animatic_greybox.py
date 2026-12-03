# animatic.py - grey-box animatic for STORYBOARD.md (27 shots, 30 fps, cut to the voice). Workbench render, object colours.
# Each shot is built in its own region (x = 50 km * index) with its own ground/water so nothing leaks between shots;
# timeline markers switch cameras at the cuts. Run: Blender -b --factory-startup --python animatic.py -- [render]
import bpy, bmesh, math, os, sys, random
from mathutils import Vector
OUT = os.path.expanduser("~/gangasagar-short/out/animatic")
FPS = 30
R = random.Random(4)
SKIN = (0.55, 0.36, 0.25); SKIN2 = (0.48, 0.30, 0.20)
COL = {"meera": (0.95, 0.94, 0.9), "meera_b": (0.75, 0.1, 0.1), "raju": (1.0, 0.55, 0.12), "gopal": (0.35, 0.55, 0.8), "gopal_b": (0.3, 0.3, 0.32),
       "officer": (0.12, 0.18, 0.4), "engineer": (1.0, 0.45, 0.05), "sand": (0.85, 0.75, 0.55), "water": (0.2, 0.45, 0.62), "mud": (0.42, 0.32, 0.22),
       "wood": (0.55, 0.38, 0.22), "road": (0.18, 0.18, 0.2), "white": (0.93, 0.93, 0.93), "ferry_b": (0.2, 0.4, 0.75)}
CROWD = [(0.95, 0.5, 0.1), (0.85, 0.15, 0.2), (0.95, 0.85, 0.2), (0.85, 0.3, 0.6), (0.95, 0.95, 0.92), (0.2, 0.5, 0.85), (0.25, 0.6, 0.35), (0.55, 0.25, 0.65)]

bpy.ops.wm.read_homefile(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.render.engine = "BLENDER_WORKBENCH"
sh = sc.display.shading
sh.light = "FLAT"; sh.color_type = "OBJECT"; sh.show_shadows = True; sh.show_cavity = True; sh.shadow_intensity = 0.45
sc.display.light_direction = (0.45, -0.35, 0.82)
sc.render.film_transparent = False
sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
w = bpy.data.worlds.new("W"); sc.world = w; w.color = (0.62, 0.78, 0.95)
sh.background_type = "WORLD" if hasattr(sh, "background_type") else sh.background_type
sc.display.render_aa = "8"
SHOT = {"k": 0}


def ox():
    return SHOT["k"] * 50000.0


def link(o):
    if o.name not in sc.collection.objects:
        sc.collection.objects.link(o)
    return o


_MESH = {}


def _template(kind, verts):
    key_ = (kind, verts)
    if key_ not in _MESH:
        bm = bmesh.new()
        if kind == "box":
            bmesh.ops.create_cube(bm, size=2.0)
        elif kind == "plane":
            bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=1.0)
        elif kind == "cyl":
            bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=1.0, radius2=1.0, depth=2.0)
        elif kind == "cone":
            bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=1.0, radius2=0.0, depth=2.0)
        else:
            bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=1.0)
        me = bpy.data.meshes.new(f"T_{kind}_{verts}"); bm.to_mesh(me); bm.free()
        _MESH[key_] = me
    return _MESH[key_]


def prim(kind, loc, size=(1, 1, 1), color=(0.7, 0.7, 0.7), rot=(0, 0, 0), parent=None, name=None, vertices=12, **kw):
    """object sharing a unit template mesh (fast: no bpy.ops); size = full extents"""
    o = bpy.data.objects.new(name or kind, _template(kind, vertices if kind in ("cyl", "cone") else 0))
    sc.collection.objects.link(o)
    o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    o.rotation_euler = rot
    o.color = (*color, 1)
    if parent:
        o.parent = parent; o.location = loc
    else:
        o.location = (loc[0] + ox(), loc[1], loc[2])
    return o


def empty(loc, name="E", parent=None):
    e = bpy.data.objects.new(name, None); link(e)
    if parent:
        e.parent = parent; e.location = loc
    else:
        e.location = (loc[0] + ox(), loc[1], loc[2])
    return e


def key(o, f, loc=None, rot=None, scale=None, interp=None):
    if loc is not None:
        o.location = (loc[0] + (ox() if o.parent is None else 0), loc[1], loc[2]); o.keyframe_insert("location", frame=f)
    if rot is not None:
        o.rotation_euler = [math.radians(a) for a in rot]; o.keyframe_insert("rotation_euler", frame=f)
    if scale is not None:
        o.scale = scale; o.keyframe_insert("scale", frame=f)


def ground(color, size=(40000, 40000), z=0.0, y=0.0):
    return prim("plane", (0, y, z), (size[0], size[1], 1), color)


def person(name, loc, cloth, face=90.0, h=1.0, low=None, skin=SKIN, hat=None):
    """root empty at feet; face deg (0 = +X, 90 = +Y). parts: legs, body, head, nose, arms (pivots at shoulders)"""
    r = empty(loc, name)
    r.rotation_euler = (0, 0, math.radians(face - 90))
    r.scale = (h, h, h)
    lw = low or cloth
    p = {"root": r}
    for s, nm in ((1, "L"), (-1, "R")):
        hp = empty((s * 0.1, 0, 0.82), f"{name}_hip{nm}", r)
        prim("box", (0, 0, -0.41), (0.13, 0.14, 0.82), lw, parent=hp)
        p["leg" + nm] = hp
    prim("cone", (0, 0, 0.55), (0.46, 0.4, 0.75), lw, parent=r)                 # dhoti / saree skirt
    prim("cyl", (0, 0, 1.13), (0.4, 0.28, 0.62), cloth, parent=r)                # torso
    prim("sph", (0, 0, 1.58), (0.26, 0.26, 0.3), skin, parent=r)                 # head
    prim("box", (0, 0.13, 1.57), (0.05, 0.06, 0.06), skin, parent=r)            # nose (facing +Y local)
    for ex in (-0.06, 0.06):
        prim("sph", (ex, 0.115, 1.62), (0.045, 0.03, 0.045), (0.08, 0.06, 0.05), parent=r)   # eyes
    if hat:
        prim("sph", (0, 0, 1.7), (0.3, 0.3, 0.16), hat, parent=r)
    for s, nm in ((1, "L"), (-1, "R")):
        sp = empty((s * 0.23, 0, 1.4), f"{name}_sh{nm}", r)
        prim("box", (0, 0, -0.3), (0.1, 0.1, 0.6), cloth, parent=sp)
        prim("sph", (0, 0, -0.62), (0.09, 0.09, 0.09), skin, parent=sp)
        p["arm" + nm] = sp
    return p


def walk(p, f0, f1, a, b, step=0.62, bob=True, swing=28):
    """slide root a->b (local xy, z from a/b) with leg + arm swing"""
    n = max(1, f1 - f0)
    dist = math.dist(a[:2], b[:2]); cyc = max(1.0, dist / step)
    for f in range(f0, f1 + 1, 2):
        u = (f - f0) / n
        x, y, z = [a[i] + (b[i] - a[i]) * u for i in range(3)]
        ph = math.sin(u * cyc * math.pi * 2)
        key(p["root"], f, loc=(x, y, z + (0.03 * abs(ph) if bob else 0)))
        key(p["legL"], f, rot=(swing * ph, 0, 0)); key(p["legR"], f, rot=(-swing * ph, 0, 0))
        key(p["armL"], f, rot=(-swing * 0.7 * ph, 0, 0)); key(p["armR"], f, rot=(swing * 0.7 * ph, 0, 0))


def arm(p, side, f, fwd=0.0, out=0.0):
    """raise arm: fwd = degrees forward (positive lifts toward +Y), out = degrees sideways"""
    key(p["arm" + side], f, rot=(-fwd, (out if side == "L" else -out), 0))


def crowd(center, spread, n, face=90.0, seed=1, jitter=40.0, z=0.0, scale=1.0):
    rr = random.Random(seed); out = []
    for i in range(n):
        x = center[0] + rr.uniform(-spread[0], spread[0]); y = center[1] + rr.uniform(-spread[1], spread[1])
        c = rr.choice(CROWD)
        out.append(person(f"c{SHOT['k']}_{i}", (x, y, z), c, face + rr.uniform(-jitter, jitter), h=rr.uniform(0.92, 1.05) * scale,
                          low=rr.choice(CROWD), skin=rr.choice((SKIN, SKIN2))))
    return out


def ferry(loc, name="Ferry", yaw=0.0, crowd_n=14, seed=2):
    """two-deck Indian launch (white upper, blue hull), 24 m along local +Y"""
    r = empty(loc, name); r.rotation_euler = (0, 0, math.radians(yaw))
    prim("box", (0, 0, 0.5), (6, 24, 1.4), COL["ferry_b"], parent=r)
    prim("box", (0, 0, 1.25), (5.8, 23.6, 0.12), COL["wood"], parent=r)
    prim("box", (0, -2, 2.6), (5.4, 14, 0.12), COL["white"], parent=r)
    for x in (-2.6, 2.6):
        for y in range(-8, 6, 3):
            prim("cyl", (x, y, 1.9), (0.12, 0.12, 1.3), COL["white"], parent=r)
    prim("box", (0, -2, 4.0), (5.6, 14.5, 0.15), (0.9, 0.3, 0.2), parent=r)       # canopy roof
    prim("box", (0, -10.5, 3.3), (2.4, 2.4, 1.4), COL["white"], parent=r)         # wheelhouse
    for i in range(8):
        a = i * math.pi / 4
        prim("cyl", (3.05 * (1 if i % 2 else -1), -9 + i * 2.4, 0.9), (0.6, 0.6, 0.18), (1.0, 0.45, 0.1), rot=(0, math.pi / 2, 0), parent=r)   # life rings
    rr = random.Random(seed); ppl = []
    for i in range(crowd_n):
        up = i % 2 == 0
        ppl.append(person(f"{name}_p{i}", (rr.uniform(-2.2, 2.2), rr.uniform(-8, 6), 2.7 if up else 1.31), rr.choice(CROWD), rr.uniform(0, 360), h=0.95,
                          low=rr.choice(CROWD), skin=rr.choice((SKIN, SKIN2))))
        ppl[-1]["root"].parent = r
        ppl[-1]["root"].location = ppl[-1]["root"].location - Vector((ox(), 0, 0)) if False else ppl[-1]["root"].location
    for pp in ppl:
        loc0 = pp["root"].location.copy()
        pp["root"].location = (loc0[0] - ox(), loc0[1], loc0[2])
    return r, ppl


def boat(loc, name="Boat", yaw=0.0):
    """wooden country boat with a hooped canopy, 9 m"""
    r = empty(loc, name); r.rotation_euler = (0, 0, math.radians(yaw))
    prim("box", (0, 0, 0.35), (1.8, 9, 0.7), COL["wood"], parent=r)
    prim("cone", (0, 4.8, 0.45), (1.8, 1.8, 1.4), COL["wood"], rot=(-math.pi / 2, 0, 0), parent=r)
    prim("cyl", (0, -0.5, 1.0), (1.7, 3.0, 1.6), (0.35, 0.25, 0.15), rot=(math.pi / 2, 0, 0), parent=r)
    return r


def tent(loc, color):
    prim("cone", loc, (4, 4, 3.2), color, vertices=4)
    prim("cyl", (loc[0], loc[1], loc[2] + 2.1), (0.05, 0.05, 1.2), (0.3, 0.3, 0.3))
    prim("box", (loc[0] + 0.35, loc[1], loc[2] + 2.5), (0.7, 0.02, 0.45), (1.0, 0.5, 0.05))


def temple(loc):
    prim("box", (loc[0], loc[1], loc[2] + 2), (14, 14, 4), (0.95, 0.92, 0.85))
    prim("cone", (loc[0], loc[1], loc[2] + 11), (11, 11, 14), (0.95, 0.55, 0.15), vertices=8)
    prim("cyl", (loc[0], loc[1], loc[2] + 19), (0.1, 0.1, 3), (0.3, 0.3, 0.3))
    prim("box", (loc[0] + 0.9, loc[1], loc[2] + 20), (1.6, 0.03, 1.0), (0.9, 0.15, 0.1))


def island_line(y, z=0.0, temple_at=True):
    """far island: long sand strip + palms + temple silhouette"""
    prim("box", (0, y, z + 0.4), (9000, 400, 1.6), COL["sand"])
    rr = random.Random(int(y))
    for i in range(60):
        x = rr.uniform(-3000, 3000)
        prim("cyl", (x, y + rr.uniform(-80, 150), z + 6), (0.8, 0.8, 12), (0.45, 0.35, 0.25))
        prim("sph", (x, y + rr.uniform(-80, 150), z + 12.5), (7, 7, 3.5), (0.2, 0.55, 0.25))
    if temple_at:
        temple((150, y + 60, z + 1))


def rails(y0, y1, x=0.0, z=0.0):
    for s in (-0.75, 0.75):
        prim("box", (x + s, (y0 + y1) / 2, z + 0.18), (0.09, abs(y1 - y0), 0.15), (0.6, 0.6, 0.62))
    y = min(y0, y1)
    while y < max(y0, y1):
        prim("box", (x, y, z + 0.06), (2.4, 0.25, 0.12), (0.45, 0.4, 0.35)); y += 0.8


def train(loc, name="Train", cars=3, yaw=0.0, color=(0.25, 0.4, 0.7)):
    r = empty(loc, name); r.rotation_euler = (0, 0, math.radians(yaw))
    for i in range(cars):
        y = -i * 21.0
        c = (0.85, 0.2, 0.15) if i == 0 else color
        prim("box", (0, y, 2.1), (3.0, 20, 3.4), c, parent=r)
        prim("box", (0, y, 3.9), (2.8, 19.6, 0.25), (0.7, 0.7, 0.72), parent=r)
        for wy in range(-8, 9, 3):
            for s in (-1.51, 1.51):
                prim("box", (s, y + wy, 2.6), (0.02, 1.4, 0.9), (0.15, 0.2, 0.3), parent=r)
    prim("box", (0, 10.1, 2.4), (2.2, 0.05, 1.2), (0.15, 0.2, 0.3), parent=r)    # windscreen
    return r


def hovercraft(loc, name="Hover", yaw=0.0):
    r = empty(loc, name); r.rotation_euler = (0, 0, math.radians(yaw))
    prim("cyl", (0, 0, 0.6), (8, 16, 1.2), (0.15, 0.15, 0.17), parent=r)          # skirt
    prim("box", (0, 0, 1.6), (6.5, 13, 1.2), (1.0, 0.45, 0.1), parent=r)          # orange body
    prim("box", (0, 1.5, 2.8), (4.5, 6, 1.4), COL["white"], parent=r)            # cabin
    for s in (-1.6, 1.6):
        prim("cyl", (s, -5.5, 3.6), (2.6, 2.6, 0.6), (0.2, 0.2, 0.22), rot=(math.pi / 2, 0, 0), parent=r)   # fans
    return r


def cam(keys, lens=24.0, name="Cam"):
    """keys [(f, (x,y,z), (tx,ty,tz))] in shot-local coords; returns camera object"""
    c = bpy.data.objects.new(name, bpy.data.cameras.new(name)); link(c)
    c.data.lens = lens; c.data.sensor_fit = "VERTICAL"; c.data.sensor_height = 36.0; c.data.sensor_width = 20.25
    c.data.clip_start = 0.05; c.data.clip_end = 30000
    t = empty((0, 0, 0), name + "_T")
    tr = c.constraints.new("TRACK_TO"); tr.target = t; tr.track_axis = "TRACK_NEGATIVE_Z"; tr.up_axis = "UP_Y"
    for f, p, q in keys:
        key(c, f, loc=p); key(t, f, loc=q)
    return c


SHOTS = []


def shot(n, t0, t1):
    def deco(fn):
        SHOTS.append((n, int(round(t0 * FPS)), int(round(t1 * FPS)), fn)); return fn
    return deco


# --------------------------------------------------------------------------------------------- shots
@shot(1, 0.0, 2.4)
def s1(f0, f1):
    ground(COL["sand"], (400, 300), 0, -150)
    ground(COL["water"], (40000, 40000), -0.05)
    island_line(900)
    crowd((0, -12), (14, 6), 30, 90, seed=11)
    p = person("Raju", (0, 0, 0), COL["raju"], 90, h=0.72)
    arm(p, "L", f0, 0); arm(p, "L", f1, 0)
    return cam([(f0, (0.05, 0.95, 1.12), (0, 0, 1.13)), (f0 + 22, (0.85, 0.35, 1.2), (0, 0, 1.15)), (f1, (0.42, -0.85, 1.28), (0, 300, 4))], lens=32)


@shot(2, 2.4, 4.8)
def s2(f0, f1):
    ground(COL["sand"], (3000, 3000))
    ground(COL["water"], (40000, 40000), -0.05, -2000)
    temple((0, 200, 0))
    cols = CROWD
    for i in range(-6, 7):
        for j in range(0, 9):
            tent((i * 14 + (j % 2) * 7, 60 + j * 14, 0), cols[(i + j) % len(cols)])
    crowd((0, 20), (60, 25), 160, 90, seed=21, jitter=180)
    crowd((0, 120), (8, 70), 60, 90, seed=22)
    for i in range(12):
        x = 3.5 if i % 2 else -3.5
        prim("cyl", (x, -40 + i * 9, 4), (0.08, 0.08, 8), (0.4, 0.4, 0.4))
        prim("box", (x + 0.6 * (1 if x > 0 else -1), -40 + i * 9, 7.4), (1.2, 0.03, 0.8), (1.0, 0.5, 0.05))
    return cam([(f0, (0, -32, 9), (0, 40, 1)), (f1, (0, 22, 6), (0, 120, 2))], lens=24)


@shot(3, 5.0, 6.2)
def s3(f0, f1):
    ground(COL["sand"], (400, 200), 0, -100)
    ground(COL["water"], (40000, 40000), -0.05)
    island_line(4000)
    crowd((0, -8), (12, 5), 40, 90, seed=31)
    m = person("Meera", (-0.4, -1.0, 0), COL["meera"], 90, low=COL["meera_b"])
    r = person("Raju", (0.35, -1.0, 0), COL["raju"], 90, h=0.72)
    arm(m, "R", f0, 0); arm(m, "R", f1, 15, 20)                                  # Meera's hand on Raju's shoulder
    return cam([(f0, (0, -8, 1.7), (0, 10, 1.1)), (f1, (0, -4.2, 1.55), (0, 10, 1.1))], lens=28)


@shot(4, 6.2, 7.1)
def s4(f0, f1):
    ground(COL["sand"], (400, 200), 0, -100)
    ground(COL["water"], (40000, 40000), -0.05)
    prim("box", (0, -60, 0.03), (7, 120, 0.06), COL["road"])
    for y in range(-118, 0, 6):
        prim("box", (0, y, 0.07), (0.15, 3, 0.02), (0.95, 0.85, 0.2))
    car = empty((1.6, -40, 0), "Car")
    prim("box", (0, 0, 0.75), (1.8, 4.3, 0.9), (0.98, 0.82, 0.1), parent=car)
    prim("box", (0, -0.2, 1.4), (1.6, 2.2, 0.6), (0.1, 0.1, 0.1), parent=car)
    for x in (-0.9, 0.9):
        for y in (-1.4, 1.4):
            prim("cyl", (x, y, 0.35), (0.65, 0.65, 0.25), (0.1, 0.1, 0.1), rot=(0, math.pi / 2, 0), parent=car)
    key(car, f0, loc=(1.6, -40, 0), rot=(0, 0, 0)); key(car, f0 + 14, loc=(1.6, -12, 0), rot=(0, 0, 0))
    key(car, f0 + 20, loc=(1.6, -4.0, 0), rot=(-4, 0, 0)); key(car, f1, loc=(1.6, -3.2, 0), rot=(0, 0, 0))
    return cam([(f0, (5.0, -34, 0.9), (1.6, -40, 0.8)), (f0 + 14, (5.0, -8, 0.9), (1.6, -12, 0.8)), (f1, (4.5, 1.5, 1.1), (1.6, -3.5, 0.8))], lens=24)


@shot(5, 7.1, 8.0)
def s5(f0, f1):
    ground(COL["sand"], (400, 200), 0, -100)
    ground(COL["water"], (40000, 40000), -0.05, 0)
    island_line(4000)
    r = person("Raju", (0, -1.6, 0), COL["raju"], 90, h=0.72)
    walk(r, f0, f0 + 18, (0, -1.6, 0), (0, -0.25, 0), step=0.45)
    key(r["legL"], f1, rot=(0, 0, 0)); key(r["legR"], f1, rot=(0, 0, 0))
    return cam([(f0, (1.0, -1.4, 0.35), (0, -1.3, 0.25)), (f0 + 16, (1.1, 0.4, 0.4), (0, -0.25, 0.3)), (f1, (0.9, 1.1, 0.6), (0, -0.2, 1.0))], lens=28)


@shot(6, 8.0, 9.0)
def s6(f0, f1):
    ground(COL["sand"], (400, 300), 0, -150)
    ground(COL["water"], (40000, 40000), -0.05)
    rails(-150, 0)
    prim("box", (0, 0.3, 0.7), (2.8, 0.5, 1.2), (0.85, 0.1, 0.1))
    t = train((0, -40, 0), "Train", cars=3)
    key(t, f0, loc=(0, -40, 0)); key(t, f0 + 18, loc=(0, -13.5, 0)); key(t, f1, loc=(0, -11.2, 0))
    return cam([(f0, (5, -4, 0.6), (0, -30, 2.5)), (f1, (4.2, -2.5, 0.5), (0, -2, 2.4))], lens=22)


@shot(7, 9.0, 11.8)
def s7(f0, f1):
    ground(COL["sand"], (400, 200), 0, -100)
    ground(COL["water"], (40000, 40000), -0.05)
    island_line(4800)
    m = person("Meera", (-0.4, -1.0, 0), COL["meera"], 90, low=COL["meera_b"])
    r = person("Raju", (0.35, -1.0, 0), COL["raju"], 90, h=0.72)
    crowd((0, -9), (14, 5), 30, 90, seed=71)
    return cam([(f0, (0.1, -3.4, 1.5), (0, 40, 1.2)), (f1, (0.3, -14, 16), (0, 900, 0))], lens=26)


@shot(8, 11.8, 14.4)
def s8(f0, f1):
    ground(COL["water"], (40000, 40000), -0.05)
    for y in (-2600, 2600):
        prim("box", (0, y, 0.3), (40000, 500, 1.2), COL["sand"])
    rr = random.Random(8)
    for i in range(9):
        x = rr.uniform(-1500, 1500); y0 = rr.uniform(-2000, 2000); d = rr.choice((-1, 1))
        b = empty((x, y0, 0), f"spk{i}")
        prim("box", (0, 0, 1), (6, 24, 3), (0.95, 0.95, 0.95), parent=b)
        prim("box", (0, -40, 0.02), (14, 60, 0.02), (0.85, 0.92, 0.95), parent=b)
        b.rotation_euler = (0, 0, 0 if d > 0 else math.pi)
        key(b, f0, loc=(x, y0, 0)); key(b, f1, loc=(x, y0 + d * 80, 0))
    return cam([(f0, (-250, 0, 900), (-245, 0, 0)), (f1, (200, 0, 850), (205, 0, 0))], lens=22)


@shot(9, 14.5, 16.3)
def s9(f0, f1):
    ground(COL["water"], (40000, 40000), -0.05)
    prim("box", (0, -14, 0.75), (4, 28, 0.3), COL["wood"])                      # jetty deck z 0.9
    for y in range(-26, 0, 4):
        for x in (-1.8, 1.8):
            prim("cyl", (x, y, 0.0), (0.3, 0.3, 2.2), COL["wood"])
    island_line(3500)
    fr, ppl = ferry((0, 12.5, 0), "Ferry", 0, crowd_n=18)
    g = person("Gopal", (0.6, 1.6, 1.31), COL["gopal"], -90, low=COL["gopal_b"])
    g["root"].parent = fr; g["root"].location = (0.6, -10.9, 1.31)
    arm(g, "R", f0, 20); arm(g, "R", f0 + 18, 75); arm(g, "R", f1, 40)
    m = person("Meera", (0, -3.0, 0.9), COL["meera"], 90, low=COL["meera_b"])
    walk(m, f0, f0 + 20, (0, -3.0, 0.9), (0, 0.4, 0.95), step=0.5)
    key(m["root"], f0 + 28, loc=(0, 1.6, 1.45)); key(m["root"], f1, loc=(0, 2.4, 1.31))
    arm(m, "L", f0 + 14, 70); arm(m, "L", f0 + 30, 30)
    r = person("Raju", (0.6, -4.5, 0.9), COL["raju"], 90, h=0.72)
    walk(r, f0 + 6, f0 + 30, (0.6, -4.5, 0.9), (0.6, 0.2, 0.95), step=0.4)
    key(r["root"], f0 + 38, loc=(0.6, 1.4, 1.7)); key(r["root"], f1, loc=(0.6, 2.2, 1.31))
    crowd((0, -16), (1.3, 8), 18, 90, seed=91, z=0.9)
    return cam([(f0, (2.6, -5.5, 2.4), (0, -1.5, 1.6)), (f1, (2.4, -0.5, 2.6), (0, 2.6, 2.0))], lens=26)


@shot(10, 16.3, 17.6)
def s10(f0, f1):
    ground(COL["water"], (40000, 40000), -0.05)
    island_line(3000)
    fr, ppl = ferry((0, 0, 0), "Ferry", 0, crowd_n=20, seed=10)
    for k, p in enumerate(ppl[:8]):
        arm(p, "R", f0 + k, 160 if k % 2 else 120)
        arm(p, "R", f0 + 8 + k, 140 if k % 2 else 170); arm(p, "R", f1, 160)
    wk = prim("box", (0, -26, 0.02), (16, 30, 0.02), (0.92, 0.95, 0.96))
    for o in (fr, wk):
        key(o, f0, loc=(0, (0 if o is fr else -26), 0.02 if o is wk else 0)); key(o, f1, loc=(0, 8 + (0 if o is fr else -26), 0.02 if o is wk else 0))
    return cam([(f0, (6.5, -10, 0.35), (0, 0, 2.2)), (f1, (6.5, -1.5, 0.45), (0, 8, 2.4))], lens=20)


@shot(11, 17.6, 19.2)
def s11(f0, f1):
    wat = ground(COL["water"], (40000, 40000), 0)
    ground(COL["mud"], (40000, 40000), -2.4)
    for x in range(-12, 13, 4):
        for y in (0, 6):
            prim("cyl", (x, y, 1.0), (0.5, 0.5, 6), COL["wood"])
    prim("box", (0, 3, 3.8), (28, 9, 0.3), COL["wood"])
    key(wat, f0, loc=(0, 0, 0)); key(wat, f1, loc=(0, 0, -1.8))
    w.color = (0.55, 0.72, 0.92); w.keyframe_insert("color", frame=f0)
    w.color = (0.95, 0.75, 0.5); w.keyframe_insert("color", frame=f0 + 25)
    w.color = (0.55, 0.72, 0.92); w.keyframe_insert("color", frame=f1)
    w.color = (0.55, 0.72, 0.92); w.keyframe_insert("color", frame=f1 + 1)
    return cam([(f0, (24, -30, 9), (0, 3, 0.5)), (f1, (24, -30, 9), (0, 3, 0.5))], lens=26)


@shot(12, 19.2, 20.8)
def s12(f0, f1):
    wat = ground(COL["water"], (40000, 40000), 0)
    rr = random.Random(12)
    for i in range(26):
        x, y = rr.uniform(-300, 300), rr.uniform(-200, 300)
        prim("sph", (x, y, -0.9), (rr.uniform(40, 110), rr.uniform(20, 60), 3.0), COL["mud"])
    for i in range(4):
        b, _ = ferry((rr.uniform(-150, 150), rr.uniform(-80, 200), 0), f"F12_{i}", rr.uniform(0, 360), crowd_n=4, seed=i)
    key(wat, f0, loc=(0, 0, 0.3)); key(wat, f1, loc=(0, 0, -0.45))
    return cam([(f0, (0, -230, 120), (0, 60, 0)), (f1, (0, -170, 80), (0, 60, 0))], lens=22)


@shot(13, 20.8, 23.6)
def s13(f0, f1):
    wat = ground(COL["water"], (40000, 40000), 0)
    rr = random.Random(13)
    for i in range(30):
        prim("sph", (rr.uniform(-25, 25), rr.uniform(-10, 140), -0.25 + rr.uniform(-0.2, 0.15)), (rr.uniform(4, 14), rr.uniform(4, 14), 0.8), COL["mud"])
    fr, _ = ferry((0, 0, 0), "Ferry", 0, crowd_n=16, seed=13)
    key(fr, f0, loc=(0, 0, 0)); key(fr, f1, loc=(0, 60, -0.2))
    return cam([(f0, (5.5, -8, 0.08), (0, 4, 0.6)), (f1, (5.5, 52, 0.08), (0, 64, 0.6))], lens=20)


@shot(14, 23.6, 25.1)
def s14(f0, f1):
    wat = ground(COL["water"], (40000, 40000), 0)
    ground(COL["mud"], (40000, 40000), -0.35)
    fr, ppl = ferry((0, 0, 0), "Ferry", 0, crowd_n=16, seed=14)
    g = person("Gopal", (0, 0, 0), COL["gopal"], 90, low=COL["gopal_b"]); g["root"].parent = fr; g["root"].location = (0, -9, 2.66)
    key(fr, f0, loc=(0, -6, 0), rot=(0, 0, 0)); key(fr, f0 + 10, loc=(0, 0, 0), rot=(0, 0, 0)); key(fr, f0 + 14, loc=(0, 0.6, -0.1), rot=(-3, 0, 0))
    key(fr, f0 + 22, loc=(0, 0.6, -0.15), rot=(1, 0, 0)); key(fr, f1, loc=(0, 0.6, -0.15), rot=(0, 0, 0))
    for p in ppl:
        key(p["root"], f0 + 10, rot=(0, 0, p["root"].rotation_euler[2] * 57.3)); key(p["root"], f0 + 15, rot=(14, 0, p["root"].rotation_euler[2] * 57.3))
        key(p["root"], f0 + 24, rot=(0, 0, p["root"].rotation_euler[2] * 57.3))
    arm(g, "L", f0 + 22, 0, 0); arm(g, "R", f0 + 22, 0, 0); arm(g, "L", f0 + 30, 150, 30); arm(g, "R", f0 + 30, 150, 30)
    c = cam([(f0, (9, 2, 4.5), (0, 0, 2.5)), (f0 + 20, (9, 2.6, 4.4), (0, 0.6, 2.5))], lens=24, name="Cam14a")
    c2 = cam([(f0 + 21, (1.2, -6.4, 4.4), (0, -8.4, 4.3)), (f1, (1.1, -6.6, 4.4), (0, -8.4, 4.3))], lens=32, name="Cam14b")
    return [(f0, c), (f0 + 21, c2)]


@shot(15, 25.3, 26.5)
def s15(f0, f1):
    ground(COL["mud"], (40000, 40000), 0)
    rr = random.Random(15)
    for x, y in ((-60, 40), (20, 90), (90, 20), (-10, -10)):
        for i in range(6):
            prim("sph", (x + rr.uniform(-60, 60), y + rr.uniform(-50, 50), -0.2), (rr.uniform(20, 50), rr.uniform(10, 30), 0.6), COL["water"])
        ferry((x, y, -0.4), f"F15_{x}", rr.uniform(0, 360), crowd_n=6, seed=x)
    return cam([(f0, (-120, -150, 40), (0, 40, 0)), (f1, (-80, -160, 40), (30, 40, 0))], lens=24)


@shot(16, 26.5, 28.4)
def s16(f0, f1):
    ground(COL["mud"], (40000, 40000), 0)
    prim("box", (0, 0, 0.05), (5.8, 14, 0.12), COL["wood"])
    prim("box", (0, 0, 3.0), (5.6, 14, 0.15), (0.9, 0.3, 0.2))
    prim("box", (-2.4, 0, 0.35), (0.7, 12, 0.5), COL["wood"])                  # bench
    m = person("Meera", (-2.3, 1.0, 0.0), COL["meera"], 0, low=COL["meera_b"])
    for s in ("legL", "legR"):
        key(m[s], f0, rot=(-80, 0, 0))
    key(m["root"], f0, loc=(-2.3, 1.0, -0.2))
    r = person("Raju", (-2.0, -0.2, 0.62), COL["raju"], 0, h=0.72)
    key(r["root"], f0, loc=(-2.0, -0.4, 0.75), rot=(0, -85, -90)); key(r["root"], f1, loc=(-2.0, -0.4, 0.75), rot=(0, -85, -90))
    for k, f in enumerate(range(f0, f1 + 1, 6)):
        arm(m, "R", f, 100, 10 if k % 2 else 40)
    crowd((1.2, 0), (1.0, 5), 8, 180, seed=16)
    w.color = (0.55, 0.72, 0.92); w.keyframe_insert("color", frame=f0)
    w.color = (0.98, 0.72, 0.45); w.keyframe_insert("color", frame=f1)
    w.color = (0.55, 0.72, 0.92); w.keyframe_insert("color", frame=f1 + 1)
    return cam([(f0, (3.2, 4.5, 1.6), (-2.2, 0.4, 0.9)), (f1, (3.0, 4.2, 1.6), (-2.2, 0.4, 0.9))], lens=26)


@shot(17, 28.4, 30.7)
def s17(f0, f1):
    ground(COL["mud"], (40000, 40000), 0)
    prim("sph", (0, 0, -0.5), (60, 40, 2.4), (0.62, 0.52, 0.36))
    fr, ppl = ferry((0, 0, 0.3), "Ferry", 20, crowd_n=18, seed=17)
    fr.rotation_euler = (math.radians(8), 0, math.radians(20))
    return cam([(f0, (10, -22, 1.2), (0, 0, 2.2)), (f1, (7, -13, 1.8), (0, 0, 2.6))], lens=22)


@shot(18, 30.7, 32.8)
def s18(f0, f1):
    ground(COL["mud"], (40000, 40000), 0)
    rr = random.Random(18)
    for i in range(10):
        prim("sph", (rr.uniform(-200, 200), rr.uniform(-50, 300), -0.15), (rr.uniform(30, 80), rr.uniform(15, 40), 0.4), COL["water"])
    h = hovercraft((180, 200, 0), "Hover", -150)
    sp = [prim("cone", (0, 0, 0), (4, 4, 6), (0.95, 0.95, 0.95), rot=(math.pi / 2, 0, 0), parent=h) for _ in range(1)]
    sp[0].location = (0, -10, 1.5)
    key(h, f0, loc=(180, 200, 0)); key(h, f1 - 10, loc=(10, 10, 0)); key(h, f1, loc=(-6, -8, 0))
    return cam([(f0, (-8, -22, 2.2), (180, 200, 2)), (f1 - 12, (-8, -22, 2.2), (14, 14, 2)), (f1, (-8, -22, 2.2), (-14, -10, 2))], lens=24)


@shot(19, 32.8, 34.3)
def s19(f0, f1):
    ground(COL["mud"], (40000, 40000), 0)
    fr, _ = ferry((0, 0, 0.3), "Ferry", 0, crowd_n=10, seed=19)
    h = hovercraft((7.5, 2, 0), "Hover", 0)
    o = person("Officer", (6.0, 2.0, 2.2), COL["officer"], 180, hat=COL["white"])
    arm(o, "L", f0, 100, 10); arm(o, "R", f0, 100, -10); arm(o, "L", f0 + 25, 40); arm(o, "R", f0 + 25, 40)
    r = person("Raju", (2.6, 2.2, 1.6), COL["raju"], 0, h=0.72)
    key(r["root"], f0, loc=(2.6, 2.2, 1.6)); key(r["root"], f0 + 10, loc=(4.2, 2.2, 2.6)); key(r["root"], f0 + 25, loc=(5.0, 2.4, 2.2))
    arm(r, "L", f0 + 26, 0); arm(r, "L", f1, 170); arm(r, "R", f1, 170)
    m = person("Meera", (2.4, 0.8, 1.6), COL["meera"], 0, low=COL["meera_b"])
    key(m["root"], f0 + 18, loc=(2.4, 0.8, 1.6)); key(m["root"], f1, loc=(4.6, 0.8, 2.2))
    return cam([(f0, (6, 18, 6), (4.0, 2.2, 2.4)), (f1, (7, 17, 5.5), (5.0, 2.3, 2.4))], lens=35)


@shot(20, 34.3, 36.9)
def s20(f0, f1):
    ground(COL["sand"], (400, 300), 0, -150)
    ground(COL["water"], (40000, 40000), -0.05)
    island_line(4800)
    prim("box", (0, -6, 0.7), (1.6, 0.6, 1.4), (0.6, 0.58, 0.55))
    prim("torus" if False else "cyl", (0, -6.32, 1.25), (1.2, 0.08, 0.5), (1.0, 0.55, 0.05))
    cr = empty((10, 4, 0), "Crane")
    prim("box", (0, 0, 14), (1.4, 1.4, 28), (1.0, 0.75, 0.1), parent=cr)
    jib = empty((0, 0, 27.5), "Jib", cr)
    prim("box", (0, 8, 0), (1.0, 22, 1.0), (1.0, 0.75, 0.1), parent=jib)
    key(jib, f0, rot=(0, 0, -30)); key(jib, f1, rot=(0, 0, 25))
    crowd((2, -3), (6, 3), 10, 90, seed=20)
    for i in range(6):
        person(f"wk{i}", (-6 + i * 2.4, -1 + (i % 2), 0), (1.0, 0.45, 0.05), 90 + i * 20, hat=(1.0, 0.85, 0.1))
    return cam([(f0, (-4, -12, 1.6), (0, -6, 1.0)), (f1, (3, -4, 1.8), (0, 60, 2))], lens=26)


@shot(21, 36.9, 39.4)
def s21(f0, f1):
    ground(COL["water"], (40000, 40000), -0.05)
    prim("box", (0, -40, 0.3), (40000, 80, 1.2), COL["sand"])
    island_line(4800)
    n = 22
    for i in range(n):
        y = 40 + i * 210
        pi_ = empty((0, y, -20), f"pier{i}")
        prim("cyl", (0, 0, 9), (3, 3, 18), (0.78, 0.78, 0.76), parent=pi_)
        prim("box", (0, 0, 18.5), (12, 3, 1.2), (0.78, 0.78, 0.76), parent=pi_)
        a = f0 + int(i * (f1 - f0 - 15) / n)
        key(pi_, f0, loc=(0, y, -20)); key(pi_, a, loc=(0, y, -20)); key(pi_, a + 12, loc=(0, y, 0))
    return cam([(f0, (30, -20, 30), (0, 400, 8)), (f1, (30, 400, 40), (0, 1500, 8))], lens=22)


@shot(22, 39.5, 42.4)
def s22(f0, f1):
    ground(COL["sand"], (400, 300), 0, -150)
    ground(COL["water"], (40000, 40000), -0.05)
    island_line(4800)
    tp = empty((0, 0, 0), "Tripod")
    for a in (0, 120, 240):
        prim("cyl", (0.25 * math.cos(math.radians(a)), 0.25 * math.sin(math.radians(a)), 0.7), (0.05, 0.05, 1.45), (1.0, 0.8, 0.1),
             rot=(0.18 * math.sin(math.radians(a)), -0.18 * math.cos(math.radians(a)), 0), parent=tp)
    prim("box", (0, 0, 1.5), (0.18, 0.4, 0.2), (0.95, 0.95, 0.9), parent=tp)
    e = person("Engineer", (0, -0.75, 0), COL["engineer"], 90, low=(0.15, 0.2, 0.35), hat=(1.0, 0.85, 0.1))
    arm(e, "R", f0, 80); arm(e, "L", f0, 80)
    for i, x in enumerate((-30, -60, 40)):
        for k in range(4):
            prim("cyl", (x, 30 + i * 40, 0.25 + k * 0.5), (0.08, 0.08, 0.5), (0.9, 0.1, 0.1) if k % 2 else (0.95, 0.95, 0.95))
    c = cam([(f0, (0.7, -2.3, 1.75), (0, 0, 1.5)), (f1 - 12, (0.05, -0.45, 1.55), (0, 10, 1.5)), (f1, (0, -0.3, 1.52), (0, 100, 1.4))], lens=28)
    return c


@shot(23, 42.4, 44.6)
def s23(f0, f1):
    ground(COL["water"], (40000, 40000), -0.05)
    island_line(4800)
    prim("box", (0, -40, 0.3), (40000, 80, 1.2), COL["sand"])
    n = 20
    for i in range(n):
        y = 100 + i * 235
        seg = prim("box", (0, y, 18), (8, 235, 2), (0.45, 0.75, 1.0))
        pier = prim("cyl", (0, y, 9), (2.5, 2.5, 18), (0.45, 0.75, 1.0))
        a = f0 + int(i * (f1 - f0 - 12) / n)
        for o in (seg, pier):
            sz = o.scale.copy()
            key(o, f0, scale=(0, 0, 0)); key(o, a, scale=(0, 0, 0)); key(o, a + 6, scale=sz)
    c = cam([(f0, (60, -120, 3), (0, 2000, 10)), (f1, (60, -120, 3), (0, 2000, 10))], lens=60)
    # eyepiece ring added in the edit (assemble.sh)
    return c


def annulus(c):
    bm = bmesh.new(); seg = 48
    inner = [bm.verts.new((0.03 * math.cos(2 * math.pi * i / seg), 0.03 * math.sin(2 * math.pi * i / seg), 0)) for i in range(seg)]
    outer = [bm.verts.new((0.5 * math.cos(2 * math.pi * i / seg), 0.5 * math.sin(2 * math.pi * i / seg), 0)) for i in range(seg)]
    for i in range(seg):
        bm.faces.new((inner[i], inner[(i + 1) % seg], outer[(i + 1) % seg], outer[i]))
    me = bpy.data.meshes.new("Ring"); bm.to_mesh(me)
    o = bpy.data.objects.new("Ring", me); link(o); o.color = (0.02, 0.02, 0.02, 1)
    o.parent = c; o.location = (0, 0, -0.1)
    return o


@shot(24, 44.6, 47.6)
def s24(f0, f1):
    ground(COL["water"], (40000, 40000), -0.05)
    island_line(3000)
    prim("box", (0, 0, 18.5), (8, 8000, 2), (0.82, 0.82, 0.8))
    for y in range(-2000, 3000, 200):
        prim("cyl", (0, y, 9), (3, 3, 18), (0.8, 0.8, 0.78))
    rails(-2000, 3000, 0, 19.5)
    t = train((0, -200, 19.5), "Train", cars=5)
    key(t, f0, loc=(0, -200, 19.5)); key(t, f1, loc=(0, 60, 19.5))
    fr, _ = ferry((-60, 100, 0), "Ferry", 90, crowd_n=6, seed=24)
    w.color = (0.55, 0.72, 0.92); w.keyframe_insert("color", frame=f0 - 1)
    w.color = (0.98, 0.78, 0.55); w.keyframe_insert("color", frame=f0)
    w.color = (0.98, 0.78, 0.55); w.keyframe_insert("color", frame=f1)
    w.color = (0.55, 0.72, 0.92); w.keyframe_insert("color", frame=f1 + 1)
    return cam([(f0, (-30, -230, 30), (0, -160, 20)), (f1, (-30, 30, 30), (0, 100, 20))], lens=24)


@shot(25, 47.6, 49.6)
def s25(f0, f1):
    ground(COL["water"], (40000, 40000), -0.05)
    isl = empty((0, 2000, 0), "Isl")
    prim("box", (0, 0, 0.4), (9000, 400, 1.6), COL["sand"], parent=isl)
    isl.location = (ox(), 520, 0)
    temple_root = empty((150, 60, 1), "T", isl)
    t = train((0, 0, 19.5), "Train", cars=2)
    r = person("Raju", (0, 0, 0), COL["raju"], 0, h=0.72)
    r["root"].parent = t; r["root"].location = (1.2, -3, 0.9)
    key(t, f0, loc=(0, 0, 19.5)); key(t, f1, loc=(0, 300, 19.5))
    return cam([(f0, (6, -3.2, 21.2), (1.2, -3, 21.0)), (f0 + 40, (6, 200 - 3.2, 21.2), (1.2, 200 - 3, 21.0)), (f1, (6, 300 - 3.2, 21.2), (0, 520, 3))], lens=32)


@shot(26, 49.7, 51.9)
def s26(f0, f1):
    ground(COL["sand"], (400, 300), 0, -150)
    ground(COL["water"], (40000, 40000), -0.05)
    island_line(4800)
    for k in range(4):
        prim("cyl", (0, -2, 0.25 + k * 0.5), (0.08, 0.08, 0.5), (0.9, 0.1, 0.1) if k % 2 else (0.95, 0.95, 0.95))
    ghost = prim("box", (0, 2400, 18), (8, 4800, 2), (0.45, 0.75, 1.0))
    key(ghost, f0, scale=ghost.scale.copy()); key(ghost, f0 + 30, scale=(0, 0, 0))
    b = boat((-14, 14, 0), "Boat", 90)
    key(b, f0, loc=(-14, 14, 0)); key(b, f1, loc=(-6, 14, 0))
    return cam([(f0, (0.6, -4.5, 1.4), (0, 30, 2)), (f1, (1.0, -9, 2.0), (0, 30, 2))], lens=28)


@shot(27, 51.9, 56.1)
def s27(f0, f1):
    ground(COL["water"], (40000, 40000), -0.05)
    island_line(900)
    b = boat((0, 0, 0), "Boat", 0)
    g = person("Gopal", (0, 0, 0), COL["gopal"], -90, low=COL["gopal_b"])
    g["root"].parent = b; g["root"].location = (0, -3.2, 0.7)
    arm(g, "R", f0, 0); arm(g, "R", f0 + 25, 70, 10); arm(g, "R", f1, 70, 10)
    for k, f in enumerate(range(f0, f1 + 1, 30)):
        key(b, f, rot=(2.0 * (1 if k % 2 else -1), 0, 0))
    e = f1 - 80
    return cam([(f0, (0, -9, 2.4), (0, -3.2, 2.0)), (e, (0, -5.6, 2.3), (0, -3.2, 2.05)), (f1, (25, -60, 60), (0, 900, 5))], lens=32)


# --------------------------------------------------------------------------------------------- build
for i, (n, f0, f1, fn) in enumerate(SHOTS):
    SHOT["k"] = i
    res = fn(f0, f1)
    cams = res if isinstance(res, list) else [(f0, res)]
    for fm, c in cams:
        m = sc.timeline_markers.new(f"S{n}", frame=fm); m.camera = c
sc.frame_start, sc.frame_end = 0, SHOTS[-1][2]
sc.camera = sc.timeline_markers[0].camera if False else [m for m in sc.timeline_markers if m.frame == 0][0].camera
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.expanduser("~/gangasagar-short/anim/animatic.blend"))
print("ANIMATIC built", len(SHOTS), "shots", len(bpy.data.objects), "objects", sc.frame_end, "frames")
if "render" in sys.argv:
    sc.render.image_settings.file_format = "JPEG"
    sc.render.filepath = OUT + "/"
    sc.frame_step = 2
    bpy.ops.render.render(animation=True)
    print("ANIMATIC rendered")
