"""End-to-end verification scene for the cute-3d-modeling skill (Blender 5.2).

Exercises all 5 modeling families from SKILL.md:
  1. Plump Bevel Hard-Surface (L-room, floor planks, trim caps, desk, riser, monitor, keyboard, shelf, outlet, window/blinds)
  2. Cushion/Ceramic/Plush (chair seat/back, Mr. Whiskers, Boba plushie, mug, flower pot & petals, book covers, egg rug)
  3. Round-Cube & Quad-Circle Hole (desktop speakers with circular driver cones, pegboard grid)
  4. Capped Curve Tubes (power cords, hanging plant vines, mug handle, whiskers)
  5. Cleaned 3D Text (COZY wall sign with remove_doubles)
"""

from __future__ import annotations

import math
import subprocess
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Vector

SKILL_SCRIPTS = Path("/Volumes/Learning/GeminiBlenderAsset/.agents/skills/cute-3d-modeling/scripts")
sys.path.insert(0, str(SKILL_SCRIPTS))

import audit_mesh  # noqa: E402
import cute_kit as ck  # noqa: E402


OUT_DIR = Path("/Volumes/Learning/GeminiBlenderAsset/demo/out")
DIAG_DIR = OUT_DIR / "diagnostic_angles"


def build_palette() -> dict[str, bpy.types.Material]:
    return {
        "wall": ck.pastel_material("Mat_Wall", "#F2E1EB", roughness=0.86, secondary_hex="#E5D1E4", gradient_axis="Z"),
        "wood": ck.pastel_material("Mat_Wood", "#DDA579", roughness=0.72, wood_grain=True),
        "wood_dark": ck.pastel_material("Mat_WoodDark", "#C98D63", roughness=0.75, wood_grain=True),
        "lavender": ck.pastel_material("Mat_Lavender", "#D2AFE8", roughness=0.68),
        "lavender_deep": ck.pastel_material("Mat_LavenderDeep", "#B68AD8", roughness=0.68),
        "cream": ck.pastel_material("Mat_Cream", "#F7EFEA", roughness=0.78),
        "sky": ck.pastel_material("Mat_SkyBlue", "#87C0DE", roughness=0.70),
        "rose": ck.pastel_material("Mat_Rose", "#DF9699", roughness=0.78),
        "sage": ck.pastel_material("Mat_Sage", "#95C77F", roughness=0.80, secondary_hex="#BAE0A4", gradient_axis="Z"),
        "soil": ck.pastel_material("Mat_Soil", "#7E5D4E", roughness=0.92),
        "coffee": ck.pastel_material("Mat_Coffee", "#5C3D2E", roughness=0.30),
        "yolk": ck.pastel_material("Mat_Yolk", "#F7C55D", roughness=0.72),
        "charcoal": ck.pastel_material("Mat_Charcoal", "#3B313E", roughness=0.60),
        "metal": ck.pastel_material("Mat_Metal", "#DCD9E2", roughness=0.38, metallic=0.78),
        "screen": ck.pastel_material("Mat_Screen", "#B9A7F5", roughness=0.40, secondary_hex="#FFD5E8", gradient_axis="Z", emission_strength=1.15),
        "sky_window": ck.pastel_material("Mat_WindowSky", "#BBD3F5", roughness=0.35, emission_strength=0.65),
    }


def build_room(mats: dict[str, bpy.types.Material], coll: bpy.types.Collection) -> bpy.types.Object:
    shell = ck.make_l_room_shell(
        name="Room_Shell",
        width=4.2,
        depth=4.2,
        height=2.9,
        thickness=0.18,
        bevel_width=0.025,
        collection=coll,
    )
    ck.assign_material(shell, mats["wall"])

    planks = ck.make_floor_planks(
        name="Floor_Planks",
        width=4.16,
        depth=4.16,
        rows=10,
        cols=3,
        gap=0.012,
        thickness=0.032,
        bevel_width=0.005,
        z=0.0,
        collection=coll,
    )
    ck.assign_material(planks, mats["wood"])

    # Wooden top cornice trim caps & bottom baseboard trim
    cap_back = ck.make_box("Room_Cap_Back", (4.54, 0.28, 0.13), (0.0, 2.19, 2.86), bottom_origin=True, collection=coll)
    ck.add_plump_bevel(cap_back, width=0.028, segments=4, profile=0.32)
    ck.assign_material(cap_back, mats["wood_dark"])

    cap_left = ck.make_box("Room_Cap_Left", (0.28, 4.54, 0.13), (-2.19, 0.0, 2.86), bottom_origin=True, collection=coll)
    ck.add_plump_bevel(cap_left, width=0.028, segments=4, profile=0.32)
    ck.assign_material(cap_left, mats["wood_dark"])

    base_back = ck.make_box("Baseboard_Back", (4.18, 0.04, 0.11), (0.0, 2.08, 0.032), bottom_origin=True, collection=coll)
    ck.add_plump_bevel(base_back, width=0.008, segments=3)
    ck.assign_material(base_back, mats["cream"])

    base_left = ck.make_box("Baseboard_Left", (0.04, 4.18, 0.11), (-2.08, 0.0, 0.032), bottom_origin=True, collection=coll)
    ck.add_plump_bevel(base_left, width=0.008, segments=3)
    ck.assign_material(base_left, mats["cream"])

    return planks


