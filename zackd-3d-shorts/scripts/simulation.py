"""Cloth drop and smoke, with the settings read in the tutorials.

Cloth (tutorial 1, 1:34:32 to 1:46:53): a towel plane dropped onto a character's head. Blender's default cloth
slid off; the fixes that made it stay were high friction on the collider, tighter collision distances, self
collision, more collision quality, and starting the simulation at the cue frame.

Smoke (tutorial 2 part 4, 13:57 to 19:44): Quick Smoke, a low-resolution gas domain that dissolves fast.

    import simulation as sim
    towel = sim.cloth_towel(location=(0, 0, 1.6), size=(1.6, 0.95), sim_start=83, sim_end=289)
    sim.add_collider(head_mesh, friction=80.0)
    sim.bake_all()
    sim.finish_cloth(towel)
"""
import bpy
import zd_compat as zc


# ---------------------------------------------------------------- cloth

def cloth_towel(name="Towel", location=(0, 0, 1.6), size=(1.6, 0.95), cuts=24, sim_start=83, sim_end=289,
                collision_quality=5, object_distance=0.001, self_collision=True, self_distance=0.00307,
                self_friction=5.0, collection=None):
    """Subdivided plane with a Cloth modifier, hanging in the air until sim_start.

    Values kept from the tutorial's bake (read at 1:42:10 to 1:45:12):
      left at Blender defaults  Quality Steps 5, Vertex Mass 0.3 kg, Air Viscosity 1, stiffness 15 / 15 / 5 / 0.5,
                                damping 5 / 5 / 5 / 0.5, no pin group, no pressure
      changed                   Simulation Start 83 and End 289; Collisions Quality 5 (tried 2, 4, 3, 4);
                                Object Collisions Distance 0.001 m (0.0373 m made it slip);
                                Self Collisions on, Friction 5, Distance 0.00307 m

    cuts  the towel's mesh density was not readable (three loop cuts and three Subdivides were seen). 24 cuts per
          side on a towel this size gives folds without a slow bake; this number is mine.

    Scale is applied to the mesh, because cloth behaves differently on an object with unapplied scale; the tutorial
    applies transforms after enlarging the towel.
    """
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=location)
    ob = bpy.context.object
    ob.name = name
    ob.scale = (size[0], size[1], 1.0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.subdivide(number_cuts=cuts)
    bpy.ops.object.mode_set(mode="OBJECT")
    if collection is not None:
        zc.link_object(ob, collection)

    mod = ob.modifiers.new("Cloth", "CLOTH")
    s, c = mod.settings, mod.collision_settings
    s.quality = 5
    s.mass = 0.3
    s.air_damping = 1.0
    s.tension_stiffness, s.compression_stiffness, s.shear_stiffness, s.bending_stiffness = 15.0, 15.0, 5.0, 0.5
    s.tension_damping, s.compression_damping, s.shear_damping, s.bending_damping = 5.0, 5.0, 5.0, 0.5
    c.collision_quality = collision_quality
    c.use_collision = True
    c.distance_min = object_distance
    c.impulse_clamp = 0.0
    c.use_self_collision = self_collision
    c.self_friction = self_friction
    c.self_distance_min = self_distance
    c.self_impulse_clamp = 0.0
    mod.point_cache.frame_start = sim_start
    mod.point_cache.frame_end = sim_end
    return ob


def add_collider(obj, friction=80.0, thickness_outer=0.02, thickness_inner=0.2, damping=0.1, single_sided=True):
    """Collision physics on a mesh the cloth should land on.

    friction 80 on the alligator's body is what stopped the towel sliding off (tutorial 1, 1:41:40); Blender's
    default is 5. The other values are the defaults the tutorial left alone. Collision needs a mesh: the tutorial
    first tries the armature and Blender refuses.
    """
    obj = zc.require_object(obj)
    if obj.type != "MESH":
        raise zc.ZDError("Collision needs a mesh object; %s is a %s. Use the character's body mesh, not its rig."
                         % (obj.name, obj.type))
    if obj.collision is None or not any(m.type == "COLLISION" for m in obj.modifiers):
        obj.modifiers.new("Collision", "COLLISION")
    col = obj.collision
    col.cloth_friction = friction
    col.thickness_outer = thickness_outer
    col.thickness_inner = thickness_inner
    col.damping = damping
    col.use_culling = single_sided
    return col


def bake_all(scene=None):
    """Cache > Bake All Dynamics. Bakes every cloth and soft-body cache in the scene, into memory.

    The tutorial's bake of 207 frames took about 20 s. An in-memory bake is stored inside the .blend, so save the
    file afterwards; a render farm or another machine needs that saved file, or a Disk Cache.
    """
    scene = scene or bpy.context.scene
    caches = [(o, m.point_cache) for o in scene.objects for m in o.modifiers if m.type in ("CLOTH", "SOFT_BODY")]
    if not caches:
        raise zc.ZDError("nothing to bake: no Cloth or Soft Body modifier in the scene")
    ob, pc = caches[0]
    with bpy.context.temp_override(scene=scene, active_object=ob, object=ob, point_cache=pc):
        bpy.ops.ptcache.bake_all(bake=True)
    report = [(o.name, c.is_baked, c.info) for o, c in caches]
    for name, baked, info in report:
        zc.log("bake %s: %s (%s)" % (name, "ok" if baked else "NOT BAKED", info))
    return report


def free_bakes(scene=None):
    """Cache > Delete All Bakes. Needed before any cloth or collider setting change takes effect."""
    scene = scene or bpy.context.scene
    for o in scene.objects:
        for m in o.modifiers:
            if m.type in ("CLOTH", "SOFT_BODY"):
                with bpy.context.temp_override(scene=scene, active_object=o, object=o, point_cache=m.point_cache):
                    bpy.ops.ptcache.free_bake_all()
                return True
    return False


def finish_cloth(obj, viewport_levels=1, render_levels=2):
    """After the bake: Shade Smooth and a Subdivision modifier placed after Cloth (tutorial 1, 1:45:45 to 1:46:12).
    Subdividing after the simulation smooths the folds without making the simulation heavier."""
    obj = zc.require_object(obj, "MESH")
    for p in obj.data.polygons:
        p.use_smooth = True
    sub = obj.modifiers.new("Subdivision", "SUBSURF")
    sub.levels = viewport_levels
    sub.render_levels = render_levels
    names = [m.name for m in obj.modifiers]
    if names.index(sub.name) < names.index("Cloth"):
        raise zc.ZDError("Subdivision must come after Cloth in the modifier stack")
    return sub


# ---------------------------------------------------------------- smoke

def smoke(flow_obj, domain_size=(2.0, 2.0, 3.0), domain_location=None, resolution=32, dissolve_time=3,
          frame_start=1, frame_end=250, density=20.0, bake=False):
    """Gas domain around an emitter, set as in tutorial 2 part 4.

    Read at 16:54 to 17:40: Domain Type Gas, Resolution Divisions 32, Time Scale 1, adaptive time steps, Dissolve on
    with Time 3 and Slow on (tried 5, 4, 2), cache type Replay over frames 1 to 250, smoke material Principled
    Volume white at density 20. The emitter's own settings were never on screen, so the flow keeps Blender's
    defaults for a smoke inflow.

    bake  the tutorial leaves the cache on Replay and plays the timeline. Replay recomputes as frames advance, which
          is fine in the viewport. For a background or farm render, pass bake=True: the cache switches to All and is
          baked to disk beside the .blend (save the file first).
    """
    import material_setup as ms
    flow_obj = zc.require_object(flow_obj, "MESH")
    if bake and not bpy.data.filepath:
        # checked before anything is created, so a refused call leaves the scene untouched
        raise zc.ZDError("save the .blend before baking smoke: the cache is written next to it")
    fmod = flow_obj.modifiers.new("Fluid", "FLUID")
    fmod.fluid_type = "FLOW"
    fmod.flow_settings.flow_type = "SMOKE"
    fmod.flow_settings.flow_behavior = "INFLOW"

    loc = domain_location or (flow_obj.location.x, flow_obj.location.y, flow_obj.location.z + domain_size[2] / 2.0 - 0.1)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    dom = bpy.context.object
    dom.name = "Smoke Domain"
    dom.scale = domain_size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    dmod = dom.modifiers.new("Fluid", "FLUID")
    dmod.fluid_type = "DOMAIN"
    d = dmod.domain_settings
    d.domain_type = "GAS"
    d.resolution_max = resolution
    d.time_scale = 1.0
    d.use_adaptive_timesteps = True
    d.use_dissolve_smoke = True
    d.dissolve_speed = dissolve_time
    d.use_dissolve_smoke_log = True          # the "Slow" tick box
    d.cache_frame_start = frame_start
    d.cache_frame_end = frame_end
    d.cache_type = "REPLAY"
    ms.assign(dom, ms.volume_material("Smoke Domain Material", "#FFFFFF", density))
    dom.display_type = "WIRE"

    if bake:
        d.cache_type = "ALL"
        with bpy.context.temp_override(active_object=dom, object=dom):
            bpy.ops.fluid.bake_all()
    return dom
