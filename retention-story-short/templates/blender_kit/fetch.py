#!/usr/bin/env python3
"""Download BlenderKit assets one at a time into the open Blender, each into its own collection A_<id8>.
fetch.py <id8>[:resolution] ...   (records must exist in raw/<id8>.json; default resolution_1K)"""
import sys, time, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from bl import send
K = pathlib.Path(__file__).resolve().parent
def run(code):
    r = send({"type": "execute_code", "params": {"code": code}})
    if r.get("status") != "success": raise SystemExit("ERROR " + str(r.get("message", r))[:3000])
    return r["result"].get("result", "")
PRE = f"""
import bpy, json, pathlib
K = pathlib.Path({str(K)!r})
def coll(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(c)
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[c.name]
    return c
"""
print(run(PRE + """
if not bpy.data.filepath: bpy.ops.wm.save_as_mainfile(filepath=str(K / 'kit.blend'))
print('blend', bpy.data.filepath)
"""))
for a in sys.argv[1:]:
    sid, res = (a.split(":") + ["resolution_1K"])[:2]
    out = run(PRE + f"""
from bl_ext.user_default.blenderkit import search, download
c = coll('A_{sid}')
if len(c.all_objects): print('have', len(c.all_objects))
else:
    ad = search.parse_result(json.loads((K / 'raw/{sid}.json').read_text()))
    ok = download.start_download(ad, model_location=(0, 0, 0), model_rotation=(0, 0, 0), resolution={res!r}, cast_parent='', target_object='', target_collection='', material_target_slot=0, replace=False, replace_resolution=False, parent=None, node_x=0.0, node_y=0.0, nodegroup_mode='')
    print('started', ok)
""")
    print(sid, out.strip(), flush=True)
    if out.startswith("have"): continue
    t = time.time()
    while time.time() - t < 420:
        time.sleep(3)
        st = run(f"import bpy\nfrom bl_ext.user_default.blenderkit import download\nc = bpy.data.collections['A_{sid}']\nprint(len(download.download_tasks), len(c.all_objects))").split()
        if st[0] == "0" and int(st[1]) > 0: break
        if st[0] == "0" and time.time() - t > 40: break
    print("   ", sid, "tasks", st[0], "objects", st[1], f"{time.time() - t:.0f}s", flush=True)
print(run("import bpy\nbpy.ops.wm.save_mainfile()\nprint('saved')"))
