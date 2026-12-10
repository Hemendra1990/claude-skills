"""Episode timeline: word times from the recorded voice, and the shot table. Plain Python (no bpy).

Until the voice is recorded this runs on placeholder values so a smoke test works. After voice_rec.py:
set DUR by hand to the locked length, then write SHOTS and TRANS from the storyboard using T(line, word)."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name):
    p = f'{HERE}/voice/{name}'
    return json.load(open(p)) if os.path.exists(p) else []


WORDS = _load('words.json')
LINES = _load('lines.json')
FPS = 30
DUR = round(LINES[-1]['end'] + 0.35, 2) if LINES else 4.0
NFRAMES = int(round(DUR * FPS))


def T(line, word, n=0, end=False):
    """Time the n-th occurrence of `word` (lower case, as in words.json) starts (or ends) in line `line` (0-based)."""
    hits = [w for w in WORDS if w['line'] == line and w['w'] == word]
    if len(hits) <= n:
        raise KeyError(f"no word {word!r} #{n} in line {line}; words there: {[w['w'] for w in WORDS if w['line'] == line]}")
    return hits[n]['e' if end else 's']


# (shot id, world module in worlds/, global start, global end, time shift: world time = global time + shift)
# One row per storyboard shot. End with the LOOP: the first world again at negative time, so the film closes into
# frame 0. The starter has one world, so the loop rows are commented out:
#   ('s15', 'last_world',  50.00, DUR - 0.35, 0.0),
#   ('s99', 'first_world', DUR - 0.35, DUR, -DUR),
# and give it a join in TRANS below.
# The shot before the loop must use a different world: frames are files named by global frame, one per world.
SHOTS = [
    ('s01', 'hello', 0.00, DUR, 0.0),
]

# transition centred on the START of the shot named here: (type, duration, colour)
# types: arch, iris, ripple, barn, frost, flash. Avoid 'dip' to a dark colour: it reads as a black blink.
# loop example: {'s99': ('frost', 0.36, '#E6FAFF')}
TRANS = {}


def span(i):
    """Global start/end of shot i including the overlap its transitions need."""
    sid, world, a, b, sh = SHOTS[i]
    pre = TRANS.get(sid, (0, 0, 0))[1] / 2
    post = TRANS.get(SHOTS[i + 1][0], (0, 0, 0))[1] / 2 if i + 1 < len(SHOTS) else 0
    return max(a - pre, 0.0), min(b + post, DUR), sh


def frames_for(world):
    """[(global frame, world time)] this world must render."""
    out = []
    for i, s in enumerate(SHOTS):
        if s[1] != world:
            continue
        a, b, sh = span(i)
        for g in range(int(a * FPS), min(int(round(b * FPS)) + 1, NFRAMES)):
            out.append((g, g / FPS + sh))
    times = {}
    for g, lt in out:
        if abs(times.setdefault(g, lt) - lt) > 1e-6:
            raise ValueError(f'world {world!r} is needed at two different times for frame {g}: '
                             'put another world between its two shots, or give them the same time shift')
    return sorted(times.items())
