"""Mor step 2: rig, accessories, feather fan, clips, GLB.
blender -b --factory-startup --python rig.py -- build OUT [--preview]
Body: Sketchfab "Indian Peacock - Fanned Tail Bird" by s8819296 (CC BY 4.0), prepared by prep.py (faces -Y, 0.95 m to the crest).
Everything else is ours: bones, weights, eyes + lids, beak hinge, mouth, ankle thread, the feather fan and every clip.
Clips key only their own bones, so three.js can layer them (idle + talk + blink): see CLIPS at the bottom."""
import bpy, sys, os, math, json
import numpy as np
from mathutils import Vector, Matrix, Quaternion

A = sys.argv[sys.argv.index("--") + 1:]
SRC, OUT = A[0], A[1]; PREVIEW = "--preview" in A
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.join(SRC, "prep.blend"))
sc = bpy.context.scene; sc.render.fps = 30
for o in list(sc.objects):
    if o.name != "mor_body":
        bpy.data.objects.remove(o, do_unlink=True)
body = bpy.data.objects["mor_body"]
V = np.array([v.co for v in body.data.vertices]); X, Y, Z = V[:, 0], V[:, 1], V[:, 2]

# ------------------------------------------------------------------ landmarks (metres, measured in landmarks.py / head grid)
LX = 0.062                                     # leg x
EYE = Vector((0.0, -0.569, 0.841))             # eye centre (x set from the surface below)
T = Vector((0.0, -0.17, 0.50))                 # tail base: the fan and the train pivot here
m_eye = (np.abs(Y - EYE.y) < 0.004) & (np.abs(Z - EYE.z) < 0.004) & (X > 0)
EYE_SURF_X = float(X[m_eye].max()) if m_eye.any() else 0.033

# ------------------------------------------------------------------ armature
arm = bpy.data.armatures.new("mor_rig"); rig = bpy.data.objects.new("mor_rig", arm); sc.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig; rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT"); eb = arm.edit_bones
def bone(n, h, t, parent=None, connect=False, deform=True):
    b = eb.new(n); b.head = Vector(h); b.tail = Vector(t); b.roll = 0.0; b.use_deform = deform
    if parent: b.parent = eb[parent]; b.use_connect = connect
    return b
bone("root", (0, -0.33, 0), (0, -0.23, 0), deform=False)
bone("hips", (0, -0.20, 0.46), (0, -0.36, 0.47), "root")
bone("chest", (0, -0.36, 0.47), (0, -0.52, 0.52), "hips", True)
NECK = [(0, -0.52, 0.52), (0, -0.556, 0.62), (0, -0.548, 0.70), (0, -0.528, 0.775), (0, -0.540, 0.825)]
prev = "chest"
for k in range(4):
    bone(f"neck{k}", NECK[k], NECK[k + 1], prev, True); prev = f"neck{k}"
bone("head", NECK[4], (0, -0.592, 0.840), "neck3", True)
bone("jaw", (0, -0.589, 0.816), (0, -0.648, 0.809), "head")
bone("crest", (0, -0.528, 0.885), (0, -0.50, 0.94), "head")
for s, sd in ((1, "L"), (-1, "R")):
    ex = s * (EYE_SURF_X - 0.0045)
    bone(f"lid.{sd}", (ex, EYE.y, EYE.z), (ex + s * 0.012, EYE.y, EYE.z), "head")
    bone(f"wing.{sd}", (s * 0.14, -0.45, 0.52), (s * 0.15, -0.30, 0.40), "chest")
    bone(f"wing2.{sd}", (s * 0.15, -0.30, 0.40), (s * 0.13, -0.16, 0.26), f"wing.{sd}", True)
    bone(f"thigh.{sd}", (s * 0.07, -0.28, 0.44), (s * 0.075, -0.36, 0.37), "hips")
    bone(f"shin.{sd}", (s * 0.075, -0.36, 0.37), (s * 0.07, -0.33, 0.25), f"thigh.{sd}", True)
    bone(f"tarsus.{sd}", (s * 0.07, -0.33, 0.25), (s * LX, -0.345, 0.035), f"shin.{sd}", True)
    bone(f"toe.{sd}", (s * LX, -0.345, 0.035), (s * LX, -0.44, 0.012), f"tarsus.{sd}", True)
