"""Shared timeline for every set file: shot frame ranges derived from the narration (voice/lines.json + words.json).
FPS 30, frame 1 = voice t 0 (the voice starts at the first frame; the finish tool lays the audio from frame 1).
SHOTS: name -> (set, first frame, last frame). Cuts sit ~2 frames before the first word of the new line/phrase."""
import json, os

HOME = os.path.expanduser("~/ufo-short")
FPS = 30
_L = json.load(open(HOME + "/voice/lines.json"))
_W = json.load(open(HOME + "/voice/words.json"))
OFF = _L["line_offsets"]            # seconds, start of each line in voice.wav
WORDS = _W if isinstance(_W, list) else _W.get("words", _W)


def f(t):
    return int(round(t * FPS)) + 1


def word_t(line, word_idx_text):
    """time (s) of the first word in `line` whose text starts with word_idx_text (case-insensitive)"""
    t0 = OFF[line]
    t1 = OFF[line + 1] if line + 1 < len(OFF) else 1e9
    for w in WORDS:
        if t0 - 0.05 <= w["start"] < t1 - 0.02 and w["word"].strip().lower().strip(",.?!:;'\"") == word_idx_text.lower():
            return w["start"]
    raise KeyError((line, word_idx_text))


def voice_end():
    return max(w["end"] for w in WORDS)


def build():
    L = [f(t) - 2 for t in OFF] + [f(voice_end())]
    L[0] = 1
    cut = lambda line, word: f(word_t(line, word)) - 2
    S = {}
    S["K1"] = ("sky", 1, L[1] - 1)                                   # hook: airliner + fire in the sky
    S["K2"] = ("sky", L[1], L[2] - 1)                                # over the nose, push to the glint
    S["O1"] = ("office", L[2], cut(2, "but") - 1)                    # drawer opens: UFO files
    S["O2"] = ("office", cut(2, "but"), L[3] - 1)                    # secret folder, U-2 photo
    S["D1"] = ("desert", L[3], L[5] - 1)                             # drone to Groom Lake + Area 51 (lines 3-4)
    S["D3"] = ("desert", L[5], L[6] - 1)                             # hangar doors open on the U-2
    S["K3"] = ("sky", L[6], cut(6, "the") - 1)                       # airliner at 20,000 ft
    S["K4"] = ("sky", cut(6, "the"), L[7] - 1)                       # U-2 above 60,000 ft
    S["K5"] = ("sky", L[7], L[8] - 1)                                # sunset: airliner falls into shadow
    S["K6"] = ("sky", L[8], L[9] - 1)                                # U-2 wings still in the sun
    S["K7"] = ("sky", L[9], L[10] - 1)                               # pilots look up: fiery object
    S["O3"] = ("office", L[10], L[11] - 1)                           # letters pour in, Blue Book
    S["O4"] = ("office", L[11], L[12] - 1)                           # flight logs vs reports
    S["O5"] = ("office", L[12], cut(12, "so") - 1)                   # SECRET stamp
    S["O6"] = ("office", cut(12, "so"), L[13] - 1)                   # radio: ice crystals, temperature inversions
    S["DI"] = ("drivein", L[13], cut(14, "the") - 1)                 # drive-in: America kept watching
    S["D4"] = ("desert", cut(14, "the"), cut(14, "explained") - 1)   # U-2 takeoff: CIA's own history
    S["K8"] = ("sky", cut(14, "explained"), L[15] - 1)               # U-2 climbs into the sunset: more than half
    S["D5"] = ("desert", L[15], cut(15, "not") - 1)                  # base at dusk: on the record
    S["K9"] = ("sky", cut(15, "not"), L[16] - 1 + 0)                 # glint -> U-2 reveal: for a plane
    S["END"] = ("sky", L[16], f(voice_end()) + 12)                   # end card over the U-2 (tag line)
    return S


SHOTS = build()
LAST = max(v[2] for v in SHOTS.values())


def ranges(set_name):
    return [(k, a, b) for k, (s, a, b) in SHOTS.items() if s == set_name]


if __name__ == "__main__":
    for k, (s, a, b) in SHOTS.items():
        print("%-4s %-8s %5d-%5d  %5.2f s" % (k, s, a, b, (b - a + 1) / FPS))
    print("LAST", LAST, "voice end", round(voice_end(), 2))
