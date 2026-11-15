"""Crowd pose functions shared by crowd_bake.py and short.py."""
import poses


def P_hammer(rig, up):
    poses.relaxed(rig, out=9.0, bend=12.0, legs=0.62)
    poses.spine(rig, fwd=20.0)
    poses.head(rig, nod=18.0)
    if up:
        poses.arm(rig, "R", (0.30, -0.45, 0.65), (0.05, -0.15, 0.98), palm=(-1, 0, 0))
    else:
        poses.arm(rig, "R", (0.18, -0.75, -0.40), (-0.10, -0.98, -0.20), palm=(-1, 0, 0))
    poses.arm(rig, "L", (0.10, -0.60, -0.78), (-0.20, -0.96, -0.15), palm=(-1, 0, 0))
    poses.curl(rig, "L", 70, thumb=30); poses.curl(rig, "R", 75, thumb=30)


def P_look(rig):
    poses.relaxed(rig, out=7.0, bend=12.0, legs=0.5)
    poses.spine(rig, fwd=-6.0)
    poses.head(rig, nod=-32.0)
    for s in ("L", "R"):
        poses.arm(rig, s, (0.12, -0.30, -0.94), (-0.55, -0.70, 0.45), palm=(0, 1, 0))   # hands drawn up to the chest
        poses.curl(rig, s, 45, thumb=20)


def P_point(rig):
    poses.relaxed(rig, out=8.0, bend=10.0, legs=0.55)
    poses.head(rig, nod=-28.0)
    poses.arm(rig, "R", (0.20, -0.45, 0.87), (0.15, -0.40, 0.90), palm=(-1, 0, 0))
    poses.curl(rig, "R", 60, fingers=(3, 4, 5), thumb=20)


def P_carry(rig):
    poses.relaxed(rig, out=8.0, bend=10.0, legs=0.6)
    for s in ("L", "R"):
        poses.arm(rig, s, (0.62, -0.08, 0.78), (-0.70, -0.05, 0.71), palm=(0, 0, 1))
    poses.head(rig, nod=4.0)


def P_kneel(rig):
    poses.relaxed(rig, out=6.0, bend=20.0, legs=0.5)
    poses.spine(rig, fwd=28.0)
    poses.head(rig, nod=25.0)
    for s in ("L", "R"):
        poses.leg(rig, s, (0.12, -0.55, -0.83), (0.0, 0.97, -0.25), (0.0, 0.6, -0.8))
        poses.arm(rig, s, (0.05, -0.55, -0.83), (0.0, -0.9, -0.4), palm=(0, 0, -1))   # palms toward the ground in front


