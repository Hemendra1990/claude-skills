"""Build the village, bake every vehicle and camera, then render stills or the whole film.
  blender -b --python src/film.py -- --stills 70,200,360            look at single frames
  blender -b --python src/film.py -- --frames 1 1056 --step 6 --scale 40   motion preview
  blender -b --python src/film.py -- --frames 1 1056                final render
"""
import argparse
import math
import os
import pathlib
import re
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import bpy
import numpy as np
from mathutils import Vector

import kit
import people
import vehicles
import villagers
from world import World

ROOT = pathlib.Path(os.environ.get("VILLAGE_PROJECT", pathlib.Path(__file__).parent.parent)).resolve()
FPS = 24
HIDE = (0.0, 0.0, -500.0)
ROAD_Z = 0.075  # top of the painted road surface
LANE = {"cycle": 2.2, "scooty": 2.1, "bike": 1.9, "car": 1.65, "jeep": 1.65, "trekker": 1.65}


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


class Shot:
    def __init__(self, sid, n, lanes, cam):
        self.sid, self.n, self.lanes, self.cam = sid, n, lanes, cam
        self.first = self.last = 0

    def t(self, f):
        return (f - self.first) / FPS

    def u(self, f):
        return (f - self.first) / max(1, self.n - 1)


class Baker:
    def __init__(self, w, fleet):
        self.w, self.road, self.fleet = w, w.road, fleet
        self.puffs = {}
        puff = kit.C("#f3e3c4")
        for name, v in fleet.items():
            if v.puff_at:
                self.puffs[name] = []
                for i in range(6):
                    b = kit.MB()
                    b.blob((0, 0, 0), 0.36, puff, "flat", nu=10, nv=7)
                    b.blob((0.25, 0.1, 0.1), 0.22, puff, "flat", nu=8, nv=6)
                    b.blob((-0.2, -0.1, 0.06), 0.25, puff, "flat", nu=8, nv=6)
                    o = b.build(f"puff_{name}{i}", coll="fx")
                    o.visible_shadow = False
                    self.puffs[name].append(o)

    def pose(self, name, spec, f, shot):
        s0, speed, d = spec
        s = s0 + d * speed * shot.t(f)
        P, T, N, K = self.road.at(s)
        lane = LANE[name]
        p = P + N * d * lane
        yaw = math.atan2(T[1], T[0]) + (0.0 if d > 0 else math.pi)
        return np.array([p[0], p[1]]), yaw, K * d, s

    def where(self, name, f, shot):
        """World position of a vehicle at a frame, with travel direction and sideways unit vector."""
        p, yaw, k, s = self.pose(name, shot.lanes[name], f, shot)
        return Vector((p[0], p[1], 0.0)), Vector((math.cos(yaw), math.sin(yaw), 0.0)), s

    def check(self, shot):
        names = list(shot.lanes)
        worst = 1e9
        for f in range(shot.first, shot.last + 1, 2):
            for i, a in enumerate(names):
                for b in names[i + 1:]:
                    pa, _, _, _ = self.pose(a, shot.lanes[a], f, shot)
                    pb, _, _, _ = self.pose(b, shot.lanes[b], f, shot)
                    gap = float(np.hypot(*(pa - pb))) - (self.fleet[a].length + self.fleet[b].length) / 2
                    worst = min(worst, gap)
                    same = shot.lanes[a][2] == shot.lanes[b][2]
                    if same and gap < 1.0:
                        raise RuntimeError(f"{shot.sid}: {a} hits {b} at frame {f}, gap {gap:.1f}")
                    if not same and float(np.hypot(*(pa - pb))) < 2.2:
                        raise RuntimeError(f"{shot.sid}: {a} and {b} too close passing at frame {f}")
        return worst

    def bake_shot(self, shot):
        unwrap, spin = {}, {}
        for name, v in self.fleet.items():
            active = name in shot.lanes
            for f in range(shot.first, shot.last + 1):
                if not active:
                    v.root.location = HIDE
                    v.root.keyframe_insert("location", frame=f)
                    continue
                spec = shot.lanes[name]
                p, yaw, k, s = self.pose(name, spec, f, shot)
                if name in unwrap:
                    yaw += round((unwrap[name] - yaw) / (2 * math.pi)) * 2 * math.pi
                unwrap[name] = yaw
                t = shot.t(f)
                ph = len(name) * 1.7
                v.root.location = (p[0], p[1], ROAD_Z)
                roll = 0.0
                speed = spec[1]
                if v.lean:
                    roll = max(-0.36, min(0.36, -math.atan(k * speed * speed / 9.8) * 1.6))
                    roll += 0.012 * math.sin(t * 2.3 + ph)
                v.root.rotation_euler = (roll, 0.0, yaw)
                v.root.keyframe_insert("location", frame=f)
                v.root.keyframe_insert("rotation_euler", frame=f)
                # suspension
                b = v.bounce
                bz = b * (math.sin(t * 13.1 + ph) * 0.5 + math.sin(t * 7.3 + ph * 2) + math.sin(t * 23.0 + ph) * 0.3)
                pitch = b * 0.8 * math.sin(t * 9.7 + ph)
                body_roll = 0.0 if v.lean else max(-0.04, min(0.04, k * speed * speed / 9.8 * 0.5)) + b * 0.5 * math.sin(t * 8.1 + ph)
                v.body.location = (0, 0, bz)
                v.body.rotation_euler = (body_roll, pitch, 0)
                v.body.keyframe_insert("location", frame=f)
                v.body.keyframe_insert("rotation_euler", frame=f)
                dist = speed * t
                for wheel, R, sym in v.wheels:
                    # Pick the spin nearest the true one that shows the pattern creeping forward,
                    # because 24 fps sampling would otherwise make it strobe or run backwards.
                    pitch_a = 2 * math.pi / sym
                    per_frame = round(speed / R / FPS / pitch_a) * pitch_a + 0.3 * pitch_a
                    wheel.rotation_euler = (0, per_frame * (f - shot.first), 0)
                    wheel.keyframe_insert("rotation_euler", frame=f)
                steer = max(-0.5, min(0.5, math.atan(v.wheelbase * k)))
                for sobj, gain in v.steer:
                    sobj.rotation_euler = (0, 0, steer * gain)
                    sobj.keyframe_insert("rotation_euler", frame=f)
                phi = 0.0
                if v.crank:
                    phi = dist / 0.34 / 2.1
                    v.crank.rotation_euler = (0, phi, 0)
                    v.crank.keyframe_insert("rotation_euler", frame=f)
                # riders glance towards the sun-side camera mid-shot, so their faces read
                left_x, left_y = -math.sin(yaw), math.cos(yaw)
                sun = self.w.sun_side(s)
                glance = (0.75 if left_x * sun[0] + left_y * sun[1] > 0 else -0.75) * math.sin(math.pi * shot.u(f)) ** 2
                if v.rider_pose:
                    q = v.rider_pose(t, phi)
                    q["look"] += glance
                    v.rider.apply(q)
                    v.rider.key(f)
                for rider, hip, lean, hands, feet, y in v.extras:
                    q = people.ride_pose(rider, hip, lean, hands, feet, y=y, t=t, ph=ph)
                    q["look"] += glance
                    rider.apply(q)
                    rider.key(f)
        # dust puffs
        for name, plist in self.puffs.items():
            active = name in shot.lanes
            life = 20
            for i, o in enumerate(plist):
                for f in range(shot.first, shot.last + 1):
                    if not active:
                        o.location = HIDE
                        o.scale = (0.01, 0.01, 0.01)
                    else:
                        age = (f - shot.first + i * (life / len(plist))) % life
                        born = f - int(age)
                        born_c = max(shot.first, born)
                        p, yaw, k, s = self.pose(name, shot.lanes[name], born_c, shot)
                        off = self.fleet[name].puff_at
                        cy, sy = math.cos(yaw), math.sin(yaw)
                        wx = p[0] + off[0] * cy - off[1] * sy
                        wy = p[1] + off[0] * sy + off[1] * cy
                        u = age / life
                        size = (0.22 + 0.75 * u) * (1 - ease((u - 0.6) / 0.4)) * ease(u / 0.12)
                        size = max(size, 0.005)
                        jit = (i * 2.399) % 6.283
                        o.location = (wx + 0.5 * u * math.cos(jit), wy + 0.5 * u * math.sin(jit), off[2] + 0.2 + 1.2 * u)
                        o.scale = (size, size, size * 0.8)
                    o.keyframe_insert("location", frame=f)
                    o.keyframe_insert("scale", frame=f)