def build_egg_rug(floor_top: bpy.types.Object, mats: dict[str, bpy.types.Material], coll: bpy.types.Collection) -> None:
    # Organic 8-vertex egg white profile extruded and SubD'd
    pts = [
        (-0.78, -0.45), (-0.15, -0.68), (0.65, -0.58), (0.90, -0.05),
        (0.75, 0.56), (0.10, 0.72), (-0.58, 0.62), (-0.88, 0.12),
    ]
    bm = bmesh.new()
    verts_b = [bm.verts.new((x, y, 0.0)) for x, y in pts]
    f_bot = bm.faces.new(verts_b)
    bmesh.ops.inset_region(bm, faces=[f_bot], thickness=0.22)
    ext = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
    top_verts = [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=top_verts, vec=(0.0, 0.0, 0.028))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("Egg_Rug_White")
    bm.to_mesh(mesh)
    bm.free()

    rug = bpy.data.objects.new("Egg_Rug_White", mesh)
    ck.link_to_collection(rug, coll)
    ck.add_cushion_subd(rug, levels=2)
    ck.assign_material(rug, mats["cream"])
    ck.place_on(rug, floor_top, x=0.08, y=-0.12, rel_xy=True, sink=0.001)

    yolk = ck.make_round_cube("Egg_Rug_Yolk", size=(0.50, 0.48, 0.045), cuts=3, roundness=0.9, collection=coll)
    ck.assign_material(yolk, mats["yolk"])
    ck.place_on(yolk, rug, x=0.14, y=-0.06, rel_xy=True, sink=0.008)


def build_standing_desk(floor_top: bpy.types.Object, mats: dict[str, bpy.types.Material], coll: bpy.types.Collection) -> bpy.types.Object:
    desk_top = ck.make_box("Desk_Top", (1.86, 0.84, 0.08), (0.15, 1.56, 0.72), bottom_origin=True, collection=coll)
    ck.add_plump_bevel(desk_top, width=0.018, segments=4)
    ck.assign_material(desk_top, mats["wood"])

    floor_z = ck.world_bbox(floor_top)[1].z
    for side, sx in (("L", -0.74), ("R", 0.74)):
        lx = 0.15 + sx
        foot = ck.make_box(f"Desk_Foot_{side}", (0.11, 0.66, 0.045), (lx, 1.56, floor_z - 0.001), bottom_origin=True, collection=coll)
        ck.add_plump_bevel(foot, width=0.012, segments=3)
        ck.assign_material(foot, mats["cream"])

        outer = ck.make_box(f"Desk_LegOuter_{side}", (0.085, 0.085, 0.39), (lx, 1.56, floor_z + 0.04), bottom_origin=True, collection=coll)
        ck.add_plump_bevel(outer, width=0.01, segments=3)
        ck.assign_material(outer, mats["cream"])

        inner = ck.make_box(f"Desk_LegInner_{side}", (0.062, 0.062, 0.34), (lx, 1.56, floor_z + 0.40), bottom_origin=True, collection=coll)
        ck.add_plump_bevel(inner, width=0.008, segments=3)
        ck.assign_material(inner, mats["metal"])

    return desk_top


