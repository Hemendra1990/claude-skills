"""Smoke-test world and shape of a world module. Replace it with the storyboard's own worlds.

Contract: RENDER dict -> setup_render; World.__init__ builds everything; World.frame(t) places everything for time t
and ends by shooting the camera. frame(t) is STATELESS: any frame must render alone and in any order."""
from core import *
from cast import *
from anim import *
from type3d import Word, Captions
from fx import *

RENDER = dict(bloom=0.5, threshold=1.25)


class World:
    def __init__(self):
        sky([(0.0, '#06122E'), (0.4, '#123A7A'), (0.65, '#3C6FD0'), (1.0, '#0A1440')], 0.8, stars=0.3)
        floor = pbr('floor', '#9FD4FF', 0.5, emit='#3C7FD0', es=0.12)
        mesh_obj('floor', [(-30, -12, 0), (30, -12, 0), (30, 30, 0), (-30, 30, 0)], [(0, 1, 2, 3)], floor, smooth=False)
        area('key', (-4, -6, 6), (0, 0, 1.4), '#FFE2B8', 300, 2.5)
        area('rim', (3.5, 3, 4), (0, 0, 1.6), '#27E8FF', 500, 1.2)
        area('rim2', (-3.5, 3, 2), (0, 0, 1.2), '#FF2E93', 350, 1.2)
        self.hero = Kyu('kyu', (0, 0, 0.45), 0.8)
        self.snow = Drift('snow', proto_sphere('flake', 0.025, glow('flake', '#E8F8FF', 2.0)), 160, (-4, -2, 0), (4, 6, 7), vel=(0, 0, -0.9))
        self.ring = Ring('ring', (0, 0.4, 1.9), 0.35, r1=2.6)
        self.cam = CamPath([(0.0, (0.0, -10.5, 2.4), (0, 0, 2.2), 55), (4.0, (1.4, -8.8, 2.9), (0, 0, 2.1), 55)], shakes=[(0.35, 0.05)])
        self.cap = Captions()
        self.cap.add('REPLACE ME', 540, 420, 190, 'ice', t_in=-1.0, enter='slam')
        self.cap.add('WITH YOUR WORLD', 540, 1340, 120, 'gold', t_in=0.35, enter='pop')

    def frame(self, t):
        bob = 0.18 * math.sin(t * 5.0)
        self.hero.root.location.z = 0.45 + bob
        self.hero.pose(t=t, uncurl=0.25 * math.sin(t * 3.1), flap=(0.4 * math.sin(t * 7), 0.4 * math.sin(t * 6)),
                       open_=(blink(t, [1.4]), blink(t, [1.4])), look=(0.3 * math.sin(t * 1.7), 0.1), mouth=0.8,
                       dot=(0.0, 0.0, -bob * 0.5), lean=0.12 * math.sin(t * 2.3))
        self.snow.at(t)
        self.ring.at(t)
        c = self.cam(t)
        self.cap.cam = camera(c['loc'], c['target'], c['lens'], roll=c['roll'])
        self.cap.update(t)
