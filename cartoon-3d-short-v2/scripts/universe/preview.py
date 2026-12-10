"""Live preview of one universe world inside the Blender window. Nothing is rendered to disk.

blender --factory-startup -P preview.py -- EPDIR WORLD [--time 3.2] [--samples 16] [--selftest shot.png]
Space = play with narration, drag the timeline to scrub, N panel is not needed. Markers show shots and spoken words.
Saving a world, timeline or lib file rebuilds the view by itself, so a change can be judged before any render."""
import bpy, os, sys, time, argparse, importlib, traceback, glob

ap = argparse.ArgumentParser()
ap.add_argument('ep'); ap.add_argument('world')
ap.add_argument('--time', type=float, default=None); ap.add_argument('--samples', type=int, default=16)
ap.add_argument('--selftest', default='')
A = ap.parse_args(sys.argv[sys.argv.index('--') + 1:])
EP = os.path.abspath(A.ep)
LIB = os.path.abspath(EP + '/../../lib')
for p in (EP, EP + '/worlds', LIB):
    sys.path.insert(0, p)
sys.dont_write_bytecode = True
bpy.context.preferences.view.show_splash = False

S = dict(world=None, local={}, fps=30, shots=[], words=[], stamp=None, frame_ms=0.0, errors=0, builds=0)


def stamp():
    files = glob.glob(LIB + '/*.py') + glob.glob(EP + '/worlds/*.py') + glob.glob(EP + '/*.py')
    files += [EP + '/voice/words.json', EP + '/voice/voice.wav', EP + '/audio/mix.wav']
    return tuple(sorted((f, os.path.getmtime(f)) for f in files if os.path.exists(f)))


def purge():
    for name, m in list(sys.modules.items()):
        f = getattr(m, '__file__', None)
        if name != '__main__' and f and (f.startswith(EP + os.sep) or f.startswith(LIB + os.sep)):
            del sys.modules[name]
    importlib.invalidate_caches()


@bpy.app.handlers.persistent
def on_frame(scene, *_):
    w = S['world']
    if w is None:
        return
    g = scene.frame_current
    t0 = time.time()
    try:
        w.frame(S['local'].get(g, g / S['fps']))
    except Exception:
        S['errors'] += 1
        traceback.print_exc()
    S['frame_ms'] = (time.time() - t0) * 1000
    hud(g)


def hud(g):
    # shot, film time and spoken word in the 3D view header, so a note can say exactly where
    t = g / S['fps']
    shot = next((sid for sid, a, b in S['shots'] if a <= t < b), '-')
    word = next((w for w, a, b in S['words'] if a <= t < b + 0.15), '')
    for _, area in views():
        area.header_text_set(f'{A.world}   shot {shot}   {t:6.2f} s   frame {g}   {word.upper()}')


def views():
    for win in bpy.context.window_manager.windows:
        for area in win.screen.areas:
            if area.type == 'VIEW_3D':
                yield win, area


def setup_ui():
    for win, area in views():
        sp = area.spaces.active
        sp.shading.type = 'RENDERED'
        sp.shading.use_compositor = 'ALWAYS'
        sp.overlay.show_overlays = False
        sp.show_gizmo = False
        sp.region_3d.view_perspective = 'CAMERA'
        region = next(r for r in area.regions if r.type == 'WINDOW')
        with bpy.context.temp_override(window=win, area=area, region=region):
            bpy.ops.view3d.view_center_camera()
    hud(bpy.context.scene.frame_current)


def add_audio(sc):
    path = next((p for p in (EP + '/audio/mix.wav', EP + '/voice/voice.wav') if os.path.exists(p)), None)
    if not path:
        return None
    se = sc.sequence_editor_create()
    se.strips.new_sound('narration', path, 1, 0)
    for win in bpy.context.window_manager.windows:
        if hasattr(win.workspace, 'sequencer_scene'):
            win.workspace.sequencer_scene = sc
    sc.sync_mode = 'AUDIO_SYNC'
    return path


