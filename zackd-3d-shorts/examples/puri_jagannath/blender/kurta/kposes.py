# kposes.py - the six crowd poses of the devotee bake (puri-jagannath-short/blender/crowd/crowd_bake_dev.py), with the arms
# held a few degrees further out so hands clear a kurta's skirt: 0 relaxed, 1 looking up with hands at the chest, 2 pointing
# up, 3 head turned up, 4 kneel, 5 stride.
import poses


def P_relaxed(rig):
    poses.relaxed(rig, out=14.5, bend=10.0, legs=0.55)
    poses.head(rig, nod=-6.0)


def P_look(rig):
    poses.relaxed(rig, out=9.0, bend=12.0, legs=0.5)
    poses.spine(rig, fwd=-6.0)
    poses.head(rig, nod=-32.0)
    for s in ("L", "R"):
        poses.arm(rig, s, (0.14, -0.40, -0.90), (-0.48, -0.78, 0.40), palm=(0, 1, 0))   # hands drawn up in front of the chest
        poses.curl(rig, s, 45, thumb=20)


def P_point(rig):
    poses.relaxed(rig, out=14.5, bend=10.0, legs=0.55)
    poses.head(rig, nod=-28.0)
    poses.arm(rig, "R", (0.20, -0.45, 0.87), (0.15, -0.40, 0.90), palm=(-1, 0, 0))
    poses.curl(rig, "R", 60, fingers=(3, 4, 5), thumb=20)


def P_turn(rig):
    poses.relaxed(rig, out=15.0, bend=10.0, legs=0.6, asym=0.08)
    poses.head(rig, nod=-22.0, yaw=28.0)
    poses.spine(rig, yaw=10.0)


def P_kneel(rig):
    poses.relaxed(rig, out=6.0, bend=20.0, legs=0.5)
    poses.spine(rig, fwd=28.0)
    poses.head(rig, nod=25.0)
    for s in ("L", "R"):
        poses.leg(rig, s, (0.12, -0.55, -0.83), (0.0, 0.97, -0.25), (0.0, 0.6, -0.8))
        poses.arm(rig, s, (0.05, -0.55, -0.83), (0.0, -0.9, -0.4), palm=(0, 0, -1))   # palms toward the ground in front


def P_stride(rig):
    poses.relaxed(rig, out=14.0, bend=12.0, legs=0.5)
    poses.leg(rig, "L", (0.05, -0.35, -0.94), (0.0, 0.10, -0.99))
    poses.leg(rig, "R", (0.05, 0.30, -0.95), (0.0, 0.45, -0.89))
    poses.arm(rig, "L", (0.19, 0.25, -0.95), (0.08, -0.2, -0.98), palm=(1, 0, 0))
    poses.arm(rig, "R", (0.19, -0.28, -0.94), (0.08, -0.45, -0.89), palm=(-1, 0, 0))


POSES = [P_relaxed, P_look, P_point, P_turn, P_kneel, P_stride]
