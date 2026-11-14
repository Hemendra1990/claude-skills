"""Pre-render checks, rendering, and turning a PNG sequence into an mp4.

Both tutorials render each shot as a PNG sequence into its own folder, so one bad frame can be re-rendered, and
only then make a video file. Tutorial 2 part 8 does the conversion in Blender's Video Sequencer.

The checks in preflight() are the mistakes the two artists actually hit:
  - Render Region left ticked when the output was set up (tutorial 2 parts 1 and 5)
  - an object hidden in the viewport that still rendered and covered an arrow (tutorial 1, 2:25:36)
  - a cloth cache marked outdated at render time
  - a frame range longer than the animation (tutorial 1 keyed to frame 313 and rendered to 289)

Command line:

    blender -b shot.blend --python render_setup.py -- preflight
    blender -b shot.blend --python render_setup.py -- still 60 /path/preview.png
    blender -b shot.blend --python render_setup.py -- animation
    blender -b --python render_setup.py -- mp4 "/path/render sequence/scene 1" /path/scene1.mp4 30
"""
import glob
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import zd_compat as zc


# ---------------------------------------------------------------- checks

def preflight(scene=None, expect_fps=None, expect_res=(1080, 1920)):
    """Return a list of (level, message). level is 'ERROR' (the render will be wrong) or 'WARN' (look at it)."""
    scene = scene or bpy.context.scene
    r = scene.render
    out = []

    def add(level, msg):
        out.append((level, msg))

    if scene.camera is None:
        add("ERROR", "no active camera in the scene")
    if r.use_border:
        add("ERROR", "Render Region is ticked (Output > Format): only part of the frame will render")
    if (r.resolution_x, r.resolution_y) != tuple(expect_res):
        add("WARN", "resolution is %dx%d, expected %dx%d" % (r.resolution_x, r.resolution_y, *expect_res))
    if r.resolution_percentage != 100:
        add("WARN", "resolution scale is %d %%" % r.resolution_percentage)
    if expect_fps and r.fps != expect_fps:
        add("ERROR", "frame rate is %d fps, the project uses %d" % (r.fps, expect_fps))
    if not r.filepath or r.filepath.rstrip("/\\") in ("/tmp", "//", ""):
        add("ERROR", "output path is still the default (%r); set a folder per shot" % r.filepath)
    if r.image_settings.file_format not in ("PNG", "OPEN_EXR", "OPEN_EXR_MULTILAYER", "TIFF", "JPEG"):
        add("WARN", "output format is %s; render an image sequence so single frames can be redone"
            % r.image_settings.file_format)

    # hidden in the viewport but still set to render, and the reverse
    for ob in scene.objects:
        animated = any(fc.data_path in ("hide_viewport", "hide_render") for fc in zc.fcurves(ob))
        if animated:
            continue
        viewport_hidden = ob.hide_viewport or ob.hide_get()
        if viewport_hidden and not ob.hide_render and ob.type in ("MESH", "CURVE", "FONT", "SURFACE", "META", "VOLUME"):
            add("WARN", "%s is hidden in the viewport but will render (turn off its camera icon)" % ob.name)

    # animation extent against the frame range
    last_key = 0
    for id_block in list(scene.objects) + [o.data.shape_keys for o in scene.objects
                                           if getattr(o.data, "shape_keys", None)]:
        for fc in zc.fcurves(id_block):
            if fc.keyframe_points:
                last_key = max(last_key, int(fc.keyframe_points[-1].co.x))
    if last_key and last_key > scene.frame_end:
        add("WARN", "keys run to frame %d but the render stops at %d" % (last_key, scene.frame_end))
    if last_key and last_key < scene.frame_end - scene.render.fps:
        add("WARN", "nothing is keyed after frame %d; the last %d frames will be still"
            % (last_key, scene.frame_end - last_key))

    # physics caches
    for ob in scene.objects:
        for m in ob.modifiers:
            if m.type in ("CLOTH", "SOFT_BODY"):
                pc = m.point_cache
                if not pc.is_baked:
                    add("ERROR", "%s: %s cache is not baked" % (ob.name, m.type.lower()))
                elif pc.is_outdated:
                    # A baked cache keeps playing while flagged outdated (tested: the towel still drapes). The flag
                    # appears after any edit to the cloth object, including smooth shading or a modifier added later.
                    add("WARN", "%s: baked %s cache is flagged outdated. It still plays; bake again only if cloth or "
                        "collider settings changed since the bake" % (ob.name, m.type.lower()))
                if pc.frame_end < scene.frame_end:
                    add("WARN", "%s: simulation ends at %d, before the last frame %d" % (ob.name, pc.frame_end, scene.frame_end))
            if m.type == "FLUID" and m.fluid_type == "DOMAIN" and m.domain_settings.cache_type == "REPLAY":
                add("WARN", "%s: smoke cache is Replay; bake it (cache type All) before a background render" % ob.name)

    if scene.render.engine == "CYCLES" and scene.cycles.device != "GPU":
        add("WARN", "Cycles is on the CPU")
    return out


def report(problems):
    if not problems:
        zc.log("preflight: clean")
    for level, msg in problems:
        zc.log("preflight %s: %s" % (level, msg))
    return not any(level == "ERROR" for level, _ in problems)


# ---------------------------------------------------------------- render

