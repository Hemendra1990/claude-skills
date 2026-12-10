# mix.py - the sound of "आख़िरी ट्रेन": voice (ElevenLabs, voice_el) + rain bed + horror drone + cue SFX placed on script line ids.
#   python3 mix.py [--end SECONDS] [--out mix.wav]
# Sources (own library first): rain/thunder (ramu_pond), dog bark + whistle (kevit_football_e01), footsteps (kevit_screen_demons),
# horror drone (anime-train-test, synthesized), train horn + train running (Pixabay: Aman Kumar "tanweraman", Sandro Lima
# "phoenix_connection_brazil" - credit both in the description).
import json, os, subprocess, sys
import numpy as np
SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__)); FILM = os.path.dirname(HERE)
LIB = "/Volumes/Learning/KevitChannel2DAnimation/cartoon/projects"
SRC = {
    "rain": f"{LIB}/ramu_pond/audio/sfx/rain.wav",
    "thunder": f"{LIB}/ramu_pond/audio/sfx/thunder.wav",
    "bark": f"{LIB}/kevit_football_e01/audio/sfx/dog_bark.wav",
    "whistle": f"{LIB}/kevit_football_e01/audio/sfx/whistle_echo.wav",
    "steps": f"{LIB}/kevit_screen_demons/audio/sfx/footsteps_outdoor.wav",
    "drone": os.path.expanduser("~/anime-train-test/audio/horror_bed.wav"),
    "horn": os.path.expanduser("~/trainx-short/audio/pixabay/tanweraman-train-horn-337875.mp3"),
    "run": os.path.expanduser("~/trainx-short/audio/pixabay/phoenix_connection_brazil-train-1-99265.mp3"),
}


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def db(x): return 10 ** (x / 20)


