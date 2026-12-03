"""Speed pass for the Puri main shot file: thousands of house / tree / palm copies -> one Geometry Nodes instancer per
prototype mesh (EEVEE draws instances in batches). House tint moves from the object colour to an instance attribute
'hcol' read by the wall material (Attribute node, Instancer). Adapted from examples/u2_ufo/desert_fast.py.
    blender -b out/main.blend --python fast.py -- out/main_fast.blend [--samples 16]
"""
import bpy, sys, time
from collections import defaultdict

argv = sys.argv[sys.argv.index("--") + 1:]
out = argv[0]
samples = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else 16
sc = bpy.context.scene
t0 = time.time()
proto_col = bpy.data.collections.get("Inst Protos") or bpy.data.collections.new("Inst Protos")
if proto_col.name not in [c.name for c in sc.collection.children]:
    sc.collection.children.link(proto_col)
total = 0
for cname in ("TOWN", "TREES", "PALMS"):
    cs = bpy.data.collections.get(cname)
    if cs is None:
        continue
    groups = defaultdict(list)
    for o in list(cs.objects):
        if o.type == "MESH" and not o.hide_render:
            groups[(o.data.name, o.visible_shadow)].append(o)
    for (mname, shadow), obs in groups.items():
        if len(obs) < 3:
            continue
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
        col = me.attributes.new("hcol", "FLOAT_COLOR", "POINT")
        rot.data.foreach_set("vector", [c for o in obs for c in o.rotation_euler])
        scl.data.foreach_set("vector", [c for o in obs for c in o.scale])
        col.data.foreach_set("color", [c for o in obs for c in o.color])
        pts = bpy.data.objects.new("Inst " + mname, me)
        cs.objects.link(pts)
        pts.visible_shadow = shadow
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
        total += len(obs)
print("INSTANCED", total, "copies", round(time.time() - t0, 1), "s")
# house wall tint: Object Info colour -> instancer attribute
m = bpy.data.materials.get("H Plaster")
if m:
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type == "OBJECT_INFO":
            at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_type = "INSTANCER"; at.attribute_name = "hcol"
            for l in list(n.outputs["Color"].links):
                nt.links.new(at.outputs["Color"], l.to_socket)
            nt.nodes.remove(n)
sc.eevee.taa_render_samples = samples
print("OBJECTS NOW", len(bpy.data.objects))
bpy.ops.wm.save_as_mainfile(filepath=out)
print("SAVED", out)
