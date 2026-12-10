# shots.py - the shot list of "आख़िरी ट्रेन" (data for film.py). Frames come from the recorded voice (shotlib.ITEMS).
# facing: 0 = faces -Y (the station wall), 180 = +Y (the tracks), 90 = +X (toward the footbridge), -90 = -X.
import math
from shotlib import *
import os

SHOTS = []
def face_to(a, b):
    return math.degrees(math.atan2(b[0] - a[0], -(b[1] - a[1])))
def K(pose, xy, facing=0.0, f=0, face=None, z=0.0, hold=False):
    return {"pose": pose, "xy": list(xy), "facing": facing, "f": f, "face": face, "z": z, "hold": hold}
def W(f, f2, pts, run=False, z_of=None, carry=False):
    return {"walk": [list(p) for p in pts], "f": f, "f2": f2, "run": run, "z_of": z_of, "carry": carry}
def shot(f0, f1, cam, actors=None, **kw):
    if actors is None and "actors" in kw: actors = kw.pop("actors")
    d = {"f0": int(f0), "f1": int(f1), "cam": cam, "actors": actors or {}}; d.update(kw); SHOTS.append(d); return d

MS = MEERA_SPOT; AS = ARJUN_SPOT
HEAD_M, HEAD_A, HEAD_R, HEAD_MO = 1.42, 1.62, 1.6, 1.62
STOP = TRAIN_STOP
def T_arrive(): return {"x0": 46.0, "x1": STOP, "doors": [(0, 0.0)], "head": [(0, 1.0)]}   # front comes out of the fog at the platform end
def T_stand(doors=1.0): return {"x0": STOP, "x1": STOP, "doors": [(0, doors)]}
def meera_wait(face=None, pose="stand"): return K(pose, MS, 180, face=face)
def at(xy, z): return (xy[0], xy[1], z)
def pov(name, who, lens=45.0):
    """the actor's own eyes looking at a prop (watch, phone)"""
    return {"track": name, "pov": who, "orbit": (0, 0, 0, lens, "push", 1.0), "from": (0.0, -6.0, 1.6), "look": (0.0, 0.0, 1.0), "lens": lens}
def track(name, az, el, dist, lens=55.0, move="push", amt=1.0, rel=None, dz=0.0):
    """camera aimed at a prop's real position mid-shot (film.py resolves it); rel = actor whose facing az is relative to"""
    return {"track": name, "orbit": (az, el, dist, lens, move, amt), "rel": rel, "dz": dz, "from": (0.0, -6.0, 1.6), "look": (0.0, 0.0, 1.0), "lens": lens}
def ots(fg, bg, fg_head, bg_head, side=1, lens=70.0, move="push", back=0.75, off=0.38):
    """over fg's shoulder onto bg: camera behind fg (away from bg), offset to one side, at fg's head height"""
    dx, dy = bg[0] - fg[0], bg[1] - fg[1]; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L
    px, py = -uy * side, ux * side
    frm = (fg[0] - ux * back + px * off, fg[1] - uy * back + py * off, fg_head + 0.12)
    look = (bg[0], bg[1], bg_head + 0.05)
    k = {"push": 0.12, "pull": -0.12}.get(move, 0.06)
    to = (frm[0] + ux * k, frm[1] + uy * k, frm[2])
    return {"from": frm, "to": to, "look": look, "look_to": look, "lens": lens}

# ======================================================================= SCENE 1 - the girl at eleven
ids = ["s1_1", "s1_2", "s1_3", "s1_4", "s1_5", "s1_6", "s1_7", "s1_8", "s1_9", "train_leaves", "s1_10", "s1_11", "s1_12", "s1_13",
       "s1_14", "s1_15", "s1_16", "s1_17", "s1_18"]
C = dict(zip(ids, cuts(ids)))
# 0 s: the thumbnail picture - Meera at the edge, open train doors glowing behind the rain (word one at frame 0)
f0, f1 = C["s1_1"]
shot(f0, f1, orbit(at(MS, 1.25), 18, 4, 4.6, 35, "push", 1.2), {"Meera": [K("stand", MS, -20)]}, train=T_stand(1.0))
f0, f1 = C["s1_2"]
shot(f0, f1, orbit(at(MS, HEAD_M), 125, 3, 1.3, 50, "arcR"), {"Meera": [meera_wait(pose="stand_b")]}, train=T_stand(1.0), clock=(10, 58))
f0, f1 = C["s1_3"]          # day: lively station (rendered from day.blend over this range)
shot(f0, f1, orbit((-4, -0.5, 1.6), 155, 7, 9.5, 26, "arcL"), {"Mohan": [K("pour", STALL, 180)], "Ramesh": [K("stand", (-6, -1.5), 120)]}, day=True)
f0, f1 = C["s1_4"]          # night: fog, rain on the tin roof, the old clock
fm = (f0 + f1) // 2
shot(f0, fm, orbit((0, 0.5, 3.6), 180, -8, 9, 28, "rise"), {}, clock=(10, 58))
shot(fm + 1, f1, orbit(CLOCK, 20, -6, 1.6, 50, "push"), {}, clock=(10, 58))
f0, f1 = C["s1_5"]          # the last train arrives, doors open, light falls on the rain
fm = f0 + int((f1 - f0) * 0.55)
shot(f0, fm, {"from": (14.0, 1.2, 1.3), "to": (12.5, 1.0, 1.4), "look": (40, 4.3, 1.6), "look_to": (0, 4.3, 1.2), "lens": 30},
     {"Meera": [meera_wait()]}, train=T_arrive())
shot(fm + 1, f1, orbit((MS[0] + 0.3, 3.0, 1.0), -20, 4, 4.2, 35, "push"), {"Meera": [meera_wait()]},
     train={"x0": STOP, "x1": STOP, "doors": [(0, 0.0), (12, 1.0)]})
f0, f1 = C["s1_6"]          # she just stands. She never boards.
shot(f0, f1, orbit(at(MS, 1.3), 140, 2, 3.0, 40, "pull", 0.8), {"Meera": [meera_wait()]}, train=T_stand())
f0, f1 = C["s1_7"]          # my name is Arjun: Arjun on the bench in the dark, watching
shot(f0, f1, orbit(at(BENCH_ARJUN, 1.2), 200, 4, 3.0, 40, "push"), {"Arjun": [K("sit", BENCH_ARJUN, 200, z=0.02)], "Meera": [meera_wait()]}, train=T_stand(), nocover=True)
f0, f1 = C["s1_8"]          # my feet bring me here before eleven: his sneakers, low
shot(f0, f1, orbit((BENCH_ARJUN[0], BENCH_ARJUN[1] + 0.4, 0.2), 150, 6, 1.4, 35, "arcL"), {"Arjun": [K("sit", BENCH_ARJUN, 200, z=0.02)]}, train=T_stand())
f0, f1 = C["s1_9"]          # whistle, doors shut
shot(f0, f1, orbit((MS[0] + 0.5, 3.2, 1.2), -60, 3, 3.5, 40, "push"), {"Meera": [meera_wait()]},
     train={"x0": STOP, "x1": STOP, "doors": [(0, 1.0), (40, 0.0)]})
f0, f1 = C["train_leaves"]
shot(f0, f1, {"from": (MS[0] - 2, 1.0, 1.4), "to": (MS[0] - 2.5, 0.8, 1.5), "look": (-30, 4.3, 1.4), "look_to": (-80, 4.3, 1.4), "lens": 35},
     {"Meera": [meera_wait()]}, train={"x0": STOP, "x1": STOP - 140, "doors": [(0, 0.0)]})
f0, f1 = C["s1_10"]         # she smiles at the empty tracks: see you tomorrow
shot(f0, f1, orbit(at(MS, HEAD_M), 170, 2, 1.5, 55, "push"), {"Meera": [K("smile", MS, 180)]})
f0, f1 = C["s1_11"]         # but that wasn't the strangest part
shot(f0, f1, orbit((6, 0, 1.6), 90, 10, 14, 28, "pull"), {"Meera": [meera_wait()], "Arjun": [K("stand", (9.5, -2.2), face_to((9.5, -2.2), MS))]})
f0, f1 = C["s1_12"]         # Ramesh babu with his lantern walks out and bows to her
shot(f0, f1, orbit((-1.0, 0.2, 1.3), -70, 6, 7.5, 32, "arcR"),
     {"Ramesh": [W(0, f1 - f0 - 20, [SM_DOOR, (-1.5, -0.6), (MS[0] - 1.1, MS[1] - 0.6)]), K("nod_lantern", (MS[0] - 1.1, MS[1] - 0.6), face_to((MS[0] - 1.1, MS[1] - 0.6), MS), f=f1 - f0 - 8)],
      "Meera": [K("stand", MS, face_to(MS, (MS[0] - 1.1, MS[1] - 0.6)))]})
