"""Materials and shader effects from the tutorials.

The centrepiece is the layered "effect spreads across the body" shader from tutorial 2 (frostbite, then blackened
skin). Its structure was read node by node in part 1 (0:45:52 to 1:02:36) and seen again in parts 2 and 4:

  WHERE  a vertex-painted colour attribute: red on the affected area, blue elsewhere. Read through
         Color Attribute -> Separate Color (Red) -> Mix Shader factor.
  WHEN   an Empty. Texture Coordinate (Object = the empty) -> Mapping -> Gradient Texture -> Color Ramp (Ease)
         -> Mix Shader factor. Moving the empty slides the gradient across the mesh, so only the empty is keyed.

The tutorial's frost and black surfaces are one BlenderKit material group whose inside was never opened. The
effect shaders built here (frost_shader, black_shader) are stand-ins of my own. Swap in any shader you like; the
masking is the technique.

    import material_setup as ms
    ms.paint_vertex_mask(body, lambda co: co.z < 0.45)              # red below the knee
    empty = zc.new_empty("frost bite", (0, 0, 0.1))
    ms.layered_effect_material(body, [dict(driver=empty, lo=0.458, hi=0.815, shader="frost", masked=True)])
"""
import bpy
import zd_compat as zc

MASK_ATTRIBUTE = "Attribute"        # the name Blender gives the first colour attribute; tutorial 2 keeps it


# ---------------------------------------------------------------- basics

