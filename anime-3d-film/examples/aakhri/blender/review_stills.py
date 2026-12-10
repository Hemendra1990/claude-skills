# review_stills.py - one still per camera piece (the 237 cuts) for the staging reviewers.
#   Blender -b out/film.blend --python review_stills.py -- OUTDIR [PCT] [SAMPLES] [--only 12,40,...]
import bpy, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import shots as S
a = sys.argv[sys.argv.index("--") + 1:]
out = a[0]; pct = int(a[1]) if len(a) > 1 and a[1].isdigit() else 33; smp = int(a[2]) if len(a) > 2 and a[2].isdigit() else 8
only = {int(x) for x in a[a.index("--only") + 1].split(",")} if "--only" in a else None
sc = bpy.context.scene; sc.render.resolution_percentage = pct; sc.eevee.taa_render_samples = smp
sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 88
os.makedirs(out, exist_ok=True); n = 0
def line_of(f):
    for it in S.TL["items"]:
        if it["f0"] <= f <= it["f1"]: return it["id"]
    return "gap"
for k, s in enumerate(S.SHOTS):
    if only is not None and k not in only: continue
    for j, (a_, b_, c) in enumerate(S.subcams(s)):
        f = (a_ + b_) // 2; p = os.path.join(out, "s%03d_%d_f%05d_%s.jpg" % (k, j, f, line_of(a_)))
        if os.path.exists(p): continue
        sc.frame_set(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True); n += 1
print("REVIEW STILLS", n)