f0, f1 = C["s1_13"]         # "namaste bitiya"
RP = (MS[0] - 1.1, MS[1] - 0.6)
shot(f0, f1, orbit(at(RP, HEAD_R), 70, 2, 1.9, 50, "push"), {"Ramesh": [K("nod_lantern", RP, face_to(RP, MS))], "Meera": [K("smile", MS, face_to(MS, RP))]})
f0, f1 = C["s1_14"]         # he passes right by me, never greets me
AP = (MS[0] + 3.5, MS[1] - 2.0)
shot(f0, f1, orbit((MS[0] + 2.0, MS[1] - 1.5, 1.5), -150, 4, 4.5, 35, "arcL"),
     {"Ramesh": [W(0, f1 - f0, [RP, (AP[0] - 0.4, AP[1] + 0.5), (AP[0] + 3, AP[1] + 0.2)])], "Arjun": [K("look_left", AP, face_to(AP, RP))]})
f0, f1 = C["s1_15"]         # Kalu barks only at me
DOG = (AP[0] + 1.9, AP[1] + 0.9)
shot(f0, f1, orbit((DOG[0], DOG[1], 0.5), 120, 6, 2.6, 40, "push"), {"Arjun": [K("stand", AP, face_to(AP, DOG))]}, dog={"action": "alert", "xy": DOG, "facing": face_to(DOG, AP) + 90})
f0, f1 = C["s1_16"]
shot(f0, f1, orbit(at(AP, HEAD_A), 160, 3, 1.8, 50, "arcR"), {"Arjun": [K("stand_b", AP, face_to(AP, DOG))]}, dog={"action": "alert", "xy": DOG, "facing": face_to(DOG, AP) + 90})
f0, f1 = C["s1_17"]
shot(f0, f1, orbit((AP[0] - 1, AP[1] + 1, 1.4), 200, 12, 7, 32, "drift"), {"Arjun": [K("stand", AP, face_to(AP, MS))], "Meera": [meera_wait()]})
f0, f1 = C["s1_18"]         # tonight I will ask her
shot(f0, f1, orbit(at(AP, HEAD_A), 215, 0, 1.4, 55, "push"), {"Arjun": [K("stand", AP, face_to(AP, MS))], "Meera": [meera_wait()]})