def build_desk_setup(desk_top: bpy.types.Object, mats: dict[str, bpy.types.Material], coll: bpy.types.Collection) -> None:
    # Monitor riser
    riser_top = ck.make_box("Monitor_Riser_Top", (0.82, 0.24, 0.032), (0, 0, 0), collection=coll)
    ck.add_plump_bevel(riser_top, width=0.009, segments=3)
    ck.assign_material(riser_top, mats["wood_dark"])

    riser_leg_l = ck.make_box("Monitor_Riser_Leg_L", (0.036, 0.21, 0.075), (0, 0, 0), collection=coll)
    ck.add_plump_bevel(riser_leg_l, width=0.008, segments=3)
    ck.assign_material(riser_leg_l, mats["wood_dark"])
    ck.place_on(riser_leg_l, desk_top, x=-0.18, y=0.22, rel_xy=True)

    riser_leg_r = ck.make_box("Monitor_Riser_Leg_R", (0.036, 0.21, 0.075), (0, 0, 0), collection=coll)
    ck.add_plump_bevel(riser_leg_r, width=0.008, segments=3)
    ck.assign_material(riser_leg_r, mats["wood_dark"])
    ck.place_on(riser_leg_r, desk_top, x=0.18, y=0.22, rel_xy=True)

    ck.place_on(riser_top, riser_leg_l, x=0.0, y=0.0, rel_xy=False)
    riser_top.location.x = 0.5 * (riser_leg_l.location.x + riser_leg_r.location.x)
    riser_top.location.y = riser_leg_l.location.y
    bpy.context.view_layer.update()

    # Chunky-chin monitor
    mon_base = ck.make_box("Monitor_StandBase", (0.20, 0.16, 0.018), (0, 0, 0), collection=coll)
    ck.add_plump_bevel(mon_base, width=0.006, segments=3)
    ck.assign_material(mon_base, mats["lavender"])
    ck.place_on(mon_base, riser_top, x=0.0, y=0.05, rel_xy=True)

    mon_neck = ck.make_box("Monitor_StandNeck", (0.065, 0.035, 0.15), (0, 0, 0), collection=coll)
    ck.add_plump_bevel(mon_neck, width=0.008, segments=3)
    ck.assign_material(mon_neck, mats["lavender"])
    ck.place_on(mon_neck, mon_base, x=0.0, y=0.20, rel_xy=True, sink=0.004)

    mon_body = ck.make_box("Monitor_Body", (0.64, 0.062, 0.41), (0, 0, 0), collection=coll)
    ck.add_plump_bevel(mon_body, width=0.014, segments=4)
    ck.assign_material(mon_body, mats["lavender"])
    ck.place_on(mon_body, riser_top, x=0.0, y=-0.02, rel_xy=True)
    mon_body.location.z += 0.09  # lift onto neck

    # Screen panel (slightly higher than center for chunky bottom chin)
    screen = ck.make_box("Monitor_Screen", (0.57, 0.016, 0.32), (0, 0, 0), collection=coll)
    ck.add_plump_bevel(screen, width=0.004, segments=2)
    ck.assign_material(screen, mats["screen"])
    bpy.context.view_layer.update()
    bmin, bmax, bctr, _ = ck.world_bbox(mon_body)
    screen.location = Vector((bctr.x, bmin.y + 0.004, bctr.z + 0.015 - 0.16))

    # Desk pad + cute keyboard
    pad = ck.make_box("Table_Pad", (0.76, 0.36, 0.010), (0, 0, 0), collection=coll)
    ck.add_plump_bevel(pad, width=0.004, segments=3)
    ck.assign_material(pad, mats["lavender_deep"])
    ck.place_on(pad, desk_top, x=-0.02, y=-0.18, rel_xy=True)

    kb_tray = ck.make_box("Keyboard_Tray", (0.38, 0.15, 0.024), (0, 0, 0), collection=coll)
    ck.add_plump_bevel(kb_tray, width=0.008, segments=3)
    ck.assign_material(kb_tray, mats["lavender"])
    ck.place_on(kb_tray, pad, x=-0.05, y=0.02, rel_xy=True)

    # 4x10 arrayed cute keys built cleanly in one bmesh
    kb_bm = bmesh.new()
    rows, cols = 4, 10
    key_w, key_d, key_h = 0.027, 0.025, 0.015
    gap = 0.006
    total_w = cols * key_w + (cols - 1) * gap
    total_d = rows * key_d + (rows - 1) * gap
    for r in range(rows):
        for c in range(cols):
            # Spacebar merge in front row
            if r == 0 and c in (3, 4, 5, 6):
                if c != 3:
                    continue
                w = key_w * 4 + gap * 3
                cx = -total_w * 0.5 + c * (key_w + gap) + w * 0.5
            else:
                w = key_w
                cx = -total_w * 0.5 + c * (key_w + gap) + w * 0.5
            cy = -total_d * 0.5 + r * (key_d + gap) + key_d * 0.5
            ret = bmesh.ops.create_cube(kb_bm, size=1.0)
            verts = ret["verts"]
            # Taper top face slightly smaller like real keycaps
            for v in verts:
                if v.co.z > 0:
                    v.co.x *= 0.80
                    v.co.y *= 0.80
            bmesh.ops.scale(kb_bm, vec=(w, key_d, key_h), verts=verts)
            bmesh.ops.translate(kb_bm, vec=(cx, cy, key_h * 0.5), verts=verts)
    bmesh.ops.recalc_face_normals(kb_bm, faces=kb_bm.faces)
    kb_mesh = bpy.data.meshes.new("Keyboard_Keys")
    kb_bm.to_mesh(kb_mesh)
    kb_bm.free()
    kb_keys = bpy.data.objects.new("Keyboard_Keys", kb_mesh)
    ck.link_to_collection(kb_keys, coll)
    ck.add_plump_bevel(kb_keys, width=0.003, segments=2)
    ck.assign_material(kb_keys, mats["cream"])
    ck.place_on(kb_keys, kb_tray, x=0.0, y=0.0, rel_xy=True, sink=0.002)

    # Family 3: Pair of Round-Cube Speakers with Quad-Circle recessed driver cones
    for side, rx in (("L", -0.31), ("R", 0.31)):
        spk = ck.make_round_cube(f"Speaker_{side}", radius=0.068, size=(0.135, 0.13, 0.145), cuts=4, roundness=0.80, collection=coll)
        # Flatten bottom and carve quad-circle driver cone on front (-Y) face
        bm = bmesh.new()
        bm.from_mesh(spk.data)
        bm.faces.ensure_lookup_table()
        for v in bm.verts:
            if v.co.z < 0.014:
                v.co.z = 0.0
        front_faces = [
            f for f in bm.faces
            if f.normal.y < -0.60 and abs(f.calc_center_median().x) < 0.042 and 0.030 < f.calc_center_median().z < 0.115
        ]
        ck.cut_quad_circle_hole(bm, front_faces, radius=0.036, guard_inset=0.004, extrude_depth=-0.020, delete_inner=False)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(spk.data)
        bm.free()
        ck.set_smooth_shading(spk, auto_angle_deg=35.0)
        ck.assign_material(spk, mats["lavender_deep"])
        ck.place_on(spk, desk_top, x=rx, y=0.20, rel_xy=True)

        dome = ck.make_round_cube(f"Speaker_Dome_{side}", radius=0.018, size=(0.034, 0.020, 0.034), cuts=3, roundness=0.95, bottom_origin=False, collection=coll)
        ck.assign_material(dome, mats["cream"])
        sb_min, sb_max, sb_ctr, _ = ck.world_bbox(spk)
        dome.location = Vector((sb_ctr.x, sb_min.y + 0.020, sb_ctr.z))

    # Coffee Mug (Family 2 + 4)
    mug = ck.make_vessel_from_profile("Coffee_Mug", width=0.085, depth=0.085, height=0.095, wall_thickness=0.012, subd_levels=2, collection=coll)
    ck.assign_material(mug, mats["sky"])
    ck.place_on(mug, desk_top, x=-0.30, y=-0.16, rel_xy=True)

    m_min, m_max, m_ctr, _ = ck.world_bbox(mug)
    handle = ck.make_cord(
        "Coffee_Mug_Handle",
        points=[
            (m_min.x + 0.008, m_ctr.y, m_max.z - 0.020),
            (m_min.x - 0.032, m_ctr.y, m_max.z - 0.022),
            (m_min.x - 0.032, m_ctr.y, m_min.z + 0.022),
            (m_min.x + 0.008, m_ctr.y, m_min.z + 0.020),
        ],
        radius=0.009,
        collection=coll,
    )
    ck.assign_material(handle, mats["sky"])

    coffee_disk = ck.make_round_cube("Coffee_Liquid", size=(0.068, 0.068, 0.012), cuts=2, roundness=0.9, collection=coll)
    ck.assign_material(coffee_disk, mats["coffee"])
    coffee_disk.location = Vector((m_ctr.x, m_ctr.y, m_max.z - 0.024))

    # Flower Pot + Flowers (Family 2 + 4)
    pot = ck.make_vessel_from_profile("Flower_Pot", width=0.14, depth=0.14, height=0.14, wall_thickness=0.016, subd_levels=2, collection=coll)
    ck.assign_material(pot, mats["rose"])
    ck.place_on(pot, desk_top, x=0.39, y=-0.06, rel_xy=True)

    p_min, p_max, p_ctr, _ = ck.world_bbox(pot)
    soil = ck.make_round_cube("Flower_Soil", size=(0.115, 0.115, 0.03), cuts=2, roundness=0.95, collection=coll)
    ck.assign_material(soil, mats["soil"])
    soil.location = Vector((p_ctr.x, p_ctr.y, p_max.z - 0.042))

    flower_specs = [
        ((0.0, 0.0, 0.14), (0.12, -0.05, 0.0), "yolk"),
        ((-0.032, 0.022, 0.11), (-0.25, -0.18, 0.5), "rose"),
        ((0.034, -0.018, 0.12), (0.20, 0.25, -0.4), "cream"),
    ]
    for idx, (offset, rot_rad, petal_mat) in enumerate(flower_specs, start=1):
        base_pt = Vector((p_ctr.x, p_ctr.y, p_max.z - 0.025))
        head_pt = base_pt + Vector(offset)
        mid_pt = (base_pt + head_pt) * 0.5 + Vector((offset[0] * 0.35, offset[1] * 0.35, 0.01))
        stem = ck.make_cord(f"Flower_Stem_{idx}", [base_pt, mid_pt, head_pt], radius=0.0055, collection=coll)
        ck.assign_material(stem, mats["sage"])

        head = ck.make_round_cube(f"Flower_Head_{idx}", size=(0.034, 0.034, 0.024), cuts=2, roundness=0.95, bottom_origin=False, collection=coll)
        head.location = head_pt
        ck.assign_material(head, mats["yolk"] if petal_mat != "yolk" else mats["cream"])

        for p_idx in range(5):
            ang = p_idx * (2 * math.pi / 5.0)
            petal = ck.make_round_cube(f"Flower_{idx}_Petal_{p_idx}", size=(0.032, 0.022, 0.012), cuts=2, roundness=0.9, bottom_origin=False, collection=coll)
            petal_off = Euler(rot_rad, "XYZ").to_matrix() @ Vector((math.cos(ang) * 0.025, math.sin(ang) * 0.025, 0.0))
            petal.location = head_pt + petal_off
            petal.rotation_euler = Euler((rot_rad[0], rot_rad[1], ang), "XYZ")
            ck.assign_material(petal, mats[petal_mat])