def build():
    S['world'] = None
    purge()
    import core, timeline
    mod = importlib.import_module(A.world)
    keep = bpy.context.scene.frame_current if S['builds'] else None
    core.reset()
    core.setup_render(1080, 1920, samples=A.samples, **getattr(mod, 'RENDER', {}))
    w = mod.World()
    sc = bpy.context.scene
    sc.eevee.taa_samples = A.samples
    sc.render.fps = timeline.FPS
    frames = timeline.frames_for(A.world)
    main = [g for g, lt in frames if abs(lt - g / timeline.FPS) < 1e-6] or [g for g, _ in frames]
    sc.frame_start, sc.frame_end = (min(main), max(main)) if main else (0, timeline.NFRAMES - 1)
    sc.timeline_markers.clear()
    for sid, world, a, b, _ in timeline.SHOTS:
        if world == A.world and a >= 0:
            sc.timeline_markers.new(f'[{sid}]', frame=int(a * timeline.FPS))
    for word in timeline.WORDS:
        g = int(word['s'] * timeline.FPS)
        if sc.frame_start <= g <= sc.frame_end:
            sc.timeline_markers.new(word['w'], frame=g)
    S.update(world=w, local=dict(frames), fps=timeline.FPS,
             shots=[(sid, a, b) for sid, _, a, b, _ in timeline.SHOTS],
             words=[(x['w'], x['s'], x['e']) for x in timeline.WORDS])
    audio = add_audio(sc)
    if on_frame not in bpy.app.handlers.frame_change_pre:
        bpy.app.handlers.frame_change_pre.append(on_frame)
    if keep is None:
        keep = int(round(A.time * timeline.FPS)) if A.time is not None else sc.frame_start
    sc.frame_set(min(max(keep, sc.frame_start), sc.frame_end))
    if sc.camera:
        sc.camera.data.passepartout_alpha = 1.0  # show only the 9:16 frame
    S['builds'] += 1
    print(f'PREVIEW {A.world} frames {sc.frame_start}-{sc.frame_end} markers={len(sc.timeline_markers)} audio={audio}', flush=True)


def rebuild():
    S['stamp'] = stamp()
    try:
        build()
        bpy.app.timers.register(ui_later, first_interval=0.3, persistent=True)
    except Exception:
        S['errors'] += 1
        traceback.print_exc()
        print('PREVIEW build failed: fix the file and save, the view rebuilds', flush=True)


def ui_later():
    try:
        setup_ui()
    except Exception:
        S['errors'] += 1
        traceback.print_exc()
    return None


def watch():
    if stamp() != S['stamp'] and not bpy.context.screen.is_animation_playing:
        rebuild()
    return 1.0


def selftest():
    sc = bpy.context.scene
    ms = []
    for g in range(sc.frame_start, min(sc.frame_start + 30, sc.frame_end + 1)):
        sc.frame_set(g)
        ms.append(S['frame_ms'])
    win, area = next(views())
    region = next(r for r in area.regions if r.type == 'WINDOW')
    with bpy.context.temp_override(window=win, area=area, region=region):
        t0 = time.time()
        bpy.ops.wm.redraw_timer(type='ANIM_STEP', iterations=30)
        step = (time.time() - t0) / 30
    sc.frame_set(min(sc.frame_start + 45, sc.frame_end))
    before = S['builds']
    os.utime(f'{EP}/worlds/{A.world}.py')
    rebuild()
    print(f'SELFTEST frame() {sum(ms) / len(ms):.1f} ms, play step {step * 1000:.0f} ms = {1 / step:.1f} fps, '
          f'rebuild {S["builds"] - before}, errors {S["errors"]}', flush=True)

    def shoot():
        win, area = next(views())
        with bpy.context.temp_override(window=win):
            bpy.ops.screen.screenshot(filepath=os.path.abspath(A.selftest))
        print(f'SELFTEST shot errors {S["errors"]}', flush=True)
        bpy.ops.wm.quit_blender()
    bpy.app.timers.register(shoot, first_interval=6.0, persistent=True)


def start():
    rebuild()
    bpy.app.timers.register(watch, first_interval=2.0, persistent=True)
    if A.selftest:
        def go():
            selftest()
        bpy.app.timers.register(go, first_interval=5.0, persistent=True)


bpy.app.timers.register(start, first_interval=0.5, persistent=True)