# ======================================================================= SCENE 2 - the first question
ids = ["s2_1", "s2_2", "s2_3", "s2_4", "s2_5", "s2_6", "s2_7", "s2_8", "s2_9", "s2_10", "s2_11", "s2_12", "s2_13", "s2_14"]
C = dict(zip(ids, cuts(ids)))
f0, f1 = C["s2_1"]          # I walked to her; no footsteps
shot(f0, f1, orbit((AS[0], AS[1], 1.0), 240, 5, 5, 35, "arcR"), {"Arjun": [W(0, f1 - f0, [AP, AS])], "Meera": [meera_wait()]})
FA = face_to(AS, MS); FM = face_to(MS, AS)
two = lambda az, mv="push": orbit(((MS[0] + AS[0]) / 2, (MS[1] + AS[1]) / 2, 1.45), az, 3, 3.6, 38, mv)
ots_m = lambda mv="push": ots(AS, MS, HEAD_A, HEAD_M, side=1, move=mv)       # over Arjun's shoulder onto Meera
ots_a = lambda mv="push": ots(MS, AS, HEAD_M, HEAD_A, side=-1, move=mv)      # over Meera's shoulder onto Arjun
f0, f1 = C["s2_2"]
shot(f0, f1, ots_a(), {"Arjun": [K("talk", AS, FA)], "Meera": [K("stand", MS, 180)]})
f0, f1 = C["s2_3"]          # she turns slowly
shot(f0, f1, ots_m("arcL"), {"Arjun": [K("stand", AS, FA)], "Meera": [K("stand", MS, 180), K("stand_b", MS, FM, f=(f1 - f0) // 2)]})
f0, f1 = C["s2_4"]
shot(f0, f1, orbit(at(MS, HEAD_M), FM + 10, 1, 1.3, 60, "push"), {"Meera": [K("smile", MS, FM)], "Arjun": [K("stand", AS, FA)]})
f0, f1 = C["s2_5"]
shot(f0, f1, two(-40, "arcR"), {"Arjun": [K("smile", AS, FA)], "Meera": [K("stand", MS, FM)]})
f0, f1 = C["s2_6"]
shot(f0, f1, ots_a("push"), {"Arjun": [K("talk_b", AS, FA)], "Meera": [K("stand", MS, FM)]})
f0, f1 = C["s2_7"]
shot(f0, f1, ots_m("push"), {"Meera": [K("stand_b", MS, FM, face={"eyebrows_left_up": 0.4, "eyebrows_right_up": 0.4})], "Arjun": [K("stand", AS, FA)]})
f0, f1 = C["s2_8"]          # she looks at my wrist
shot(f0, f1, ots(MS, AS, HEAD_M, 1.0, side=-1, lens=60), {"Arjun": [K("stand", AS, FA)], "Meera": [K("look_down", MS, FM)]})       # over her shoulder onto his wrist
f0, f1 = C["s2_9"]
shot(f0, f1, ots_m("push"), {"Meera": [K("talk", MS, FM)], "Arjun": [K("stand", AS, FA)]})
f0, f1 = C["s2_10"]         # the watch: 10:58, the hand does not move
shot(f0, f1, pov("watch_face", "Arjun", 70), {"Arjun": [K("watch", AS, FA)]}, watch=True)
f0, f1 = C["s2_11"]
shot(f0, f1, orbit(at(AS, HEAD_A), FA - 5, -3, 1.4, 55, "arcL"), {"Arjun": [K("watch", AS, FA)]})
f0, f1 = C["s2_12"]         # how did she know my name?
shot(f0, f1, two(200, "push"), {"Arjun": [K("stand", AS, FA, face={"eyebrows_left_up": 0.6, "eyebrows_right_up": 0.6})], "Meera": [K("stand", MS, FM)]})
f0, f1 = C["s2_13"]
shot(f0, f1, ots_m("pull"), {"Meera": [K("smile", MS, FM)], "Arjun": [K("stand", AS, FA)]})
f0, f1 = C["s2_14"]         # she walks into the fog
GONE = (-14, 1.6)
shot(f0, f1, orbit((MS[0] - 4, MS[1] - 0.3, 1.3), 120, 4, 9, 35, "drift"), {"Meera": [W(0, f1 - f0, [MS, (MS[0] - 6, MS[1] - 0.3), GONE])], "Arjun": [K("stand", AS, face_to(AS, GONE))]})

# ======================================================================= SCENE 3 - small wrongnesses
ids = ["s3_1", "s3_2", "s3_3", "s3_4", "s3_5", "s3_6", "chai_pour", "s3_7", "s3_8", "s3_9", "s3_10", "s3_11", "s3_12", "s3_13", "s3_14",
       "s3_15", "s3_16", "s3_17", "s3_18", "s3_19"]
C = dict(zip(ids, cuts(ids)))
MO = STALL; MO_F = 180
f0, f1 = C["s3_1"]          # next night, the same: rain, lantern, train
shot(f0, f1, orbit((0, 1.5, 1.8), 95, 1, 18, 26, "arcL", 0.4), {"Meera": [meera_wait()], "Ramesh": [K("lantern", (-3.0, -1.2), 90)]}, train=T_stand())
f0, f1 = C["s3_2"]
shot(f0, f1, orbit(at(BENCH_ARJUN, 1.2), 230, 2, 2.0, 45, "push"), {"Arjun": [K("sit", BENCH_ARJUN, 200, z=0.02)]})
f0, f1 = C["s3_3"]          # Mohan closing up, making two cups
shot(f0, f1, orbit((MO[0], MO[1] + 0.6, 1.2), 170, 6, 2.6, 40, "arcR"), {"Mohan": [K("pour", MO, MO_F)]})
f0, f1 = C["s3_4"]
shot(f0, f1, orbit(at(MO, HEAD_MO), 175, 2, 1.6, 55, "push"), {"Mohan": [K("talk", MO, MO_F, face={"mouth_corner_puller": 0.3})]})       # chin up: his mouth reads
f0, f1 = C["s3_5"]          # I thought the second cup was for me
shot(f0, f1, orbit(at((MO[0] + 2.2, -1.2), HEAD_A), 240, 0, 1.6, 50, "push"), {"Arjun": [K("smile", (MO[0] + 2.2, -1.2), face_to((MO[0] + 2.2, -1.2), MO))]})
EDGE = (MO[0] + 0.5, 2.6)
f0, f1 = C["s3_6"]          # he carries it to the edge and pours it on the tracks
shot(f0, f1, orbit((EDGE[0], EDGE[1] - 0.5, 1.1), -80, 5, 4.2, 35, "arcR"),
     {"Mohan": [W(0, (f1 - f0) // 2, [MO, (-11.0, -3.3), (-11.0, -1.9), (EDGE[0], EDGE[1] - 0.4)]), K("pour_out", (EDGE[0], EDGE[1] - 0.4), 180, f=(f1 - f0) // 2 + 6)],
      "Arjun": [K("stand", (MO[0] + 2.2, -1.2), face_to((MO[0] + 2.2, -1.2), EDGE))]}, cup=True)
f0, f1 = C["chai_pour"]     # tea steams on the wet rails
shot(f0, f1, {"from": (EDGE[0] + 1.0, 3.9, -0.35), "to": (EDGE[0] + 0.85, 3.8, -0.3), "look": (EDGE[0], 2.35, 0.9), "look_to": (EDGE[0], 2.4, 0.95), "lens": 28}, {"Mohan": [K("pour_out", (EDGE[0], EDGE[1] - 0.4), 180)]})   # from the track bed: rail, edge, Mohan pouring
f0, f1 = C["s3_7"]          # rain all around me, but my scarf was dry
P3 = (MO[0] + 2.2, -1.2)
shot(f0, f1, orbit((P3[0], P3[1], 1.45), 160, 8, 0.9, 55, "push"), {"Arjun": [K("look_down", P3, 180)]})
f0, f1 = C["s3_8"]          # 47 missed calls, all Meera
shot(f0, f1, pov("phone_screen", "Arjun", 40), {"Arjun": [K("phone", P3, 180)]}, phone="calls")
f0, f1 = C["s3_9"]
shot(f0, f1, orbit(at(P3, HEAD_A), 190, -2, 1.5, 50, "arcL"), {"Arjun": [K("phone", P3, 180)]}, phone="calls")
f0, f1 = C["s3_10"]         # every call three years old
shot(f0, f1, pov("phone_screen", "Arjun", 60), {"Arjun": [K("phone", P3, 180)]}, phone="dates")
f0, f1 = C["s3_11"]
shot(f0, f1, orbit(at(P3, HEAD_A), 150, 4, 2.4, 40, "drift"), {"Arjun": [K("stand_b", P3, 180)]})
f0, f1 = C["s3_12"]         # the station clock also sticks at 10:58
shot(f0, f1, orbit(CLOCK, 200, -10, 1.3, 55, "push"), {}, clock=(10, 58))
f0, f1 = C["s3_13"]         # then jumps to 11 as the train light appears
shot(f0, f1, {"from": (-5.5, 0.9, 2.0), "to": (-4.8, 0.9, 2.05), "look": (8.0, 1.6, 2.3), "look_to": (8.0, 1.6, 2.3), "lens": 30}, {}, clock_jump=True,
     train={"x0": 125.0, "x1": 62.0, "head": [(0, 1.0)]})        # only its light, far off in the fog
f0, f1 = C["s3_14"]         # I asked Mohan
shot(f0, f1, orbit(((MO[0] + P3[0]) / 2, -2.0, 1.5), 20, 4, 4.0, 38, "push"), {"Arjun": [K("talk", (MO[0] + 1.75, -1.85), face_to((MO[0] + 1.75, -1.85), MO))], "Mohan": [K("pour", MO, MO_F)]})
f0, f1 = C["s3_15"]         # he did not even look at me
shot(f0, f1, orbit(at(MO, HEAD_MO), 205, 2, 1.7, 55, "push"), {"Mohan": [K("pour", MO, MO_F)], "Arjun": [K("talk_b", (MO[0] + 1.75, -1.85), face_to((MO[0] + 1.75, -1.85), MO))]})
RB = (MO[0] - 2.3, -1.4)
f0, f1 = C["s3_16"]         # Mohan to Ramesh babu, about the clock
shot(f0, f1, orbit(((MO[0] + RB[0]) / 2 + 0.3, (MO[1] + RB[1]) / 2, 1.55), 150, 3, 4.4, 35, "arcR"), nocover=True,
     actors={"Mohan": [K("talk", MO, face_to(MO, RB))], "Ramesh": [K("lantern", RB, face_to(RB, MO))], "Arjun": [K("stand", (MO[0] + 1.75, -1.85), face_to((MO[0] + 1.75, -1.85), MO))]})
f0, f1 = C["s3_17"]
shot(f0, f1, orbit(at(BENCH_ARJUN, 1.2), 170, 3, 2.4, 40, "push"), {"Arjun": [K("sit", BENCH_ARJUN, 180, z=0.02)]})
f0, f1 = C["s3_18"]         # I don't know how I get home
shot(f0, f1, orbit(at(BENCH_ARJUN, 1.25), 185, 0, 1.2, 55, "push"), {"Arjun": [K("sit", BENCH_ARJUN, 180, z=0.02, face={"eyebrows_left_inner_up": 0.6, "eyebrows_right_inner_up": 0.6})]})
f0, f1 = C["s3_19"]
shot(f0, f1, orbit((BENCH_ARJUN[0], BENCH_ARJUN[1], 1.5), 200, 7, 9, 28, "drift"), {"Arjun": [K("sit", BENCH_ARJUN, 180, z=0.02)]})

# ======================================================================= SCENE 4 - the platform's last edge
ids = ["s4_1", "s4_2", "s4_3", "s4_4", "diya", "s4_5", "s4_6", "s4_7", "s4_8", "fog_edge", "s4_9", "s4_10"]
C = dict(zip(ids, cuts(ids)))
f0, f1 = C["s4_1"]          # I will follow her
shot(f0, f1, orbit(at(BENCH_ARJUN, 1.3), 120, 4, 3.5, 40, "push"), {"Arjun": [K("stand", (BENCH_ARJUN[0], BENCH_ARJUN[1] + 0.6), 90)], "Meera": [W(0, f1 - f0, [(8, 1.4), (13, 0.4)])]})
f0, f1 = C["s4_2"]
shot(f0, f1, orbit((14, 0, 1.3), 260, 5, 7, 35, "arcL"), {"Meera": [W(0, f1 - f0, [(13, 0.4), FOB_FOOT])], "Arjun": [W(0, f1 - f0, [(10, -1.5), (12.5, -1.6)])]})
f0, f1 = C["s4_3"]          # she climbs the footbridge stairs, stops halfway, takes out a diya
STAIR_MID = (21.0, -2.4)
shot(f0, f1, orbit((20, -2.4, 2.8), 150, 12, 9, 32, "rise"), {"Meera": [W(0, int((f1 - f0) * 0.7), [FOB_FOOT, STAIR_MID], z_of="fob_z"), K("diya", STAIR_MID, 90, z=fob_z(STAIR_MID), f=int((f1 - f0) * 0.75))]})
DECK = (26.4, 9.4)
f0, f1 = C["s4_4"]          # in the rain she lights it and sets it on the rail over the tracks
shot(f0, f1, orbit((DECK[0], DECK[1], FOB_Z + 1.3), -65, 14, 2.2, 45, "push"), {"Meera": [K("diya", DECK, -90, z=FOB_Z)]}, diya=DIYA)
f0, f1 = C["diya"]
shot(f0, f1, orbit((DIYA[0], DIYA[1], DIYA[2]), 140, 8, 0.7, 60, "push"), {}, diya=DIYA)
f0, f1 = C["s4_5"]          # "you didn't recognise me today either"
shot(f0, f1, orbit((DECK[0], DECK[1], FOB_Z + 1.4), -45, 12, 1.9, 55, "push"), {"Meera": [K("sad", DECK, -60, z=FOB_Z)]}, diya=DIYA)
f0, f1 = C["s4_6"]          # who was she talking to? nobody there
shot(f0, f1, orbit((DECK[0], DECK[1], FOB_Z + 1.2), 180, 12, 5.0, 32, "arcR"), {"Meera": [K("sad", DECK, -60, z=FOB_Z)]}, diya=DIYA)
f0, f1 = C["s4_7"]          # I followed... at the platform's last edge my feet stopped
shot(f0, f1, orbit((38, 0.8, 1.2), 250, 5, 6, 35, "arcL"), {"Arjun": [W(0, f1 - f0, [(29, 0.6), (END_LINE[0] - 0.4, 0.6)])]})
f0, f1 = C["s4_8"]          # ahead only fog
shot(f0, f1, orbit((END_LINE[0] + 3, 0.6, 1.4), 270, 2, 6.5, 32, "push", 0.6), {"Arjun": [K("stand", (END_LINE[0] - 0.4, 0.6), 90)]})
f0, f1 = C["fog_edge"]      # his sneakers at the white line
shot(f0, f1, orbit((END_LINE[0] - 0.2, 0.6, 0.1), 200, 12, 1.2, 40, "push"), {"Arjun": [K("stand", (END_LINE[0] - 0.4, 0.6), 90)]})
f0, f1 = C["s4_9"]
shot(f0, f1, orbit((END_LINE[0], 0.6, 1.6), 95, 6, 3.5, 40, "pull"), {"Arjun": [K("look_down", (END_LINE[0] - 0.4, 0.6), 90)]})
f0, f1 = C["s4_10"]         # back on the bench, afraid for the first time
shot(f0, f1, orbit(at(BENCH_ARJUN, 1.2), 200, 2, 1.7, 50, "push"), {"Arjun": [K("sit", BENCH_ARJUN, 180, z=0.02, face={"eyebrows_left_inner_up": 0.8, "eyebrows_right_inner_up": 0.8, "eye_left_opened_up": 0.5, "eye_right_opened_up": 0.5})]})

# ======================================================================= SCENE 5 - every night the same question
ids = ["s5_1", "s5_2", "s5_3", "s5_4", "s5_5", "s5_6", "s5_7", "s5_8", "s5_9", "s5_10", "s5_11", "s5_12", "s5_13", "s5_14",
       "lantern_through", "s5_15", "s5_16", "s5_17", "s5_18"]
C = dict(zip(ids, cuts(ids)))
NS = (5.4, -2.85)            # where Arjun stands to read the notice board (beside it, the board stays in view)
f0, f1 = C["s5_1"]
shot(f0, f1, orbit((AS[0] + 1.5, AS[1] - 1.5, 1.4), 200, 4, 6, 35, "push"), {"Arjun": [W(0, f1 - f0, [(AS[0] + 4, AS[1] - 3), (AS[0] + 3.2, AS[1] - 0.85), AS])], "Meera": [meera_wait()]})
f0, f1 = C["s5_2"]
shot(f0, f1, ots_a("push"), {"Arjun": [K("talk", AS, FA, face={"eyebrows_left_down": 0.5, "eyebrows_right_down": 0.5})], "Meera": [K("stand", MS, FM)]})
f0, f1 = C["s5_3"]          # her anger
shot(f0, f1, orbit(at(MS, HEAD_M), FM + 15, -4, 1.25, 55, "push", 1.4), {"Meera": [K("angry", MS, FM)], "Arjun": [K("stand", AS, FA)]}, shake=1.2)
f0, f1 = C["s5_4"]
shot(f0, f1, ots_m("arcR"), {"Meera": [K("angry", MS, FM)], "Arjun": [K("stand", AS, FA)]})
f0, f1 = C["s5_5"]
shot(f0, f1, ots_a("push"), {"Arjun": [K("angry", AS, FA)], "Meera": [K("stand", MS, FM)]})
f0, f1 = C["s5_6"]          # "you are just... stuck"
shot(f0, f1, orbit(at(MS, HEAD_M - 0.05), FM + 8, -12, 1.15, 60, "push"), {"Meera": [K("sad", MS, FM)], "Arjun": [K("stand", AS, FA)]})
f0, f1 = C["s5_7"]          # her voice echoes off the roof; Kalu stops barking
shot(f0, f1, orbit((MS[0] + 1, MS[1] - 0.5, 3.4), 140, -20, 7, 28, "rise", 0.45), {"Meera": [K("sad", MS, FM)], "Arjun": [K("stand", AS, FA)]},
     dog={"action": "idle", "xy": (MS[0] + 1.5, MS[1] - 1.1), "facing": 200})       # Kalu in the frame when he falls silent
f0, f1 = C["s5_8"]          # look at the notice board
shot(f0, f1, ots_m("push"), {"Meera": [K("talk", MS, face_to(MS, NOTICE))], "Arjun": [K("stand", AS, FA)]})
f0, f1 = C["s5_9"]          # the soaked newspaper
shot(f0, f1, orbit((NOTICE[0] - 0.3, NOTICE[1] - 0.3, 1.6), 240, 4, 3.0, 35, "push"), {"Arjun": [W(0, int((f1 - f0) * 0.6), [AS, (NS[0], NS[1] + 0.5)]), K("stand", NS, 0, f=int((f1 - f0) * 0.65))]})
f0, f1 = C["s5_10"]
shot(f0, f1, track("newspaper", 180, 0, 0.8, 45, dz=0.3), {"Arjun": [K("stand", NS, 0)]})
f0, f1 = C["s5_11"]
shot(f0, f1, orbit(at(NS, HEAD_A), 65, 0, 1.2, 55, "arcL"), {"Arjun": [K("look_left", NS, 30)]})
f0, f1 = C["s5_12"]         # the photo washed out; only a red scarf
shot(f0, f1, track("newspaper", 180, 0, 0.5, 50, dz=-0.03), {})
RL = (NOTICE[0] - 5, -1.2)
f0, f1 = C["s5_13"]         # Ramesh comes straight at me
shot(f0, f1, orbit(at(NS, 1.4), 120, 2, 4.0, 35, "push"), {"Arjun": [K("look_left", NS, -20)], "Ramesh": [W(0, f1 - f0, [RL, (NOTICE[0] - 1.6, NOTICE[1] + 0.2)], carry=True)]})
f0, f1 = C["s5_14"]         # he doesn't stop: the lantern light goes through my chest
shot(f0, f1, orbit((NS[0], NS[1], 1.3), 120, 0, 2.6, 40, "push"), {"Arjun": [K("scared", NS, -30)], "Ramesh": [W(0, f1 - f0, [(NOTICE[0] - 1.6, NOTICE[1] + 0.2), (NS[0] - 0.4, NS[1])], carry=True)]})
f0, f1 = C["lantern_through"]
shot(f0, f1, orbit((NS[0], NS[1], 1.25), 160, 2, 2.6, 40, "push"), {"Arjun": [K("scared", NS, -30)], "Ramesh": [W(0, f1 - f0, [(NS[0] - 0.4, NS[1]), (NS[0] + 1.2, NS[1] - 0.1)], carry=True)]}, ghost_lantern=True)
RN = (NOTICE[0] + 0.95, NOTICE[1] + 0.25)
f0, f1 = C["s5_15"]         # "why does nobody take this board down?"
shot(f0, f1, orbit(at(RN, HEAD_R), 160, 2, 1.8, 50, "push"), {"Ramesh": [K("lantern", RN, 160)], "Arjun": [K("stand", NS, 0)]})        # he turns from the board: his face reads
f0, f1 = C["s5_16"]         # his guilt
shot(f0, f1, orbit(at(RN, HEAD_R), 200, 0, 1.3, 60, "push"), {"Ramesh": [K("sad", RN, 190)]})
f0, f1 = C["s5_17"]         # he lowers the lantern and goes into his room
shot(f0, f1, orbit((RN[0] - 4, -1.6, 1.4), 170, 4, 6.5, 32, "drift"), {"Ramesh": [W(0, f1 - f0, [RN, (RN[0] - 2.5, -2.15), (SM_DOOR[0] + 1.2, -2.15), SM_DOOR])], "Arjun": [K("stand", NS, face_to(NS, SM_DOOR))]})
f0, f1 = C["s5_18"]         # "bitiya" - he never said my name
shot(f0, f1, orbit(at(NS, HEAD_A), 195, 0, 1.15, 60, "push"), {"Arjun": [K("sad", NS, 10)]})

# ======================================================================= SCENE 6 - the reflection, the flashback
ids = ["s6_1", "s6_2", "s6_3", "s6_4", "puddle_reveal", "s6_5", "s6_6", "s6_7", "s6_8", "s6_9", "s6_10", "s6_11", "s6_12", "s6_13",
       "flash_light", "s6_14", "s6_15", "s6_16", "s6_17", "s6_18", "s6_19"]
C = dict(zip(ids, cuts(ids)))
M6, A6 = (1.9, 2.45), (3.25, 2.4)              # the far edge of the big puddle: water between them and the camera
F6m, F6a = face_to(M6, A6), face_to(A6, M6)
f0, f1 = C["s6_1"]          # she comes to me and points at the water
shot(f0, f1, orbit(((M6[0] + A6[0]) / 2, 2.4, 1.4), -20, 4, 3.6, 38, "push"),
     {"Meera": [W(0, int((f1 - f0) * 0.5), [MS, M6]), K("point_down", M6, F6m, f=int((f1 - f0) * 0.55))], "Arjun": [W(0, int((f1 - f0) * 0.4), [AS, A6]), K("stand", A6, F6a, f=int((f1 - f0) * 0.45))]})
f0, f1 = C["s6_2"]          # (whisper) look at your reflection, Arjun
shot(f0, f1, orbit(at(M6, HEAD_M), F6m - 20, 0, 1.05, 65, "push"), {"Meera": [K("point_down", M6, F6m)], "Arjun": [K("stand", A6, F6a)]})
f0, f1 = C["s6_3"]          # the puddle, lamp light trembling in it
shot(f0, f1, orbit((PUDDLE[0], PUDDLE[1], 0.05), -10, 38, 3.4, 35, "push"), {"Meera": [K("look_down", M6, 0)], "Arjun": [K("look_down", A6, 0)]})
f0, f1 = C["s6_4"]          # her reflection... not mine: the low floor mirror
shot(f0, f1, {"from": (2.6, -0.4, 0.22), "to": (2.6, -0.1, 0.2), "look": (2.6, 2.4, 0.7), "look_to": (2.6, 2.4, 0.65), "lens": 28},
     {"Meera": [K("look_down", M6, 0)], "Arjun": [K("look_down", A6, 0)]})
f0, f1 = C["puddle_reveal"]
shot(f0, f1, {"from": (2.55, 0.2, 1.25), "to": (2.55, 0.5, 1.05), "look": (2.55, 1.9, 0.0), "look_to": (2.55, 1.9, 0.0), "lens": 32},
     {"Meera": [K("look_down", M6, 0)], "Arjun": [K("look_down", A6, 0)]})
f0, f1 = C["s6_5"]          # my shoes at the edge; under them only dark water
shot(f0, f1, {"from": (A6[0] + 0.2, A6[1] - 1.3, 0.3), "to": (A6[0] + 0.1, A6[1] - 1.0, 0.25), "look": (A6[0], A6[1], 0.05), "look_to": (A6[0], A6[1] - 0.2, 0.0), "lens": 40},
     {"Arjun": [K("look_down", A6, 0)]})
f0, f1 = C["s6_6"]          # and then I remembered
shot(f0, f1, orbit(at(A6, HEAD_A), 0, -2, 0.9, 65, "push", 1.5), {"Arjun": [K("scared", A6, 0)]})
# ---- flashback (three years ago): the same rain; graded cold and desaturated in the finish
FB = dict(flashback=True)
f0, f1 = C["s6_7"]
shot(f0, f1, orbit((0, 1.0, 2.6), 100, 2, 16, 26, "arcL"), {"Meera": [K("phone_ear", MS, 180)]}, **FB)
f0, f1 = C["s6_8"]          # our fight; I didn't take her calls, forty-seven times
shot(f0, f1, orbit(at(MS, HEAD_M), 165, 2, 1.6, 50, "push"), {"Meera": [K("phone_ear", MS, 180, face={"eyebrows_left_inner_up": 0.6, "eyebrows_right_inner_up": 0.6})]}, **FB)
f0, f1 = C["s6_9"]          # two minutes before eleven I picked up
shot(f0, f1, orbit((FOB_TOP[0], FOB_TOP[1], FOB_Z + 1.5), 60, 4, 2.0, 45, "push"), {"Arjun": [K("phone_ear", FOB_TOP, -90, z=FOB_Z)]}, **FB)
f0, f1 = C["s6_10"]         # I was coming to apologise
shot(f0, f1, orbit((FOB_TOP[0], FOB_TOP[1], FOB_Z + 1.5), 20, 2, 1.4, 55, "arcR"), {"Arjun": [K("phone_ear", FOB_TOP, -90, z=FOB_Z)]}, **FB)
f0, f1 = C["s6_11"]         # Meera on the phone: hurry, the last train!
shot(f0, f1, orbit(at(MS, HEAD_M), 190, 0, 1.2, 60, "push", 1.3), {"Meera": [K("phone_ear", MS, 160)]}, train={"x0": 200.0, "x1": 150.0, "head": [(0, 1.0)]}, **FB)
f0, f1 = C["s6_12"]         # I ran down the stairs, phone at my ear, watch at 10:58
shot(f0, f1, orbit((19, -2.2, 2.4), -40, 8, 5.5, 32, "arcR"), {"Arjun": [W(0, f1 - f0, [FOB_TOP, FOB_FOOT, (13, 0.8)], run=True, z_of="fob_z")]},
     train={"x0": 150.0, "x1": 92.0, "head": [(0, 1.0)]}, **FB)
SLIP = (8.2, 2.2)
f0, f1 = C["s6_13"]         # the platform was wet; my foot slipped; the train's light, so close
shot(f0, f1, orbit((SLIP[0] + 1, SLIP[1] - 0.6, 1.1), -40, 3, 4.5, 32, "push"), {"Arjun": [W(0, int((f1 - f0) * 0.6), [(13, 0.8), SLIP], run=True), K("slip", SLIP, -60, f=int((f1 - f0) * 0.65))]},
     train={"x0": 92.0, "x1": 32.0, "head": [(0, 1.0)]}, **FB)
f0, f1 = C["flash_light"]   # the headlight fills the frame
shot(f0, f1, {"from": (SLIP[0], SLIP[1] + 0.2, 0.9), "to": (SLIP[0] + 0.3, SLIP[1] + 0.4, 0.85), "look": (40, 4.3, 2.0), "look_to": (30, 4.3, 1.9), "lens": 30}, {},
     train={"x0": 32.0, "x1": SLIP[0] + 2.0, "head": [(0, 1.0)]}, flash=True, **FB)
f0, f1 = C["s6_14"]         # the last thing: her voice in the phone, calling my name
shot(f0, f1, orbit((SLIP[0], SLIP[1], 0.1), 200, 25, 1.0, 45, "push"), {}, phone_drop=SLIP, **FB)
f0, f1 = C["s6_15"]         # "Arjun? Arjun!"
shot(f0, f1, orbit(at(MS, HEAD_M), 175, 0, 1.0, 65, "push", 1.3), {"Meera": [K("phone_ear", MS, 120, face={"eye_left_opened_up": 0.8, "eye_right_opened_up": 0.8, "mouth_open": 0.3})]}, **FB)
# ---- back to tonight
f0, f1 = C["s6_16"]         # my watch stopped at that moment; I stayed in that moment
shot(f0, f1, pov("watch_face", "Arjun", 70), {"Arjun": [K("watch", AS, FA)]}, watch=True)
f0, f1 = C["s6_17"]         # Meera: I called you, I told you to hurry
shot(f0, f1, orbit(at(MS, HEAD_M - 0.05), FM + 10, -12, 1.2, 60, "push"), {"Meera": [K("sad", MS, FM)], "Arjun": [K("stand", AS, FA)]})
f0, f1 = C["s6_18"]
shot(f0, f1, ots_m("arcL"), {"Meera": [K("sad", MS, FM)], "Arjun": [K("look_down", AS, FA)]})
f0, f1 = C["s6_19"]         # three years, every night
shot(f0, f1, two(-40, "pull"), {"Meera": [K("talk_b", MS, FM, face={"eyebrows_left_inner_up": 0.6, "eyebrows_right_inner_up": 0.6})], "Arjun": [K("sad", AS, FA)]})

# ======================================================================= SCENE 7 - the last train
ids = ["s7_1", "s7_2", "s7_3", "s7_4", "s7_5", "s7_6", "s7_7", "s7_8", "s7_9", "doors_close", "s7_10", "s7_11", "lamps_off", "s7_12",
       "s7_13", "s7_14", "s7_15", "s7_16", "s7_17", "end_clock"]
C = dict(zip(ids, cuts(ids, f_end=END)))
f0, f1 = C["s7_1"]          # the whistle, exactly eleven
shot(f0, f1, {"from": (15, 1.4, 1.3), "to": (13, 1.2, 1.4), "look": (40, 4.3, 1.8), "look_to": (2, 4.3, 1.3), "lens": 30}, {"Meera": [K("stand", MS, 90)], "Arjun": [K("stand", AS, 90)]}, train=T_arrive(), clock=(11, 0))
f0, f1 = C["s7_2"]          # doors open, the same yellow light on the rain
shot(f0, f1, orbit((MS[0] + 0.4, 3.0, 1.2), -25, 3, 4.0, 35, "push"), {"Meera": [K("stand", MS, 180)], "Arjun": [K("stand", AS, FA)]}, train={"x0": STOP, "x1": STOP, "doors": [(0, 0.0), (10, 1.0)]})
f0, f1 = C["s7_3"]          # "today I will board this train"
shot(f0, f1, ots_m("push"), {"Meera": [K("talk", MS, FM)], "Arjun": [K("stand", AS, FA)]}, train=T_stand())
f0, f1 = C["s7_4"]          # "don't go"
shot(f0, f1, ots_a("push"), {"Arjun": [K("talk_b", AS, FA, face={"eyebrows_left_inner_up": 0.7, "eyebrows_right_inner_up": 0.7})], "Meera": [K("stand", MS, FM)]}, train=T_stand())
f0, f1 = C["s7_5"]          # "nobody. that's why I'm going"
shot(f0, f1, orbit(at(MS, HEAD_M - 0.05), FM + 10, -12, 1.1, 65, "push"), {"Meera": [K("sad", MS, FM)], "Arjun": [K("stand", AS, FA)]}, train=T_stand())
f0, f1 = C["s7_6"]
shot(f0, f1, ots_a("arcL"), {"Arjun": [K("talk", AS, FA)], "Meera": [K("stand", MS, FM)]}, train=T_stand())
f0, f1 = C["s7_7"]
shot(f0, f1, ots_m("push"), {"Meera": [K("talk_b", MS, FM)], "Arjun": [K("stand", AS, FA)]}, train=T_stand())
f0, f1 = C["s7_8"]          # "I have to live. And you... have to go."
shot(f0, f1, orbit(at(MS, HEAD_M - 0.02), FM + 6, -4, 1.2, 60, "push"), {"Meera": [K("sad", MS, FM)], "Arjun": [K("stand", AS, FA)]}, train=T_stand())
DOOR = (1.6, 2.75)            # platform edge opposite coach 1 front door; inside the vestibule: (1.6, 3.75)
IN_DOOR = (1.6, 3.95)         # just inside the vestibule, behind coach 1 front door (0.45 m clear all round)
f0, f1 = C["s7_9"]          # she boards, the first time in three years: up the 0.36 m step into the lit vestibule
d_ = f1 - f0
shot(f0, f1, orbit((1.6, 2.9, 1.3), -40, 4, 4.0, 35, "push"), {"Meera": [W(0, int(d_ * 0.55), [MS, (1.42, 2.7)]), K("stand", (1.5, 3.15), 180, z=0.25, f=int(d_ * 0.62)),
     K("stand", IN_DOOR, 180, z=COACH_FLOOR, f=int(d_ * 0.72)), K("stand_b", IN_DOOR, 0, z=COACH_FLOOR, f=int(d_ * 0.88))], "Arjun": [K("stand", AS, face_to(AS, DOOR))]}, train=T_stand())
f0, f1 = C["doors_close"]
shot(f0, f1, orbit((1.6, 3.3, 1.6), 0, 2, 2.4, 45, "push"), {"Meera": [K("stand_b", IN_DOOR, 0, z=COACH_FLOOR)], "Arjun": [K("stand", AS, face_to(AS, DOOR))]}, train={"x0": STOP, "x1": STOP, "doors": [(0, 1.0), (40, 0.0)]})
WIN = IN_DOOR                 # the door drop-window of coach 1 (glass 1.53-2.14 m above the platform): she stands behind it
f0, f1 = C["s7_10"]         # her palm on the window; she smiles, for real
shot(f0, f1, orbit((WIN[0], 3.4, 1.92), 0, -3, 2.3, 45, "push"), {"Meera": [K("hands_window", WIN, 0, z=COACH_FLOOR)]}, train=T_stand(0.0))
f0, f1 = C["s7_11"]         # the train into the fog; Ramesh puts the lamps out one by one
shot(f0, f1, {"from": (MS[0] - 2, 0.8, 1.5), "to": (MS[0] - 2.5, 0.6, 1.6), "look": (-30, 4.3, 1.4), "look_to": (-80, 4.3, 1.4), "lens": 32}, {"Arjun": [K("stand", AS, -100)]},
     train={"x0": STOP, "x1": STOP - 150, "doors": [(0, 0.0)]})
f0, f1 = C["lamps_off"]
shot(f0, f1, orbit((0, 0.3, 2.2), 90, 2, 22, 26, "rise", 0.5), {"Ramesh": [K("lantern", (-20, 0.4), -90)], "Arjun": [K("stand", AS, -90)]},
     lamps=[(int((f1 - f0) * k / 10), i, 0.0) for k, i in enumerate([0, 1, 2, 3, 4, 6, 7, 8, 9, 5])])
f0, f1 = C["s7_12"]         # her diya on the footbridge still burning in the rain
shot(f0, f1, orbit((DIYA[0], DIYA[1], DIYA[2]), 120, 10, 2.0, 50, "push"), {}, diya=DIYA)
f0, f1 = C["s7_13"]         # Kalu comes and lies at my feet
shot(f0, f1, orbit((AS[0] + 0.4, AS[1], 0.5), 200, 10, 2.4, 40, "push"), {"Arjun": [K("stand", AS, 200)]}, dog={"action": "idle", "xy": (AS[0] + 0.95, AS[1] - 0.8), "facing": 30})
f0, f1 = C["s7_14"]         # the first night nobody waited for me
shot(f0, f1, orbit((AS[0], AS[1], 1.3), 180, 14, 10, 30, "pull"), {"Arjun": [K("stand", AS, 180)]}, dog={"action": "idle", "xy": (AS[0] + 0.95, AS[1] - 0.8), "facing": 30})
f0, f1 = C["s7_15"]
shot(f0, f1, orbit(at(AS, HEAD_A), 190, 0, 1.2, 60, "push"), {"Arjun": [K("sad", AS, 180)]})
f0, f1 = C["s7_16"]         # my watch still says 10:58
shot(f0, f1, pov("watch_face", "Arjun", 70), {"Arjun": [K("watch", AS, 180)]}, watch=True)
f0, f1 = C["s7_17"]         # tomorrow at eleven, I'll come again
shot(f0, f1, orbit(at(AS, HEAD_A), 175, 0, 1.0, 65, "push", 1.4), {"Arjun": [K("stand", AS, 180)]})
f0, f1 = C["end_clock"]     # the clock jumps from 10:58 to 11:00, horn, black
shot(f0, f1, orbit(CLOCK, 200, -8, 1.4, 50, "push"), {}, clock_jump=True)


# ======================================================================= props and per-shot effects (called by film.py)
def _tex(path, draw):
    try:
        from PIL import Image, ImageDraw
    except ImportError:                       # inside Blender: textures were drawn beforehand by `python shots.py --tex`
        if not os.path.exists(path): raise SystemExit("missing %s: run shots.py --tex with a Python that has PIL" % path)
        return path
    im = Image.new("RGB", (512, 1024), (12, 14, 18)); d = ImageDraw.Draw(im); draw(im, d); im.save(path); return path


class _FakeBpy:                               # lets `python shots.py --tex` run extra() far enough to draw the textures
    pass


def _emissive_image(name, path, strength=2.0, alpha=False):
    import bpy
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(path)
    nt.links.new(tx.outputs["Color"], b.inputs["Base Color"]); nt.links.new(tx.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = strength; b.inputs["Roughness"].default_value = 0.2
    if alpha: nt.links.new(tx.outputs["Alpha"], b.inputs["Alpha"])
    return m


def _plane(name, w, h, mat):
    import bpy, bmesh
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    v = [bm.verts.new(p) for p in ((-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2))]
    f = bm.faces.new(v); uv = bm.loops.layers.uv.new()
    for l, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uv].uv = c
    bm.to_mesh(me); bm.free(); me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob


def _pose_frame(who, pose):
    for s in SHOTS:
        for k in s.get("actors", {}).get(who, []):
            if k.get("pose") == pose: return (s["f0"] + s["f1"]) // 2
    raise SystemExit("no %s pose for %s" % (pose, who))


def _attach(ob, rig, bone, frame, back=0.0, lift=0.03, face_head=False):
    """put a flat prop on a hand at `frame`, its front (-Y) facing the owner's eyes, then parent it to the bone in place.
    back > 0 slides it from the wrist toward the elbow (a watch), back < 0 toward the fingers (a phone in the palm)."""
    import bpy
    from mathutils import Matrix
    sc = bpy.context.scene; sc.frame_set(frame); bpy.context.view_layer.update()
    pb = rig.pose.bones[bone]; h = rig.matrix_world @ pb.head; t = rig.matrix_world @ pb.tail
    hb = rig.pose.bones["head"]; eye = rig.matrix_world @ (hb.head + (hb.tail - hb.head) * 0.45)
    axis = (t - h).normalized(); base = h - axis * back
    d = (eye - base).normalized(); pos = base + d * lift
    if face_head:                                       # a phone at the ear lies flat against the cheek: its back toward the head centre
        hc = rig.matrix_world @ ((hb.head + hb.tail) / 2); d = (pos - hc).normalized(); pos = base + (hc - base).normalized() * lift
        q = d.to_track_quat("-Y", "Z") if False else (-d).to_track_quat("Y", "Z")
    else:
        q = d.to_track_quat("-Y", "Z")
    ob.parent = rig; ob.parent_type = "BONE"; ob.parent_bone = bone
    bpy.context.view_layer.update(); ob.matrix_world = Matrix.LocRotScale(pos, q, None)
    print("ATTACH", ob.name, "frame", frame, tuple(round(v, 2) for v in pos))


def _vis(ob, ranges):
    ob.hide_render = True; ob.keyframe_insert("hide_render", frame=0)
    for a, b in ranges:
        ob.hide_render = False; ob.keyframe_insert("hide_render", frame=a); ob.hide_render = True; ob.keyframe_insert("hide_render", frame=b + 1)


def extra(A, train_ob, dog, cam, diya_ob):
    import bpy, os
    from mathutils import Vector
    tdir = os.path.join(HERE, "out", "tex"); os.makedirs(tdir, exist_ok=True)
    # --- the lamp over the big puddle: lamp 5 moves from the wall side to above the puddle (the reflection shots need light)
    for nm in ("lamp_rod_05", "lamp_cage_05", "lamp_glass_05", "lampL_05"):
        ob = bpy.data.objects.get(nm)
        if ob: ob.location.y = PUDDLE[1] - 0.2
    # --- each lamp gets its own glass material so lamps can go dark one by one
    for i in range(10):
        g = bpy.data.objects.get("lamp_glass_%02d" % i); L = bpy.data.objects.get("lampL_%02d" % i)
        if not g or not L: continue
        m = g.active_material.copy(); g.active_material = m
        b = m.node_tree.nodes["Principled BSDF"]
        d = b.inputs["Emission Strength"].driver_add("default_value").driver; d.type = "SCRIPTED"
        v = d.variables.new(); v.name = "e"; v.targets[0].id_type = "LIGHT"; v.targets[0].id = L.data; v.targets[0].data_path = "energy"
        d.expression = "e/140*12"
    # --- soaked newspaper on the notice board: illegible wet columns, a washed-out photo with only a red scarf left
    def news(im, d):
        from PIL import ImageFilter
        im.paste((214, 205, 180), (0, 0, 512, 1024))
        d.rectangle((30, 40, 482, 120), fill=(70, 66, 60))
        for c in range(2):
            for r in range(36):
                x0 = 30 + c * 236; y = 560 + r * 12
                d.rectangle((x0, y, x0 + 210 - (r * 7) % 60, y + 5), fill=(95, 90, 82))
        d.rectangle((30, 150, 482, 530), fill=(150, 146, 138))
        d.polygon([(220, 300), (300, 300), (290, 470), (270, 470), (262, 330), (240, 330), (232, 470), (212, 470)], fill=(150, 25, 30))
        im2 = im.filter(ImageFilter.GaussianBlur(3.5)); im.paste(im2)
    p = _tex(os.path.join(tdir, "newspaper.png"), news)
    paper = bpy.data.objects.get("notice_paper")
    src = os.path.join(tdir, "newspaper_src.png")              # Hindi front page drawn by Chrome from newspaper.html (shaped Devanagari)
    if paper and os.path.exists(src):
        bb = [paper.matrix_world @ Vector(c) for c in paper.bound_box]
        cx = sum(v.x for v in bb) / 8; cz = sum(v.z for v in bb) / 8; fy = max(v.y for v in bb)
        h = max(v.z for v in bb) - min(v.z for v in bb); w = h * 800 / 1100
        np_ = _plane("newspaper", w, h, _emissive_image("newspaper", src, 0.12)); np_.location = (cx, fy + 0.004, cz); np_.rotation_euler = (0, 0, math.pi)
        paper.hide_render = True
    # --- Arjun's wrist watch, stopped at 10:58
    rigA = A["Arjun"].rig
    def watchface(im, d):
        im.paste((10, 10, 10), (0, 0, 512, 1024)); d.ellipse((56, 312, 456, 712), fill=(232, 228, 216))
        cx, cy = 256, 512
        for k in range(12):
            a = k * math.pi / 6; d.line((cx + 170 * math.sin(a), cy - 170 * math.cos(a), cx + 195 * math.sin(a), cy - 195 * math.cos(a)), fill=(20, 20, 20), width=8)
        ah = (10 + 58 / 60) / 12 * 2 * math.pi; am = 58 / 60 * 2 * math.pi
        d.line((cx, cy, cx + 100 * math.sin(ah), cy - 100 * math.cos(ah)), fill=(15, 15, 15), width=14)
        d.line((cx, cy, cx + 160 * math.sin(am), cy - 160 * math.cos(am)), fill=(15, 15, 15), width=9)
    wm = _emissive_image("watchface", os.path.join(tdir, "watch.png"), 0.25, alpha=True)   # round dial only (reviewer: black slab)
    watch = _plane("watch_face", 0.05, 0.1, wm)
    _vis(watch, [(s["f0"], s["f1"]) for s in SHOTS if "Arjun" in s.get("actors", {})])
    import bpy; ANIME = os.environ.get("AAKHRI_CAST") == "anime" or any(o.name.endswith(".Face") for o in bpy.data.objects if o.name.startswith("Arjun"))
    _attach(watch, rigA, "wrist.L", _pose_frame("Arjun", "watch"), back=0.012, lift=0.10 if ANIME else 0.055)   # on top of the wrist, clear of the cuff (anime sleeves are wide)
    # --- Arjun's phone: 47 missed calls from Meera, dated three years ago
    def calls(im, d):
        im.paste((18, 20, 26), (0, 0, 512, 1024)); d.rectangle((0, 0, 512, 90), fill=(30, 34, 44))
        for r in range(9):
            y = 120 + r * 98; d.ellipse((30, y, 100, y + 70), fill=(200, 60, 60))
            d.rectangle((120, y + 10, 330, y + 34), fill=(225, 80, 80)); d.rectangle((120, y + 44, 260, y + 60), fill=(120, 124, 132))
        try:
            from PIL import ImageFont
            f = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 34); f2 = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 24)
            d.text((24, 26), "Missed calls (47)", fill=(235, 235, 235), font=f)
            for r in range(9):
                y = 120 + r * 98; d.rectangle((120, y + 6, 400, y + 64), fill=(18, 20, 26))
                d.text((122, y + 6), "Meera", fill=(235, 90, 90), font=f); d.text((122, y + 44), "20 Nov 2023, 10:%02d pm" % (57 - r // 3), fill=(150, 152, 160), font=f2)
        except Exception:
            pass
    pm = _emissive_image("phone_screen", _tex(os.path.join(tdir, "phone.png"), calls), 1.6)
    phone = _plane("phone_screen", 0.07, 0.145, pm)
    _attach(phone, rigA, "wrist.R", _pose_frame("Arjun", "phone"), back=-0.06, lift=0.075 if ANIME else 0.035)
    ph_ranges = [(s["f0"], s["f1"]) for s in SHOTS if s.get("phone") or any(k.get("pose") in ("phone", "phone_ear") for k in s.get("actors", {}).get("Arjun", []))]
    _vis(phone, ph_ranges)
    drop = [(s["f0"], s["f1"], s["phone_drop"]) for s in SHOTS if s.get("phone_drop")]
    if drop:
        ph2 = _plane("phone_dropped", 0.07, 0.145, pm); ph2.rotation_euler = (math.pi / 2 + math.pi / 2, 0, 0.6)
        ph2.location = (drop[0][2][0] + 0.4, drop[0][2][1] - 0.2, 0.012); _vis(ph2, [(a, b) for a, b, _ in drop])
    # --- Meera's phone at her ear in the flashback call
    mr = [(s_["f0"], s_["f1"]) for s_ in SHOTS if any(k.get("pose") == "phone_ear" for k in s_.get("actors", {}).get("Meera", []))]
    if mr:
        dm = bpy.data.materials.new("phone_back"); dm.use_nodes = True; db = dm.node_tree.nodes["Principled BSDF"]
        db.inputs["Base Color"].default_value = (0.015, 0.015, 0.018, 1); db.inputs["Roughness"].default_value = 0.3
        ph4 = _plane("phone_meera", 0.06, 0.12, dm)
        _attach(ph4, A["Meera"].rig, "wrist.R", _pose_frame("Meera", "phone_ear"), back=-0.06, lift=0.03, face_head=True); _vis(ph4, [])   # hidden: a flat phone read as a blade (final review)
    # --- Mohan's tea glass
    gm = bpy.data.materials.new("chai"); gm.use_nodes = True; gb = gm.node_tree.nodes["Principled BSDF"]
    gb.inputs["Base Color"].default_value = (0.55, 0.3, 0.12, 1); gb.inputs["Roughness"].default_value = 0.15
    import bmesh
    me = bpy.data.meshes.new("cup"); bb = bmesh.new(); bmesh.ops.create_cone(bb, cap_ends=True, segments=16, radius1=0.028, radius2=0.034, depth=0.09)
    bb.to_mesh(me); bb.free(); me.materials.append(gm); cup = bpy.data.objects.new("chai_cup", me); bpy.context.scene.collection.objects.link(cup)
    cup.parent = A["Mohan"].rig; cup.parent_type = "BONE"; cup.parent_bone = "wrist.R"; cup.location = (0, 0.09, 0.0)
    _vis(cup, [(s["f0"], s["f1"]) for s in SHOTS if s.get("cup") or any(k.get("pose") in ("pour", "pour_out") for k in s.get("actors", {}).get("Mohan", []))])
    # --- the station clock: hands keyed per shot (10:58, or the jump to 11:00 two thirds of the way in)
    def hands(f, hh, mm):
        for sd in (-1, 1):
            for nm, ang in (("hour", (hh % 12 + mm / 60) / 12 * 2 * math.pi), ("minute", mm / 60 * 2 * math.pi)):
                piv = bpy.data.objects.get("clock_%s_%d" % (nm, sd))
                if piv:
                    piv.rotation_euler = (0, ang * (1 if sd < 0 else -1), 0); piv.keyframe_insert("rotation_euler", frame=f)
                    import zd_compat as zc
                    for fc in zc.fcurves(piv):
                        for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
    hands(0, 10, 58)
    for s in SHOTS:
        if s.get("clock_jump"):
            hands(s["f0"], 10, 58); hands(s["f0"] + int((s["f1"] - s["f0"]) * 0.62), 11, 0)
        elif s.get("clock"):
            hands(s["f0"], *s["clock"])
    # --- the chai stall stands 15 cm further from the wall (Mohan needs room behind it)
    for o in bpy.data.objects:
        if o.name.startswith(("stall_", "stove", "kettle", "glass_")) and o.type in ("MESH", "LIGHT", "CURVE"):
            o.location.y += 0.15
    # --- the station clock dial: pure glow, no glossy/ray-traced reflection (blocky denoise noise on the old material)
    cf = bpy.data.materials.get("clock_face")
    if cf and cf.use_nodes:
        nt = cf.node_tree; out = next(n for n in nt.nodes if n.bl_idname == "ShaderNodeOutputMaterial")
        em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.93, 0.9, 0.82, 1); em.inputs["Strength"].default_value = 0.75   # below the fog-glow threshold (1.1)
        nt.links.new(em.outputs[0], out.inputs["Surface"])
    # --- the station clock: hands/ticks clear of the dial, no shadows on it (reviewer: blocky smears in every close-up)
    for o in bpy.data.objects:
        if o.name.startswith(("clock_", "tick_")):
            o.visible_shadow = False
            if o.name.startswith("clock_rim") and o.type == "MESH":      # rim disc was coplanar with the dial: z-fight blocks
                sd = 1 if o.location.y > -0.45 else -1; o.location.y -= sd * 0.012
            if o.name.startswith("tick_") and o.type == "MESH":
                sd = 1 if o.location.y > -0.45 else -1; o.location.y += sd * 0.008
            if o.type == "EMPTY" and (o.name.startswith("clock_hour") or o.name.startswith("clock_minute")):
                sd = 1 if o.location.y > -0.45 else -1; o.location.y += sd * 0.014
    # --- stair stringers: the treads sit on two steel beams (reviewer: treads floating)
    iron = bpy.data.materials.get("iron")
    import bmesh as _bm
    L = math.hypot(25.62 - 16.26, 5.6); ang = math.atan2(5.6, 25.62 - 16.26)
    for yy in (-3.12, -1.68):
        me = bpy.data.meshes.new("fob_stringer"); bb = _bm.new(); _bm.ops.create_cube(bb, size=1.0)
        _bm.ops.scale(bb, vec=(L, 0.06, 0.26), verts=bb.verts); bb.to_mesh(me); bb.free()
        if iron: me.materials.append(iron)
        st = bpy.data.objects.new("fob_stringer_%d" % int(yy * 100), me); bpy.context.scene.collection.objects.link(st)
        st.location = ((16.26 + 25.62) / 2, yy, 2.8 - 0.2); st.rotation_euler = (0, -ang, 0)
    # --- the stairs land on the deck through a gap in the west parapet
    r = bpy.data.objects.get("fob_rail_-1")
    if r: r.scale.y = 16.0 / 17.0; r.location.y = 6.5
    for nm in ("fob_truss_-1_12", "fob_truss_-1_13"):
        o = bpy.data.objects.get(nm)
        if o: o.hide_render = True; o.hide_viewport = True
    o = bpy.data.objects.get("fob_col_-1_-2")
    if o: o.hide_render = True; o.hide_viewport = True
    for k in range(2):
        o = bpy.data.objects.get("fob_truss_-1_%d" % k)
        if o: o.hide_render = True; o.hide_viewport = True
    # --- the fog wall beyond the platform's last line (Arjun's world ends there)
    fm = bpy.data.materials.new("fog_wall"); fm.use_nodes = True; fn = fm.node_tree.nodes
    fn.remove(fn["Principled BSDF"]); pv = fn.new("ShaderNodeVolumePrincipled"); pv.inputs["Density"].default_value = 0.22
    pv.inputs["Color"].default_value = (0.78, 0.82, 0.88, 1); pv.inputs["Emission Strength"].default_value = 0.012
    pv.inputs["Emission Color"].default_value = (0.6, 0.66, 0.75, 1)
    fm.node_tree.links.new(pv.outputs[0], fn["Material Output"].inputs["Volume"])
    me = bpy.data.meshes.new("fog_wall"); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(40, 40, 16), verts=bm.verts); bm.to_mesh(me); bm.free(); me.materials.append(fm)
    fw = bpy.data.objects.new("fog_wall", me); fw.location = (END_LINE[0] + 22.5, 4.0, 6.0); bpy.context.scene.collection.objects.link(fw)