def build_mr_whiskers(mats: dict[str, bpy.types.Material], coll: bpy.types.Collection) -> None:
    riser = bpy.data.objects["Monitor_Riser_Top"]
    body = ck.make_round_cube("Mr_Whiskers_Body", size=(0.115, 0.095, 0.092), cuts=3, roundness=0.88, collection=coll)
    ck.assign_material(body, mats["cream"])
    ck.place_on(body, riser, x=-0.34, y=-0.06, rel_xy=True)

    b_min, b_max, b_ctr, _ = ck.world_bbox(body)
    for side, sx in (("L", -0.026), ("R", 0.026)):
        eye = ck.make_round_cube(f"Mr_Whiskers_Eye_{side}", size=(0.015, 0.014, 0.020), cuts=2, roundness=0.95, bottom_origin=False, collection=coll)
        eye.location = Vector((b_ctr.x + sx, b_min.y + 0.004, b_ctr.z + 0.008))
        ck.assign_material(eye, mats["charcoal"])

        ear = ck.make_round_cube(f"Mr_Whiskers_Ear_{side}", size=(0.028, 0.022, 0.034), cuts=2, roundness=0.72, bottom_origin=False, collection=coll)
        ear.location = Vector((b_ctr.x + sx * 1.35, b_ctr.y + 0.005, b_max.z - 0.005))
        ear.rotation_euler = Euler((0.0, math.radians(-16 if sx < 0 else 16), 0.0), "XYZ")
        ck.assign_material(ear, mats["cream"])

        sgn = -1.0 if sx < 0 else 1.0
        for w_i, dz in enumerate((-0.008, 0.006), start=1):
            whisker = ck.make_cord(
                f"Mr_Whiskers_Whisker_{side}_{w_i}",
                [
                    (b_ctr.x + sgn * 0.044, b_min.y + 0.018, b_ctr.z - 0.004 + dz),
                    (b_ctr.x + sgn * 0.064, b_min.y + 0.015, b_ctr.z - 0.005 + dz * 1.4),
                    (b_ctr.x + sgn * 0.082, b_min.y + 0.018, b_ctr.z - 0.009 + dz * 1.8),
                ],
                radius=0.0025,
                collection=coll,
            )
            ck.assign_material(whisker, mats["charcoal"])


