# lip_strips.py - frames for the lip-sync review: Blender -b out/film.blend --python lip_strips.py -- OUTDIR id1,id2,...
# for each line id: the speaker's close-up piece; 16 frames every 2nd frame from the loudest 1.1 s of the line, 25 %.
import bpy, sys, os, json, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import shots as S
a = sys.argv[sys.argv.index("--") + 1:]; out = a[0]; ids = a[1].split(",")
ROLE = {"MEERA": "Meera", "ARJUN": "Arjun", "STATIONMASTER": "Ramesh", "CHAIWALA": "Mohan"}
sc = bpy.context.scene; sc.render.resolution_percentage = 30; sc.eevee.taa_render_samples = 6
sc.render.image_settings.file_format = "JPEG"; os.makedirs(out, exist_ok=True)
VD = os.path.join(S.FILM, S.VOICE_DIR); meta = {}
for lid in ids:
    it = S.ITEMS[lid]; role = it["role"]
    raw = subprocess.run(["ffmpeg", "-v", "quiet", "-i", os.path.join(VD, "stem_%s.wav" % role), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
    y = np.frombuffer(raw, np.float32); hop = 16000 // 30
    env = np.array([np.sqrt(np.mean(y[f * hop:(f + 1) * hop] ** 2) + 1e-12) for f in range(it["f0"], it["f1"])])
    w = 33; best = it["f0"] + int(np.argmax(np.convolve(env, np.ones(w), "valid"))) if len(env) > w else it["f0"]
    frames = list(range(best, best + 32, 2)); meta[lid] = {"role": role, "frames": frames, "env": [float(np.sqrt(np.mean(y[f * hop:(f + 1) * hop] ** 2))) for f in frames]}
    body = next(o for o in bpy.data.collections["CH_" + ROLE[role]].all_objects if o.type == "MESH" and o.data.shape_keys and "x_mouth-open" in o.data.shape_keys.key_blocks)
    meta[lid]["open"] = []
    for f in frames:
        sc.frame_set(f); meta[lid]["open"].append(float(body.data.shape_keys.key_blocks["x_mouth-open"].value))
        sc.render.filepath = os.path.join(out, "%s_f%05d.jpg" % (lid, f)); bpy.ops.render.render(write_still=True)
json.dump(meta, open(os.path.join(out, "meta.json"), "w"))
print("LIP STRIPS", len(ids))
