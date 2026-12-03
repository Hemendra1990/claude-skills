#!/usr/bin/env python3
"""zelva_measure.py - measure a finished (or draft) vertical short against the bands of the five reference shorts.

    PY=~/.cache/retention-short-venv/bin/python
    $PY zelva_measure.py film.mp4 [--words words.json] [--json] [--caption-hue 20 34]

Reads every native frame at 360x640. Checks: motion (camera moving share, longest still, dead seconds), transitions
(hard cuts per 10 s), look (brightness, saturation, ink, flat fills, two-family palette), captions (band, size, cover),
sound (loudness, range, peak) and, with --words (list of {"w","s","e"} or ASR segments with "words"), speech timing.

Bands are the reference min-max widened by 15 %. Five videos is a small sample: a MISS is a prompt to look at frames,
not a verdict. The house gates (motion_check.py, visual gate, user review) still decide.
"""
import sys, os, re, json, subprocess
import numpy as np, cv2

W, H = 360, 640
# name: (lo, hi, unit, why). Reference values in the comment are medal, burned, killer, orphans, soldier.
BANDS = {
    "camera_moving_pct": (56, 100, "% of frames", "66-76: the camera is the editor; it almost never rests"),
    "longest_still_s": (0, 0.6, "s", "0.04-0.50: no frozen picture, even on a held close-up something moves"),
    "dead_seconds_pct": (0, 3, "% of seconds", "0-2: seconds whose mean frame change is under 1.5"),
    "mean_change": (9.3, 16.7, "0-255", "10.9-14.5 mean abs frame difference at 180x320"),
    "hard_cuts_per_10s": (0.6, 1.6, "per 10 s", "0.8-1.3 strong scene events; most new compositions arrive by camera move"),
    "luminance": (0.31, 0.55, "0-1", "0.37-0.48: dark-mid picture, never washed out"),
    "saturation": (0.28, 0.53, "0-1", "0.34-0.46"),
    "dark_px_pct": (7, 24, "%", "8-21 near-black: ink, night, silhouettes"),
    "ink_px_pct": (0.75, 3.6, "%", "0.9-3.1 thin dark line pixels (black-hat)"),
    "flat_px_pct": (40, 62, "%", "47-54 pixels inside a flat fill (local sd < 2)"),
    "two_family_pct": (88, 100, "% of coloured px", "94-97 of saturated pixels are warm (red, orange, rose, yellow) or cool (cyan, azure, blue)"),
    "green_pct": (0, 6, "% of coloured px", "0.3-3.9 lime+green+spring; green is rare and muted"),
    "caption_cover_pct": (74, 100, "% of frames", "87-93 frames carry a caption"),
    "caption_y_pct": (76, 83, "% of height", "78.4-80.5 caption centre"),
    "caption_h_pct": (2.8, 4.7, "% of height", "3.3-4.1 cap height"),
    "mix_lufs": (-18.5, -13.0, "LUFS", "-17.3 to -15.4 in the references; the house master is -14"),
    "mix_lra": (2.5, 6.0, "LU", "3.5-4.5: voice-led, tightly levelled"),
    "first_word_s": (0, 0.35, "s", "0.0 in 5 of 5"),
    "words_per_s": (2.45, 2.95, "words/s", "2.59-2.83 over the whole runtime"),
    "tail_s": (0, 2.4, "s", "0.08-2.05 after the last word"),
    "gaps_over_0.6s": (0, 5, "count", "0-4 pauses longer than 0.6 s"),
}


def probe(f):
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate,nb_frames:format=duration", "-of", "json", f], capture_output=True, text=True).stdout)
    a, b = j["streams"][0]["r_frame_rate"].split("/"); return float(a) / float(b), float(j["format"]["duration"])


def frames(f):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", f, "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    n = W * H * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)