TR = [(0, -0.20, 0.48), (0, 0.0, 0.33), (0, 0.2, 0.21), (0, 0.4, 0.12), (0, 0.64, 0.10)]
prev = "hips"
for k in range(4):
    bone(f"train{k}", TR[k], TR[k + 1], prev, k > 0); prev = f"train{k}"
bone("fanroot", T, T + Vector((0, 0, 0.06)), "hips")
TILT = math.radians(10)
NCOL, SPAN = 35, math.radians(105)
COLS = []
for k in range(NCOL):
    th = -SPAN + 2 * SPAN * k / (NCOL - 1)
    d = Vector((math.sin(th), math.sin(TILT) * math.cos(th), math.cos(TILT) * math.cos(th))).normalized()
    COLS.append((th, d))
    bone(f"fc{k:02d}", T, T + d * 0.15, "fanroot")
bpy.ops.object.mode_set(mode="OBJECT")
REST = {b.name: b.matrix_local.copy() for b in arm.bones}
OPEN = {f"fc{k:02d}": REST[f"fc{k:02d}"].copy() for k in range(NCOL)}

# ------------------------------------------------------------------ weights: region masks + distance to bone segments
def seg_d(P, a, b):
    a, b = np.array(a), np.array(b); ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(P - (a + t[:, None] * ab), axis=1)
SEG = {b.name: (tuple(b.head_local), tuple(b.tail_local)) for b in arm.bones if b.use_deform}
W = np.zeros((len(V), len(SEG))); NAMES = list(SEG)
def assign(mask, names, p=4.0):
    idx = np.where(mask)[0]
    if not len(idx): return
    P = V[idx]; D = np.stack([seg_d(P, *SEG[n]) for n in names], 1)
    w = 1.0 / (D + 0.006) ** p; w /= w.sum(1, keepdims=True)
    W[idx] = 0
    for j, n in enumerate(names): W[idx, NAMES.index(n)] = w[:, j]
done = np.zeros(len(V), bool)
def region(mask, names, p=4.0):
    global done
    m = mask & ~done; assign(m, names, p); done |= m
# jaw: the lower 35 % of the beak's height at each y (the gape line sits low), hooked tip excluded, ramp at the hinge
BK = (Y < -0.592) & (np.abs(X) < 0.017) & (Z > 0.795) & (Z < 0.835)
split = np.full(len(V), -1.0)
for y0 in np.arange(-0.652, -0.590, 0.002):
    mb = BK & (Y >= y0) & (Y < y0 + 0.002)
    if mb.sum() > 3: split[mb] = Z[mb].min() + 0.35 * (Z[mb].max() - Z[mb].min())
JAWM = BK & (Z < split) & (Y > -0.636)
ji = np.where(JAWM)[0]; W[ji] = 0
wj = np.clip((-0.592 - Y[ji]) / 0.008, 0, 1) * 0.6 + 0.4
W[ji, NAMES.index("jaw")] = wj; W[ji, NAMES.index("head")] = 1 - wj; done[ji] = True
# crest: the fan of crest feathers reaches back to y -0.43 just under z 0.884 (the first mask missed those tips)
region(((Z > 0.86) & (Y > -0.53)) | ((Z > 0.89) & (Y > -0.548)), ["crest"])
region((Z > 0.56) & (Y < -0.40), ["neck0", "neck1", "neck2", "neck3", "head", "chest"])
for s, sd in ((1, "L"), (-1, "R")):
    region((s * X > 0.0) & (np.abs(X) < 0.13) & (Y > -0.47) & (Y < -0.20) & (Z < 0.27),
           [f"thigh.{sd}", f"shin.{sd}", f"tarsus.{sd}", f"toe.{sd}", "hips"])
for s, sd in ((1, "L"), (-1, "R")):
    region((s * X > 0.115) & (Y > -0.50) & (Y < -0.10) & (Z > 0.22) & (Z < 0.60), [f"wing.{sd}", f"wing2.{sd}", "chest", "hips"])
