# train.py - narrow-gauge hill train (Kalka-Shimla style): ZDM diesel loco + N blue/cream coaches with lit interiors and
# sliding platform-side doors. Everything hangs off one empty "TRAIN" (move it along X to run the train) and the custom
# properties on it: doors (0 shut .. 1 open), interior (light level), head (headlight).
#   import train; t = train.build(n_coaches=4, y=4.3, rail_top=-0.345); t.location.x = ...
import bpy, bmesh, math
from mathutils import Vector

V = Vector


def srgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (1.0,)


def mat(name, hexc, rough=0.5, metal=0.0, emit=0.0, ehex=None, coat=0.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = srgb(hexc); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if coat and "Coat Weight" in b.inputs: b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.1
    if emit:
        b.inputs["Emission Color"].default_value = srgb(ehex or hexc); b.inputs["Emission Strength"].default_value = emit
    return m


def grime(m, amount=0.45, scale=6.0):
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 8
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeMapRange"); ramp.inputs["From Min"].default_value = 0.35; ramp.inputs["From Max"].default_value = 0.75
    ramp.inputs["To Min"].default_value = 1.0 - amount; ramp.inputs["To Max"].default_value = 1.0; nt.links.new(nz.outputs["Fac"], ramp.inputs["Value"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1.0
    mx.inputs[6].default_value = b.inputs["Base Color"].default_value
    cm = nt.nodes.new("ShaderNodeCombineColor")
    for i in range(3): nt.links.new(ramp.outputs[0], cm.inputs[i])
    nt.links.new(cm.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    rr = nt.nodes.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = 0.25; rr.inputs["To Max"].default_value = 0.7
    nt.links.new(nz.outputs["Fac"], rr.inputs["Value"]); nt.links.new(rr.outputs[0], b.inputs["Roughness"])
    return m


def cube(name, size, loc, m, parent, coll, bevel=0.0):
    b = bmesh.new(); bmesh.ops.create_cube(b, size=1.0)
    bmesh.ops.scale(b, vec=size, verts=b.verts)
    if bevel:
        bmesh.ops.bevel(b, geom=list(b.edges), offset=bevel, segments=2, affect="EDGES")
    me = bpy.data.meshes.new(name); b.to_mesh(me); b.free(); me.materials.append(m)
    ob = bpy.data.objects.new(name, me); ob.location = loc; ob.parent = parent; coll.objects.link(ob); return ob


def wheel(name, r, w, loc, m, parent, coll):
    b = bmesh.new(); bmesh.ops.create_cone(b, cap_ends=True, segments=20, radius1=r, radius2=r, depth=w)
    me = bpy.data.meshes.new(name); b.to_mesh(me); b.free(); me.materials.append(m)
    ob = bpy.data.objects.new(name, me); ob.location = loc; ob.rotation_euler = (math.pi / 2, 0, 0); ob.parent = parent; coll.objects.link(ob); return ob


def drive(owner, path, ctl, prop, expr):
    d = owner.driver_add(path).driver; d.type = "SCRIPTED"
    v = d.variables.new(); v.name = "p"; v.targets[0].id = ctl; v.targets[0].data_path = '["%s"]' % prop
    d.expression = expr


def roof(name, L, W, z0, rise, m, parent, coll, x0):
    n = 12; verts, faces = [], []
    for i in range(n + 1):
        t = i / n; y = -W / 2 + W * t; z = z0 + rise * math.sin(math.pi * t)
        verts += [(x0 - L / 2, y, z), (x0 + L / 2, y, z)]
    for i in range(n):
        a = 2 * i; faces.append((a, a + 1, a + 3, a + 2))
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me); ob.parent = parent; coll.objects.link(ob)
    so = ob.modifiers.new("t", "SOLIDIFY"); so.thickness = 0.04
    return ob


def build(n_coaches=4, y=4.3, rail_top=-0.345, name="TRAIN"):
    coll = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(coll)
    ctl = bpy.data.objects.new(name, None); coll.objects.link(ctl); ctl.location = (0, y, rail_top)
    ctl["doors"] = 0.0; ctl["interior"] = 1.0; ctl["head"] = 1.0
    blue = mat("coach_blue", "#2b5aa6", 0.35, coat=0.5); cream = mat("coach_cream", "#e6dcc2", 0.4, coat=0.4)
    grey = mat("coach_roof", "#9a9a96", 0.5, metal=0.3); black = mat("under_black", "#151515", 0.6)
    steel = mat("wheel_steel", "#5a5a58", 0.3, metal=1.0); glass = mat("win_glass", "#20262c", 0.05, metal=0.1)
    warm = mat("coach_interior", "#ffd9a0", 0.6, emit=0.45, ehex="#ffc477")
    seat = mat("coach_seat", "#5c3a28", 0.7)
    loco_red = mat("loco_red", "#a72a22", 0.35, coat=0.5)
    for m_ in (blue, cream, grey, loco_red):
        if not m_.get("grimed"): grime(m_); m_["grimed"] = 1
    W, H0, H1 = 2.15, 0.62, 2.75            # body width, floor height above rail top, roof eave height
    x = 0.0
    # ---------------- loco (front at x = 0, running toward -X)
    L = 8.2; cx = x + L / 2
    cube("loco_frame", (L, W, 0.35), (cx, 0, H0 - 0.1), black, ctl, coll)
    cube("loco_hood", (L - 2.6, 1.6, 1.45), (cx + 1.1, 0, H0 + 0.85), loco_red, ctl, coll, bevel=0.06)
    cube("loco_cab", (2.0, W - 0.05, 2.0), (x + 1.4, 0, H0 + 1.1), loco_red, ctl, coll, bevel=0.05)
    cube("loco_cab_band", (2.02, W - 0.03, 0.22), (x + 1.4, 0, H0 + 0.55), cream, ctl, coll)
    cube("loco_hood_band", (L - 2.58, 1.62, 0.18), (cx + 1.1, 0, H0 + 0.3), cream, ctl, coll)
    cube("loco_win", (0.05, 1.5, 0.6), (x + 0.38, 0, H0 + 1.55), glass, ctl, coll)
    hl = cube("loco_headlamp", (0.06, 0.32, 0.32), (x + 0.36, 0, H0 + 2.0), mat("headlamp", "#fff7e0", 0.2, emit=60.0, ehex="#fff2d0"), ctl, coll)
    for sx in (1.3, L - 1.3):
        for sy in (-0.381, 0.381):
            wheel("loco_wheel_%d_%d" % (sx * 10, sy * 1000), 0.38, 0.1, (x + sx, sy, 0.38), steel, ctl, coll)
    sd = bpy.data.lights.new("loco_head", "SPOT"); sd.energy = 4000; sd.spot_size = math.radians(28); sd.spot_blend = 0.4; sd.color = (1.0, 0.96, 0.86)
    sl = bpy.data.objects.new("loco_head", sd); sl.parent = ctl; sl.location = (x + 0.2, 0, H0 + 2.0); sl.rotation_euler = (0, -math.pi / 2, 0)
    coll.objects.link(sl); drive(sd, "energy", ctl, "head", "4000*p")
    x += L + 0.6
    # ---------------- coaches
    CL = 10.6
    for c in range(n_coaches):
        cx = x + CL / 2; nm = "coach%d" % c
        cube(nm + "_frame", (CL, W, 0.3), (cx, 0, H0 - 0.1), black, ctl, coll)
        cube(nm + "_lower", (CL, W, 0.85), (cx, 0, H0 + 0.48), blue, ctl, coll, bevel=0.03)
        cube(nm + "_band", (CL + 0.01, W + 0.01, 0.16), (cx, 0, H0 + 0.95), cream, ctl, coll)
        cube(nm + "_upper", (CL, W, 0.55), (cx, 0, H1 - 0.28), blue, ctl, coll, bevel=0.03)
        roof(nm + "_roof", CL + 0.1, W + 0.1, H1, 0.3, grey, ctl, coll, cx)
        # window band: 8 windows a side, interior glow behind each (dark glass in between = pillars)
        # far wall lit warm (reads as a lit carriage); the platform side stays open so people inside are seen
        cube(nm + "_inner_far", (CL - 0.4, 0.02, 0.62), (cx, (W / 2 - 0.12), H0 + 1.38), warm, ctl, coll)
        cube(nm + "_floor_in", (CL - 0.3, W - 0.2, 0.02), (cx, 0, H0 + 0.07), seat, ctl, coll)
        for side in (-1, 1):
            for k in range(8):
                wx = x + 1.3 + k * (CL - 2.6) / 7
                cube(nm + "_pillar_%d_%d" % (side, k), (0.14, 0.04, 0.62), (wx + 0.55, side * (W / 2 + 0.005), H0 + 1.38), blue, ctl, coll)
                cube(nm + "_bar_%d_%d" % (side, k), (0.9, 0.03, 0.02), (wx, side * (W / 2 + 0.01), H0 + 1.38), black, ctl, coll)
        # seats visible through the windows/doors
        for k in range(6):
            cube(nm + "_seat_%d" % k, (0.45, W - 0.5, 0.45), (x + 1.6 + k * 1.5, 0, H0 + 0.25), seat, ctl, coll)
        # platform-side doors (+Y side faces the platform: the platform is at lower Y, so doors are on side -1)
        for e, dx in (("a", 0.55), ("b", CL - 0.55)):
            dpanel = cube(nm + "_door_" + e, (0.75, 0.05, 1.85), (x + dx, -(W / 2 + 0.03), H0 + 0.95), blue, ctl, coll)
            drive(dpanel, "location", ctl, "doors", "%f + p*0.78*(%d)" % (x + dx, 1 if e == "a" else -1)) if False else None
            fc = dpanel.driver_add("location", 0).driver; fc.type = "SCRIPTED"
            v = fc.variables.new(); v.name = "p"; v.targets[0].id = ctl; v.targets[0].data_path = '["doors"]'
            fc.expression = "%f + p*0.78*(%d)" % (x + dx, 1 if e == "a" else -1)
            cube(nm + "_doorway_" + e, (0.72, 0.02, 1.8), (x + dx, -(W / 2 - 0.06), H0 + 0.95), warm, ctl, coll)
            ld = bpy.data.lights.new(nm + "_doorL_" + e, "AREA"); ld.size = 0.7; ld.energy = 0; ld.color = (1.0, 0.78, 0.5); ld.use_shadow = False
            lo = bpy.data.objects.new(nm + "_doorL_" + e, ld); lo.parent = ctl; lo.location = (x + dx, -(W / 2 - 0.2), H0 + 1.4)
            lo.rotation_euler = (math.pi / 2, 0, 0); coll.objects.link(lo)
            drive(ld, "energy", ctl, "doors", "70*p")
        il = bpy.data.lights.new(nm + "_inside", "AREA"); il.size = CL - 1.0; il.energy = 45; il.color = (1.0, 0.8, 0.55); il.use_shadow = False
        lo = bpy.data.objects.new(nm + "_inside", il); lo.parent = ctl; lo.location = (cx, 0, H1 - 0.1); lo.rotation_euler = (0, 0, 0)
        coll.objects.link(lo); drive(il, "energy", ctl, "interior", "45*p")
        for sx in (1.6, CL - 1.6):
            for sy in (-0.381, 0.381):
                for dw in (-0.35, 0.35):
                    wheel(nm + "_w_%d_%d_%d" % (sx * 10, sy * 1000, dw * 100), 0.3, 0.08, (x + sx + dw, sy, 0.3), steel, ctl, coll)
        x += CL + 0.5
    ctl["length"] = x
    return ctl


if __name__ == "__main__":
    import sys, os
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    t = build()
    t["doors"] = 1.0
    sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE"; sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[1].default_value = 0.15
    cd = bpy.data.cameras.new("c"); cd.lens = 28; cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam
    cam.location = (-6, -6, 1.6); cam.rotation_euler = (V((10, 4.3, 0.8)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "set_stills", "train_test.png")
    bpy.ops.render.render(write_still=True); print("TRAIN OK", t["length"])