def build_chair(floor_top: bpy.types.Object, mats: dict[str, bpy.types.Material], coll: bpy.types.Collection) -> None:
    # Swivel chair angled slightly toward camera so desk stays visible
    cx, cy = 0.24, 0.72
    yaw = math.radians(-38.0)
    floor_z = ck.world_bbox(floor_top)[1].z

    hub = ck.make_round_cube("Chair_Hub", size=(0.10, 0.10, 0.34), cuts=2, roundness=0.65, collection=coll)
    hub.location = Vector((cx, cy, floor_z + 0.09))
    ck.assign_material(hub, mats["cream"])

    for i in range(5):
        ang = yaw + i * (2 * math.pi / 5.0)
        dx, dy = math.cos(ang), math.sin(ang)
        leg = ck.make_box(f"Chair_Leg_{i+1}", (0.30, 0.045, 0.042), (cx + dx * 0.16, cy + dy * 0.16, floor_z + 0.048), bottom_origin=True, collection=coll)
        leg.rotation_euler = Euler((0.0, -0.14, ang), "XYZ")
        ck.add_plump_bevel(leg, width=0.012, segments=3)
        ck.assign_material(leg, mats["cream"])

        wheel = ck.make_round_cube(f"Chair_Wheel_{i+1}", size=(0.052, 0.042, 0.052), cuts=2, roundness=0.85, collection=coll)
        wheel.location = Vector((cx + dx * 0.29, cy + dy * 0.29, floor_z - 0.001))
        ck.rotation_euler = Euler((0.0, 0.0, ang), "XYZ") if False else wheel.rotation_euler
        wheel.rotation_euler = Euler((0.0, 0.0, ang), "XYZ")
        ck.assign_material(wheel, mats["charcoal"])

    seat_base = ck.make_box("Chair_SeatTray", (0.50, 0.48, 0.065), (cx, cy, floor_z + 0.41), bottom_origin=True, collection=coll)
    seat_base.rotation_euler = Euler((0.0, 0.0, yaw), "XYZ")
    ck.add_cushion_subd(seat_base, levels=2)
    ck.assign_material(seat_base, mats["cream"])

    seat_cushion = ck.make_box("Chair_SeatCushion", (0.47, 0.45, 0.095), (cx, cy, floor_z + 0.46), bottom_origin=True, collection=coll)
    seat_cushion.rotation_euler = Euler((0.0, 0.0, yaw), "XYZ")
    ck.add_cushion_subd(seat_cushion, levels=2)
    ck.assign_material(seat_cushion, mats["lavender"])

    back_dir = Vector((-math.sin(yaw), math.cos(yaw), 0.0))  # chair local +Y points away from desk? wait:
    # Let's place backrest on the -Y local side (towards camera-left, away from desk at +Y)
    back_offset = Euler((0.0, 0.0, yaw), "XYZ").to_matrix() @ Vector((0.0, -0.22, 0.0))
    spine = ck.make_box("Chair_Spine", (0.07, 0.055, 0.42), (cx + back_offset.x, cy + back_offset.y, floor_z + 0.45), bottom_origin=True, collection=coll)
    spine.rotation_euler = Euler((0.0, 0.0, yaw), "XYZ")
    ck.add_plump_bevel(spine, width=0.015, segments=3)
    ck.assign_material(spine, mats["cream"])

    backrest = ck.make_box("Chair_Backrest", (0.48, 0.12, 0.40), (cx + back_offset.x * 0.98, cy + back_offset.y * 0.98, floor_z + 0.56), bottom_origin=True, collection=coll)
    backrest.rotation_euler = Euler((math.radians(-6.0), 0.0, yaw), "XYZ")
    ck.add_cushion_subd(backrest, levels=2)
    ck.assign_material(backrest, mats["lavender"])


