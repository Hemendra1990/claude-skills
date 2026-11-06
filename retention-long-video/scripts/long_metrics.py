#!/usr/bin/env python3
"""Measure a long animated video over its running time.
  long_metrics.py --json OUT.json a.mp4 b.mp4 ...     extract (slow: about 1 min per 10 min of video)
  long_metrics.py --score final.mp4 --audience family score against references/data/long_bands.json (kids, family, general)
Stems from demucs are used when present in --stems DIR, otherwise an energy estimate.
Every curve is split into 30 s bins, so a dead stretch cannot hide inside a good average.
The cut detector misses dissolves: for exact shot lengths on our own films use plan_check.py."""
import argparse, json, os, re, subprocess, sys
import numpy as np, cv2

W, H, FPS = 426, 240, 10
BIN = 30


def loud(p):
    e = subprocess.run(f'ffmpeg -nostats -i "{p}" -af ebur128=peak=true -f null -', shell=True, capture_output=True, text=True).stderr
    s = e[e.rfind('Summary'):]
    g = lambda r: float(re.search(r, s).group(1))
    return g(r'I:\s+(-?[\d.]+) LUFS'), g(r'LRA:\s+([\d.]+) LU')


def frames(f):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', f, '-vf', f'fps={FPS},scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
    n = W * H * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)


