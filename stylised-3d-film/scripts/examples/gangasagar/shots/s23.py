# Shot 23 (42.4-44.6 s) "with its own bridge.": through the total station's eyepiece (round view, crosshair) a slender
# rail bridge sketches itself across the river in glowing blueprint lines, pier by pier and span by span out to the
# island, then fills in. Locked view from the shot-22 station.
import sys; sys.path.insert(0, "/Users/hemendra/gangasagar-short/anim3d")
from lib_c import *

o = args()
f0, f1 = new_shot(23, elev=34, rot=215)
E.water(size=(20000, 20000), z=0.0)
SZ = SURVEY["SZ"]; TX, TY = SURVEY["TX"], SURVEY["TY"]
survey_shore()
E.far_island(y=4800); E.clouds(base_dir=0.0, center=(0, 600))

# ---- blueprint bridge: clean line drawings of each span and pier (glowing cyan, drawn out along the alignment as a
# front sweeps from the mainland to the island) + a translucent fill of the real meshes following behind
N_B = 106
front = [(f0 - 2, -60.0), (f0 + 12, 260.0), (f0 + 28, 1000.0), (f0 + 46, 4900.0)]
lag = [(f + 10, v) for f, v in front]
wire_m = blueprint_mat("BP_wire", front, col=(0.22, 0.78, 1.0, 1.0), strength=3.0, soft=50.0)
fill_m = blueprint_mat("BP_fill", lag, fill_keys=[(f0, 0.0), (f0 + 16, 0.0), (f0 + 36, 0.32), (f1, 0.36)],
                       col=(0.20, 0.55, 1.0, 1.0), strength=0.7, soft=30.0)


def coll_of(obj, name):
    c = bpy.data.collections.new(name)
    for cc in obj.users_collection:
        cc.objects.unlink(obj)
    c.objects.link(obj)
    return c


def fill_coll(src, name):
    import shotlib
    sc_ = shotlib._append(PROPS % "bridge", src)
    me = [o for o in sc_.all_objects if o.type == "MESH"][0].data.copy()
    me.materials.clear(); me.materials.append(fill_m)
    ob = bpy.data.objects.new(name, me)
    c = bpy.data.collections.new(name); c.objects.link(ob)
    return c


C = {}
for lvl, t in (("near", 0.10), ("mid", 0.32), ("far", 1.0)):
    C["span_" + lvl] = coll_of(bp_span_lines(t, wire_m, "BPspan_" + lvl), "BPspan_" + lvl)
    C["pier_" + lvl] = coll_of(bp_pier_lines(t * 1.2, wire_m, "BPpier_" + lvl), "BPpier_" + lvl)
C["span_fill"] = fill_coll("P_Span_rail", "BPspan_fill")
C["pier_fill"] = fill_coll("P_Pier_s2_lod", "BPpier_fill")


def put(coll, loc):
    e = bpy.data.objects.new(coll.name + "_i", None); e.instance_type = "COLLECTION"; e.instance_collection = coll
    bpy.context.scene.collection.objects.link(e); e.location = loc
    return e


for k in range(N_B):
    lvl = "near" if k < 8 else ("mid" if k < 30 else "far")
    put(C["pier_" + lvl], (0, k * 45.0, 0)); put(C["span_" + lvl], (0, k * 45.0 + 22.5, 0))
    put(C["pier_fill"], (0, k * 45.0, 0)); put(C["span_fill"], (0, k * 45.0 + 22.5, 0))

# ---- life in the view: a launch crossing under the drawing, a country boat
lr, _ = prop("boats", "P_Launch", (70, 330, 0), yaw=90)
for f in range(f0 - 6, f1 + 7, 6):
    t = (f - f0) / (f1 - f0)
    key(lr, f, loc=(70 - 12 * t, 330, 0.04 * math.sin(f * 0.3)), rot=(0.6 * math.sin(f * 0.2), 0.4 * math.sin(f * 0.17), 90))
linear(lr); wake(lr, length=55, width=6.0, y0=-13.0)
bt, _ = prop("boats", "P_CountryBoat", (-30, 170, 0), yaw=-60)
rock(bt, f0, f1, (-30, 170, 0), -60, seed=3)

# ---- camera at the eyepiece, locked; round mask + crosshair in front of the lens
LENS = 40.0
eye = Vector((TX, TY - 0.14, SZ + 1.55))
AIM = Vector(SURVEY["AIM"]) + Vector((0, 0, 16.0))         # tilted up a touch to centre the drawing in the circle
cam = camera([(f0, eye, AIM), (f1, eye, AIM)], lens=LENS)
eyepiece(cam, LENS)
render_c(o)
