#!/usr/bin/env python3
"""Render a stickman film in resumable chunks, join losslessly, mux the mix.
usage: render_film.py FILM_DIR [--out FILM_DIR/final/<slug>_1080p.mp4] [--audio FILM_DIR/mix.wav] [--chunk 1800] [--scale 1]
                      [--concurrency 4] [--crf 18] [--frames A-B] [--project /Volumes/Learning/KevitChannel2DAnimation/stickman]
Needs FILM_DIR/props.json from `stick_plan.py resolve`. Measured 2026-11-20 on the M5: 1080p renders at about real time
(20 s of film in 20 s at concurrency 4), so an 8-minute film is ~8-12 min. Chunks are kept: a re-run renders only what is
missing; delete a chunk to redo it (after a plan fix, re-resolve, delete the affected chunks, re-run).
--frames A-B renders just that range to FILM_DIR/render/preview_A-B.mp4 (quick check of a fixed shot)."""
import argparse, json, os, shutil, subprocess, sys

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("film"); ap.add_argument("--out", default=""); ap.add_argument("--audio", default="")
    ap.add_argument("--chunk", type=int, default=1800); ap.add_argument("--scale", default="1"); ap.add_argument("--concurrency", type=int, default=4)
    ap.add_argument("--crf", type=int, default=18); ap.add_argument("--frames", default=""); ap.add_argument("--tmp", default="/Volumes/Learning/remotion-tmp")
    ap.add_argument("--project", default="/Volumes/Learning/KevitChannel2DAnimation/stickman"); a = ap.parse_args()
    film = os.path.abspath(a.film); slug = os.path.basename(film.rstrip("/")); props = os.path.join(film, "props.json")
    if not os.path.exists(props): sys.exit("no props.json: run stick_plan.py resolve first")
    total = json.load(open(props))["plan"]["frames"]
    rdir = os.path.join(film, "render"); os.makedirs(rdir, exist_ok=True); os.makedirs(a.tmp, exist_ok=True)
    env = dict(os.environ, TEMP=a.tmp, TMP=a.tmp, TMPDIR=a.tmp, REMOTION_TMP=a.tmp)
    bdir = os.path.join(rdir, "bundle"); shutil.rmtree(bdir, ignore_errors=True)
    if subprocess.run(["npx", "remotion", "bundle", "src/index.ts", "--out-dir", bdir], cwd=a.project, env=env).returncode: sys.exit("bundle failed")
    def render(s, e, path):
        r = subprocess.run(["npx", "remotion", "render", bdir, "StickFilm", path + ".part.mp4", f"--props={props}", f"--frames={s}-{e}", "--codec", "h264",
                            "--crf", str(a.crf), f"--concurrency={a.concurrency}", "--scale", a.scale, "--muted"], cwd=a.project, env=env)
        if r.returncode: sys.exit(f"frames {s}-{e} failed; fix and re-run (finished chunks are kept)")
        os.replace(path + ".part.mp4", path)
    if a.frames:
        s, e = [int(x) for x in a.frames.split("-")]; p = os.path.join(rdir, f"preview_{s}-{e}.mp4"); render(s, e, p)
        shutil.rmtree(bdir, ignore_errors=True); print("wrote", p); return
    parts = []
    for s in range(0, total, a.chunk):
        e = min(total, s + a.chunk) - 1; p = os.path.join(rdir, f"chunk_{s:06d}-{e:06d}.mp4"); parts.append(p)
        if os.path.exists(p) and os.path.getsize(p) > 1000: print("have", os.path.basename(p)); continue
        print(f"render frames {s}-{e} of {total}", flush=True); render(s, e, p)
    lst = os.path.join(rdir, "list.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    out = a.out or os.path.join(film, "final", f"{slug}_1080p.mp4"); os.makedirs(os.path.dirname(out), exist_ok=True)
    silent = out[:-4] + "_silent.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent], check=True)
    audio = a.audio or os.path.join(film, "mix.wav")
    if os.path.exists(audio):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", silent, "-i", audio, "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", out], check=True)
        os.remove(silent)
    else: os.replace(silent, out); print("no mix.wav: video is silent")
    shutil.rmtree(bdir, ignore_errors=True)
    subprocess.run(f'find "{a.tmp}" -maxdepth 1 -name "remotion-webpack-bundle-*" -type d -exec rm -rf {{}} +', shell=True)
    print("wrote", out)

if __name__ == "__main__":
    main()
