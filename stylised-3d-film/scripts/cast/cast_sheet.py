# gs_sheet.py - Gangasagar cast sheet: leads neutral, leads in their story actions, face close-ups, crowd lineup.
#   Blender -b out/cast_all.blend --python gs_sheet.py        -> out/sheet/*.png + labels.json (compose with gs_compose.py)
import bpy, sys, math, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "kit"))
import studio, poses, sheetlib, chars, vkit
from mathutils import Vector, Matrix

OUT = os.path.join(HERE, "out", "sheet"); os.makedirs(OUT, exist_ok=True)
LEADS = ["Meera", "Raju", "Gopal", "Officer", "Engineer"]
CROWD = ["CrowdW1", "CrowdM1", "CrowdW2", "Sadhu1", "CrowdW3", "CrowdY1", "CrowdW4", "Sadhu2", "Girl", "CrowdM2"]
cam = studio.setup(bg="#e4d6bd", samples=64, sun=3.2, amb=0.75)
sc = bpy.context.scene
try:
    sc.view_settings.look = "AgX - Base Contrast"
except Exception:
    pass
for o in bpy.data.objects:                       # warm late-morning sun, cool sky fill
    if o.type == "LIGHT":
        if o.name == "key":
            o.data.color = (1.0, 0.92, 0.80)
        elif o.name == "fill":
            o.data.color = (0.82, 0.90, 1.0)
w = sc.world.node_tree.nodes["Background"]; w.inputs[0].default_value = (0.80, 0.88, 1.0, 1.0)
rigs = {c.name[3:]: [o for o in c.objects if o.type == "ARMATURE"][0] for c in bpy.data.collections if c.name.startswith("CH_")}


def body(nm):
    return bpy.data.objects[nm]


def face(nm, **u):
    ks = body(nm).data.shape_keys.key_blocks
    for k in ks:
        if k.name.startswith("x_"):
            k.value = 0.0
    for k, v in u.items():
        n = "x_" + k.replace("_", "-")
        if n in ks:
            ks[n].value = v


SMILE = dict(mouth_corner_puller=0.55, eye_left_slit=0.15, eye_right_slit=0.15)


def neutral(nm):
    rig = rigs[nm]
    poses.relaxed(rig, out=9.0, legs=0.5); poses.head(rig, nod=-3.0)
    face(nm, mouth_corner_puller=0.3)


# ---------------------------------------------------------------- story actions
LOTA = {}


def act_meera(rig):              # carries her brass lota in both hands
    sheetlib.carry(rig, lift=0.12, out=0.02, reach=1.0, inward=0.42)
    poses.head(rig, nod=4.0)
    if "Meera" not in LOTA:
        pot = chars.brass_pot("Meera.lota", chars.brass("Meera.lotabrass"), 0.068)
        LOTA["Meera"] = pot
        bpy.context.view_layer.update()
        chars.hold_between(rig, pot, 0.068, up=0.02)
        for c in list(pot.users_collection):
            c.objects.unlink(pot)
        bpy.data.collections["CH_Meera"].objects.link(pot)
    face("Meera", **SMILE)


def act_raju(rig):               # waves, wide-eyed and grinning (train window / ferry)
    poses.relaxed(rig, out=9.0, legs=0.5)
    poses.arm(rig, "R", (0.55, -0.25, 0.55), (0.25, -0.3, 1.0), palm=(0, -1, 0.1), hand=(0.1, -0.2, 1.0))
    poses.curl(rig, "R", 2.0, thumb=0.0)
    poses.head(rig, nod=-6.0, tilt=6.0)
    face("Raju", mouth_corner_puller=0.9, mouth_open=0.35, eye_left_slit=0.1, eye_right_slit=0.1)


def act_gopal(rig):              # holds out his hand: "Would you still take the boat?"
    sheetlib.o_offer(rig)
    face("Gopal", mouth_corner_puller=0.7, eye_left_slit=0.2, eye_right_slit=0.2)


def act_officer(rig):            # reaches up to lift Raju down from the ferry
    poses.reset(rig); poses.stance(rig, 0.65)
    poses.spine(rig, fwd=-3.0); poses.head(rig, nod=-12.0)
    for side in ("L", "R"):
        poses.arm(rig, side, (0.16, -0.82, 0.48), (0.06, -0.72, 0.68), palm=(-1, 0, 0.2))
        poses.curl(rig, side, 20.0, thumb=10.0)
    face("Officer", mouth_corner_puller=0.5)