def render_still(frame, filepath, scene=None, percentage=None):
    """Render one frame to a file without disturbing the shot's sequence output path."""
    scene = scene or bpy.context.scene
    r = scene.render
    keep = (r.filepath, r.resolution_percentage, scene.frame_current)
    filepath = os.path.abspath(os.path.expanduser(filepath))
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    try:
        scene.frame_set(frame)
        r.filepath = filepath
        if percentage:
            r.resolution_percentage = percentage
        bpy.ops.render.render(write_still=True)
    finally:
        r.filepath, r.resolution_percentage = keep[0], keep[1]
        scene.frame_set(keep[2])
    if not os.path.isfile(filepath) and not glob.glob(os.path.splitext(filepath)[0] + "*"):
        raise zc.ZDError("render finished but no file was written at %s" % filepath)
    return filepath


def render_animation(scene=None, force=False, percentage=None, step=None):
    """Render the shot's frame range to its PNG sequence folder. Refuses to start while preflight has errors."""
    scene = scene or bpy.context.scene
    if not report(preflight(scene)) and not force:
        raise zc.ZDError("preflight found errors; fix them or pass force=True")
    r = scene.render
    keep = (r.resolution_percentage, scene.frame_step)
    try:
        if percentage:
            r.resolution_percentage = percentage
        if step:
            scene.frame_step = step
        bpy.ops.render.render(animation=True)
    finally:
        r.resolution_percentage, scene.frame_step = keep
    return r.filepath


# ---------------------------------------------------------------- image sequence to video

def _sequence_files(folder):
    files = sorted(glob.glob(os.path.join(folder, "*.png")))
    if not files:
        raise zc.ZDError("no PNG frames in %s" % folder)
    return files


def sequence_to_mp4_vse(folder, out_path, fps=30, quality="PERC_LOSSLESS"):
    """The tutorial's way (part 8): load the frames as an image strip in the Video Sequencer and render H.264 in an
    MPEG-4 container with no audio. Read on screen: 1080 x 1920, 30 fps, quality Medium at first and Perceptually
    Lossless for the final. Runs in a new scene so the shot is untouched."""
    files = _sequence_files(folder)
    out_path = os.path.abspath(os.path.expanduser(out_path))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    img = bpy.data.images.load(files[0], check_existing=False)
    width, height = img.size
    bpy.data.images.remove(img)

    sc = bpy.data.scenes.new("ZD Sequence to MP4")
    r = sc.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = width, height, 100
    r.fps, r.fps_base = int(fps), 1.0
    sc.frame_start, sc.frame_end = 1, len(files)
    se = sc.sequence_editor_create()
    strips = se.strips if hasattr(se, "strips") else se.sequences        # 5.x renamed sequences to strips
    strip = strips.new_image("frames", files[0], 1, 1)
    for f in files[1:]:
        strip.elements.append(os.path.basename(f))
    im = r.image_settings
    if hasattr(im, "media_type"):
        im.media_type = "VIDEO"
    im.file_format = "FFMPEG"
    r.ffmpeg.format = "MPEG4"
    r.ffmpeg.codec = "H264"
    r.ffmpeg.constant_rate_factor = quality
    r.ffmpeg.audio_codec = "NONE"
    r.use_file_extension = False
    r.filepath = out_path
    try:
        with bpy.context.temp_override(scene=sc):
            bpy.ops.render.render(animation=True, scene=sc.name)
    finally:
        bpy.data.scenes.remove(sc)
    if not os.path.isfile(out_path):
        raise zc.ZDError("video was not written: %s" % out_path)
    return out_path


def sequence_to_mp4(folder, out_path, fps=30, crf=14):
    """Same job with the ffmpeg command line when it is installed, falling back to the Video Sequencer.
    The ffmpeg route is my addition: it is faster and needs no Blender scene. yuv420p keeps the file playable on
    phones and in every editor."""
    files = _sequence_files(folder)
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        return sequence_to_mp4_vse(folder, out_path, fps)
    out_path = os.path.abspath(os.path.expanduser(out_path))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    cmd = [ffmpeg, "-y", "-v", "error", "-framerate", str(fps), "-pattern_type", "glob",
           "-i", os.path.join(folder, "*.png"), "-c:v", "libx264", "-crf", str(crf), "-preset", "slow",
           "-pix_fmt", "yuv420p", "-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2", "-movflags", "+faststart", out_path]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0 or not os.path.isfile(out_path):
        raise zc.ZDError("ffmpeg failed: %s" % res.stderr[-400:])
    zc.log("wrote %s from %d frames at %s fps" % (out_path, len(files), fps))
    return out_path


# ---------------------------------------------------------------- command line

def _main(argv):
    if not argv:
        print(__doc__)
        return 0
    cmd = argv[0]
    if cmd == "preflight":
        return 0 if report(preflight()) else 1
    if cmd == "still":
        if len(argv) < 3:
            raise zc.ZDError("usage: still FRAME FILE [PERCENT]")
        print(render_still(int(argv[1]), argv[2], percentage=int(argv[3]) if len(argv) > 3 else None))
        return 0
    if cmd == "animation":
        print(render_animation(percentage=int(argv[1]) if len(argv) > 1 else None))
        return 0
    if cmd == "mp4":
        if len(argv) < 3:
            raise zc.ZDError("usage: mp4 FRAME_FOLDER OUT.mp4 [FPS]")
        print(sequence_to_mp4(argv[1], argv[2], int(argv[3]) if len(argv) > 3 else 30))
        return 0
    raise zc.ZDError("unknown command %r (preflight, still, animation, mp4)" % cmd)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    try:
        code = _main(args)
    except zc.ZDError as e:
        zc.log("ERROR: %s" % e)
        code = 2
    if code:
        sys.exit(code)