def make_shots(w, fleet):
    road = w.road
    z = w.zones
    mid = lambda name: sum(z[name]) / 2
    sp = {k: fleet[k].speed for k in fleet}

    def on(name, s_at_mid, n, speed=None, d=1):
        speed = sp[name] if speed is None else speed
        return (s_at_mid - d * speed * (n / FPS) / 2, speed, d)

    shots = []
    # S1: drifting down over the village, the day already moving
    sv = mid("village")
    side1 = w.sun_side(sv)
    n = 150
    def cam1(b, f, sh):
        u = ease(sh.u(f))
        P, T, N, _ = road.at(sv)
        P3, T3, S3 = Vector((P[0], P[1], 0)), Vector((T[0], T[1], 0)), Vector((side1[0], side1[1], 0))
        loc = P3 + S3 * (60 - 18 * u) + T3 * (-84 + 28 * u) + Vector((0, 0, 40 - 12 * u))
        return loc, P3 + T3 * (34 - 6 * u) + Vector((0, 0, 1.0)), 30, 128, 40
    shots.append(Shot("S1", n, {"cycle": on("cycle", sv - 20, n), "scooty": on("scooty", sv + 22, n, d=-1), "bike": on("bike", sv + 34, n), "jeep": on("jeep", sv + 8, n, d=-1)}, cam1))

    # S2: side-on with the milk seller, cutting through mustard
    n = 120
    s2 = mid("mustard")
    def cam2(b, f, sh):
        p, T, s = b.where("cycle", f, sh)
        P, _, _, _ = road.at(s)
        side = w.sun_side(s)
        S3 = Vector((side[0], side[1], 0))
        return p + S3 * 6.0 + T * 0.5 + Vector((0, 0, 1.35)), p + T * 0.25 + Vector((0, 0, 0.92)), 42, 2.0, None
    shots.append(Shot("S2", n, {"cycle": on("cycle", s2, n)}, cam2))

    # S3: the scooty coming down the bunting street
    n = 120
    s3 = mid("village") - 6
    def cam3(b, f, sh):
        p, T, s = b.where("scooty", f, sh)
        side = w.sun_side(s)
        S3 = Vector((side[0], side[1], 0))
        u = sh.u(f)
        return p + T * (7.8 - 2.6 * u) + S3 * 2.7 + Vector((0, 0, 1.0)), p + Vector((0, 0, 1.1)), 34, 2.4, None
    shots.append(Shot("S3", n, {"scooty": on("scooty", s3, n), "cycle": on("cycle", s3 + 14, n, d=-1)}, cam3))

    # S4: low and fast, the motorbike past a roadside camera
    n = 90
    s4 = 0.86 * road.L
    side4 = w.sun_side(s4)
    _p4, _t4, n4, _k4 = road.at(s4)
    d4 = 1 if n4[0] * side4[0] + n4[1] * side4[1] > 0 else -1  # ride in the lane nearest the camera
    def cam4(b, f, sh):
        P, T, N, _ = road.at(s4)
        side = side4
        P3, S3 = Vector((P[0], P[1], 0)), Vector((side[0], side[1], 0))
        p, _t, s = b.where("bike", f, sh)
        loc = P3 + S3 * 4.6 + Vector((0, 0, 0.34))
        return loc, p + Vector((0, 0, 0.95)), 26, 3.5, None
    shots.append(Shot("S4", n, {"bike": (s4 - d4 * 25, 11.0, d4)}, cam4))

    # S5: the red car along the far bank of the pond
    n = 125
    sp5 = w.s_pond
    def cam5(b, f, sh):
        P, _, _, _ = road.at(sp5)
        side = w.side_pond
        pond = Vector((w.pond[0], w.pond[1], 0))
        out = Vector((side[0], side[1], 0))
        p, _t, s = b.where("car", f, sh)
        return pond + out * 21.0 + Vector((0, 0, 2.0)), p + Vector((0, 0, 1.0)), 74, 128, None
    shots.append(Shot("S5", n, {"car": on("car", sp5, n), "trekker": on("trekker", sp5 + 18, n, d=-1)}, cam5))

    # S6: running beside the jeep's front wheel
    n = 120
    s6 = mid("palms") + 7.0  # keeps a roadside pole out of the opening frames
    def cam6(b, f, sh):
        p, T, s = b.where("jeep", f, sh)
        side = w.sun_side(s)
        S3 = Vector((side[0], side[1], 0))
        u = ease(sh.u(f))
        return p + T * (2.5 - 2.1 * u) + S3 * 3.5 + Vector((0, 0, 0.55 + 0.45 * u)), p + T * 0.2 + Vector((0, 0, 0.95)), 27, 3.2, None
    shots.append(Shot("S6", n, {"jeep": on("jeep", s6, n)}, cam6))

    # S7: the loaded Trekker through the hamlet, with a scooty heading the other way
    n = 130
    s7 = mid("hamlet")
    def cam7(b, f, sh):
        P, T, N, _ = road.at(s7)
        side = w.sun_side(s7)
        P3, T3, S3 = Vector((P[0], P[1], 0)), Vector((T[0], T[1], 0)), Vector((side[0], side[1], 0))
        p, _t, s = b.where("trekker", f, sh)
        return P3 + S3 * 8.5 + T3 * 5.0 + Vector((0, 0, 1.55)), p + Vector((0, 0, 1.2)), 31, 3.5, None
    shots.append(Shot("S7", n, {"trekker": on("trekker", s7 - 1, n), "scooty": on("scooty", s7 + 6, n, d=-1)}, cam7))

    # S8: all six together, then the camera lifts away over the whole village
    n = 195
    s8 = mid("village") - 8
    speed = 6.5
    convoy = [("jeep", 0.0), ("car", 8.5), ("bike", 15.0), ("scooty", 20.0), ("cycle", 25.0), ("trekker", 32.5)]
    lanes = {k: on(k, s8 - gap + 16, n, speed=speed) for k, gap in convoy}
    def cam8(b, f, sh):
        lead, T, s = b.where("jeep", f, sh)
        mid_p, _t, _s = b.where("bike", f, sh)
        side = w.sun_side(s)
        S3 = Vector((side[0], side[1], 0))
        u = ease((sh.u(f) - 0.5) / 0.5)
        right = Vector((T.y, -T.x, 0))  # the empty opposite lane, clear of poles and plants
        loc = lead + T * (10.5 + 18 * u) + right * 3.0 * (1 - u) + S3 * 66 * u ** 1.4 + Vector((0, 0, 1.5 + 44 * u ** 0.6))
        return loc, mid_p + Vector((0, 0, 1.1)), 30 - 6 * u, 128, None
    shots.append(Shot("S8", n, lanes, cam8))

    f = 1
    for sh in shots:
        sh.first, sh.last = f, f + sh.n - 1
        f += sh.n
    return shots