region(Y > -0.22, ["train0", "train1", "train2", "train3", "hips"])
region(np.ones(len(V), bool), ["hips", "chest", "neck0", "thigh.L", "thigh.R"])
for j, n in enumerate(NAMES):
    g = body.vertex_groups.new(name=n)
    nz = np.where(W[:, j] > 1e-3)[0]
    for i in nz: g.add([int(i)], float(W[i, j]), "REPLACE")
bpy.ops.object.select_all(action="DESELECT"); body.select_set(True); bpy.context.view_layer.objects.active = body
bpy.ops.object.mode_set(mode="WEIGHT_PAINT")
bpy.ops.object.vertex_group_smooth(group_select_mode="ALL", factor=0.5, repeat=3)
bpy.ops.object.mode_set(mode="OBJECT")
bpy.ops.object.vertex_group_limit_total(limit=4); bpy.ops.object.vertex_group_normalize_all(lock_active=False)
zero = sum(1 for v in body.data.vertices if not any(g.weight > 1e-4 for g in v.groups))
print("WEIGHTS unweighted", zero, flush=True)

# ------------------------------------------------------------------ helpers for accessories (rigid, one bone each)
def mat(name, col, rough=0.5, metal=0.0, emit=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    return m
def rigid(ob, bone_name):
    g = ob.vertex_groups.new(name=bone_name); g.add(list(range(len(ob.data.vertices))), 1.0, "REPLACE")
    ob.parent = rig; md = ob.modifiers.new("Armature", "ARMATURE"); md.object = rig
def sphere(name, r, loc, m, seg=24):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg, ring_count=seg // 2)
    o = bpy.context.object; o.name = name; o.data.materials.append(m); bpy.ops.object.shade_smooth()
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); return o

M_EYE = mat("mor_eye", (0.10, 0.05, 0.025), rough=0.06)
M_PUP = mat("mor_pupil", (0.005, 0.005, 0.006), rough=0.04)
M_LID = mat("mor_lid", (0.72, 0.71, 0.70), rough=0.55)
M_MOUTH = mat("mor_mouth", (0.25, 0.05, 0.05), rough=0.5)
SAFF, TEAL = mat("mor_thread_saffron", (0.89, 0.27, 0.02), rough=0.7), mat("mor_thread_teal", (0.0, 0.26, 0.27), rough=0.7)
acc = []
for s, sd in ((1, "L"), (-1, "R")):
    c = Vector((s * (EYE_SURF_X - 0.0045), EYE.y, EYE.z))
    gaze = Vector((s * math.cos(math.radians(18)), -math.sin(math.radians(18)), 0)).normalized()
    e = sphere(f"eye.{sd}", 0.0075, c, M_EYE); rigid(e, "head"); acc.append(e)
    p = sphere(f"pupil.{sd}", 0.0032, c + gaze * 0.0050, M_PUP, 16); rigid(p, "head"); acc.append(p)
    # upper lid: the front hemisphere of a slightly larger sphere; rest = rotated 95 deg up/back (open), blink rotates it down
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0096, location=(0, 0, 0), segments=24, ring_count=12)
    lid = bpy.context.object; lid.name = f"lid.{sd}"
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="DESELECT"); bpy.ops.object.mode_set(mode="OBJECT")
    for v in lid.data.vertices: v.select = Vector(v.co).dot(gaze) < -0.0005
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.delete(type="VERT"); bpy.ops.object.mode_set(mode="OBJECT")
    ax = gaze.cross(Vector((0, 0, 1))).normalized()
    lid.data.transform(Matrix.Translation(c) @ Matrix.Rotation(math.radians(120), 4, ax)); lid.data.update()
    lid.data.materials.append(M_LID); bpy.ops.object.shade_smooth(); rigid(lid, f"lid.{sd}"); acc.append(lid)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -0.604, 0.8155)); mo = bpy.context.object; mo.name = "mouth"
mo.scale = (0.008, 0.026, 0.004); bpy.ops.object.transform_apply(scale=True); mo.data.materials.append(M_MOUTH); rigid(mo, "head"); acc.append(mo)
for k, (dz, m) in enumerate(((0.0, SAFF), (0.006, TEAL), (0.012, SAFF))):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.0118, minor_radius=0.0026, major_segments=28, minor_segments=8,
                                     location=(LX + 0.001, -0.336, 0.115 + dz))
    t = bpy.context.object; t.name = f"thread{k}"; t.data.materials.append(m); bpy.ops.object.shade_smooth(); rigid(t, "tarsus.L"); acc.append(t)

