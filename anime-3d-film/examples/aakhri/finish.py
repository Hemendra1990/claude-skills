# finish.py - frames + mix -> mp4 for "आख़िरी ट्रेन".
#   python3 finish.py FRAMES_DIR AUDIO.wav OUT.mp4 [--f0 0] [--f1 N] [--height 1080]
# Grade: the flashback (s6_7 .. s6_15) goes cold and desaturated with a soft vignette; the last 1.2 s fades to black.
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
a = sys.argv[1:]
frames, audio, out = a[0], a[1], a[2]
opt = lambda k, d: type(d)(a[a.index(k) + 1]) if k in a else d
f0, f1, height = opt("--f0", 0), opt("--f1", -1), opt("--height", 0)
tl = json.load(open(os.path.join(HERE, os.environ.get("AAKHRI_VOICE", "voice_el"), "timeline.json"))); fps = tl["fps"]
IT = {it["id"]: it for it in tl["items"]}
if f1 < 0: f1 = tl["frames"] + int(1.2 * fps) - 1
n = f1 - f0 + 1
fb0, fb1 = IT["s6_7"]["f0"] - f0, IT["s6_16"]["f0"] - 1 - f0          # flashback span (s6_7 .. s6_15) in output frames
fb = f"between(n,{fb0},{fb1})"
vf = [f"eq=saturation=0.35:brightness=-0.02:enable='{fb}'",
      f"colorbalance=bs=0.10:bm=0.06:rs=-0.05:enable='{fb}'",
      f"vignette=PI/4.5:enable='{fb}'",
      f"eq=saturation=1.22:enable='not({fb})'",           # night grade a touch richer (long_metrics saturation 0.28 vs ref 0.36)
      f"fade=t=out:st={(n - int(1.2 * fps) - 4) / fps:.3f}:d=1.2",     # ends on black before the audio-length trim
      "scale=in_range=full:out_range=tv,format=yuv420p"]
if height: vf.insert(0, f"scale=-2:{height}:flags=lanczos")
cmd = ["ffmpeg", "-v", "error", "-y", "-framerate", str(fps), "-start_number", str(f0), "-i", os.path.join(frames, "%05d.jpg"),
       "-ss", f"{f0 / fps:.3f}", "-i", audio, "-frames:v", str(n), "-vf", ",".join(vf),
       "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-shortest", out]
subprocess.run(cmd, check=True); print("FINISHED", out, n, "frames")
