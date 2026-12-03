# Shot 9 (14.5-16.3 s) "so everyone squeezes onto ferries": jetty crush; Gopal reaches from the launch and takes
# Meera's hand as she steps down onto the deck, Raju hops after her, pilgrims pack both decks.
# Camera: deck level on the launch, eased drift that follows Meera's step aboard.
import sys; sys.path.insert(0, "/Users/hemendra/gangasagar-short/anim3d")
from shotlib import *

o = args()
f0, f1 = new_shot(9, elev=38, rot=250)
WZ = 2.2                                                     # high tide: launch deck (z+0.85) sits 0.45 m under the jetty deck
E.water(size=(20000, 20000), z=WZ)
jet, jp = prop("boats", "P_Jetty", (0, 0, 0))
lau, lp = prop("boats", "P_Launch", (0, 24.35, WZ), yaw=90)       # port side along the berth face
print("GATE", cut_gap(lp["structure"], (-3.6, -0.75, 1.15), (-2.6, 0.75, 2.05)))   # boarding gate in the port rail
DECK = WZ + 0.85; JET = 3.5
E.far_island(y=4200); E.clouds(base_dir=0.0)
# gentle rocking of the moored launch
for f in range(f0, f1 + 1, 12):
    key(lau, f, loc=(0, 24.35, WZ + 0.04 * math.sin(f * 0.35)), rot=(0.5 * math.sin(f * 0.21), 0.4 * math.sin(f * 0.17), 90))


def deck_or_jetty(x, y):
    return JET if y < 21.0 else DECK


# Meera: walks to the edge of the jetty, steps down onto the deck holding Gopal's hand
me = cast("Meera")
act(me, "02_01", f0, nframes=f1 - f0 + 1)
walk_path(me, [(0.1, 19.6), (0.1, 20.8), (0.1, 21.9)], f0, f1, z_fn=lambda x, y: JET if y < 21.2 else JET + (DECK - JET) * min(1.0, (y - 21.2) / 0.5))
RT.offset_bone(me, "upperarm01.R", (-55, 0, -10), f0 + 18, f1, ramp=10)        # right arm reaches forward for Gopal's hand
smile(me, 0.3)
# Gopal: on the deck edge, reaches up and pulls (CMU 22_01: A pulls B up)
go = cast("Gopal")
place(go, 0.6, 22.6, yaw=-20, z=DECK)
act(go, "22_01", f0, nframes=f1 - f0 + 1, src=180)
smile(go, 0.5)
# Raju follows Meera
ra = cast("Raju")
act(ra, "02_01", f0, nframes=f1 - f0 + 1, src=60)
walk_path(ra, [(-0.7, 18.4), (-0.6, 19.6), (-0.4, 20.5)], f0, f1, z_fn=lambda x, y: JET)
smile(ra, 0.7)
# pilgrims: queue on the jetty behind, packed lower and upper decks
rnd = random.Random(9)
IDLE = ["40_10", "18_08", "19_08", "77_02", "141_20"]
crowd = [("CrowdW1", (-1.6, 18.6), JET, 170), ("CrowdM1", (1.4, 18.2), JET, 185), ("Sadhu1", (-1.2, 15.9), JET, 175), ("CrowdW3", (1.2, 15.6), JET, 180),
         ("CrowdW2", (-1.6, 23.2), DECK, 30), ("CrowdY1", (2.3, 23.4), DECK, -40), ("CrowdW4", (-3.0, 25.6), DECK, 60), ("CrowdM2", (3.4, 25.2), DECK, -70),
         ("Sadhu2", (-1.8, 22.6), WZ + 3.2, 10), ("Girl", (1.0, 22.5), WZ + 3.2, -10), ("CrowdW1", (3.2, 22.8), WZ + 3.2, -25)]
for i, (nm, (x, y), z, yaw) in enumerate(crowd):
    r = cast(nm, as_name="X%d" % i)
    place(r, x, y, yaw=yaw, z=z)
    clip = rnd.choice(IDLE)
    act(r, clip, f0, nframes=f1 - f0 + 1, src=rnd.randint(200, 1200) if clip in ("40_10", "18_08", "19_08", "13_28") else None)
# camera: on the launch's lower deck, looking back at the jetty edge; drifts right as Meera steps aboard
camera([(f0, (3.0, 16.4, JET + 1.7), (0.1, 21.2, JET + 0.9)), (f1, (2.6, 17.6, JET + 1.55), (0.2, 22.3, DECK + 1.0))], lens=26)
render(o)