# ------------------------------------------------------------------ the feather fan (our own cards on 27 column bones)
def fmat(name, img):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(os.path.join(SRC, "tex", img)); tx.interpolation = "Linear"
    rd = nt.nodes.new("ShaderNodeMath"); rd.operation = "ROUND"
    nt.links.new(tx.outputs["Color"], b.inputs["Base Color"]); nt.links.new(tx.outputs["Alpha"], rd.inputs[0]); nt.links.new(rd.outputs[0], b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = 0.42; b.inputs["Metallic"].default_value = 0.0
    m.use_backface_culling = True
    try: m.surface_render_method = "DITHERED"
    except Exception: pass
    return m
M_FE, M_FF = fmat("mor_feather_eye", "feather_eye.png"), fmat("mor_feather_fish", "feather_fish.png")
M_FE2, M_FB = fmat("mor_feather_eye2", "feather_eye2.png"), fmat("mor_feather_back", "feather_back.png")
import random as _r; RND = _r.Random(11)
ROWS = [(0.95, 0.13), (0.79, 0.12), (0.63, 0.11), (0.47, 0.10)]
nrm = Vector((0, -math.cos(TILT), math.sin(TILT)))
verts, faces, uvs, mats, groups = [], [], [], [], []
SEGS = 8
for k, (th, d) in enumerate(COLS):
    fish = k < 2 or k >= NCOL - 2
    for r, (L, wd) in enumerate(ROWS):
        if k == NCOL - 1 and r % 2: continue
        dth = (0.5 if r % 2 else 0.0) * (2 * SPAN / (NCOL - 1)) + math.radians(RND.uniform(-1.0, 1.0))
        L = L * RND.uniform(0.95, 1.04); th2 = th + dth
        dd = Vector((math.sin(th2), math.sin(TILT) * math.cos(th2), math.cos(TILT) * math.cos(th2))).normalized()
        w = nrm.cross(dd).normalized()
        for side in (0, 1):                       # 0 = front (eye, faces the viewer), 1 = plain back just behind it
            off = nrm * (0.012 * r + 0.0015 * (k % 3) - 0.003 * side)
            base = len(verts)
            for i in range(SEGS + 1):
                v = i / SEGS
                for u in (0.0, 1.0):
                    p = T + off + dd * (0.03 + v * L) + w * ((u - 0.5) * wd) + nrm * (0.08 * L * v * v)
                    verts.append(tuple(p)); uvs.append((u, v)); groups.append(k)
            for i in range(SEGS):
                a = base + 2 * i
                faces.append((a, a + 2, a + 3, a + 1) if side == 0 else (a, a + 1, a + 3, a + 2))
                mats.append(3 if side else (1 if fish else (0 if (k + r) % 2 else 2)))
me = bpy.data.meshes.new("mor_fan"); me.from_pydata(verts, [], faces); me.update()
uvl = me.uv_layers.new(name="UVMap")
for poly in me.polygons:
    poly.material_index = mats[poly.index]
    for li in poly.loop_indices: uvl.data[li].uv = uvs[me.loops[li].vertex_index]
fan = bpy.data.objects.new("mor_fan", me); sc.collection.objects.link(fan)
for mm in (M_FE, M_FF, M_FE2, M_FB): me.materials.append(mm)
for k in range(NCOL):
    g = fan.vertex_groups.new(name=f"fc{k:02d}"); g.add([i for i, gk in enumerate(groups) if gk == k], 1.0, "REPLACE")
fan.parent = rig; amf = fan.modifiers.new("Armature", "ARMATURE"); amf.object = rig
print("FAN cards", len(faces) // SEGS // 2, "x2 sides", flush=True)

# ------------------------------------------------------------------ bind the body
body.parent = rig; amb = body.modifiers.new("Armature", "ARMATURE"); amb.object = rig

# ------------------------------------------------------------------ fold the fan into the rest pose (tiny, along the train)
FOLD_DIR = Vector((0, 0.86, -0.5)).normalized(); FOLD_S = 0.05
bpy.ops.object.select_all(action="DESELECT"); rig.select_set(True); bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="POSE"); P = rig.pose.bones
for p in P: p.rotation_mode = "QUATERNION"
def fold_q(k):
    return COLS[k][1].rotation_difference(FOLD_DIR)
for k in range(NCOL):
    pb = P[f"fc{k:02d}"]; R = fold_q(k).to_matrix()
    pb.matrix = Matrix.Translation(T) @ (R @ OPEN[pb.name].to_3x3()).to_4x4() @ Matrix.Scale(FOLD_S, 4)
bpy.context.view_layer.update()
bpy.ops.object.mode_set(mode="OBJECT")
bpy.ops.object.select_all(action="DESELECT"); fan.select_set(True); bpy.context.view_layer.objects.active = fan
bpy.ops.object.modifier_apply(modifier=amf.name)
bpy.ops.object.select_all(action="DESELECT"); rig.select_set(True); bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="POSE")
bpy.ops.pose.select_all(action="DESELECT")
for k in range(NCOL):
    try: rig.pose.bones[f"fc{k:02d}"].select = True          # Blender 5.x: selection lives on the pose bone
    except AttributeError: rig.data.bones[f"fc{k:02d}"].select = True