def bake_cameras(cam, shots, b):
    for sh in shots:
        for f in range(sh.first, sh.last + 1):
            loc, tgt, lens, fstop, _ = sh.cam(b, f, sh)
            drift = 0.018 * Vector((math.sin(f * 0.031), math.cos(f * 0.023), 0.5 * math.sin(f * 0.017)))
            kit.aim(cam, loc + drift, tgt)
            cam.keyframe_insert("location", frame=f)
            cam.keyframe_insert("rotation_euler", frame=f)
            cam.data.lens = lens
            cam.data.dof.aperture_fstop = fstop
            cam.data.dof.focus_distance = max(0.5, (Vector(tgt) - loc).length)
            cam.data.keyframe_insert("lens", frame=f)
            cam.data.dof.keyframe_insert("aperture_fstop", frame=f)
            cam.data.dof.keyframe_insert("focus_distance", frame=f)


def cast_actors(actors, shots, b, world):
    """Drop anyone a camera would hit, then bake each actor only in shots where they can be seen."""
    cam = {}
    for sh in shots:
        for f in range(sh.first, sh.last + 1):
            cam[f] = sh.cam(b, f, sh)[0]
    kept = []
    for a in actors:
        hit = False
        for f in range(1, shots[-1].last + 1, 2):
            x, y, _ = a.where((f - 1) / FPS)
            if (Vector((x, y, cam[f].z)) - cam[f]).length < 2.4 and cam[f].z < 6:
                hit = True
                break
        if hit:
            a.person.remove()
        else:
            kept.append(a)
    print(f"villagers: {len(kept)} kept, {len(actors) - len(kept)} moved out of a camera's way", flush=True)
    for a in kept:
        if not a.moving:
            x, y, yaw = a.where(0.0)
            a.person.root.location = (x, y, world.h(x, y) + 0.04)
            a.person.root.rotation_euler = (0, 0, yaw)
        unwrap = None
        for sh in shots:
            x, y, _ = a.where(sh.t((sh.first + sh.last) // 2) + (sh.first - 1) / FPS)
            near = min((Vector((x, y, 0)) - Vector((cam[f].x, cam[f].y, 0))).length for f in range(sh.first, sh.last + 1, 12))
            if near > 175:
                continue
            for f in range(sh.first, sh.last + 1):
                t = (f - 1) / FPS
                if a.moving:
                    x, y, yaw = a.where(t)
                    if unwrap is not None:
                        yaw += round((unwrap - yaw) / (2 * math.pi)) * 2 * math.pi
                    unwrap = yaw
                    a.person.root.location = (x, y, world.h(x, y) + 0.04)
                    a.person.root.rotation_euler = (0, 0, yaw)
                    a.person.root.keyframe_insert("location", frame=f)
                    a.person.root.keyframe_insert("rotation_euler", frame=f)
                a.person.apply(a.pose(t))
                a.person.key(f)
    return kept


def clear_camera_paths(world, shots, b):
    """Remove plants and props the low cameras would pass through, and report close poles."""
    reach = {"palm": 6.0, "banana": 6.5, "papaya": 4.0, "bamboo": 5.5, "bush": 9.0, "mango": 7.0, "neem": 5.5, "peepal": 7.0, "gulmohar": 7.5, "amaltas": 5.5, "banyan": 10.0, "hay": 3.5, "cow": 2.6, "cart": 3.5}
    pts = []
    for sh in shots:
        for f in range(sh.first, sh.last + 1, 2):
            loc = sh.cam(b, f, sh)[0]
            if loc.z < 10:
                pts.append((loc.x, loc.y))
    P = np.array(pts)
    gone = 0
    for o in list(kit.collection("world").objects):
        m = re.match(r"^(palm|banana|papaya|bamboo|bush|mango|neem|peepal|gulmohar|amaltas|banyan|hay|cow|cart)", o.name)
        if m and np.min(np.hypot(P[:, 0] - o.location.x, P[:, 1] - o.location.y)) < reach[m.group(1)]:
            bpy.data.objects.remove(o)
            gone += 1
    close = [(x, y) for x, y in world.poles if np.min(np.hypot(P[:, 0] - x, P[:, 1] - y)) < 1.2]
    print(f"camera paths: removed {gone} objects, poles within 1.2 m of a camera: {len(close)}", flush=True)
    for x, y in close:
        for sh in shots:
            fs = [f for f in range(sh.first, sh.last + 1) if (sh.cam(b, f, sh)[0] - Vector((x, y, sh.cam(b, f, sh)[0].z))).length < 1.2]
            if fs:
                print(f"  pole at ({x:.0f},{y:.0f}) near {sh.sid} frames {fs[0]}-{fs[-1]}", flush=True)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", default="")
    ap.add_argument("--frames", nargs=2, type=int)
    ap.add_argument("--step", type=int, default=1)
    ap.add_argument("--scale", type=int, default=100)
    ap.add_argument("--samples", type=int, default=16)
    ap.add_argument("--out", default="frames")
    ap.add_argument("--save", action="store_true")
    a = ap.parse_args(argv)
    (ROOT / "out" / "stills").mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    scene = kit.setup_scene(1920, 1080, FPS, a.samples)
    scene.render.resolution_percentage = a.scale
    w = World()
    w.build(lambda m: print(f"[{time.time() - t0:5.1f}s] {m}", flush=True))
    fleet = vehicles.make_all()
    cam = kit.make_camera(30)
    cam.data.dof.use_dof = True
    b = Baker(w, fleet)
    shots = make_shots(w, fleet)
    for sh in shots:
        worst = b.check(sh)
        print(f"{sh.sid}: frames {sh.first}-{sh.last}, tightest gap {worst:.1f} m", flush=True)
    for sh in shots:
        b.bake_shot(sh)
    bake_cameras(cam, shots, b)
    clear_camera_paths(w, shots, b)
    actors = villagers.populate(w)
    cast_actors(actors, shots, b, w)
    scene.frame_start, scene.frame_end = 1, shots[-1].last
    print(f"[{time.time() - t0:5.1f}s] baked, {len(bpy.data.objects)} objects, road {w.road.L:.0f} m", flush=True)
    if a.save:
        bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "out" / "village_vehicles.blend"))
    if a.stills:
        for f in [int(x) for x in a.stills.split(",")]:
            scene.frame_set(f)
            scene.render.filepath = str(ROOT / "out" / "stills" / f"f{f:04}.png")
            scene.render.image_settings.file_format = "PNG"
            t = time.time()
            bpy.ops.render.render(write_still=True)
            print(f"frame {f}: {time.time() - t:.1f}s", flush=True)
    if a.frames:
        out = ROOT / "out" / a.out
        out.mkdir(parents=True, exist_ok=True)
        scene.frame_start, scene.frame_end, scene.frame_step = a.frames[0], a.frames[1], a.step
        scene.render.image_settings.file_format = "JPEG"
        scene.render.image_settings.quality = 96
        scene.render.filepath = str(out / "f_")
        bpy.ops.render.render(animation=True)
    print("DONE", flush=True)


main()
