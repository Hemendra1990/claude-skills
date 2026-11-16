"""Make the desert shot file render fast: thousands of scrub / Joshua-tree copies -> one Geometry Nodes instancer per
prototype mesh (EEVEE draws instances in batches), no shadows on small lamps, lighter volumes, 16 samples.
    blender -b out/desert_shot.blend --python desert_fast.py -- out/desert_fast.blend"""
import bpy, sys, time
from collections import defaultdict

out = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
t0 = time.time()
cs = bpy.data.collections["Scrub"]
groups = defaultdict(list)
for o in list(cs.objects):
    if o.type == "MESH":
        groups[o.data.name].append(o)
proto_col = bpy.data.collections.get("Inst Protos") or bpy.data.collections.new("Inst Protos")
if proto_col.name not in sc.collection.children:
    sc.collection.children.link(proto_col)
n_inst = 0
for mname, obs in groups.items():
    src = obs[0]
    proto = bpy.data.objects.new("Proto " + mname, src.data)
    proto_col.objects.link(proto)
    proto.hide_render = True
    proto.hide_viewport = True
    me = bpy.data.meshes.new("Pts " + mname)
    me.vertices.add(len(obs))
    me.vertices.foreach_set("co", [c for o in obs for c in o.location])
    rot = me.attributes.new("irot", "FLOAT_VECTOR", "POINT")
    scl = me.attributes.new("iscl", "FLOAT_VECTOR", "POINT")
    rot.data.foreach_set("vector", [c for o in obs for c in o.rotation_euler])
    scl.data.foreach_set("vector", [c for o in obs for c in o.scale])
    pts = bpy.data.objects.new("Inst " + mname, me)
    cs.objects.link(pts)
    ng = bpy.data.node_groups.new("Inst " + mname, "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, L = ng.nodes, ng.links
    gi = N.new("NodeGroupInput"); go = N.new("NodeGroupOutput")
    oi = N.new("GeometryNodeObjectInfo"); oi.inputs["Object"].default_value = proto
    try:
        oi.inputs["As Instance"].default_value = True
    except Exception:
        pass
    iop = N.new("GeometryNodeInstanceOnPoints")
    ra = N.new("GeometryNodeInputNamedAttribute"); ra.data_type = "FLOAT_VECTOR"; ra.inputs["Name"].default_value = "irot"
    sa = N.new("GeometryNodeInputNamedAttribute"); sa.data_type = "FLOAT_VECTOR"; sa.inputs["Name"].default_value = "iscl"
    L.new(gi.outputs[0], iop.inputs["Points"])
    L.new(oi.outputs["Geometry"], iop.inputs["Instance"])
    L.new(ra.outputs["Attribute"], iop.inputs["Rotation"])
    L.new(sa.outputs["Attribute"], iop.inputs["Scale"])
    L.new(iop.outputs["Instances"], go.inputs[0])
    md = pts.modifiers.new("Inst", "NODES"); md.node_group = ng
    for o in obs:
        bpy.data.objects.remove(o)
    n_inst += len(obs)
print("INSTANCED", n_inst, "copies into", len(groups), "instancers", round(time.time() - t0, 1), "s")
ns = 0
for o in bpy.data.objects:
    if o.type == "LIGHT" and o.data.type != "SUN":
        if o.data.use_shadow:
            ns += 1
        o.data.use_shadow = False
print("SHADOWS OFF on", ns, "lamps")
e = sc.eevee
e.taa_render_samples = 16
e.volumetric_tile_size = "16"
e.volumetric_end = 400.0
e.volumetric_samples = 32
print("OBJECTS NOW", len(bpy.data.objects))
bpy.ops.wm.save_as_mainfile(filepath=out)
print("SAVED", out)
