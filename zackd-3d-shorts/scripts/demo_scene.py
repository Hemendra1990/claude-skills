"""Demonstration shot: the tutorials' techniques on an original scene built from primitives.

Nothing here comes from the tutorials' assets. A block figure stands beside a ball on a grid cyclorama; a towel
drops over the ball, arrows point the way, and frost climbs the figure's leg.

  from tutorial 1  cyclorama set, Sun 9.07 / 10.3 deg with a flat world at 11.3, 25 mm camera dolly, depth of field
                   on an Empty at f/1.6, cloth towel with the read collision values, arrows + X on visibility keys
                   (first group hidden from frame 58), Glare + Lens Distortion, EEVEE 100 samples, motion blur
  from tutorial 2  vertex-colour mask + Empty-driven wipe (frost), the Empty keyed at frames 40 and 70

Run:

    blender -b --python demo_scene.py -- OUT_DIR                 build, check, save OUT_DIR/zd_demo.blend
    blender -b --python demo_scene.py -- OUT_DIR --stills        also render frames 36, 60, 84 at full size
    blender -b --python demo_scene.py -- OUT_DIR --anim 50       also render all frames at 50 % and make an mp4
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import bmesh
from mathutils import Matrix, Vector

import zd_compat as zc
import scene_setup
import animation_helpers as ah
import create_camera as cc
import lighting_setup as ls
import material_setup as ms
import graphics as gx
import simulation as sim
import compositing as comp
import render_setup as rs

FRAMES = 96                      # 4 s at 24 fps
STILL_FRAMES = (36, 60, 84)      # arrows in place; frost climbing; frost done and the down arrow on
BALL_AT = Vector((0.55, 0.0, 0.42))
FIGURE_AT = Vector((-0.8, 1.0, 0.0))


# ---------------------------------------------------------------- set

def grid_material(name="ZD Grid", base_hex="#2F62D6", line_hex="#BBD4FF", cell=0.8, line=0.035, roughness=0.826):
    """Blue floor with pale grid lines, drawn from UVs measured in metres.

    Stand-in for the BlenderKit "Blueprint Grid" material used in tutorial 1, whose node group was never opened.
    Roughness 0.826 is the value the tutorial sets on its floor.
    """
    m = ms.principled(name, base_hex, roughness=roughness)
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    uv = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uv.outputs["UV"], sep.inputs["Vector"])
    hits = []
    for axis in ("X", "Y"):
        mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 1.0 / cell
        fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "FRACT"
        lt = nt.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = line
        nt.links.new(sep.outputs[axis], mul.inputs[0])
        nt.links.new(mul.outputs[0], fr.inputs[0])
        nt.links.new(fr.outputs[0], lt.inputs[0])
        hits.append(lt.outputs[0])
    either = nt.nodes.new("ShaderNodeMath"); either.operation = "MAXIMUM"
    nt.links.new(hits[0], either.inputs[0])
    nt.links.new(hits[1], either.inputs[1])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    fac = [s for s in mix.inputs if s.name == "Factor" and s.enabled][0]
    a = [s for s in mix.inputs if s.name == "A" and s.enabled][0]
    b = [s for s in mix.inputs if s.name == "B" and s.enabled][0]
    a.default_value = zc.hex_rgba(base_hex)
    b.default_value = zc.hex_rgba(line_hex)
    nt.links.new(either.outputs[0], fac)
    nt.links.new([s for s in mix.outputs if s.enabled][0], p.inputs["Base Color"])
    return m


def cyclorama(width=24.0, front=-10.0, wall_y=6.0, height=10.0, radius=3.0, segments=7):
    """Floor that curves up into a back wall, so there is no visible corner.

    Tutorial 1 builds this by extruding a plane's edge up and bevelling the corner (width 5.73 m, 7 segments).
    Here the same profile is swept directly, with UVs in metres so the grid stays square round the bend.
    """
    profile = [(front, 0.0), (wall_y - radius, 0.0)]
    for i in range(1, segments + 1):
        ang = -math.pi / 2 + (math.pi / 2) * i / segments
        profile.append((wall_y - radius + radius * math.cos(ang), radius + radius * math.sin(ang)))
    profile.append((wall_y, height))
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    rows, dist = [], 0.0
    for i, (y, z) in enumerate(profile):
        if i:
            py, pz = profile[i - 1]
            dist += math.hypot(y - py, z - pz)
        rows.append((bm.verts.new((-width / 2, y, z)), bm.verts.new((width / 2, y, z)), dist))
    for (l0, r0, d0), (l1, r1, d1) in zip(rows, rows[1:]):
        face = bm.faces.new((l0, r0, r1, l1))
        for loop, uv in zip(face.loops, ((0.0, d0), (width, d0), (width, d1), (0.0, d1))):
            loop[uv_layer].uv = uv
        face.smooth = True
    me = bpy.data.meshes.new("Cyclorama")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("Cyclorama", me)
    zc.link_object(ob)
    ms.assign(ob, grid_material())
    return ob


# ---------------------------------------------------------------- cast (original, from primitives)

def _ring_cylinder(name, radius, height, location, rings=12, segments=24):
    """Cylinder with edge rings up its length, so a painted mask and a travelling wipe have vertices to follow.
    Rings only: subdividing the faces instead would leave each one flat and the limb would look faceted."""
    bm = bmesh.new()
    loops = []
    for k in range(rings + 1):
        z = height * k / rings
        loops.append([bm.verts.new((radius * math.cos(2 * math.pi * i / segments),
                                    radius * math.sin(2 * math.pi * i / segments), z)) for i in range(segments)])
    for lower, upper in zip(loops, loops[1:]):
        for i in range(segments):
            j = (i + 1) % segments
            bm.faces.new((lower[i], lower[j], upper[j], upper[i])).smooth = True
    bm.faces.new(list(reversed(loops[0])))
    bm.faces.new(loops[-1])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    zc.link_object(ob)
    ob.location = location
    return ob


def block_figure(name="Figure", location=(0, 0, 0)):
    """A plain standing figure joined from primitives: two legs, boots, a torso, arms and a head. Faces -Y.
    Its origin is on the floor between the feet."""
    parts = []

    def add(op, **kw):
        op(**kw)
        parts.append(bpy.context.object)
        return bpy.context.object

    for x in (-0.13, 0.13):
        parts.append(_ring_cylinder("leg", 0.09, 0.85, (x, 0, 0.08)))
        boot = add(bpy.ops.mesh.primitive_cube_add, size=1.0, location=(x, -0.05, 0.05))
        boot.scale = (0.2, 0.32, 0.1)
    torso = add(bpy.ops.mesh.primitive_uv_sphere_add, radius=1.0, segments=48, ring_count=24, location=(0, 0, 1.22))
    torso.scale = (0.25, 0.17, 0.4)
    for x, lean in ((-0.33, 12), (0.33, -12)):
        arm = add(bpy.ops.mesh.primitive_cylinder_add, radius=0.06, depth=0.62, vertices=24, location=(x, 0, 1.2))
        arm.rotation_euler = (0, math.radians(lean), 0)
    add(bpy.ops.mesh.primitive_uv_sphere_add, radius=0.15, segments=48, ring_count=24, location=(0, 0, 1.77))

    for o in bpy.context.view_layer.objects:
        o.select_set(o in parts)
    bpy.context.view_layer.objects.active = torso
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    bpy.ops.object.join()
    fig = bpy.context.object
    fig.name = name
    bpy.context.scene.cursor.location = (0, 0, 0)
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    bpy.ops.object.shade_smooth()
    for mod_name, angle in (("Smooth by Angle", 40),):
        try:
            bpy.ops.object.shade_auto_smooth(angle=math.radians(angle))     # keeps the boots' corners crisp
        except (AttributeError, RuntimeError, TypeError):
            pass
    ms.assign(fig, ms.principled("Figure Clay", "#B5561F", roughness=0.62))
    fig.location = location
    return fig


def ball(location, radius=0.42):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, segments=48, ring_count=24, location=location)
    ob = bpy.context.object
    ob.name = "Ball"
    for poly in ob.data.polygons:
        poly.use_smooth = True
    ms.assign(ob, ms.principled("Ball Green", "#2E7A3B", roughness=1.0))   # tutorial 1 sets its animal to roughness 1
    return ob


# ---------------------------------------------------------------- build

def build(out_dir):
    scene = zc.new_file()
    seq_dir = os.path.join(out_dir, "render sequence", "scene 1")
    scene_setup.setup_shot("T1_EEVEE", FRAMES, out_dir=seq_dir)

    # set and light (tutorial 1: 9:10 to 16:22)
    cyclorama()
    ls.recipe_flat_bright(sun_rotation_deg=(48, 0, 28))

    # cast
    fig = block_figure(location=FIGURE_AT)
    target = ball(BALL_AT)

    # a little body motion in the hand-keyed style: a lean toward the ball, a hold, and back
    ah.key_transform(fig, 1, rotation=(0, 0, math.radians(-20)))
    ah.key_transform(fig, 24, rotation=(0, math.radians(7), math.radians(-34)))
    ah.hold(fig, 24, 60, paths=("rotation_euler",))
    ah.key_transform(fig, 78, rotation=(0, 0, math.radians(-24)))

    # frost wipe (tutorial 2 part 1: 40:36 to 56:27). Mask: the figure's +X leg below the knee.
    ms.paint_vertex_mask(fig, lambda co: co.x > 0.0 and co.z < 0.5)
    frost = zc.new_empty("frost bite", (FIGURE_AT.x, FIGURE_AT.y, 0.4), size=0.3)
    frost.rotation_euler = (0, math.radians(90), 0)       # local X points down, so raising the empty raises the edge
    ms.layered_effect_material(fig, [dict(driver=frost, lo=0.458, hi=0.815, shader="frost", masked=True)])
    ah.key_transform(frost, 40, location=(FIGURE_AT.x, FIGURE_AT.y, 0.4))
    ah.key_transform(frost, 70, location=(FIGURE_AT.x, FIGURE_AT.y, 1.45))
    ah.parent_keep_transform(frost, fig)                  # part 6 lesson: the mask slips unless it rides the character

    # towel (tutorial 1: 1:34:32 to 1:46:53). Finish first, then bake, so the cache is not flagged outdated.
    sim.add_collider(target, friction=80.0)
    towel = sim.cloth_towel(location=(BALL_AT.x, BALL_AT.y, 1.25), size=(1.25, 0.9), cuts=22,
                            sim_start=20, sim_end=FRAMES)
    ms.assign(towel, ms.principled("Towel", "#C9A63A", roughness=0.9))
    sim.finish_cloth(towel)
    sim.bake_all(scene)
    ah.visibility_keys(towel, [(19, None)])               # hidden until its cue, as the tutorial does at 89 / 90

    # arrows and X (tutorial 1: 1:59:46 to 2:19:12)
    behind = gx.make_arrow("Arrow Behind", rotation_z_deg=0.0, glow=True)
    gx.slide(behind, 0, 24, (BALL_AT.x - 2.3, BALL_AT.y, 0.02), (BALL_AT.x - 1.05, BALL_AT.y, 0.02),
             49, 56, (BALL_AT.x - 6.0, BALL_AT.y, 0.02))       # exits well outside the frame
    front = gx.make_arrow("Arrow Front", rotation_z_deg=90.0, glow=False)
    gx.add_x_mark(front, offset=(0.0, 0.0, 0.5))
    gx.slide(front, 2, 25, (BALL_AT.x, BALL_AT.y - 2.4, 0.02), (BALL_AT.x, BALL_AT.y - 1.15, 0.02),
             49, 56, (BALL_AT.x + 5.0, BALL_AT.y - 1.15, 0.02))
    for a in (behind, front):
        gx.show_only(a, [(None, 57)])                     # the tutorial's own frames: on to 57, off from 58

    down = gx.make_arrow("Arrow Down", scale=0.24, glow=True)
    # stand it up facing the camera and point it down: arrow +X -> world -Z, its top face -> world -Y
    down.rotation_euler = Matrix(((0, 1, 0), (0, 0, -1), (-1, 0, 0))).to_euler("XYZ")
    down.location = (BALL_AT.x, BALL_AT.y - 0.5, 1.55)
    gx.bob(down, (66, 73, 80, 86, 92), amplitude=0.1)
    gx.show_only(down, [(66, 92)])

    # camera (tutorial 1: 25 mm, dollies only, depth of field on an Empty at f/1.6)
    focus = zc.new_empty("Focus", (BALL_AT.x, BALL_AT.y, 0.6), size=0.2)
    cam = cc.add_camera(lens=25.0, clip=(0.1, 100.0))
    look = (0.0, 0.3, 0.75)
    cc.dolly_keys(cam, [(1, (0.6, -6.4, 4.2)), (40, (-0.4, -4.6, 1.5)), (62, (-0.4, -4.6, 1.5)),
                        (FRAMES, (1.3, -3.3, 1.25))], look_at=look)
    cc.focus_on(cam, focus, fstop=1.6)

    # finish (tutorial 1: 2:22:56 to 2:25:14)
    comp.glow_and_lens(scene)

    os.makedirs(out_dir, exist_ok=True)
    blend = os.path.join(out_dir, "zd_demo.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    zc.log("saved %s" % blend)
    return scene, seq_dir


def main(argv):
    if not argv:
        print(__doc__)
        return 1
    out_dir = os.path.abspath(os.path.expanduser(argv[0]))
    scene, seq_dir = build(out_dir)
    problems = rs.preflight(scene, expect_fps=24)
    clean = rs.report(problems)
    if "--stills" in argv:
        for f in STILL_FRAMES:
            zc.log("still: %s" % rs.render_still(f, os.path.join(out_dir, "still_%03d.png" % f), scene))
    if "--anim" in argv:
        pct = int(argv[argv.index("--anim") + 1])
        rs.render_animation(scene, force=not clean, percentage=pct)
        zc.log("video: %s" % rs.sequence_to_mp4(seq_dir, os.path.join(out_dir, "zd_demo_preview.mp4"), fps=24))
    return 0


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    try:
        code = main(args)
    except zc.ZDError as e:
        zc.log("ERROR: %s" % e)
        code = 2
    if code:
        sys.exit(code)