bpy.ops.pose.armature_apply(selected=True)
bpy.ops.object.mode_set(mode="OBJECT")
amf = fan.modifiers.new("Armature", "ARMATURE"); amf.object = rig
REST = {b.name: b.matrix_local.copy() for b in arm.bones}

# ------------------------------------------------------------------ posing
bpy.ops.object.select_all(action="DESELECT"); rig.select_set(True); bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="POSE"); P = rig.pose.bones
for p in P: p.rotation_mode = "QUATERNION"
for o in (body, fan, *acc):
    for md in o.modifiers: md.show_viewport = False     # fast keying; turned back on for renders/export
RX = lambda a: Matrix.Rotation(a, 3, "X"); RY = lambda a: Matrix.Rotation(a, 3, "Y"); RZ = lambda a: Matrix.Rotation(a, 3, "Z")
def setm(n, R=None, Tp=None, s=1.0):
    bpy.context.view_layer.update(); pb = P[n]; rest = REST[n]
    head = Vector(Tp) if Tp is not None else pb.head.copy()
    rot = (R if R is not None else Matrix.Identity(3)) @ rest.to_3x3()
    pb.matrix = Matrix.Translation(head) @ rot.to_4x4() @ Matrix.Scale(s, 4)
def chain(names, rots, R0=None):
    """FK down a chain: each bone's armature rotation = parent's accumulated rotation @ its own local bend"""
    acc_ = R0 if R0 is not None else Matrix.Identity(3)
    for n, r in zip(names, rots):
        acc_ = acc_ @ r; setm(n, acc_)
    return acc_
ease = lambda u: (lambda x: x * x * (3 - 2 * x))(min(1.0, max(0.0, u)))
def back(u, k=1.4):
    u = min(1.0, max(0.0, u)); return 1 + (k + 1) * (u - 1) ** 3 + k * (u - 1) ** 2
NECKS = ["neck0", "neck1", "neck2", "neck3"]
SIDES = (("L", 1), ("R", -1))
LEGLEN = {sd: ((REST[f"shin.{sd}"].translation - REST[f"tarsus.{sd}"].translation).length,
               (REST[f"tarsus.{sd}"].translation - REST[f"toe.{sd}"].translation).length) for sd, _ in SIDES}
ANK = {sd: REST[f"toe.{sd}"].translation.copy() for sd, _ in SIDES}
ang_down = lambda v: math.atan2(v[1], -v[2])
def solve_leg(sd, ankle, toe_pitch=0.0):
    """2-bone IK (shin, tarsus) in the sagittal plane, the hock bends backward (+Y)"""
    bpy.context.view_layer.update()
    knee = P[f"shin.{sd}"].head.copy(); a, b = LEGLEN[sd]
    D = ankle - knee; d = min(D.length, (a + b) * 0.999); phi = ang_down(D)
    al = math.acos(max(-1, min(1, (a * a + d * d - b * b) / (2 * a * d))))
    th_u = phi + al
    hock = knee + Vector((0, a * math.sin(th_u), -a * math.cos(th_u)))
    th_l = ang_down(ankle - hock)
    ru = ang_down(REST[f"tarsus.{sd}"].translation - REST[f"shin.{sd}"].translation)
    rl = ang_down(REST[f"toe.{sd}"].translation - REST[f"tarsus.{sd}"].translation)
    setm(f"shin.{sd}", RX(th_u - ru)); setm(f"tarsus.{sd}", RX(th_l - rl)); setm(f"toe.{sd}", RX(toe_pitch))
