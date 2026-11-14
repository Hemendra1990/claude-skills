"""Shared helpers for the zackd-3d-shorts scripts.

The two source tutorials were recorded in Blender 4.3.1 and 4.3.2. These scripts were written and tested in
Blender 5.2.2 LTS and keep a 4.x path wherever the Python API differs. Every difference handled here was found by
running the call in 5.2.2 (see references/python-automation/blender-python-api.md).

Import from another script in this folder:

    import os, sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import zd_compat as zc
"""
import bpy

V = bpy.app.version          # (major, minor, patch)
IS_5 = V >= (5, 0, 0)


class ZDError(RuntimeError):
    """Raised with a message that says what to fix, instead of a bare Blender traceback."""


def log(msg):
    print("[zd] " + str(msg))


# ---------------------------------------------------------------- colour

def _srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_rgba(hex_str, alpha=1.0):
    """'#E7280F' as typed in Blender's Hex field -> linear RGBA tuple for a node socket.

    Blender shows hex in sRGB but stores socket colours in linear, so a straight divide by 255 would be too bright.
    """
    h = hex_str.strip().lstrip("#")
    if len(h) not in (6, 8):
        raise ZDError("hex colour must be 6 or 8 digits, got %r" % hex_str)
    r, g, b = (int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    return (_srgb_to_linear(r), _srgb_to_linear(g), _srgb_to_linear(b), alpha)


# ---------------------------------------------------------------- engine

def engine_id(name):
    """'EEVEE' or 'CYCLES' -> the identifier this Blender accepts.

    4.2 to 4.5 call the current EEVEE 'BLENDER_EEVEE_NEXT'; 5.x calls it 'BLENDER_EEVEE'.
    """
    name = name.upper()
    if name == "CYCLES":
        return "CYCLES"
    if name in ("EEVEE", "BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        items = {i.identifier for i in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
        # the engine enum is filled at run time, so fall back to trying both
        for cand in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT") if IS_5 else ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
            if not items or cand in items:
                return cand
        return "BLENDER_EEVEE"
    raise ZDError("unknown engine %r (use 'EEVEE' or 'CYCLES')" % name)


def set_engine(scene, name):
    last = None
    cands = [engine_id(name)]
    if cands[0].startswith("BLENDER_EEVEE"):
        cands += [c for c in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT") if c not in cands]
    for cand in cands:
        try:
            scene.render.engine = cand
            return cand
        except TypeError as e:      # enum value not present in this version
            last = e
    raise ZDError("could not set render engine %r: %s" % (name, last))


# ---------------------------------------------------------------- animation data

def fcurves(id_block):
    """All F-curves animating an object, shape-key block, material, camera data, and so on.

    4.x: action.fcurves. 5.x: actions are layered and slotted, so the curves live in a channelbag for the slot the
    data-block uses. Returns an empty list when nothing is animated.
    """
    ad = getattr(id_block, "animation_data", None)
    if ad is None or ad.action is None:
        return []
    act = ad.action
    if hasattr(act, "fcurves"):                      # Blender 4.x
        return list(act.fcurves)
    try:
        from bpy_extras import anim_utils
        cb = anim_utils.action_get_channelbag_for_slot(act, ad.action_slot)
        return list(cb.fcurves) if cb else []
    except Exception:
        out = []
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    out.extend(cb.fcurves)
        return out


def find_fcurves(id_block, data_path, index=None):
    return [fc for fc in fcurves(id_block)
            if fc.data_path == data_path and (index is None or fc.array_index == index)]


# ---------------------------------------------------------------- objects and collections

def ensure_object_mode():
    ob = bpy.context.view_layer.objects.active
    if ob is not None and ob.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")


def get_collection(name, scene=None):
    """Find or make a collection and link it under the scene collection."""
    scene = scene or bpy.context.scene
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
    if col.name not in {c.name for c in scene.collection.children_recursive}:
        scene.collection.children.link(col)
    return col


def link_object(obj, collection=None, scene=None):
    """Link an object to exactly one collection (the scene collection by default)."""
    scene = scene or bpy.context.scene
    target = collection or scene.collection
    for c in list(obj.users_collection):
        if c != target:
            c.objects.unlink(obj)
    if obj.name not in target.objects:
        target.objects.link(obj)
    return obj


def new_empty(name, location=(0, 0, 0), size=1.0, display="PLAIN_AXES", collection=None):
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = display
    e.empty_display_size = size
    e.location = location
    return link_object(e, collection)


def require_object(name_or_obj, kind=None):
    """Return the object, or raise a ZDError that names what is missing."""
    obj = bpy.data.objects.get(name_or_obj) if isinstance(name_or_obj, str) else name_or_obj
    if obj is None:
        raise ZDError("object %r not found in this file" % (name_or_obj,))
    if kind and obj.type != kind:
        raise ZDError("object %r is a %s, expected %s" % (obj.name, obj.type, kind))
    return obj


def set_active(obj):
    ensure_object_mode()
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    return obj


def new_file(empty=True):
    """Start from a clean file. The tutorials begin most shots this way (File > New > General)."""
    bpy.ops.wm.read_factory_settings(use_empty=empty)
    return bpy.context.scene
