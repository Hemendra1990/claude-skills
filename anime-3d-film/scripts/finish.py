# finish.py - frames + mix -> YouTube mp4 (H.264 CRF 18, AAC 192k, BT.709 limited range, fade to black at the end).
#   python3 finish.py FRAMES_DIR AUDIO.wav OUT.mp4 [--fps 30] [--f0 0] [--f1 N] [--height 1080] [--sat 1.0] [--fade 1.2]
#                     [--grade A-B:FILTERS ...]
# --grade applies ffmpeg filters to output frames A..B only, e.g. a cold flashback:
#   --grade "9120-9870:eq=saturation=0.35:brightness=-0.02,colorbalance=bs=0.10:bm=0.06,vignette=PI/4.5"
# Frames are %05d.jpg. Full-range JPEGs are converted to TV range (players show crushed blacks otherwise).
import os, subprocess, sys
a = sys.argv[1:]
frames, audio, out = a[0], a[1], a[2]
opt = lambda k, d: type(d)(a[a.index(k) + 1]) if k in a else d
fps, f0, f1, height = opt("--fps", 30), opt("--f0", 0), opt("--f1", -1), opt("--height", 0)
sat, fade = opt("--sat", 1.0), opt("--fade", 1.2)
if f1 < 0: f1 = max(int(n[:5]) for n in os.listdir(frames) if n.endswith(".jpg"))
n = f1 - f0 + 1
vf, spans = [], []
for i, x in enumerate(a):
    if x == "--grade":
        rng, filt = a[i + 1].split(":", 1); g0, g1 = (int(v) - f0 for v in rng.split("-")); spans.append((g0, g1))
        en = "between(n,%d,%d)" % (g0, g1)
        vf += ["%s:enable='%s'" % (f, en) for f in filt.split(",")]
if sat != 1.0:
    rest = "+".join("between(n,%d,%d)" % s for s in spans)
    vf.append("eq=saturation=%s" % sat + (":enable='not(%s)'" % rest if rest else ""))
if fade > 0: vf.append("fade=t=out:st=%.3f:d=%s" % ((n - int(fade * fps) - 4) / fps, fade))
vf.append("scale=in_range=full:out_range=tv,format=yuv420p")
if height: vf.insert(0, "scale=-2:%d:flags=lanczos" % height)
cmd = ["ffmpeg", "-v", "error", "-y", "-framerate", str(fps), "-start_number", str(f0), "-i", os.path.join(frames, "%05d.jpg"),
       "-ss", "%.3f" % (f0 / fps), "-i", audio, "-frames:v", str(n), "-vf", ",".join(vf),
       "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709",
       "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-shortest", out]
subprocess.run(cmd, check=True); print("FINISHED", out, n, "frames")
