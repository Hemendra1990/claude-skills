# key_stills.py - look-dev stills of key storyboard shots: cast + props + environment (9:16, EEVEE).
#   Blender -b --factory-startup --python tests/key_stills.py -- [S02,S09,...]
import bpy, sys, math, os, random
sys.path.insert(0, "/Users/hemendra/gangasagar-short/world"); sys.path.insert(0, "/Users/hemendra/gangasagar-short/cast/kit")
import wkit as W, env as E, poses, sheetlib
from mathutils import Vector

PROPS = "/Users/hemendra/gangasagar-short/world/props/%s.blend"
OUT = "/Users/hemendra/gangasagar-short/world/out/key"; os.makedirs(OUT, exist_ok=True)
RES = (540, 960)
_C = {}


def coll(blend, name):
    """Append a prop collection once (not linked to the scene); its instance offset = the prop root's position."""
    if name in _C:
        return _C[name]
    with bpy.data.libraries.load(PROPS % blend, link=False) as (s, d):
        d.collections = [name]
    c = d.collections[0]
    roots = [o for o in c.all_objects if o.parent is None]
    if roots:
        c.instance_offset = roots[0].location.copy()          # roots carry the side-by-side layout offset; matrix_world is stale on append
        c["root_props"] = {k: roots[0][k] for k in roots[0].keys() if isinstance(roots[0][k], (int, float))}
    _C[name] = c
    return c


def inst(blend, name, loc, yaw=0.0, tilt=(0.0, 0.0), scale=1.0):
    c = coll(blend, name)
    e = bpy.data.objects.new(name + "_i", None); e.instance_type = "COLLECTION"; e.instance_collection = c
    bpy.context.scene.collection.objects.link(e)
    e.location = loc; e.rotation_euler = (math.radians(tilt[0]), math.radians(tilt[1]), math.radians(yaw)); e.scale = (scale,) * 3
    return e


def rootprop(blend, name, key, default=0.0):
    c = coll(blend, name)
    with bpy.data.libraries.load(PROPS % blend) as (s, d):
        pass
    for o in c.all_objects:
        if o.parent is None and key in o.keys():
            v = o[key]
            return list(v) if hasattr(v, "__len__") else v
    return default


def ground_z(x, y, top=200.0):
    ok, loc, *_ = bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(), Vector((x, y, top)), Vector((0, 0, -1)))
    return loc.z if ok else 0.0


def place_char(rig, loc, yaw, z=None):
    rig.location = (0, 0, 0); rig.rotation_euler = (0, 0, 0)
    poses.ground(rig)
    dz = rig.location.z
    rig.location = (loc[0], loc[1], (z if z is not None else loc[2]) + dz)
    rig.rotation_euler = (0, 0, math.radians(yaw))


def camera(loc, target, lens=28.0):
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    cam.data.lens = lens; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24.0; cam.data.clip_start = 0.1; cam.data.clip_end = 30000
    cam.location = loc; cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return cam


def fresh(elev=40, rot=200, **sky):
    W.clear()
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)
    _C.clear()
    E.sky(elev=elev, rot=rot, **sky)


def render(tag):
    E.render_setup(res=RES, samples=32)
    bpy.context.scene.render.filepath = os.path.join(OUT, tag + ".png")
    bpy.ops.render.render(write_still=True)
    print("STILL", tag)


# ---------------------------------------------------------------- shots
def S02():   # Mela from the air: endless tents, flags, the temple, beach, river
    fresh(elev=42, rot=150)
    E.water(size=(20000, 20000), z=0.0)
    E.bank("Beach", length=3000, depth=1400, loc=(0, 0, 0), face=-1, beach=60, height=2.5)   # land toward +Y
    for i in range(-4, 5):
        for j in range(0, 6):
            inst("mela", "P_MelaBlock_s%d" % (1 + (i + j) % 2), (i * 120.0, 140 + j * 120.0, 2.3))
    inst("mela", "P_Temple", (30, 95, 2.0), yaw=180)
    E.clouds(base_dir=0.0, center=(0, 400))
    camera((-60, -170, 95), (20, 260, 0), lens=24)
    render("S02_mela_aerial")