def open_col(k, u):
    """u 0 folded (rest) -> 1 open; armature-space rotation from the folded rest back to the open direction, scale 1/FOLD_S"""
    q = fold_q(k).inverted()
    qq = Quaternion().slerp(q, min(1.0, max(0.0, u)))
    s = math.exp(math.log(1.0 / FOLD_S) * min(1.0, max(0.0, u))) if u > 0 else 1.0
    setm(f"fc{k:02d}", qq.to_matrix(), T, s)

BODY = ["root", "hips", "chest", *NECKS, "head", *[f"{b}.{sd}" for sd, _ in SIDES for b in ("thigh", "shin", "tarsus", "toe", "wing", "wing2")]]
TRAIN = [f"train{k}" for k in range(4)]
FANB = [f"fc{k:02d}" for k in range(NCOL)]
CLIPS = {}
def key_clip(name, nf, fn, bones, loop=True):
    act = bpy.data.actions.new(name); rig.animation_data_create(); rig.animation_data.action = act
    for f in range(nf + 1):
        sc.frame_set(f)
        for p in P: p.location = (0, 0, 0); p.rotation_quaternion = (1, 0, 0, 0); p.scale = (1, 1, 1)
        fn((f % nf) / nf if loop else f / nf)
        bpy.context.view_layer.update()
        for n in bones:
            pb = P[n]; pb.keyframe_insert("location", frame=f); pb.keyframe_insert("rotation_quaternion", frame=f); pb.keyframe_insert("scale", frame=f)
    act.use_fake_user = True; CLIPS[name] = dict(frames=nf, loop=loop, bones=len(bones)); return act

def legs_stand(dz=0.0):
    for sd, _ in SIDES: solve_leg(sd, ANK[sd] + Vector((0, 0, 0)), 0.0)

def idle(t):
    a = 2 * math.pi * t
    setm("hips", RY(0.015 * math.sin(a)) @ RX(0.01 * math.sin(2 * a)), REST["hips"].translation + Vector((0.004 * math.sin(a), 0, -0.004 + 0.003 * math.sin(2 * a))))
    setm("chest", RY(0.015 * math.sin(a)))
    look = 0.30 * (ease((t - 0.15) / 0.08) - ease((t - 0.45) / 0.08)) - 0.25 * (ease((t - 0.6) / 0.08) - ease((t - 0.85) / 0.08))
    chain(NECKS + ["head"], [RX(0.02 * math.sin(a + 0.4)), RX(0.0), RZ(look * 0.5), RZ(look * 0.5) @ RX(0.03 * math.sin(2 * a)), RX(-0.02 * math.sin(2 * a))],
          RY(0.015 * math.sin(a)))
    legs_stand()
N_WALK, DUTY, STRIDE, LIFT = 28, 0.62, 0.24, 0.07
def walk(t):
    a = 2 * math.pi * t
    bob = 0.012 * math.cos(2 * a); roll = 0.03 * math.sin(a); sway = 0.008 * math.sin(a)
    setm("hips", RY(roll) @ RX(0.02 * math.sin(2 * a)), REST["hips"].translation + Vector((sway, 0, bob - 0.008)))
    setm("chest", RY(roll * 0.5))
    # head bob: the head holds in space through each stance half, then thrusts forward
    ph = (2 * t) % 1.0; saw = (ph / 0.75) if ph < 0.75 else (1 - (ph - 0.75) / 0.25)
    thrust = 0.10 * (0.5 - saw)
    chain(NECKS + ["head"], [RX(thrust), RX(thrust * 0.6), RX(-thrust * 0.4), RX(-thrust * 0.7), RX(-thrust * 0.5)], RY(roll * 0.5))
    for sd, s in SIDES:
        u = (t + (0.0 if sd == "L" else 0.5)) % 1.0
        if u < DUTY:
            w = u / DUTY; dy, dz, tp = -STRIDE / 2 + STRIDE * w, 0.0, 0.0
        else:
            w = (u - DUTY) / (1 - DUTY); dy = STRIDE / 2 - STRIDE * (0.5 - 0.5 * math.cos(math.pi * w)); dz = LIFT * math.sin(math.pi * w); tp = 0.7 * math.sin(math.pi * w)
        solve_leg(sd, ANK[sd] + Vector((0, dy, dz)), tp)