def loop(x, n, xf=0.5):
    """tile x to n samples, each repeat crossfaded over xf seconds"""
    k = min(int(xf * SR), len(x) // 3); step = len(x) - k
    up = np.linspace(0, 1, k, dtype=np.float32)[:, None]; out = np.zeros((n + len(x), 2), np.float32); pos = 0
    while pos < n:
        seg = x.copy()
        if pos > 0: seg[:k] *= up
        seg[-k:] *= up[::-1]
        out[pos:pos + len(seg)] += seg; pos += step
    return out[:n]


def fade(x, a=0.05, b=0.3):
    x = x.copy(); na, nb = int(a * SR), int(b * SR)
    if na: x[:na] *= np.linspace(0, 1, na)[:, None]
    if nb: x[-nb:] *= np.linspace(1, 0, nb)[:, None]
    return x


def main():
    a = sys.argv[1:]
    vd = os.path.join(FILM, os.environ.get("AAKHRI_VOICE", "voice_el"))
    tl = json.load(open(os.path.join(vd, "timeline.json"))); fps = tl["fps"]; IT = {it["id"]: it for it in tl["items"]}
    voice = load(os.path.join(vd, "voice.wav"))
    total = len(voice) + int(1.2 * SR)
    end = float(a[a.index("--end") + 1]) if "--end" in a else None
    out_path = a[a.index("--out") + 1] if "--out" in a else os.path.join(HERE, "mix.wav")
    S = {k: load(v) for k, v in SRC.items()}
    T = lambda i, off=0.0: int((IT[i]["f0"] / fps + off) * SR)          # sample index of a line's start (+ offset seconds)
    E = lambda i, off=0.0: int((IT[i]["f1"] / fps + off) * SR)
    bed = np.zeros((total, 2), np.float32); fx = np.zeros((total, 2), np.float32)

    def put(buf, x, at, gain_db=0.0, a_=0.03, b_=0.3, dur=None):
        if dur: x = x[:int(dur * SR)]
        x = fade(x, a_, b_) * db(gain_db); at = max(0, at); m = min(len(x), total - at)
        if m > 0: buf[at:at + m] += x[:m]

    # beds: rain all night (ducked for the day shot), drone under everything, swelling into the reveal
    rain = loop(S["rain"], total) * db(-20)
    d0, d1 = T("s1_3"), T("s1_4")
    env = np.ones(total, np.float32); env[d0:d1] = 0.12
    rain *= env[:, None]
    drone = loop(S["drone"], total, xf=2.0) * db(-27)
    denv = np.ones(total, np.float32)
    if "s6_3" in IT and "s6_7" in IT:                                       # the reflection reveal: drone up 6 dB
        r0, r1 = T("s6_3"), T("s6_7"); denv[r0:r1] = db(6)
    denv[d0:d1] = 0.2
    drone *= denv[:, None]
    bed += rain + drone

    # cues
    def train_arrive(i, off=0.0, horn=True, g=-6):
        put(fx, S["run"], T(i, off), g, 1.2, 1.5)
        if horn: put(fx, S["horn"], T(i, off - 0.4), g - 1, 0.02, 0.8, dur=3.2)
    def train_leave(i, g=-7):
        put(fx, S["run"], T(i), g, 0.3, 3.0)
    train_arrive("s1_5")
    put(fx, S["whistle"], T("s1_9"), -12)
    train_leave("train_leaves")
    put(fx, S["thunder"], T("s1_4", 0.3), -10, 0.05, 1.5)
    put(fx, S["steps"], T("s1_12"), -16, 0.05, 0.5, dur=3.5)
    for k, off in enumerate((0.1, 0.9, 1.6)):
        put(fx, S["bark"], T("s1_15", off), -9 - 2 * k)
    put(fx, S["bark"], T("s1_16", 0.2), -14)
    if "s3_13" in IT: put(fx, S["horn"], T("s3_13", 0.8), -20, 0.4, 1.0, dur=2.5)
    if "s5_3" in IT: put(fx, S["thunder"], T("s5_3"), -11, 0.05, 1.5)
    if "s5_13" in IT: put(fx, S["steps"], T("s5_13"), -15, 0.05, 0.5, dur=3.8)
    if "s6_6" in IT: put(fx, S["thunder"], T("s6_6", 0.2), -8, 0.05, 2.0)
    if "s6_11" in IT:                                                      # flashback: horn in the phone, the run, the light
        put(fx, S["horn"], T("s6_11", 0.5), -14, 0.02, 0.6, dur=2.5)
        put(fx, S["run"], T("s6_12"), -8, 0.5, 0.5)
        put(fx, S["horn"], T("s6_13", 0.6), -3, 0.02, 0.2, dur=3.0)
        fx[E("flash_light", -0.05):T("s6_14")] *= 0.0                       # hard cut to silence after the light
        bed[E("flash_light", -0.05):T("s6_14", 0.6)] *= 0.15
    if "s7_1" in IT:
        train_arrive("s7_1", g=-6); put(fx, S["whistle"], T("doors_close"), -12)
        train_leave("s7_11"); put(fx, S["horn"], T("end_clock", 1.0), -8, 0.02, 1.5, dur=4.0)

    # duck beds + fx under the voice (sidechain-ish envelope from the voice level)
    vl = np.abs(voice).max(axis=1); w = int(0.08 * SR)
    vl = np.convolve(vl, np.ones(w) / w, mode="same")
    duck = 1.0 - 0.45 * np.clip(vl / (vl.max() * 0.25 + 1e-9), 0, 1)
    duck = np.concatenate([duck, np.ones(total - len(duck))])[:total]
    mix = (bed + fx * 0.85) * duck[:, None]
    mix[:len(voice)] += voice
    if end: mix = mix[:int(end * SR)]
    tmp = out_path + ".raw.wav"
    import wave
    pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
    with wave.open(tmp, "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes(pcm.tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), out_path], check=True)
    os.remove(tmp); print("MIX", out_path, round(len(mix) / SR, 1), "s")


if __name__ == "__main__":
    main()