def principled(name, base_hex="#CCCCCC", roughness=0.5, metallic=0.0, emission_hex=None, emission_strength=0.0,
               alpha=1.0, transmission=0.0):
    """New material with a Principled BSDF. Colours are given as the hex shown in Blender's colour picker."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    if p is None:
        raise zc.ZDError("new material has no Principled BSDF node")
    p.inputs["Base Color"].default_value = zc.hex_rgba(base_hex)
    p.inputs["Roughness"].default_value = roughness
    p.inputs["Metallic"].default_value = metallic
    p.inputs["Alpha"].default_value = alpha
    _set_first(p, ("Transmission Weight", "Transmission"), transmission)
    if emission_hex:
        _set_first(p, ("Emission Color", "Emission"), zc.hex_rgba(emission_hex))
        p.inputs["Emission Strength"].default_value = emission_strength
    return m


def _set_first(node, names, value):
    """Set whichever of several socket names this Blender version has (4.0 renamed several Principled inputs)."""
    for n in names:
        if n in node.inputs:
            node.inputs[n].default_value = value
            return n
    raise zc.ZDError("%s has none of the inputs %s" % (node.name, names))


def assign(obj, material, slot=0):
    while len(obj.data.materials) <= slot:
        obj.data.materials.append(None)
    obj.data.materials[slot] = material
    return material


def unlink_roughness(material, value):
    """Cut whatever drives Roughness and type a value instead.

    Tutorial 2 does this on downloaded characters and props whose gloss map makes them look wet or plastic:
    0.553 on three bike-shot materials, 0.7 and 0.6 on the doctor.
    """
    nt = material.node_tree
    n = 0
    for node in nt.nodes:
        if node.type == "BSDF_PRINCIPLED":
            for link in list(node.inputs["Roughness"].links):
                nt.links.remove(link)
            node.inputs["Roughness"].default_value = value
            n += 1
    if n == 0:
        raise zc.ZDError("material %s has no Principled BSDF" % material.name)
    return n


# ---------------------------------------------------------------- arrow graphics materials (tutorial 1, 2:05:38)

def arrow_materials():
    """The two reds of tutorial 1's instruction arrows.

    glow  base #E7280F, emission #FF6718 at 2.7. Above the compositor Glare threshold of 1.0, so it blooms.
    dark  #9F371D, roughness 0.229, no emission.
    """
    glow = bpy.data.materials.get("ZD Arrow Glow") or principled(
        "ZD Arrow Glow", "#E7280F", roughness=0.5, emission_hex="#FF6718", emission_strength=2.7)
    dark = bpy.data.materials.get("ZD Arrow Dark") or principled("ZD Arrow Dark", "#9F371D", roughness=0.229)
    return glow, dark


# ---------------------------------------------------------------- vertex mask

def paint_vertex_mask(obj, is_affected, attribute=MASK_ATTRIBUTE):
    """Write the WHERE mask without hand painting: red where is_affected(local_vertex_position) is true, blue elsewhere.

    The tutorial paints this by hand in Vertex Paint mode (blue over the body, red on the shins). A function of
    position does the same job for simple regions such as "below the knee". For shapes a rule cannot describe,
    paint by hand; the material reads the attribute either way.
    """
    obj = zc.require_object(obj, "MESH")
    me = obj.data
    attr = me.color_attributes.get(attribute) or me.color_attributes.new(attribute, "BYTE_COLOR", "CORNER")
    if attr.domain != "CORNER":
        raise zc.ZDError("colour attribute %r must be on face corners" % attribute)
    red, blue = (1.0, 0.0, 0.0, 1.0), (0.0, 0.0, 1.0, 1.0)
    hits = 0
    for loop in me.loops:
        inside = bool(is_affected(me.vertices[loop.vertex_index].co))
        attr.data[loop.index].color = red if inside else blue
        hits += inside
    me.color_attributes.active_color = attr
    me.update()
    if hits == 0:
        zc.log("paint_vertex_mask: no vertex matched on %s; the effect will not show" % obj.name)
    return attr


# ---------------------------------------------------------------- stand-in effect shaders (mine, not the tutorial's)

def _frost_shader(nt):
    """Pale icy surface with a faint glow. Stand-in for the unopened BlenderKit group used in tutorial 2."""
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 60.0
    noise.inputs["Detail"].default_value = 6.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = zc.hex_rgba("#7FA6C9")
    ramp.color_ramp.elements[1].color = zc.hex_rgba("#F2F8FF")
    p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    p.inputs["Roughness"].default_value = 0.35
    _set_first(p, ("Emission Color", "Emission"), zc.hex_rgba("#BFE0FF"))
    p.inputs["Emission Strength"].default_value = 0.15
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    return p.outputs["BSDF"]


def _black_shader(nt):
    """Dry, dark, dead-looking surface. Stand-in, as above."""
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 25.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = zc.hex_rgba("#050506")
    ramp.color_ramp.elements[1].color = zc.hex_rgba("#2A1B22")
    p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    p.inputs["Roughness"].default_value = 0.85
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    return p.outputs["BSDF"]


EFFECT_SHADERS = {"frost": _frost_shader, "black": _black_shader}


# ---------------------------------------------------------------- wipe mask (the WHEN)

def _mix_color_sockets(mix):
    a = [s for s in mix.inputs if s.name == "A" and s.enabled][0]
    b = [s for s in mix.inputs if s.name == "B" and s.enabled][0]
    fac = [s for s in mix.inputs if s.name == "Factor" and s.enabled][0]
    out = [s for s in mix.outputs if s.enabled][0]
    return fac, a, b, out


def wipe_mask(nt, driver_empty, lo=0.458, hi=0.815, use_noise=True):
    """Build the empty-driven gradient mask and return its Color Ramp output socket.

    lo, hi    Color Ramp stop positions, black then white, interpolation Ease.
              Read values: 0.458 / 0.815 (part 1 frost), 0.611 / 0.716 (part 1 black), 0.098 / 0.538 (part 4).
              A narrow gap gives a hard travelling edge; a wide gap gives a soft one.
    use_noise mix a Noise Texture into the gradient at 0.5 so the edge is ragged (part 1 frost: Scale 5, Detail 2,
              Roughness 0.5, Lacunarity 2). The black layer in part 1 ends up without it.

    The gradient runs along the empty's local X. Rotate the empty to choose the direction of travel and move it to
    make the effect advance.
    """
    if not 0.0 <= lo < hi <= 1.0:
        raise zc.ZDError("ramp stops need 0 <= lo < hi <= 1, got %s, %s" % (lo, hi))
    coord = nt.nodes.new("ShaderNodeTexCoord")
    coord.object = driver_empty
    mapping = nt.nodes.new("ShaderNodeMapping")
    grad = nt.nodes.new("ShaderNodeTexGradient")
    grad.gradient_type = "LINEAR"
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.color_mode = "RGB"
    cr.interpolation = "EASE"
    cr.elements[0].position, cr.elements[0].color = lo, (0, 0, 0, 1)
    cr.elements[1].position, cr.elements[1].color = hi, (1, 1, 1, 1)
    nt.links.new(coord.outputs["Object"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], grad.inputs["Vector"])
    if use_noise:
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.noise_dimensions = "3D"
        noise.inputs["Scale"].default_value = 5.0
        noise.inputs["Detail"].default_value = 2.0
        noise.inputs["Roughness"].default_value = 0.5
        noise.inputs["Lacunarity"].default_value = 2.0
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MIX"
        mix.clamp_factor = True
        fac, a, b, out = _mix_color_sockets(mix)
        fac.default_value = 0.5
        nt.links.new(grad.outputs["Color"], a)
        nt.links.new(noise.outputs["Color"], b)
        nt.links.new(out, ramp.inputs["Fac"])
    else:
        nt.links.new(grad.outputs["Color"], ramp.inputs["Fac"])
    return ramp.outputs["Color"]


# ---------------------------------------------------------------- the layered material

def layered_effect_material(obj, layers, attribute=MASK_ATTRIBUTE, slot=0):
    """Stack travelling effects on top of an object's existing surface shader.

    layers  list of dicts, applied bottom to top:
              driver  the Empty that moves the wipe
              lo, hi  Color Ramp stops (see wipe_mask)
              shader  "frost", "black", or a function(node_tree) -> shader output socket
              masked  True to confine the layer to the red vertex-painted area
              noise   ragged edge (default True)

    Tutorial 2 part 1 uses a masked frost layer and an unmasked black layer. Being unmasked, the black layer darkens
    any part of the mesh the gradient reaches, and the artist limits it by how far the empty travels. Setting
    masked=True on it is the tidier fix.

    The object's material is edited in place. Other objects sharing it change too (the tutorial's body material had
    two users); make it single-user first if that matters.
    """
    obj = zc.require_object(obj, "MESH")
    if not obj.data.materials or obj.data.materials[slot] is None:
        raise zc.ZDError("%s has no material in slot %d to layer effects on" % (obj.name, slot))
    mat = obj.data.materials[slot]
    mat.use_nodes = True
    nt = mat.node_tree
    out_node = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None)
    if out_node is None or not out_node.inputs["Surface"].links:
        raise zc.ZDError("material %s has nothing plugged into Material Output > Surface" % mat.name)
    current = out_node.inputs["Surface"].links[0].from_socket

    mask_red = None
    if any(l.get("masked") for l in layers):
        if attribute not in obj.data.color_attributes:
            raise zc.ZDError("%s has no colour attribute %r; run paint_vertex_mask first or paint it by hand"
                             % (obj.name, attribute))
        vc = nt.nodes.new("ShaderNodeVertexColor")
        vc.layer_name = attribute
        sep = nt.nodes.new("ShaderNodeSeparateColor")
        sep.mode = "RGB"
        nt.links.new(vc.outputs["Color"], sep.inputs["Color"])
        mask_red = sep.outputs["Red"]

    for layer in layers:
        make = layer.get("shader", "frost")
        make = EFFECT_SHADERS[make] if isinstance(make, str) else make
        effect = make(nt)
        if layer.get("masked"):
            # WHERE: skin outside the painted area, effect inside it
            where = nt.nodes.new("ShaderNodeMixShader")
            nt.links.new(mask_red, where.inputs[0])
            nt.links.new(current, where.inputs[1])
            nt.links.new(effect, where.inputs[2])
            effect = where.outputs["Shader"]
        # WHEN: previous look on the black side of the ramp, effect on the white side
        when = nt.nodes.new("ShaderNodeMixShader")
        fac = wipe_mask(nt, layer["driver"], layer.get("lo", 0.458), layer.get("hi", 0.815), layer.get("noise", True))
        nt.links.new(fac, when.inputs[0])
        nt.links.new(current, when.inputs[1])
        nt.links.new(effect, when.inputs[2])
        current = when.outputs["Shader"]

    nt.links.new(current, out_node.inputs["Surface"])
    return mat


# ---------------------------------------------------------------- water, fog, smoke, surface detail

def water_surface(obj, alpha=0.636, transmission=0.727, displace_strength=-0.3, clouds_size=0.25, subdivision=1):
    """Still water as in tutorial 2 part 4 (23:54 to 25:22, 35:19): Principled with Base Color #FCFCFC, Roughness 0,
    Alpha 0.636 and Transmission 1.0 lowered to 0.727, on a grid-filled disc; a Displace modifier with a Clouds
    texture (Size 0.25) at strength -0.3; Subdivision 1 / 1. No bump and no animated mapping, so the ripples are
    static. Lowering Transmission, not raising Alpha, is what hid the foot under the surface."""
    obj = zc.require_object(obj, "MESH")
    m = principled("ZD Water", "#FCFCFC", roughness=0.0, alpha=alpha, transmission=transmission)
    if hasattr(m, "blend_method"):
        try:
            m.blend_method = "BLEND"
        except (TypeError, AttributeError):
            pass
    assign(obj, m)
    sub = obj.modifiers.new("Subdivision", "SUBSURF")
    sub.levels = sub.render_levels = subdivision
    tex = bpy.data.textures.new("ZD Water Clouds", "CLOUDS")
    tex.noise_scale = clouds_size
    disp = obj.modifiers.new("Displace", "DISPLACE")
    disp.texture = tex
    disp.strength = displace_strength
    return m


def rough_wall(obj, cuts=30, noise_size=0.09, strength=0.010):
    """Slightly lumpy plaster wall, tutorial 2 part 5 (5:16 to 6:30): Subdivide 30, then a Subdivision modifier
    (viewport 1, render 2) above a Displace modifier with a Clouds texture (Size 0.09) at strength 0.010.
    Strength 1.0 wrecked the wall in the tutorial; keep it tiny."""
    obj = zc.require_object(obj, "MESH")
    zc.set_active(obj)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.subdivide(number_cuts=cuts)
    bpy.ops.object.mode_set(mode="OBJECT")
    sub = obj.modifiers.new("Subdivision", "SUBSURF")
    sub.levels, sub.render_levels = 1, 2
    tex = bpy.data.textures.new("ZD Wall Clouds", "CLOUDS")
    tex.noise_scale = noise_size
    disp = obj.modifiers.new("Displace", "DISPLACE")
    disp.texture = tex
    disp.strength = strength
    return obj


def volume_material(name="ZD Volume", color_hex="#FFFFFF", density=20.0, emission_strength=0.0):
    """Principled Volume into Material Output > Volume. Tutorial 2 part 4 uses white at density 20 for smoke."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = zc.hex_rgba(color_hex)
    vol.inputs["Density"].default_value = density
    vol.inputs["Emission Strength"].default_value = emission_strength
    nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    return m


def fog_box(size=(20, 20, 4), location=(0, 0, 2), density=0.02, emission_strength=0.0, name="Fog"):
    """A box of thin volume for depth haze.

    Tutorial 2 part 1 uses a cube with a BlenderKit "Ground Fog" material, in which a Color Ramp feeds the Principled
    Volume's Emission Strength and Density reads near zero (a low-confidence reading). So that fog glows more than it
    scatters. This function builds a plain scattering fog with an optional glow; it is not that BlenderKit material.
    Volumes cost render time in Cycles: start thin.
    """
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    box = bpy.context.object
    box.name = name
    box.scale = size
    assign(box, volume_material("ZD Fog", "#FFFFFF", density, emission_strength))
    box.display_type = "WIRE"
    return box


def window_blind(obj, thickness=0.02):
    """Slatted blind from a subdivided plane and a Wireframe modifier, as in tutorial 2 part 7."""
    obj = zc.require_object(obj, "MESH")
    mod = obj.modifiers.new("Wireframe", "WIREFRAME")
    mod.thickness = thickness
    return mod