def S04():   # 'drive': taxi brakes where the coast road runs down into the river
    fresh(elev=36, rot=230)
    E.water(size=(20000, 20000), z=0.0)
    E.bank("Shore", length=800, depth=300, loc=(0, 0, 0), face=+1, beach=14, height=2.0)
    def rz(y):                                    # road: level on the bank, ramps down into the water at the end
        return 2.6 if y < -30 else 2.6 - (y + 30) * (3.1 / 32.0)
    ys = [-200 + k * 1.0 for k in range(203)]
    verts = []
    for y in ys:
        verts += [(-3.5, y, rz(y)), (3.5, y, rz(y))]
    faces = [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(ys) - 1)]
    road = W.from_pydata("Road", verts, faces, W.mat("asphalt", "#55524e", 0.8, vary=0.12, vary_scale=0.3))
    so = road.modifiers.new("t", "SOLIDIFY"); so.thickness = 1.5; so.offset = -1
    ty = -14.0; slope = math.degrees(math.atan(3.1 / 32.0))
    inst("vehicles", "P_Taxi", (1.6, ty, rz(ty)), yaw=0, tilt=(-slope - 3.0, 0))
    E.far_island(y=4200)
    E.clouds(base_dir=0.0)
    camera((5.6, -20.5, rz(-20.5) + 0.7), (1.2, -10.0, 1.2), lens=22)
    render("S04_taxi")


def S09():   # boarding: Gopal pulls Meera from the jetty head onto the packed launch
    fresh(elev=38, rot=250)
    wz = 1.6
    E.water(size=(20000, 20000), z=wz)
    inst("boats", "P_Jetty", (0, 0, 0))
    inst("boats", "P_Launch", (0, 24.35, wz), yaw=90)
    rigs = E.link_cast(["Meera", "Raju", "Gopal", "CrowdW1", "CrowdM1", "Sadhu1", "CrowdW2", "CrowdW4"])
    poses.relaxed(rigs["Meera"]); sheetlib.o_offer(rigs["Gopal"])
    poses.arm(rigs["Meera"], "R", (0.15, -0.9, -0.2), (0.1, -1.0, -0.15), palm=(0, 0, -1))
    place_char(rigs["Meera"], (0.2, 20.3, 0), 180, z=3.5)
    place_char(rigs["Gopal"], (0.5, 21.9, 0), 0, z=wz + 0.85)
    for nm, (x, y, yaw, z) in {"Raju": (-0.8, 19.6, 170, 3.5), "CrowdW1": (-2.0, 23.0, 20, wz + 0.85), "CrowdM1": (2.6, 24.5, 150, wz + 0.85),
                               "Sadhu1": (-1.0, 23.5, 200, wz + 3.2), "CrowdW4": (1.5, 25.5, -30, wz + 3.2), "CrowdW2": (1.6, 17.5, 160, 3.5)}.items():
        poses.relaxed(rigs[nm]); place_char(rigs[nm], (x, y, 0), yaw, z=z)
    E.far_island(y=4200)
    E.clouds(base_dir=0.0)
    camera((-3.4, 16.6, 4.9), (0.2, 21.6, 3.4), lens=22)
    render("S09_boarding")


def S15():   # low tide: ferries stranded on shining mud flats
    fresh(elev=58, rot=200)
    E.water(size=(20000, 20000), z=-0.9)
    E.sandbars(size=(900, 900), loc=(0, 200, 0), top=0.5, floor=-1.8, scale=0.006, seed=4)
    for k, (x, y, yaw, v, tilt) in enumerate([(-30, 120, 20, "", (0, 4)), (25, 170, -35, "_v1", (2, -6)), (80, 120, 70, "_v2", (0, 3)), (-90, 230, 5, "", (-2, 5))]):
        z = ground_z(x, y) + 1.0
        inst("boats", "P_Launch" + v, (x, y, z), yaw=yaw, tilt=tilt)
    E.far_island(y=3600)
    E.clouds(base_dir=0.0)
    camera((-60, -40, 22), (10, 150, 0), lens=28)
    render("S15_stranded")