def act_engineer(rig):           # sights across the river and points to the far shore
    sheetlib.o_point(rig)
    poses.head(rig, nod=-4.0, yaw=-8.0)
    face("Engineer", mouth_corner_puller=0.2)


ACT = {"Meera": act_meera, "Raju": act_raju, "Gopal": act_gopal, "Officer": act_officer, "Engineer": act_engineer}
LABEL = {"Meera": "Meera (grandmother)", "Raju": "Raju (8)", "Gopal": "Gopal (ferryman)", "Officer": "Coast Guard officer",
         "Engineer": "Survey engineer", "CrowdW1": "pilgrim", "CrowdW2": "pilgrim", "CrowdW3": "elder pilgrim", "CrowdW4": "pilgrim",
         "CrowdM1": "pilgrim", "CrowdM2": "elder", "Sadhu1": "sadhu", "Sadhu2": "sadhu", "CrowdY1": "young pilgrim", "Girl": "girl"}
ACTLABEL = {"Meera": "carries her lota", "Raju": "waves at the island", "Gopal": "holds out his hand", "Officer": "reaches up to lift Raju",
            "Engineer": "points across the river"}


def row(names, posefn, gap, tag, W=2600, Hh=1150, dist=16.0):
    for c in bpy.data.collections:
        if c.name.startswith("CH_"):
            c.hide_render = c.name[3:] not in names
    info = []
    for i, nm in enumerate(names):
        rig = rigs[nm]
        rig.location = (0, 0, 0); rig.rotation_euler = (0, 0, 0)
        posefn(nm)
        rig.location = ((i - (len(names) - 1) / 2) * gap, 0, 0)
        rig.rotation_euler = (0, 0, math.radians(-6 if i < (len(names) - 1) / 2 else 6 if i > (len(names) - 1) / 2 else 0))
        poses.ground(rig)
    width = gap * len(names) + 0.4
    lens = 36.0 * dist / width
    studio.shoot(cam, os.path.join(OUT, tag + ".png"), (0, 0, 0.92), (0, -dist, 1.05), lens, W, Hh)
    for nm in names:
        rig = rigs[nm]
        fx, fy = sheetlib.px(cam, (rig.location.x, 0, 0))
        info.append({"name": nm, "x": fx, "y": fy})
    return {"file": tag + ".png", "chars": info}


meta = {}
meta["leads"] = row(LEADS, neutral, 1.15, "leads")
meta["actions"] = row(LEADS, lambda nm: ACT[nm](rigs[nm]), 1.35, "actions")
meta["crowd"] = row(CROWD, neutral, 0.95, "crowd", W=2600, Hh=820, dist=20.0)
# face close-ups (action expressions)
faces = []
for nm in LEADS:
    for c in bpy.data.collections:
        if c.name.startswith("CH_"):
            c.hide_render = c.name[3:] != nm
    rig = rigs[nm]
    rig.location = (0, 0, 0); rig.rotation_euler = (0, 0, 0)
    poses.relaxed(rig, out=9.0, legs=0.5); poses.head(rig, nod=-3.0)
    {"Meera": lambda: face(nm, **SMILE), "Raju": lambda: face(nm, mouth_corner_puller=0.9, mouth_open=0.3),
     "Gopal": lambda: face(nm, mouth_corner_puller=0.7, eye_left_slit=0.2, eye_right_slit=0.2),
     "Officer": lambda: face(nm, mouth_corner_puller=0.45), "Engineer": lambda: face(nm, mouth_corner_puller=0.3)}[nm]()
    poses.ground(rig); bpy.context.view_layer.update()
    h = rig.matrix_world @ rig.pose.bones["head"].head
    hz = h.z + 0.09
    studio.shoot(cam, os.path.join(OUT, "face_%s.png" % nm), (h.x, h.y, hz), (h.x + 0.35, h.y - 1.2, hz + 0.03), 85.0, 640, 760)
    faces.append({"file": "face_%s.png" % nm, "name": nm})
meta["faces"] = faces
meta["label"] = LABEL; meta["actlabel"] = ACTLABEL
json.dump(meta, open(os.path.join(OUT, "labels.json"), "w"), indent=1)
print("SHEETDONE")