def measure(f, words=None, cap_hue=(20, 34)):
    fps, dur = probe(f); r = {"file": os.path.basename(f), "fps": round(fps, 3), "duration_s": round(dur, 2)}
    prev = None; diff = []; mv = []; ok = []
    lum = []; sat = []; dark = []; ink = []; flat = []; hues = np.zeros(12); cap = []
    mask = np.ones((320, 180), np.uint8) * 255; mask[int(.72 * 320):int(.88 * 320)] = 0
    for i, im in enumerate(frames(f)):
        g = cv2.cvtColor(cv2.resize(im, (180, 320)), cv2.COLOR_BGR2GRAY)
        if prev is not None:
            diff.append(cv2.absdiff(prev, g).mean()); m = 0.0; good = False
            p = cv2.goodFeaturesToTrack(prev, 200, 0.01, 6, mask=mask)
            if p is not None and len(p) >= 12:
                q, st, _ = cv2.calcOpticalFlowPyrLK(prev, g, p, None, winSize=(21, 21), maxLevel=3); gd = st.flatten() == 1
                if gd.sum() >= 12:
                    M, inl = cv2.estimateAffinePartial2D(p[gd], q[gd], method=cv2.RANSAC, ransacReprojThreshold=1.5)
                    if M is not None and inl.sum() >= 0.4 * gd.sum():
                        m = max(float(np.hypot(M[0, 2], M[1, 2])), abs(float(np.hypot(M[0, 0], M[1, 0])) - 1) * 90); good = True
            mv.append(m); ok.append(good)
        prev = g
        hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); Hh, S, V = hsv[..., 0].astype(int), hsv[..., 1].astype(int), hsv[..., 2].astype(int)
        cm = ((Hh >= cap_hue[0]) & (Hh <= cap_hue[1]) & (S > 120) & (V > 190)).astype(np.uint8); cm[:int(.45 * H)] = 0
        cm = cv2.morphologyEx(cm, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)); ys, xs = np.nonzero(cm)
        if len(xs) > 60:
            row = cm.sum(axis=1); yc = int(np.argmax(np.convolve(row, np.ones(24), "same"))); sel = (ys > yc - 22) & (ys < yc + 22)
            cap.append((ys[sel].min(), ys[sel].max()) if sel.sum() > 50 else None)
        else:
            cap.append(None)
        if i % 12:
            continue
        a = np.vstack([im[:int(.70 * H)], im[int(.86 * H):]]); ga = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY); h2 = cv2.cvtColor(a, cv2.COLOR_BGR2HSV)
        lum.append(ga.mean() / 255); sat.append(h2[..., 1].mean() / 255); dark.append((ga < 40).mean())
        bh = cv2.morphologyEx(ga, cv2.MORPH_BLACKHAT, np.ones((5, 5), np.uint8)); ink.append(((bh > 45) & (ga < 90)).mean())
        gf = ga.astype(np.float32); k = cv2.blur(gf, (5, 5)); sd = np.sqrt(np.maximum(cv2.blur(gf ** 2, (5, 5)) - k ** 2, 0)); flat.append((sd < 2.0).mean())
        sm = h2[::4, ::4].reshape(-1, 3); c = sm[(sm[:, 1] > 60) & (sm[:, 2] > 50)]
        hues += np.bincount((c[:, 0].astype(int) * 2 // 30) % 12, minlength=12)
    diff = np.array(diff); mv = np.array(mv); ok = np.array(ok); N = len(diff) + 1
    r["frames"] = N
    r["camera_moving_pct"] = round(100 * float(((mv > 0.35) & ok).mean()), 1)
    run = best = 0
    for x in diff:
        run = run + 1 if x < 0.8 else 0; best = max(best, run)
    r["longest_still_s"] = round(best / fps, 2)
    sec = [diff[int(i * fps):int((i + 1) * fps)].mean() for i in range(int(N / fps))]
    r["dead_seconds_pct"] = round(100 * float(np.mean(np.array(sec) < 1.5)), 1); r["mean_change"] = round(float(diff.mean()), 1)
    e = subprocess.run(["ffmpeg", "-nostats", "-i", f, "-vf", f"scale={W}:{H},select='gt(scene,0.3)',showinfo", "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
    ts = [float(x) for x in re.findall(r"pts_time:([\d.]+)", e)]; cuts = []
    for t in ts:
        if not cuts or t - cuts[-1] > 0.5:
            cuts.append(t)
    r["hard_cuts"] = len(cuts); r["hard_cuts_per_10s"] = round(len(cuts) / dur * 10, 2); r["cut_times"] = [round(t, 2) for t in cuts]
    r["luminance"] = round(float(np.mean(lum)), 3); r["saturation"] = round(float(np.mean(sat)), 3)
    r["dark_px_pct"] = round(100 * float(np.mean(dark)), 1); r["ink_px_pct"] = round(100 * float(np.mean(ink)), 2); r["flat_px_pct"] = round(100 * float(np.mean(flat)), 1)
    hp = 100 * hues / max(1, hues.sum())    # 0 red 1 orange 2 yellow 3 lime 4 green 5 spring 6 cyan 7 azure 8 blue 9 violet 10 magenta 11 rose
    r["warm_pct"] = round(float(hp[0] + hp[1] + hp[2] + hp[11]), 1); r["cool_pct"] = round(float(hp[6] + hp[7] + hp[8]), 1)
    r["two_family_pct"] = round(r["warm_pct"] + r["cool_pct"], 1); r["green_pct"] = round(float(hp[3] + hp[4] + hp[5]), 1)
    on = [c for c in cap if c]; r["caption_cover_pct"] = round(100 * len(on) / max(1, len(cap)), 1)
    if on:
        r["caption_y_pct"] = round(100 * float(np.median([(a + b) / 2 for a, b in on])) / H, 1)
        r["caption_h_pct"] = round(100 * float(np.median([b - a for a, b in on])) / H, 2)
    e = subprocess.run(["ffmpeg", "-nostats", "-i", f, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    s = e[e.rfind("Summary"):]
    for key, pat in (("mix_lufs", r"I:\s+(-?[\d.]+) LUFS"), ("mix_lra", r"LRA:\s+([\d.]+) LU"), ("true_peak_db", r"Peak:\s+(-?[\d.]+) dBFS")):
        m = re.search(pat, s); r[key] = float(m.group(1)) if m else None
    if words:
        w = json.load(open(words))
        if w and isinstance(w[0], dict) and "words" in w[0]:
            w = [x for s_ in w for x in s_["words"]]
        st = lambda x: x.get("s", x.get("start")); en = lambda x: x.get("e", x.get("end"))
        r["words"] = len(w); r["first_word_s"] = round(st(w[0]), 2); r["tail_s"] = round(dur - en(w[-1]), 2)
        r["words_per_s"] = round(len(w) / dur, 2)
        r["gaps_over_0.6s"] = int(sum(st(w[k + 1]) - en(w[k]) > 0.6 for k in range(len(w) - 1)))
    return r


def judge(r):
    rows = []
    for k, (lo, hi, unit, why) in BANDS.items():
        if r.get(k) is None:
            continue
        rows.append((k, r[k], lo, hi, unit, lo <= r[k] <= hi, why))
    return rows


def main():
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"):
        print(__doc__); return 0
    words = a[a.index("--words") + 1] if "--words" in a else None
    ch = (int(a[a.index("--caption-hue") + 1]), int(a[a.index("--caption-hue") + 2])) if "--caption-hue" in a else (20, 34)
    r = measure(a[0], words, ch); rows = judge(r)
    r["checks"] = [{"metric": k, "value": v, "lo": lo, "hi": hi, "ok": ok} for k, v, lo, hi, _, ok, _ in rows]
    r["score"] = [sum(x[5] for x in rows), len(rows)]
    if "--json" in a:
        print(json.dumps(r, indent=1)); return 0
    print(f"{r['file']}  {r['duration_s']} s  {r['fps']} fps  {r['frames']} frames  hard cuts {r['hard_cuts']}")
    for k, v, lo, hi, unit, ok, why in rows:
        print(f"  {'ok  ' if ok else 'MISS'} {k:20s} {v:>8}  band {lo}-{hi} {unit}" + ("" if ok else f"\n       ref: {why}"))
    print(f"SCORE {r['score'][0]}/{r['score'][1]} in band")
    return 0


if __name__ == "__main__":
    sys.exit(main())
