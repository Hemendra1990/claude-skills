# sheetlib.py - the standing pose of each character on the cast sheet (also used by chars.py to place hand props)
import poses


def default_pose(rig):
    poses.relaxed(rig)


def officer(rig):
    poses.relaxed(rig, out=13.0, bend=12.0, legs=0.5)
    poses.spine(rig, fwd=-3.0)
    poses.head(rig, nod=-3.0)


def clerk(rig):
    poses.relaxed(rig, out=2.5, fwd=5.0, bend=16.0, legs=0.42)
    poses.arm(rig, "L", (0.15, -0.03, -1.0), (0.10, -0.10, -1.0), palm=(-1, 0, 0))     # the box hangs just clear of the thigh
    poses.curl(rig, "L", 52.0, thumb=30.0)
    poses.head(rig, yaw=8.0)


def gatekeeper(rig):
    poses.relaxed(rig, out=8.0, bend=8.0, legs=0.38)
    poses.head(rig, nod=1.0)


def carry(rig, lift=0.0, out=0.10, reach=1.0, inward=0.16):
    """Both forearms forward, palms facing each other: a basket or a pot is held between the hands."""
    poses.relaxed(rig, legs=0.4)
    for side in ("L", "R"):
        poses.arm(rig, side, (out, 0.16, -1.0), (-inward, -reach, lift), palm=(-1, 0, 0.15))
        poses.curl(rig, side, 16.0, thumb=4.0)


def flowerseller(rig):
    carry(rig, lift=0.10, out=0.22, inward=0.02)
    poses.head(rig, nod=3.0, yaw=-6.0)


def potman(rig):
    carry(rig, lift=0.55, out=0.10, inward=0.42)


def oldwoman(rig):
    poses.relaxed(rig, out=8.0, fwd=3.0, bend=12.0, legs=0.4)
    poses.spine(rig, fwd=5.0)
    poses.head(rig, nod=-3.0)


def visitorw(rig):
    poses.relaxed(rig, out=9.0, legs=0.4, asym=0.3)
    poses.head(rig, tilt=4.0, yaw=-5.0)


def visitorm(rig):
    poses.relaxed(rig, out=11.0, legs=0.5)
    poses.head(rig, yaw=6.0)


def boy(rig):
    poses.relaxed(rig, out=10.0, legs=0.45)
    poses.head(rig, nod=-4.0)


POSE = {"Officer": officer, "Clerk": clerk, "Gatekeeper": gatekeeper, "FlowerSeller": flowerseller, "PotMan": potman, "OldWoman": oldwoman,
        "VisitorW": visitorw, "VisitorM": visitorm, "Boy": boy}


# ---------------------------------------------------------------- shared by the sheet scripts
import bpy, math, json, os
from mathutils import Vector

LABEL = {"Officer": "Officer (lead)", "Clerk": "Clerk", "Gatekeeper": "Gatekeeper", "VisitorW": "Visitor woman (today)", "VisitorM": "Visitor man (today)",
         "FlowerSeller": "Flower seller", "PotMan": "Man with water pot", "OldWoman": "Older woman", "Boy": "Boy"}
FACE = {"Officer": {"mouth_corner_puller": 0.15}, "Clerk": {"eyebrows_left_inner_up": 0.3, "eyebrows_right_inner_up": 0.3},
        "Gatekeeper": {"mouth_corner_puller": 0.12}, "VisitorW": {"mouth_corner_puller": 0.55, "eye_left_slit": 0.2, "eye_right_slit": 0.2},
        "VisitorM": {"mouth_corner_puller": 0.4, "eye_left_slit": 0.12, "eye_right_slit": 0.12}, "FlowerSeller": {"mouth_corner_puller": 0.35},
        "PotMan": {}, "OldWoman": {"mouth_corner_puller": 0.3, "eye_left_slit": 0.2, "eye_right_slit": 0.2}, "Boy": {"mouth_corner_puller": 0.5}}


def rig_of(name):
    return [o for o in bpy.data.collections["CH_" + name].objects if o.type == "ARMATURE"][0]


def body_of(name):
    return bpy.data.objects[name]