STEP = STRIDE / (DUTY * N_WALK / 30.0)
def peck(t):
    k = ease(t / 0.3) * (1 - ease((t - 0.75) / 0.25))
    tap = 0.12 * math.sin(math.pi * min(1.0, max(0.0, (t - 0.32) / 0.12))) + 0.12 * math.sin(math.pi * min(1.0, max(0.0, (t - 0.5) / 0.12)))
    setm("hips", RX(0.30 * k), REST["hips"].translation + Vector((0, 0, -0.03 * k)))
    chain(["chest"] + NECKS + ["head"], [RX(0.0), RX(0.55 * k), RX(0.35 * k + tap), RX(0.15 * k + tap), RX(-0.2 * k), RX(-0.35 * k)], RX(0.30 * k))
    legs_stand()
def head_tilt(t):
    k = ease(t / 0.25) * (1 - ease((t - 0.8) / 0.2))
    setm("hips"); setm("chest")
    chain(NECKS + ["head"], [RX(0), RX(0), RZ(0.15 * k), RZ(0.15 * k), RY(0.45 * k) @ RX(-0.08 * k)])
    legs_stand()
def hop(t):
    crouch = 0.05 * (math.sin(math.pi * min(1, t / 0.3)) if t < 0.3 else 0) + 0.04 * (math.sin(math.pi * (t - 0.75) / 0.25) if t > 0.75 else 0)
    air = 0.13 * math.sin(math.pi * (t - 0.3) / 0.45) if 0.3 <= t <= 0.75 else 0.0
    setm("root", None, REST["root"].translation + Vector((0, 0, air)))
    setm("hips", RX(0.12 * crouch / 0.05), REST["hips"].translation + Vector((0, 0, -crouch + air)))
    for sd, s in SIDES:
        solve_leg(sd, ANK[sd] + Vector((0, 0.03 * (air > 0), air + (0.04 if air > 0 else 0))), 0.5 if air > 0 else 0.0)
        setm(f"wing.{sd}", RY(s * (0.35 * math.sin(math.pi * (t - 0.3) / 0.45) if 0.3 <= t <= 0.75 else 0)))
def talk(t):
    seq = [0, .8, .25, 1, .15, .7, .35, .9, 0]; x = t * (len(seq) - 1); i = int(x); f = x - i
    v = seq[i] + (seq[min(i + 1, len(seq) - 1)] - seq[i]) * ease(f)
    setm("jaw", RX(0.30 * v))
def crest_spread(t):
    k = ease(t / 0.3) * (1 - ease((t - 0.75) / 0.25))
    setm("crest", RX(-0.25 * k), None, 1.0 + 0.25 * k)
def point_wing(t):
    k = ease(t / 0.3) * (1 - ease((t - 0.75) / 0.25))
    setm("wing.L", RZ(0.35 * k) @ RX(-0.25 * k)); setm("wing2.L", RZ(0.35 * k) @ RX(-0.45 * k))
