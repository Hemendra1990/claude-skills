"""Scene, render and output setup for a vertical 3D short.

Two presets carry the values read on screen in the source tutorials. They are different on purpose; do not blend
them. Pick one per project.

  T1_EEVEE   one continuous shot, EEVEE, 24 fps      (tutorial 1, values read at 2:20:10 to 2:28:27)
  T2_CYCLES  one .blend per shot, Cycles, 30 fps     (tutorial 2 part 1, values read at 1:06:58 to 1:07:52)

Usage inside Blender:

    import scene_setup
    scene_setup.setup_shot(preset="T2_CYCLES", frames=150, out_dir="/path/project/render sequence/scene 1")
"""
import os
import bpy
import zd_compat as zc

PRESETS = {
    # tutorial 1: EEVEE, bright flat look, motion blur, compositor glow
    "T1_EEVEE": dict(
        engine="EEVEE", fps=24, res=(1080, 1920),
        eevee_render_samples=100, eevee_viewport_samples=16,
        motion_blur=True, shutter=0.20, motion_blur_steps=3,
        raytracing=True, shadows=True,
        view_transform="AgX", look="AgX - Base Contrast",
        png_compression=4,
    ),
    # tutorial 2: Cycles on the GPU, adaptive sampling, denoise, no motion blur
    "T2_CYCLES": dict(
        engine="CYCLES", fps=30, res=(1080, 1920),
        cycles_samples=256, cycles_threshold=0.1, cycles_denoise=True,
        cycles_viewport_samples=1024, cycles_viewport_threshold=0.1,
        motion_blur=False, persistent_data=True,
        view_transform=None, look=None,          # colour management panel never opened in the series
        png_compression=15,
    ),
}


def _enable_cycles_gpu(scene):
    """Cycles 'GPU Compute'. Returns the device type picked, or None when no GPU backend is usable."""
    scene.cycles.device = "GPU"
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
    except KeyError:
        return None
    for backend in ("METAL", "OPTIX", "CUDA", "HIP", "ONEAPI"):
        try:
            prefs.compute_device_type = backend
        except TypeError:
            continue
        try:
            prefs.get_devices()
        except Exception:
            pass
        devs = [d for d in prefs.devices if d.type == backend]
        if devs:
            for d in prefs.devices:
                d.use = d.type == backend
            return backend
    scene.cycles.device = "CPU"
    return None


def apply_render_preset(scene, preset):
    if preset not in PRESETS:
        raise zc.ZDError("unknown preset %r, choose from %s" % (preset, sorted(PRESETS)))
    p = PRESETS[preset]
    r = scene.render
    zc.set_engine(scene, p["engine"])
    r.resolution_x, r.resolution_y = p["res"]
    r.resolution_percentage = 100
    r.pixel_aspect_x = r.pixel_aspect_y = 1.0
    r.fps, r.fps_base = p["fps"], 1.0
    # Render Region was left ticked in two tutorial shots; a region render crops or blanks the frame.
    r.use_border = False
    r.use_crop_to_border = False
    r.film_transparent = False

    if p["engine"] == "EEVEE":
        ee = scene.eevee
        ee.taa_render_samples = p["eevee_render_samples"]
        ee.taa_samples = p["eevee_viewport_samples"]
        for attr, val in (("use_raytracing", p["raytracing"]), ("use_shadows", p["shadows"]),
                          ("motion_blur_steps", p["motion_blur_steps"])):
            if hasattr(ee, attr):
                setattr(ee, attr, val)
        r.use_motion_blur = p["motion_blur"]
        r.motion_blur_shutter = p["shutter"]
        if hasattr(r, "compositor_device"):
            try:
                r.compositor_device = "GPU"
            except TypeError:
                pass
    else:
        cy = scene.cycles
        cy.samples = p["cycles_samples"]
        cy.use_adaptive_sampling = True
        cy.adaptive_threshold = p["cycles_threshold"]
        cy.use_denoising = p["cycles_denoise"]
        cy.preview_samples = p["cycles_viewport_samples"]
        cy.use_preview_adaptive_sampling = True
        cy.preview_adaptive_threshold = p["cycles_viewport_threshold"]
        r.use_motion_blur = p["motion_blur"]
        r.use_persistent_data = p["persistent_data"]
        backend = _enable_cycles_gpu(scene)
        zc.log("Cycles device: %s" % (backend or "CPU (no GPU backend found)"))

    if p["view_transform"]:
        try:
            scene.view_settings.view_transform = p["view_transform"]
            scene.view_settings.look = p["look"]
        except TypeError as e:
            zc.log("colour management not set (%s)" % e)
    return p


def set_png_output(scene, out_dir, prefix="", compression=15):
    """PNG RGBA 8-bit image sequence into out_dir. One folder per shot, as both tutorials do."""
    r = scene.render
    out_dir = os.path.abspath(os.path.expanduser(out_dir))
    os.makedirs(out_dir, exist_ok=True)
    im = r.image_settings
    if hasattr(im, "media_type"):            # Blender 5.x splits image and video output
        im.media_type = "IMAGE"
    im.file_format = "PNG"
    im.color_mode = "RGBA"
    im.color_depth = "8"
    im.compression = compression
    r.use_file_extension = True
    r.use_overwrite = True
    r.use_placeholder = False
    r.filepath = os.path.join(out_dir, prefix)   # trailing separator when prefix is empty -> 0001.png
    return r.filepath


def setup_shot(preset="T2_CYCLES", frames=150, out_dir=None, prefix="", fps=None, start=1, scene=None):
    """Configure the current scene for one shot. Returns the scene.

    frames  shot length in frames. The tutorials' shots run 100 to 180 frames at 30 fps (tutorial 2) and one
            289-frame take at 24 fps (tutorial 1).
    fps     override the preset's frame rate. Keep one rate for the whole short and for the edit: tutorial 1 renders
            at 24 and edits at 30, which repeats frames.
    """
    scene = scene or bpy.context.scene
    if frames < 1:
        raise zc.ZDError("frames must be at least 1")
    p = apply_render_preset(scene, preset)
    if fps:
        scene.render.fps = int(fps)
    scene.frame_start = start
    scene.frame_end = start + frames - 1
    scene.frame_set(start)
    if out_dir:
        set_png_output(scene, out_dir, prefix, p["png_compression"])
    zc.log("shot: %s, %dx%d, %d fps, frames %d-%d (%.2f s)" % (
        preset, scene.render.resolution_x, scene.render.resolution_y, scene.render.fps,
        scene.frame_start, scene.frame_end, frames / scene.render.fps))
    return scene


def shot_folder(project_root, shot_number):
    """<project>/render sequence/scene N  (the layout seen in tutorial 2 at 1:07:33)."""
    return os.path.join(os.path.abspath(os.path.expanduser(project_root)), "render sequence", "scene %d" % shot_number)