def build_wall_decor(mats: dict[str, bpy.types.Material], coll: bpy.types.Collection) -> None:
    # 1. Floating shelf on Back Wall (y = 2.08 interior) holding Boba plushie & Book stack
    shelf = ck.make_box("Floating_Shelf", (0.78, 0.24, 0.036), (1.02, 1.96, 1.82), bottom_origin=True, collection=coll)
    ck.add_plump_bevel(shelf, width=0.008, segments=3)
    ck.assign_material(shelf, mats["wood_dark"])

    for sx in (-0.26, 0.26):
        brk = ck.make_box(f"Shelf_Bracket_{sx:+.2f}", (0.035, 0.18, 0.09), (1.02 + sx, 1.99, 1.73), bottom_origin=True, collection=coll)
        ck.add_plump_bevel(brk, width=0.007, segments=3)
        ck.assign_material(brk, mats["wood_dark"])

    # Boba Plushie (Family 2 + 4)
    boba_cup = ck.make_vessel_from_profile("Boba_Cup", width=0.14, depth=0.14, height=0.19, wall_thickness=0.015, subd_levels=2, collection=coll)
    ck.assign_material(boba_cup, mats["yolk"])
    ck.place_on(boba_cup, shelf, x=-0.24, y=0.0, rel_xy=True)

    boba_lid = ck.make_round_cube("Boba_Lid", size=(0.155, 0.155, 0.048), cuts=3, roundness=0.82, collection=coll)
    ck.assign_material(boba_lid, mats["cream"])
    ck.place_on(boba_lid, boba_cup, x=0.0, y=0.0, rel_xy=True, sink=0.020)

    b_min, b_max, b_ctr, _ = ck.world_bbox(boba_cup)
    straw = ck.make_cord(
        "Boba_Straw",
        [(b_ctr.x + 0.025, b_ctr.y, b_max.z - 0.01), (b_ctr.x + 0.035, b_ctr.y - 0.005, b_max.z + 0.085)],
        radius=0.015,
        collection=coll,
    )
    ck.assign_material(straw, mats["rose"])

    for side, ex in (("L", -0.026), ("R", 0.026)):
        b_eye = ck.make_round_cube(f"Boba_Eye_{side}", size=(0.016, 0.014, 0.020), cuts=2, roundness=0.95, bottom_origin=False, collection=coll)
        b_eye.location = Vector((b_ctr.x + ex, b_min.y + 0.004, b_ctr.z + 0.01))
        ck.assign_material(b_eye, mats["charcoal"])

    # Stylized Books next to Boba (Solidify+SubD cover + cream pages)
    for idx, (mat_key, rot_z, z_off) in enumerate((("sky", 0.05, 0.0), ("rose", -0.09, 0.055)), start=1):
        pages = ck.make_box(f"Book_Pages_{idx}", (0.19, 0.15, 0.044), (0, 0, 0), collection=coll)
        ck.add_plump_bevel(pages, width=0.004, segments=2)
        ck.assign_material(pages, mats["cream"])
        ck.place_on(pages, shelf, x=0.18, y=0.02, rel_xy=True)
        pages.location.z += z_off
        pages.rotation_euler = Euler((0.0, 0.0, rot_z), "XYZ")

        cover = ck.make_box(f"Book_Cover_{idx}", (0.20, 0.16, 0.052), (0, 0, 0), collection=coll)
        # Delete front page edge face (+X) so pages peek out cleanly
        bm = bmesh.new()
        bm.from_mesh(cover.data)
        bm.faces.ensure_lookup_table()
        open_faces = [f for f in bm.faces if f.normal.x > 0.8]
        bmesh.ops.delete(bm, geom=open_faces, context="FACES")
        bm.to_mesh(cover.data)
        bm.free()
        ck.add_cushion_subd(cover, levels=2, thickness=0.007, offset=1.0)
        ck.assign_material(cover, mats[mat_key])
        cover.location = pages.location - Vector((0.004, 0.0, 0.004))
        cover.rotation_euler = pages.rotation_euler

    # 2. Pegboard (Family 3: 3x3 array of real pierced quad-circle holed tiles) on back wall left of desk
    tile_bm = bmesh.new()
    # Start from a single front face (3x3 grid), circle+delete center face, Solidify via bmesh extrude
    bmesh.ops.create_grid(tile_bm, x_segments=3, y_segments=3, size=0.115)
    # Rotate grid from XY plane into XZ plane facing -Y
    bmesh.ops.rotate(tile_bm, cent=(0, 0, 0), matrix=Euler((math.radians(90.0), 0.0, 0.0), "XYZ").to_matrix(), verts=tile_bm.verts)
    tile_bm.faces.ensure_lookup_table()
    center_faces = [
        f for f in tile_bm.faces
        if abs(f.calc_center_median().x) < 0.03 and abs(f.calc_center_median().z) < 0.03
    ]
    ck.cut_quad_circle_hole(tile_bm, center_faces, radius=0.036, guard_inset=0.008, delete_inner=True)
    # Solidify cleanly in +Y (into wall) by extruding all faces
    ext = bmesh.ops.extrude_face_region(tile_bm, geom=list(tile_bm.faces))
    back_verts = [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(tile_bm, verts=back_verts, vec=(0.0, 0.026, 0.0))
    bmesh.ops.recalc_face_normals(tile_bm, faces=tile_bm.faces)
    tile_mesh = bpy.data.meshes.new("Pegboard_Grid")
    tile_bm.to_mesh(tile_mesh)
    tile_bm.free()

    pegboard = bpy.data.objects.new("Pegboard_Grid", tile_mesh)
    pegboard.location = Vector((-1.36, 2.055, 1.32))
    ck.link_to_collection(pegboard, coll)
    arr_x = pegboard.modifiers.new("ArrX", "ARRAY")
    arr_x.count = 3
    arr_x.relative_offset_displace = (1.0, 0.0, 0.0)
    arr_z = pegboard.modifiers.new("ArrZ", "ARRAY")
    arr_z.count = 3
    arr_z.relative_offset_displace = (0.0, 0.0, 1.0)
    ck.add_plump_bevel(pegboard, width=0.004, segments=2)
    ck.assign_material(pegboard, mats["wood"])

    # Pegboard mini shelf + pegs + tiny cute cactus
    peg_shelf = ck.make_box("Pegboard_Shelf", (0.48, 0.14, 0.028), (-1.13, 1.98, 1.66), bottom_origin=True, collection=coll)
    ck.add_plump_bevel(peg_shelf, width=0.007, segments=3)
    ck.assign_material(peg_shelf, mats["wood_dark"])
    for px, pz in ((-1.36, 1.55), (-0.90, 1.55), (-1.13, 1.32)):
        peg = ck.make_cord(f"Peg_{px:.2f}_{pz:.2f}", [(px, 2.07, pz), (px, 1.97, pz)], radius=0.013, collection=coll)
        ck.assign_material(peg, mats["wood_dark"])

    mini_pot = ck.make_vessel_from_profile("Pegboard_Cactus_Pot", width=0.095, depth=0.095, height=0.09, wall_thickness=0.012, subd_levels=2, collection=coll)
    ck.assign_material(mini_pot, mats["cream"])
    ck.place_on(mini_pot, peg_shelf, x=-0.18, y=0.0, rel_xy=True)
    cactus = ck.make_round_cube("Pegboard_Cactus", size=(0.062, 0.062, 0.105), cuts=3, roundness=0.88, collection=coll)
    ck.assign_material(cactus, mats["sage"])
    ck.place_on(cactus, mini_pot, x=0.0, y=0.0, rel_xy=True, sink=0.045)

    # 3. Family 5: Cleaned 3D Text on Back Wall above monitor
    title = ck.make_3d_text(
        name="Wall_Title_COZY",
        body="COZY",
        size=0.25,
        extrude=0.022,
        bevel_depth=0.006,
        loc=(0.12, 2.07, 2.22),
        rot_deg=(90.0, 0.0, 0.0),
        to_mesh=True,
        collection=coll,
    )
    ck.assign_material(title, mats["cream"])

    # 4. Left Wall Window + Blinds (at x = -2.07)
    win_y, win_z = 0.25, 1.56
    win_sky = ck.make_box("Window_Backdrop", (0.02, 1.12, 1.16), (-2.085, win_y, win_z - 0.58), bottom_origin=True, collection=coll)
    ck.assign_material(win_sky, mats["sky_window"])

    sill = ck.make_box("Window_Sill", (0.14, 1.28, 0.055), (-2.03, win_y, win_z - 0.61), bottom_origin=True, collection=coll)
    ck.add_plump_bevel(sill, width=0.010, segments=3)
    ck.assign_material(sill, mats["wood_dark"])

    pelmet = ck.make_box("Window_Pelmet", (0.15, 1.32, 0.095), (-2.02, win_y, win_z + 0.55), bottom_origin=True, collection=coll)
    ck.add_plump_bevel(pelmet, width=0.014, segments=3)
    ck.assign_material(pelmet, mats["wood_dark"])

    for name_f, size_f, pos_f in (
        ("Window_Frame_L", (0.075, 0.07, 1.16), (-2.055, win_y - 0.55, win_z - 0.58)),
        ("Window_Frame_R", (0.075, 0.07, 1.16), (-2.055, win_y + 0.55, win_z - 0.58)),
        ("Window_Cross_V", (0.055, 0.045, 1.12), (-2.065, win_y, win_z - 0.56)),
        ("Window_Cross_H", (0.055, 1.12, 0.045), (-2.065, win_y, win_z - 0.02)),
    ):
        bar = ck.make_box(name_f, size_f, pos_f, bottom_origin=True, collection=coll)
        ck.add_plump_bevel(bar, width=0.008, segments=3)
        ck.assign_material(bar, mats["wood"])

    for s_idx in range(6):
        slat = ck.make_box(f"Window_Blind_Slat_{s_idx+1}", (0.045, 1.08, 0.016), (-2.015, win_y, win_z + 0.49 - s_idx * 0.036), bottom_origin=True, collection=coll)
        slat.rotation_euler = Euler((0.0, math.radians(-18.0), 0.0), "XYZ")
        ck.add_plump_bevel(slat, width=0.003, segments=2)
        ck.assign_material(slat, mats["cream"])

    # 5. Wall Outlet + Draped Power Cords (Family 1 + 4)
    outlet = ck.make_box("Wall_Outlet", (0.028, 0.14, 0.10), (-2.08, 1.38, 0.34), bottom_origin=True, collection=coll)
    ck.add_plump_bevel(outlet, width=0.005, segments=2)
    ck.assign_material(outlet, mats["cream"])

    plug = ck.make_round_cube("Wall_Plug", size=(0.035, 0.040, 0.040), cuts=2, roundness=0.8, bottom_origin=False, collection=coll)
    plug.location = Vector((-2.055, 1.38, 0.39))
    ck.assign_material(plug, mats["charcoal"])

    cord = ck.make_cord(
        "Desk_Power_Cord",
        [
            (-2.04, 1.38, 0.39),
            (-1.98, 1.44, 0.16),
            (-1.60, 1.56, 0.045),
            (-0.90, 1.66, 0.055),
            (-0.35, 1.72, 0.42),
            (0.05, 1.72, 0.78),
        ],
        radius=0.009,
        collection=coll,
    )
    ck.assign_material(cord, mats["charcoal"])

    # 6. Hanging Plant on Left Wall near foreground (Family 2 + 4)
    h_pot = ck.make_vessel_from_profile("Hanging_Pot", width=0.20, depth=0.20, height=0.16, wall_thickness=0.020, subd_levels=2, loc=(-1.78, -1.05, 1.84), collection=coll)
    ck.assign_material(h_pot, mats["rose"])
    for r_i, ang in enumerate((0.2, 2.2, 4.3), start=1):
        rope = ck.make_cord(
            f"Hanging_Rope_{r_i}",
            [(-1.78 + math.cos(ang) * 0.085, -1.05 + math.sin(ang) * 0.085, 1.99), (-1.78, -1.05, 2.40), (-2.08, -1.05, 2.52)],
            radius=0.006,
            collection=coll,
        )
        ck.assign_material(rope, mats["wood_dark"])

    for v_i, (dx, dy, dz) in enumerate(((0.15, -0.06, -0.40), (0.10, 0.12, -0.34), (0.17, 0.02, -0.26)), start=1):
        p0 = Vector((-1.78, -1.05, 1.98))
        p1 = p0 + Vector((dx * 0.6, dy * 0.6, dz * 0.4))
        p2 = p0 + Vector((dx, dy, dz))
        vine = ck.make_cord(f"Hanging_Vine_{v_i}", [p0, p1, p2], radius=0.0065, collection=coll)
        ck.assign_material(vine, mats["sage"])
        for t in (0.35, 0.68, 0.96):
            lp = p0.lerp(p2, t) + Vector((0.0, 0.0, -0.018 * math.sin(t * math.pi)))
            leaf = ck.make_round_cube(f"Hanging_Leaf_{v_i}_{int(t*100)}", size=(0.055, 0.034, 0.012), cuts=2, roundness=0.9, bottom_origin=False, collection=coll)
            leaf.location = lp
            leaf.rotation_euler = Euler((0.4, 0.3 * v_i, t * 2.5), "XYZ")
            ck.assign_material(leaf, mats["sage"])


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    DIAG_DIR.mkdir(parents=True, exist_ok=True)

    ck.clear_scene()
    c_room = ck.ensure_collection("Room")
    c_hero = ck.ensure_collection("Hero_Furniture")
    c_desk = ck.ensure_collection("Desk_Props")
    c_decor = ck.ensure_collection("Decor")
    c_lca = ck.ensure_collection("Lights_Camera")

    mats = build_palette()
    floor_top = build_room(mats, c_room)
    build_egg_rug(floor_top, mats, c_decor)
    desk_top = build_standing_desk(floor_top, mats, c_hero)
    build_desk_setup(desk_top, mats, c_desk)
    build_mr_whiskers(mats, c_desk)
    build_chair(floor_top, mats, c_hero)
    build_wall_decor(mats, c_decor)

    _, backend = ck.setup_cozy_lighting_and_camera(
        bg_hex="#D9CAD1",
        cam_loc=(5.6, -5.6, 4.15),
        cam_target=(-0.12, 0.18, 1.05),
        lens=40.0,
        samples=48,
        res=(1280, 960),
        collection=c_lca,
    )
    print(f"RENDER_BACKEND: {backend}")

    blend_path = OUT_DIR / "cute_room_demo.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

    report = audit_mesh.audit_scene()
    print("AUDIT_SUMMARY:", {k: report[k] for k in ("object_count", "total_verts", "total_polys", "error_count", "warning_count")})
    for err in report["errors"]:
        print("AUDIT_ERROR:", err)
    for warn in report["warnings"]:
        print("AUDIT_WARN:", warn)

    # 4-angle diagnostic renders
    diag_files = ck.render_diagnostic_angles(DIAG_DIR, target_center=(-0.10, 0.25, 1.10), distance=6.8, res=512, samples=16)
    print("DIAG_FILES:", [str(p) for p in diag_files])

    # Beauty render
    beauty_path = OUT_DIR / "cute_room_beauty.png"
    bpy.context.scene.render.filepath = str(beauty_path)
    bpy.ops.render.render(write_still=True)

    # Draco .glb export
    glb_path = ck.export_glb(OUT_DIR / "cute_room_demo.glb", draco=True)
    print("GLB_SIZE_BYTES:", glb_path.stat().st_size)

    # Tile diagnostic 2x2 sheet with ffmpeg if present
    sheet_path = OUT_DIR / "diagnostic_sheet.png"
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-pattern_type", "glob", "-i", str(DIAG_DIR / "*.png"),
            "-vf", "tile=2x2:padding=4:color=white",
            str(sheet_path),
        ],
        check=False,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