def fan_pose(u_open, shimmer=0.0, t=0.0):
    lift = ease(u_open * 1.8)
    R = RX(math.radians(85) * lift)
    for k, n in enumerate(TRAIN):
        setm(n, R, None, 1.0 - 0.55 * ease(u_open * 2.0))
    for k in range(NCOL):
        d = abs(COLS[k][0]) / SPAN
        u = (u_open - 0.04 - 0.22 * d) / 0.6
        uu = back(u, 1.2) if u > 0 else 0.0
        open_col(k, uu)
        if shimmer:
            bpy.context.view_layer.update()              # pb.matrix is stale until the depsgraph updates
            pb = P[f"fc{k:02d}"]; m = pb.matrix.copy()
            j = Matrix.Rotation(shimmer * 0.035 * math.sin(2 * math.pi * (t * 15) + k * 1.7), 4, nrm)
            pb.matrix = Matrix.Translation(T) @ j @ Matrix.Translation(-T) @ m
    for sd, s in SIDES:
        setm(f"wing.{sd}", RZ(-s * 0.18 * lift) @ RX(0.15 * lift)); setm(f"wing2.{sd}", RX(0.35 * lift))
LID_AX = {}
for sd, s in SIDES:
    gz = Vector((s * math.cos(math.radians(18)), -math.sin(math.radians(18)), 0)).normalized()
    LID_AX[sd] = gz.cross(Vector((0, 0, 1))).normalized()
def blink(t):
    v = math.sin(math.pi * min(1.0, t / 0.8)) if t < 0.8 else 0.0
    for sd, s in SIDES:
        setm(f"lid.{sd}", Matrix.Rotation(-math.radians(120) * v, 3, LID_AX[sd]))

WINGS = [f"{b}.{sd}" for sd, _ in SIDES for b in ("wing", "wing2")]
LEGS = [f"{b}.{sd}" for sd, _ in SIDES for b in ("shin", "tarsus", "toe")]
STAND = ["hips", "chest", *NECKS, "head", *LEGS]          # wings belong to the fan / hop / point clips only
key_clip("idle", 120, idle, STAND)
key_clip("walk", N_WALK, walk, STAND)
key_clip("peck", 40, peck, STAND, loop=False)
key_clip("head_tilt", 45, head_tilt, [*NECKS, "head"], loop=False)
key_clip("hop", 24, hop, ["root", "hips", *LEGS, *[f"wing.{sd}" for sd, _ in SIDES]], loop=False)
key_clip("talk", 16, talk, ["jaw"])
key_clip("blink", 7, blink, ["lid.L", "lid.R"], loop=False)
key_clip("crest_spread", 30, crest_spread, ["crest"], loop=False)
key_clip("point_wing", 30, point_wing, ["wing.L", "wing2.L"], loop=False)
key_clip("fan_open", 40, lambda t: fan_pose(t), TRAIN + FANB + WINGS, loop=False)
key_clip("fan_close", 30, lambda t: fan_pose(1 - t), TRAIN + FANB + WINGS, loop=False)
key_clip("fan_shimmer", 30, lambda t: fan_pose(1.0, 1.0, t), TRAIN + FANB + WINGS)
key_clip("fan_hold", 1, lambda t: fan_pose(1.0), TRAIN + FANB + WINGS, loop=False)
rig.animation_data.action = None
for p in P: p.location = (0, 0, 0); p.rotation_quaternion = (1, 0, 0, 0); p.scale = (1, 1, 1)
bpy.ops.object.mode_set(mode="OBJECT")
for o in (body, fan, *acc):
    for md in o.modifiers: md.show_viewport = True
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "mor.blend"))

# ------------------------------------------------------------------ export
bpy.ops.object.select_all(action="DESELECT")
for o in (rig, body, fan, *acc): o.select_set(True)
bpy.context.view_layer.objects.active = rig
glb = os.path.join(OUT, "mor.glb")
bpy.ops.export_scene.gltf(filepath=glb, use_selection=True, export_format="GLB", export_apply=False, export_animations=True,
                          export_animation_mode="ACTIONS", export_def_bones=False, export_image_format="AUTO", export_force_sampling=True,
                          export_frame_range=False, export_skins=True, export_reset_pose_bones=True,
                          export_optimize_animation_size=True, export_optimize_animation_keep_anim_armature=False)
info = dict(kb=os.path.getsize(glb) // 1024, clips=CLIPS, walk_speed_m_per_s=round(STEP, 3), height_m=0.95, fan_columns=NCOL,
            eye_surface_x=EYE_SURF_X, unweighted=zero)
json.dump(info, open(os.path.join(OUT, "mor_info.json"), "w"), indent=1)
print("MOR " + json.dumps(info), flush=True)