def face(name, **units):
    """Expression units by name (underscores for dashes); everything else back to zero."""
    ks = body_of(name).data.shape_keys.key_blocks
    for k in ks:
        if k.name.startswith("x_"):
            k.value = 0.0
    missing = []
    for k, v in units.items():
        nm = "x_" + k.replace("_", "-")
        if nm in ks:
            ks[nm].value = v
        else:
            missing.append(nm)
    return missing


def px(cam, p):
    """Pixel position of a world point in the current render."""
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    v = world_to_camera_view(sc, cam, Vector(p))
    return (v.x * sc.render.resolution_x, (1.0 - v.y) * sc.render.resolution_y)


# ---------------------------------------------------------------- the Officer's eight poses (sheet 2)
FLAT = (0.0, -0.89, -0.46)        # direction of the foot bone when the sole is flat on the floor


def o_proud(rig):
    poses.reset(rig); poses.stance(rig, 0.66)
    poses.spine(rig, fwd=-5.0); poses.head(rig, nod=-7.0)
    for side in ("L", "R"):            # fists on the hips
        poses.arm(rig, side, (0.80, 0.20, -0.56), (-0.46, -0.52, -0.52), palm=(-0.3, 0.3, -1.0))
        poses.curl(rig, side, 62.0, thumb=20.0)
    return {"mouth_corner_puller": 0.3, "eyebrows_left_up": 0.25, "eyebrows_right_up": 0.25}


def o_walk(rig):
    poses.reset(rig)
    poses.spine(rig, fwd=4.0, yaw=-7.0); poses.head(rig, nod=-2.0, yaw=7.0)
    poses.leg(rig, "L", (0.03, -0.40, -1.0), (0.03, -0.16, -1.0), foot=(0.0, -0.97, -0.24))
    poses.leg(rig, "R", (0.03, 0.20, -1.0), (0.03, 0.60, -1.0), foot=(0.0, -0.50, -0.87))
    poses.arm(rig, "R", (0.12, -0.42, -1.0), (0.05, -0.80, -0.70), palm=(-1, 0, 0))
    poses.arm(rig, "L", (0.14, 0.30, -1.0), (0.12, 0.10, -1.0), palm=(-1, 0, 0))
    for side in ("L", "R"):
        poses.curl(rig, side, 26.0, thumb=10.0)
    return {}


def o_tiptoe(rig):
    poses.reset(rig); poses.stance(rig, 0.5)
    poses.tiptoe(rig, 34.0)
    poses.spine(rig, fwd=8.0); poses.head(rig, nod=-13.0)
    poses.arm(rig, "L", (0.20, -0.38, -1.0), (-0.08, -1.0, 0.30), palm=(0, 0, -1))          # left hand rests on the wall top
    poses.curl(rig, "L", 10.0, thumb=4.0)
    eye = poses.head_of(rig, "eye.R")
    poses.reach(rig, "R", eye + Vector((-0.085, -0.075, 0.030)), hint=(1.0, -0.15, -0.55))    # right hand shades the eyes at the brim
    poses.palm_to(rig, "R", (0.0, 0.3, -1.0))
    poses.aim(rig, "wrist.R", (1.0, -0.12, 0.10))
    poses.palm_to(rig, "R", (0.0, 0.3, -1.0))
    poses.aim(rig, "wrist.R", (1.0, -0.12, 0.10))
    poses.curl(rig, "R", 6.0, thumb=4.0)
    return {"eyebrows_left_up": 0.7, "eyebrows_right_up": 0.7, "eye_left_opened_up": 0.4, "eye_right_opened_up": 0.4}


def o_point(rig):
    poses.relaxed(rig, out=10.0, legs=0.6)
    poses.spine(rig, fwd=3.0, yaw=4.0)
    poses.arm(rig, "R", (0.10, -1.0, 0.10), (0.05, -1.0, 0.13), palm=(0.25, 0.0, -1.0), hand=(0.03, -1.0, 0.10))
    poses.curl(rig, "R", 78.0, fingers=(3, 4, 5), thumb=40.0)
    poses.head(rig, nod=-2.0)
    return {"eyebrows_left_down": 0.6, "eyebrows_right_down": 0.6, "mouth_open": 0.3}


