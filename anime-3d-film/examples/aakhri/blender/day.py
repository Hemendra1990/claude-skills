# day.py - the one daytime shot ("दिन में ये पहाड़ी स्टेशन ज़िंदा रहता है"): film.blend relit for a misty hill-station morning,
# rain and lamps off, the platform full of people (recoloured copies of the cast as vendors, travellers, tourists).
#   Blender -b out/film.blend --python day.py      -> out/day.blend, render range = the day shot only
import bpy, os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); FILM = os.path.dirname(HERE)
SK = os.path.expanduser("~/.claude/skills/zackd-3d-shorts/scripts"); sys.path.insert(0, HERE); sys.path.insert(0, SK)
import world_kit as wk, poses, shots, film


def anime_extra(c, hue):
    """anime cast copies as day extras: no railway cap/glasses on them (hair mask off), clothes hue-shifted in front of
    the MToon base/shade textures (world_kit.recolour only knows Principled materials)"""
    for o in c.all_objects:
        if o.type != "MESH": continue
        if ".cap" in o.name or ".glasses" in o.name: o.hide_render = True; o.hide_viewport = True; continue
        for md in list(o.modifiers):
            if md.name == "cap_mask": o.modifiers.remove(md)
        for slot in o.material_slots:
            m = slot.material
            if m is None or not any(k in m.name for k in ("CLOTH", "HAIR")): continue
            mc = m.copy(); slot.material = mc; nt = mc.node_tree
            for nd in list(nt.nodes):
                if nd.type == "TEX_IMAGE" and nd.name.startswith(("Mtoon1BaseColorTexture", "Mtoon1ShadeMultiplyTexture")):
                    links = list(nd.outputs["Color"].links)
                    if not links: continue
                    hs = nt.nodes.new("ShaderNodeHueSaturation")
                    hs.inputs["Hue"].default_value = (0.5 + (hue if "CLOTH" in m.name else 0.0)) % 1.0
                    hs.inputs["Saturation"].default_value = 1.0 if "CLOTH" in m.name else 0.0
                    hs.inputs["Value"].default_value = 1.0 if "CLOTH" in m.name else 0.35
                    nt.links.new(nd.outputs["Color"], hs.inputs["Color"])
                    for l in links: nt.links.new(hs.outputs["Color"], l.to_socket)
from mathutils import Vector as V
sc = bpy.context.scene
day = next(s for s in shots.SHOTS if s.get("day"))
f0, f1 = day["f0"], day["f1"]
# light: day sky + soft sun, no moon, no lamps, no rain, thin morning mist
wk.hdri_world(sc, os.path.join(FILM, "assets", "hdri", "kloofendal_48d_partly_cloudy_puresky_4k.hdr"), strength=1.2, light=1.0, rot_z_deg=40)
for o in bpy.data.objects:
    if o.type == "LIGHT" and (o.name.startswith("lampL") or o.name in ("Moon", "Flash Sun", "Dawn Sun", "stove_glow") or o.name.startswith("winL")):
        o.data.energy = 0.0
        if o.data.animation_data: o.data.animation_data_clear()
for nm in ("Rain",):
    o = bpy.data.objects.get(nm)
    if o: o.hide_render = True
fog = bpy.data.objects.get("fog_volume")
if fog:
    for n in fog.active_material.node_tree.nodes:
        if n.type == "PRINCIPLED_VOLUME": n.inputs["Density"].default_value = 0.003; n.inputs["Color"].default_value = (0.9, 0.93, 0.97, 1)
sd = bpy.data.lights.new("Day Sun", "SUN"); sd.energy = 3.2; sd.color = (1.0, 0.95, 0.88); sd.angle = math.radians(3)
so = bpy.data.objects.new("Day Sun", sd); sc.collection.objects.link(so); so.rotation_euler = (math.radians(50), 0, math.radians(35))
for m in bpy.data.materials:                     # the platform dries: wet sheen off the day floor
    if m.name in ("platform", "edge"):
        b = m.node_tree.nodes.get("Principled BSDF")
        if b and not b.inputs["Roughness"].links: b.inputs["Roughness"].default_value = 0.75
# the cast in the day shot is already keyed by film.py (Mohan, Ramesh); add recoloured copies as passengers
rnd = random.Random(3)
with bpy.data.libraries.load(film.CHARS, link=False) as (src, dst):
    dst.collections = [c for c in src.collections if c in ("CH_Mohan", "CH_Ramesh", "CH_Meera")] * 1
spots = [(-9.0, 1.2, 160), (-4.5, -0.8, 30), (-1.5, 1.6, 200), (2.5, -1.4, -60), (-7.0, -2.0, 90), (0.5, 0.2, 120)]
WALKS = [[(-12.0, 1.0), (-3.0, 1.0)], [(-0.5, -1.2), (-9.5, -1.2)], [(-8.0, 2.1), (0.5, 2.1)], [(-4.5, -2.3), (-13.0, -2.0)]]
k = 0
for rep in range(3):
    with bpy.data.libraries.load(film.CHARS, link=False) as (src, dst2):
        dst2.collections = [c for c in src.collections if c in ("CH_Mohan", "CH_Ramesh")]     # never a Meera look-alike by day
    for c in dst2.collections:
        if k >= len(spots): break
        sc.collection.children.link(c)
        hue_k = [0.15, 0.35, 0.55, 0.7, 0.85, 0.95][k]
        anime_extra(c, hue_k) if film.CAST == "anime" else wk.recolour(c, hue_k)
        for o in c.all_objects:
            if not (film.CAST == "anime" and (".cap" in o.name or ".glasses" in o.name)): o.hide_render = False
            if o.animation_data: o.animation_data_clear()
        a = film.Actor(c.name[3:])
        if k < len(WALKS):                                   # the station is alive: passengers cross the platform
            film.walk(a, f0, f1, WALKS[k], phase0=k)
        else:
            x, y, fc = spots[k]; a.key(f0, film.p_stand_b if k % 2 else film.p_stand, (x, y), 0.0, fc)
        k += 1
# daylight exposure and a pale day haze (the night compositor mixes toward navy), no per-shot key/rim, stronger sun + sky
sc.view_settings.exposure = 0.9
for nm in ("Key", "Rim"):
    o = bpy.data.objects.get(nm)
    if o:
        if o.data.animation_data: o.data.animation_data_clear()
        o.data.energy = 0.0
sd.energy = 6.0
ng = sc.compositing_node_group
if ng:
    for n_ in ng.nodes:
        if n_.bl_idname == "ShaderNodeMix" and not n_.inputs[7].links: n_.inputs[7].default_value = (0.62, 0.68, 0.76, 1.0)
        if n_.bl_idname == "ShaderNodeMath" and n_.operation == "MULTIPLY" and n_.use_clamp: n_.inputs[1].default_value = 0.45
for m in bpy.data.materials:                     # lamps unlit by day
    if m.name.startswith("glass_warm") or m.name.startswith("lamp_glass"):
        b = m.node_tree.nodes.get("Principled BSDF")
        if b:
            if b.inputs["Emission Strength"].links:
                for l in list(b.inputs["Emission Strength"].links): m.node_tree.links.remove(l)
            b.inputs["Emission Strength"].default_value = 0.0
sc.frame_start, sc.frame_end = f0, f1
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "out", "day_anime.blend" if film.CAST == "anime" else "day.blend"))
print("DAY SAVED", f0, f1, k, "extras")
