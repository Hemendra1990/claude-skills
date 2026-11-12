#!/usr/bin/env python3
"""Render a long Remotion composition in resumable chunks, join them without re-encoding, and mux the mix.
usage: render_long.py --project DIR --comp NAME --frames TOTAL --out final.mp4 [--audio mix.wav] [--chunk 900]
                      [--scale 1] [--concurrency 3] [--crf 16] [--tmp /Volumes/Learning/remotion-tmp]
Why chunks: a 10-minute 1080p render takes 1-2 hours; one Chromium crash (seen at concurrency 4 on a busy scene) would
lose all of it. Each chunk is its own file, so a re-run only renders what is missing. Delete a chunk to re-render it."""
import argparse, os, subprocess, sys

def main():
    ap = argparse.ArgumentParser()
    for k, d in [("--project", None), ("--comp", None), ("--out", None), ("--audio", ""), ("--entry", "src/index.ts"), ("--tmp", "/Volumes/Learning/remotion-tmp")]: ap.add_argument(k, default=d)
    ap.add_argument("--frames", type=int, required=True); ap.add_argument("--chunk", type=int, default=900); ap.add_argument("--scale", default="1")
    ap.add_argument("--concurrency", type=int, default=3); ap.add_argument("--crf", type=int, default=16); a = ap.parse_args()
    out = os.path.abspath(a.out); cdir = out[:-4] + "_chunks"; os.makedirs(cdir, exist_ok=True); os.makedirs(a.tmp, exist_ok=True)
    env = dict(os.environ, TEMP=a.tmp, TMP=a.tmp, REMOTION_TMP=a.tmp); parts = []
    # bundle once per run (each `render <entry>` call would re-bundle and copy public/ again); the bundle is deleted at the end
    bdir = os.path.join(cdir, "bundle"); import shutil; shutil.rmtree(bdir, ignore_errors=True)
    if subprocess.run(["npx", "remotion", "bundle", a.entry, "--out-dir", bdir], cwd=a.project, env=env).returncode: sys.exit("bundle failed")
    for s in range(0, a.frames, a.chunk):
        e = min(a.frames, s + a.chunk) - 1; p = os.path.join(cdir, f"chunk_{s:06d}-{e:06d}.mp4"); parts.append(p)
        if os.path.exists(p) and os.path.getsize(p) > 1000: print("have", os.path.basename(p)); continue
        print(f"render frames {s}-{e}", flush=True)
        r = subprocess.run(["npx", "remotion", "render", bdir, a.comp, p + ".part.mp4", f"--frames={s}-{e}", "--codec", "h264", "--crf", str(a.crf), "--gl=angle",
                            f"--concurrency={a.concurrency}", "--scale", a.scale, "--muted"], cwd=a.project, env=env)
        if r.returncode: sys.exit(f"chunk {s}-{e} failed; fix and re-run (finished chunks are kept)")
        os.replace(p + ".part.mp4", p)
    lst = os.path.join(cdir, "list.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    silent = out[:-4] + "_silent.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent], check=True)
    if a.audio:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", silent, "-i", a.audio, "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", out], check=True)
    else: os.replace(silent, out)
    shutil.rmtree(bdir, ignore_errors=True); print("wrote", out)

if __name__ == "__main__":
    main()