def o_offer(rig):
    poses.relaxed(rig, out=10.0, legs=0.5)
    poses.spine(rig, fwd=7.0)
    poses.arm(rig, "R", (0.14, -0.22, -1.0), (0.10, -1.0, 0.06), palm=(0.0, 0.0, 1.0), hand=(0.08, -1.0, -0.02))
    poses.palm_to(rig, "R", (0.0, 0.0, 1.0))
    poses.curl(rig, "R", -8.0)
    poses.head(rig, nod=5.0)
    return {"mouth_corner_puller": 0.6, "eyebrows_left_inner_up": 0.35, "eyebrows_right_inner_up": 0.35, "eye_left_slit": 0.15, "eye_right_slit": 0.15}


def o_crossed(rig):
    poses.reset(rig); poses.stance(rig, 0.66)
    poses.spine(rig, fwd=-3.0); poses.head(rig, nod=4.0)
    poses.arm(rig, "L", (0.26, -0.72, -0.66), (-0.97, -0.18, 0.02), palm=(0.1, 1.0, 0.2))
    poses.arm(rig, "R", (0.24, -0.80, -0.56), (-0.97, -0.25, 0.10), palm=(0.1, 1.0, 0.2))
    eL = poses.head_of(rig, "lowerarm01.L"); eR = poses.head_of(rig, "lowerarm01.R")
    poses.aim_at(rig, "wrist.R", eL + Vector((-0.02, -0.07, 0.05)))        # right hand rests on the left upper arm
    poses.aim_at(rig, "wrist.L", eR + Vector((0.05, 0.0, -0.05)))          # left hand tucks under the right arm
    for side in ("L", "R"):
        poses.curl(rig, side, 26.0, thumb=10.0)
    return {"eyebrows_left_down": 1.0, "eyebrows_right_down": 1.0, "mouth_compression": 0.8, "mouth_depression": 0.5}


def o_surprised(rig):
    poses.reset(rig); poses.stance(rig, 0.75)
    poses.spine(rig, fwd=-14.0); poses.head(rig, nod=-5.0)
    poses.leg(rig, "R", (0.06, 0.20, -1.0), (0.06, 0.26, -1.0), foot=FLAT)
    for side in ("L", "R"):
        poses.arm(rig, side, (0.48, -0.20, -0.86), (0.30, -0.60, 0.74), palm=(0.0, -1.0, 0.2))
        poses.curl(rig, side, 4.0, thumb=0.0)
    return {"eyebrows_left_up": 1.0, "eyebrows_right_up": 1.0, "eye_left_opened_up": 1.0, "eye_right_opened_up": 1.0, "mouth_open": 0.6}


def o_defeated(rig):
    poses.relaxed(rig, out=4.0, fwd=6.0, bend=4.0, legs=0.45, curl_=24.0)
    poses.turn(rig, "clavicle.L", (0, 1, 0), 10.0); poses.turn(rig, "clavicle.R", (0, 1, 0), -10.0)
    poses.spine(rig, fwd=13.0); poses.head(rig, nod=15.0)
    for side in ("L", "R"):
        poses.leg(rig, side, (0.04, -0.07, -1.0), (0.04, 0.09, -1.0), foot=FLAT)
    return {"eyebrows_left_inner_up": 0.9, "eyebrows_right_inner_up": 0.9, "mouth_depression": 0.8, "eye_left_closure": 0.3, "eye_right_closure": 0.3}


OFFICER_POSES = [
    ("Standing proud", "fists on hips, chin up", o_proud, 0.0),
    ("Walking", "mid-stride", o_walk, -55.0),
    ("On tiptoe, peering over", "one hand shading his eyes (grey block = stand-in wall)", o_tiptoe, -76.0),
    ("Pointing ahead", "", o_point, -42.0),
    ("Offering (open palm)", "", o_offer, -38.0),
    ("Arms crossed, stern", "", o_crossed, 0.0),
    ("Surprised, leaning back", "", o_surprised, -28.0),
    ("Shoulders dropped, defeated", "", o_defeated, -22.0),
]
