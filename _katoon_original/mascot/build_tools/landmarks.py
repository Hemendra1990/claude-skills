import bpy, sys, os, json
import numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; OUT = A[0]
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, "prep.blend"))
b = bpy.data.objects["mor_body"]; V = np.array([v.co for v in b.data.vertices])
x, y, z = V[:, 0], V[:, 1], V[:, 2]
def st(m, lab):
    s = V[m]
    print(lab, len(s), "x", np.round(np.percentile(s[:, 0], [5, 50, 95]), 3), "y", np.round(np.percentile(s[:, 1], [5, 50, 95]), 3), "z", np.round(np.percentile(s[:, 2], [5, 50, 95]), 3))
for zz in (0.02, 0.08, 0.15, 0.22, 0.27, 0.32):
    m = (np.abs(z - zz) < 0.01) & (y < -0.2) & (y > -0.5)
    s = V[m]
    if len(s):
        xl = s[s[:, 0] > s[:, 0].mean()]; xr = s[s[:, 0] <= s[:, 0].mean()]
        print(f"z={zz}: n={len(s)} L x/y med {np.round(np.median(xl[:,0]),3)},{np.round(np.median(xl[:,1]),3)}  R {np.round(np.median(xr[:,0]),3)},{np.round(np.median(xr[:,1]),3)}  y-range {np.round(s[:,1].min(),3)}..{np.round(s[:,1].max(),3)}")
st(y < V[:, 1].min() + 0.01, "beaktip")
st((z > 0.80) & (z < 0.88) & (y < -0.53), "head")
st(z > 0.93, "crest top")
for zz in (0.55, 0.62, 0.70, 0.78):
    m = (np.abs(z - zz) < 0.01) & (y < -0.40); s = V[m]; print(f"neck z={zz} x med {np.round(np.median(s[:,0]),3)} y {np.round(s[:,1].min(),3)}..{np.round(s[:,1].max(),3)} x {np.round(s[:,0].min(),3)}..{np.round(s[:,0].max(),3)}")
for yy in (-0.45, -0.35, -0.25, -0.15):
    m = (np.abs(y - yy) < 0.01); s = V[m]; print(f"body y={yy} z {np.round(s[:,2].min(),3)}..{np.round(s[:,2].max(),3)} x {np.round(s[:,0].min(),3)}..{np.round(s[:,0].max(),3)}")
