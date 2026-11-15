"""Blender 5.2 mesh & scene auditor for cute-3d-modeling.

Can be imported (`audit_scene(strict=False)`) or run headless:
    Blender -b scene.blend --python audit_mesh.py -- --strict
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

import bmesh
import bpy
from mathutils import Vector


def _world_min_z(eval_obj: bpy.types.Object, mesh_eval: bpy.types.Mesh) -> float:
    if mesh_eval.vertices:
        mat = eval_obj.matrix_world
        return min((mat @ v.co).z for v in mesh_eval.vertices)
    corners = [eval_obj.matrix_world @ Vector(c) for c in eval_obj.bound_box]
    return min(c.z for c in corners) if corners else 0.0


def _check_closed_inverted_normals(bm: bmesh.types.BMesh) -> bool:
    """Return True if mesh is a closed manifold whose signed volume is negative (inside-out)."""
    if not bm.faces or not bm.edges:
        return False
    if any(not e.is_manifold for e in bm.edges):
        return False
    return bm.calc_volume(signed=True) < -1e-6


def audit_scene(
    max_obj_verts: int = 25000,
    hard_obj_verts: int = 80000,
    min_floor_z: float = -0.5,
) -> dict[str, Any]:
    """Audit all visible MESH/CURVE/FONT objects in the active scene."""
    deps = bpy.context.evaluated_depsgraph_get()
    errors: list[str] = []
    warnings: list[str] = []
    objects_report: list[dict[str, Any]] = []
    total_verts = 0
    total_polys = 0

    for obj in sorted(bpy.context.scene.objects, key=lambda o: o.name):
        if obj.hide_viewport or obj.hide_render:
            continue
        if obj.type not in {"MESH", "CURVE", "FONT"}:
            continue

        eval_obj = obj.evaluated_get(deps)
        mesh_eval = eval_obj.to_mesh()
        v_count = len(mesh_eval.vertices)
        p_count = len(mesh_eval.polygons)
        min_z = _world_min_z(eval_obj, mesh_eval)

        degenerate_faces = 0
        inverted_manifold = False
        if obj.type == "MESH":
            bm = bmesh.new()
            bm.from_mesh(mesh_eval)
            degenerate_faces = sum(1 for f in bm.faces if f.calc_area() < 1e-10)
            inverted_manifold = _check_closed_inverted_normals(bm)
            bm.free()

        eval_obj.to_mesh_clear()

        total_verts += v_count
        total_polys += p_count

        mod_types = [m.type for m in obj.modifiers]
        scale_delta = max(abs(s - 1.0) for s in obj.scale)

        if scale_delta > 1e-4 and any(t in mod_types for t in ("BEVEL", "SOLIDIFY", "ARRAY")):
            errors.append(
                f"{obj.name}: unapplied scale {tuple(round(s, 3) for s in obj.scale)} with modifiers {mod_types}"
            )

        if "SOLIDIFY" in mod_types and "SUBSURF" in mod_types:
            if mod_types.index("SOLIDIFY") > mod_types.index("SUBSURF"):
                errors.append(
                    f"{obj.name}: SOLIDIFY must come BEFORE SUBSURF in modifier stack ({mod_types})"
                )

        if "BEVEL" in mod_types and "WEIGHTED_NORMAL" in mod_types:
            if mod_types.index("WEIGHTED_NORMAL") < mod_types.index("BEVEL"):
                errors.append(
                    f"{obj.name}: WEIGHTED_NORMAL must come AFTER BEVEL ({mod_types})"
                )

        if len(obj.data.materials) == 0:
            warnings.append(f"{obj.name}: has no material assigned")

        if v_count > hard_obj_verts:
            errors.append(
                f"{obj.name}: {v_count} evaluated verts exceeds hard cap {hard_obj_verts} (run remove_doubles / lower SubD)"
            )
        elif v_count > max_obj_verts:
            warnings.append(
                f"{obj.name}: {v_count} evaluated verts exceeds soft budget {max_obj_verts}"
            )

        if inverted_manifold:
            errors.append(f"{obj.name}: closed manifold has inverted (inward) normals")

        if degenerate_faces > 0:
            warnings.append(f"{obj.name}: {degenerate_faces} zero-area degenerate faces")

        if min_z < min_floor_z:
            warnings.append(f"{obj.name}: world min_z={min_z:.3f} is below floor threshold {min_floor_z}")

        objects_report.append(
            {
                "name": obj.name,
                "type": obj.type,
                "verts": v_count,
                "polys": p_count,
                "min_z": round(min_z, 4),
                "modifiers": mod_types,
            }
        )

    return {
        "object_count": len(objects_report),
        "total_verts": total_verts,
        "total_polys": total_polys,
        "error_count": len(errors),
        "warning_count": len(warnings),
        "errors": errors,
        "warnings": warnings,
        "objects": objects_report,
    }


def _parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Audit Blender scene for cute-3d-modeling quality.")
    parser.add_argument("--strict", action="store_true", help="Exit 1 if any error is found.")
    parser.add_argument("--max-obj-verts", type=int, default=25000)
    parser.add_argument("--hard-obj-verts", type=int, default=80000)
    parser.add_argument("--min-floor-z", type=float, default=-0.5)
    parser.add_argument("--json-out", type=str, default="", help="Optional path to write JSON report.")
    return parser.parse_args(argv)


def main() -> int:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    args = _parse_args(argv)
    report = audit_scene(
        max_obj_verts=args.max_obj_verts,
        hard_obj_verts=args.hard_obj_verts,
        min_floor_z=args.min_floor_z,
    )

    print("=== CUTE-3D-MODELING AUDIT ===")
    print(
        f"Objects: {report['object_count']} | Total Verts: {report['total_verts']} | "
        f"Total Polys: {report['total_polys']} | Errors: {report['error_count']} | Warnings: {report['warning_count']}"
    )
    for err in report["errors"]:
        print(f"  [ERROR] {err}")
    for warn in report["warnings"]:
        print(f"  [WARN]  {warn}")

    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)

    if args.strict and report["error_count"] > 0:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