def picture(f):
    diff, sat, val, det, pal, zoom, pan = [], [], [], [], [], [], []
    prev, pc = None, None
    feat = None
    for k, c in enumerate(frames(f)):
        g = cv2.cvtColor(c, cv2.COLOR_BGR2GRAY)
        diff.append(0.0 if prev is None else float(cv2.absdiff(g, prev).mean()))
        if k % 5 == 0:
            h = cv2.cvtColor(c, cv2.COLOR_BGR2HSV)
            sat.append(float(h[..., 1].mean()) / 255); val.append(float(h[..., 2].mean()) / 255)
            det.append(float(np.abs(cv2.Laplacian(g.astype(np.float32), cv2.CV_32F, ksize=3)).mean()))
            b = (h[..., 0].astype(int) // 12) * 25 + (h[..., 1].astype(int) // 64) * 5 + h[..., 2].astype(int) // 64
            q = np.bincount(b.ravel(), minlength=256).astype(float); q = q[q > 0] / q.sum(); pal.append(float(-(q * np.log2(q)).sum()))
        z = p_ = 0.0
        if prev is not None and k % 2 == 0:
            pts = cv2.goodFeaturesToTrack(prev, 120, 0.01, 6)
            if pts is not None and len(pts) >= 12:
                q, st, _ = cv2.calcOpticalFlowPyrLK(prev, g, pts, None, winSize=(15, 15), maxLevel=2)
                ok = st.flatten() == 1
                if ok.sum() >= 12:
                    M, inl = cv2.estimateAffinePartial2D(pts[ok], q[ok], method=cv2.RANSAC, ransacReprojThreshold=1.5)
                    if M is not None and inl.sum() > .45 * ok.sum(): z, p_ = abs(np.hypot(M[0, 0], M[1, 0]) - 1) * W / 2, float(np.hypot(M[0, 2], M[1, 2]))
        zoom.append(z); pan.append(p_)
        prev = g
    D = np.array(diff); N = len(D)
    cuts = [t for t in range(2, N - 2) if D[t] > max(16, 4 * np.median(D[max(0, t - 6):t + 7]))]
    cuts = [c for i, c in enumerate(cuts) if i == 0 or c - cuts[i - 1] > 2]
    Z, P = np.array(zoom), np.array(pan)
    return dict(N=N, D=D, cuts=np.array(cuts, int), sat=sat, val=val, det=det, pal=pal, Z=Z, P=P)


def voice_curve(f, stems):
    import librosa, soundfile as sf
    name = os.path.splitext(os.path.basename(f))[0]
    vp = f'{stems}/htdemucs/{name}/vocals.wav' if stems else ''
    if stems and not os.path.exists(vp):
        sys.exit(f'--stems given but {vp} is missing. Stems must be in <dir>/htdemucs/<video name>/. Stopping rather than scoring the mix as voice.')
    if vp and os.path.exists(vp):
        V, sr = sf.read(vp); v = V.mean(axis=1)
        o = [sf.read(f'{stems}/htdemucs/{name}/{n}.wav')[0].mean(axis=1) for n in ('drums', 'bass', 'other')]; bed = sum(o)
    else:
        wav = f'/tmp/_lm_{os.getpid()}.wav'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-ac', '1', '-ar', '22050', wav], check=True); v, sr = sf.read(wav); os.remove(wav); bed = None
    v16 = librosa.resample(v, orig_sr=sr, target_sr=8000)
    hop = 160
    rms = 20 * np.log10(librosa.feature.rms(y=v16, frame_length=640, hop_length=hop)[0] + 1e-7)  # 20 ms frames
    tight = rms > np.percentile(rms, 95) - 26  # pitch and phrase work: must stay unbridged, or phrases merge
    on = np.convolve(rms > np.percentile(rms, 95) - 32, np.ones(15), 'same') > 0  # coverage: pauses under 300 ms are still speech
    f0 = librosa.yin(v16, fmin=70, fmax=600, sr=8000, frame_length=640, hop_length=hop); n = min(len(f0), len(on))
    f0 = np.where(tight[:n], f0[:n], np.nan)
    hits = None
    if bed is not None:
        b = librosa.resample(bed, orig_sr=sr, target_sr=11025)
        hits = librosa.onset.onset_detect(y=b, sr=11025, hop_length=256, units='time', delta=.25, wait=6)
    return dict(on=on[:n], rms=rms[:n], f0=f0, hits=hits)


def metrics(f, stems=None):
    P = picture(f); dur = P['N'] / FPS; bins = int(dur // BIN) or 1
    I, L = loud(f); Vc = voice_curve(f, stems); hz = 50.0
    B = lambda a: [a[int(i * len(a) / bins):int((i + 1) * len(a) / bins)] for i in range(bins)]
    cut_bin = np.bincount((P['cuts'] / FPS // BIN).astype(int).clip(0, bins - 1), minlength=bins).astype(float) if len(P['cuts']) else np.zeros(bins)
    gap = np.diff(np.r_[0, P['cuts'], P['N']]) / FPS
    move = np.maximum(P['Z'], P['P']); frozen = P['D'] < .25
    sv = [float(np.nanstd(12 * np.log2(x[~np.isnan(x)] / np.nanmedian(x)))) if (~np.isnan(x)).sum() > 30 else 0 for x in B(Vc['f0'])]
    voiced_b = [float(x.mean()) for x in B(Vc['on'])]
    # longest stretch with no cut and little movement: the swipe-away risk
    act = (P['D'] > 1.2); run, longest = 0, 0
    for a in act:
        run = 0 if a else run + 1; longest = max(longest, run)
    # voice character changes: big median-pitch jumps between phrases
    x = Vc['f0']; phrases, cur, sw = [], [], 0
    for q in x:
        if np.isnan(q):
            if len(cur) > 12: phrases.append(np.median(cur))
            cur = []
        else: cur.append(q)
    p = np.array(phrases)
    sw = int((np.abs(12 * np.log2(p[1:] / p[:-1])) > 5).sum()) if len(p) > 2 else 0
    r = dict(id=os.path.splitext(os.path.basename(f))[0], first30=int((P['cuts'] / FPS < 30).sum()), dur=round(dur, 1), lufs=I, lra=L, cuts_min=round(len(P['cuts']) / dur * 60, 1), asl=round(float(np.median(gap)), 2), asl_p90=round(float(np.percentile(gap, 90)), 1), longest_shot=round(float(gap.max()), 1),
             cut_cv=round(float(cut_bin.std() / (cut_bin.mean() + 1e-6)), 2), weakest_bin_cuts=round(float(np.percentile(cut_bin, 10)) * 2, 1), frozen_pct=round(float(frozen.mean() * 100), 1), change=round(float(P['D'].mean()), 2), move_pct=round(float((move > .5).mean() * 100), 1), longest_still=round(longest / FPS, 1),
             sat=round(float(np.mean(P['sat'])), 3), val=round(float(np.mean(P['val'])), 3), detail=round(float(np.mean(P['det'])), 2), palette=round(float(np.mean(P['pal'])), 2), voiced_pct=round(float(Vc['on'].mean() * 100), 1), weakest_bin_voiced=round(float(np.min(voiced_b) * 100), 1),
             f0_med=round(float(np.nanmedian(Vc['f0'])), 1), pitch_var_st=round(float(np.median(sv)), 2), voice_switch_min=round(sw / dur * 60, 1), rms_p10_p90=round(float(np.percentile(Vc['rms'][Vc['on']], 90) - np.percentile(Vc['rms'][Vc['on']], 10)), 1),
             sfx_min=round(len(Vc['hits']) / dur * 60, 1) if Vc['hits'] is not None else None,
             curve_cuts=[round(float(c) * 2, 1) for c in cut_bin], curve_change=[round(float(x.mean()), 1) for x in B(P['D'])], curve_voiced=[round(v * 100) for v in voiced_b], curve_pitch=[round(s, 1) for s in sv], curve_sat=[round(float(np.mean(x)), 2) for x in B(np.array(P['sat']))], cuts_t=[round(c / FPS, 1) for c in P['cuts']])
    return r


if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('files', nargs='+'); a.add_argument('--json'); a.add_argument('--score', action='store_true'); a.add_argument('--stems'); a.add_argument('--audience', default='general', choices=['kids', 'family', 'general']); o = a.parse_args()
    if o.score:
        B = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'references', 'data', 'long_bands.json')))[o.audience]
        for f in o.files:
            m = metrics(f, o.stems); hit = 0
            for k, b in B.items():
                if m.get(k) is None:
                    print(f"--   {b['label']:36} not measured (needs --stems)"); continue
                ok = (b['kind'] == 'min' and m[k] >= b['low']) or (b['kind'] == 'max' and m[k] <= b['high']) or (b['kind'] == 'band' and b['low'] <= m[k] <= b['high'])
                hit += ok; print(f"{'ok  ' if ok else 'MISS'} {b['label']:36} {m[k]:>8}   ref {b['low']} / {b['med']} / {b['high']}")
            print(f'{os.path.basename(f)} score {hit}/{len(B)}')
        sys.exit()
    rows = []
    for f in o.files:
        rows.append(metrics(f, o.stems)); r = rows[-1]; print(r['id'], r['dur'], r['cuts_min'], r['voiced_pct'], r['pitch_var_st'], flush=True)
        if o.json: json.dump(rows, open(o.json, 'w'))