def S18():   # Coast Guard hovercraft races in across the mud
    fresh(elev=45, rot=210)
    E.water(size=(20000, 20000), z=-0.9)
    E.sandbars(size=(900, 900), loc=(0, 150, 0), top=0.5, floor=-1.8, scale=0.006, seed=4)
    inst("vehicles", "P_Hover", (5, 40, ground_z(5, 40) + 0.1), yaw=-160)
    inst("boats", "P_Launch_v1", (-40, 110, ground_z(-40, 110) + 1.0), yaw=30, tilt=(1, -5))
    E.far_island(y=3600); E.clouds(base_dir=0.0)
    camera((24, 14, 3.0), (2, 45, 3.0), lens=24)
    render("S18_hovercraft")


def S21():   # bridge piers rise across the river to the horizon
    fresh(elev=30, rot=250)
    E.water(size=(30000, 30000), z=0.0)
    for k in range(0, 70):
        y = k * 45.0
        st = "P_Pier_s2" if k < 6 else ("P_Pier_s2_lod" if k < 30 else ("P_Pier_s1" if k < 40 else "P_Pier_s0"))
        inst("bridge", st, (0, y, 0))
    for k in range(0, 5):
        inst("bridge", "P_Span_road", (0, k * 45.0 + 22.5, 0))
    inst("bridge", "P_Crane", (14, 250, 0.6), yaw=-60)
    E.far_island(y=3300); E.clouds(base_dir=0.0)
    camera((-45, -60, 38), (0, 400, 8), lens=24)
    render("S21_piers")


def S24():   # dream: a train glides across the finished rail bridge at sunrise
    fresh(elev=7, rot=95, sun_energy=3.2, sun_col=(1.0, 0.78, 0.55), horizon="#f2cf9e", mid="#c9b7c4", zenith="#5c7fb8")
    E.water(size=(30000, 30000), z=0.0)
    for k in range(0, 60):
        inst("bridge", "P_Pier_s2_lod" if k > 8 else "P_Pier_s2", (0, k * 45.0, 0))
        inst("bridge", "P_Span_rail", (0, k * 45.0 + 22.5, 0))
    rz = 20.228
    inst("vehicles", "P_Train", (0, 160, rz), yaw=0)
    for x, y, yaw in ((-60, 120, 30), (70, 260, -20)):
        inst("boats", "P_Launch", (x, y, 0), yaw=yaw)
    E.far_island(y=3000); E.clouds(base_dir=90.0)
    camera((38, 95, 26), (0, 175, 22), lens=24)
    render("S24_dream_train")


def S27():   # Gopal in his boat holds out his hand: "Would you still take the boat?"
    fresh(elev=14, rot=250, sun_col=(1.0, 0.84, 0.66), horizon="#f0d8b0")
    E.water(size=(20000, 20000), z=0.0)
    inst("boats", "P_CountryBoat", (0, 0, 0), yaw=180)
    rigs = E.link_cast(["Gopal"])
    sheetlib.o_offer(rigs["Gopal"])
    place_char(rigs["Gopal"], (0, 2.8, 0), 180, z=0.5)
    E.far_island(y=-3500); E.clouds(base_dir=180.0)
    camera((2.6, 5.6, 1.75), (0, 2.6, 1.45), lens=30)
    render("S27_gopal")


SHOTS = {"S02": S02, "S04": S04, "S09": S09, "S15": S15, "S18": S18, "S21": S21, "S24": S24, "S27": S27}
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for k in (argv[0].split(",") if argv else list(SHOTS)):
    try:
        SHOTS[k]()
    except Exception:
        import traceback; traceback.print_exc(); print("FAILED", k)
