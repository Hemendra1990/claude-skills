"""Lights and world. Each recipe carries the values read on screen in the tutorials.

Light positions and rotations were set by eye in both tutorials and never shown as numbers, so every recipe takes
them as arguments with a plain default. Strength, colour, size and angle are the tutorials' values.

    import lighting_setup as ls
    ls.recipe_flat_bright()                       # tutorial 1: sun + bright flat world
    ls.recipe_interior(key_at=(0, -2, 2.6))       # tutorial 2 part 2: two 50 W area lights
"""
import math
import bpy
from mathutils import Vector
import zd_compat as zc


def _light(name, kind, location, collection=None):
    data = bpy.data.lights.new(name, kind)
    ob = bpy.data.objects.new(name, data)
    zc.link_object(ob, collection)
    ob.location = location
    return ob


def _aim(ob, target):
    d = Vector(target) - Vector(ob.location)
    if d.length > 1e-6:
        ob.rotation_mode = "XYZ"
        ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler("XYZ")


def sun(name="Sun", strength=9.07, angle_deg=10.3, color_hex="#FFFFFF", rotation_deg=(45, 0, 35), shadow=True):
    """Sun light. angle is the soft-shadow size: tutorial 1 goes 20, 4.03, then keeps 10.3 degrees."""
    ob = _light(name, "SUN", (0, 0, 10))
    ob.data.energy = strength
    ob.data.angle = math.radians(angle_deg)
    ob.data.color = zc.hex_rgba(color_hex)[:3]
    ob.data.use_shadow = shadow
    ob.rotation_euler = tuple(math.radians(a) for a in rotation_deg)
    return ob


def area(name="Area", power_w=50.0, size_m=1.0, color_hex="#FFFFFF", location=(0, -2, 3), aim_at=(0, 0, 1)):
    ob = _light(name, "AREA", location)
    ob.data.energy = power_w
    ob.data.shape = "SQUARE"
    ob.data.size = size_m
    ob.data.color = zc.hex_rgba(color_hex)[:3]
    _aim(ob, aim_at)
    return ob


def point(name="Point", power_w=100.0, radius_m=0.1, color_hex="#FFFFFF", location=(0, 0, 3)):
    ob = _light(name, "POINT", location)
    ob.data.energy = power_w
    ob.data.shadow_soft_size = radius_m
    ob.data.color = zc.hex_rgba(color_hex)[:3]
    return ob


def _world(scene, name):
    w = bpy.data.worlds.new(name)
    w.use_nodes = True
    scene.world = w
    return w


def flat_world(strength=11.3, color=(0.05, 0.05, 0.05), scene=None, name="World"):
    """Plain Background world. Tutorial 1 swaps its HDRI for this at strength 11.300. The colour was never
    readable; Blender's default new-world grey is used here."""
    scene = scene or bpy.context.scene
    w = _world(scene, name)
    bg = w.node_tree.nodes.get("Background")
    if bg is None:
        raise zc.ZDError("new world has no Background node")
    bg.inputs["Color"].default_value = (*color, 1.0)
    bg.inputs["Strength"].default_value = strength
    return w


def hdri_world(image_path, strength=0.6, rotation_z_deg=0.0, scene=None, name="HDRI World"):
    """Environment texture world. Tutorial 2 part 1 lowers its BlenderKit HDRI from 1.0 to 0.6."""
    import os
    scene = scene or bpy.context.scene
    path = os.path.abspath(os.path.expanduser(image_path))
    if not os.path.isfile(path):
        raise zc.ZDError("HDRI not found: %s" % path)
    w = _world(scene, name)
    nt = w.node_tree
    bg = nt.nodes["Background"]
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(path, check_existing=True)
    mapping = nt.nodes.new("ShaderNodeMapping")
    coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping.inputs["Rotation"].default_value[2] = math.radians(rotation_z_deg)
    nt.links.new(coord.outputs["Generated"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], env.inputs["Vector"])
    nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    return w


# ---------------------------------------------------------------- recipes

def recipe_flat_bright(sun_rotation_deg=(45, 0, 35), scene=None):
    """Tutorial 1 (15:28 to 16:11): one Sun at 9.070 with a 10.3 degree angle, flat world at 11.300, no HDRI.
    Bright, even, soft-shadowed: the look of the blueprint set. Sun rotation was never shown."""
    return dict(sun=sun(strength=9.07, angle_deg=10.3, rotation_deg=sun_rotation_deg),
                world=flat_world(11.3, scene=scene))


def recipe_outdoor_warm(hdri_path=None, sun_rotation_deg=(55, 0, 120), fill_parent=None, scene=None):
    """Tutorial 2 part 1 (road shot): warm sun at strength 0.6 (#FFBA45, angle left at Blender's 0.526 degrees),
    a 20 W area light (1 m, trimmed to 10 W once the fog was in) and a 20 W point light (radius 0.58 m) near the
    subject, over an HDRI at 0.6. The two small lights are parented to the bike so they travel with it; pass
    fill_parent to do the same. Light positions were set by eye."""
    out = dict(sun=sun("Sun", 0.6, 0.526, "#FFBA45", sun_rotation_deg),
               area=area("Area", 20.0, 1.0, location=(1.5, -1.5, 2.0), aim_at=(0, 0, 1.0)),
               point=point("Point", 20.0, 0.58, location=(-1.0, -1.0, 1.5)))
    if hdri_path:
        out["world"] = hdri_world(hdri_path, 0.6, scene=scene)
    if fill_parent is not None:
        import animation_helpers as ah
        ah.parent_keep_transform(out["area"], fill_parent)
        ah.parent_keep_transform(out["point"], fill_parent)
    return out


def recipe_interior(key_at=(0.0, 0.0, 2.8), warm_at=(0.0, -3.0, 1.8), subject=(0, 0, 1.0), scene=None):
    """Tutorial 2 part 2, final lighting: two 50 W area lights, a white one overhead and a warm one (#FFBB0A) from
    the camera side. Earlier in the same part the room is blocked out with a 100 W point light (radius 1.63 m) and a
    sun at 0.5; use point() and sun() for that pass. Positions are described only relative to the subject."""
    return dict(key=area("Area Key", 50.0, 1.0, "#FFFFFF", key_at, subject),
                warm=area("Area Warm", 50.0, 1.0, "#FFBB0A", warm_at, subject))


def remove_default_lights(scene=None):
    """Delete every light in the scene. Tutorial 1 deletes the default lamp before adding its Sun."""
    scene = scene or bpy.context.scene
    n = 0
    for ob in [o for o in scene.objects if o.type == "LIGHT"]:
        bpy.data.objects.remove(ob, do_unlink=True)
        n += 1
    return n
