#!/usr/bin/env python3
"""Score a finished vertical short against the measured reference band.

  score_short.py final.mp4                      score one video
  score_short.py --extract OUT.json A.mp4 B.mp4 extract metrics for many (study use)
Options: --stems DIR  reuse/keep demucs stems (DIR/<name>/{vocals,drums,bass,other}.wav)
         --bands FILE band file (default ../references/data/bands.json = the reference channel);
                      --bands katoon = our own top-8 bands (Katoon Original pipeline)
Masking: the burned-in caption band (60-78 % of height) is excluded from all picture metrics,
so videos with and without captions compare fairly.
"""
import argparse, json, os, re, subprocess, sys, tempfile
import numpy as np, cv2, librosa, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import art_metrics

W, H = 270, 480
CAP = (int(.60 * H), int(.78 * H))
OPEN_MAX = 33.0   # provisional: Howrah 28.5 (20 % swiped away), Sydney 39.9 (41 %); two shorts only


def sh(c):
    return subprocess.run(c, shell=True, capture_output=True, text=True)


def loud(p):
    e = sh(f'ffmpeg -nostats -i "{p}" -af ebur128=peak=true -f null -').stderr
    s = e[e.rfind('Summary'):]
    g = lambda r: float(re.search(r, s).group(1))
    return g(r'I:\s+(-?[\d.]+) LUFS'), g(r'LRA:\s+([\d.]+) LU'), g(r'Peak:\s+(-?[\d.]+) dBFS')


def gray_frames(f):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', f, '-vf', f'fps=15,scale={W}:{H}', '-f', 'rawvideo',
                          '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
    n = W * H * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)


def picture(f):
    C = list(gray_frames(f))
    F = [cv2.cvtColor(c, cv2.COLOR_BGR2GRAY) for c in C]
    N = len(F)
    dur = N / 15
    mask = np.ones((H, W), np.uint8) * 255
    mask[CAP[0]:CAP[1], :] = 0
    keep = np.r_[0:CAP[0], CAP[1]:H]
    tx, ty, sc, diff = [np.zeros(N) for _ in range(4)]
    for t in range(1, N):
        a, b = F[t - 1], F[t]
        diff[t] = cv2.absdiff(a[keep], b[keep]).mean()
        p = cv2.goodFeaturesToTrack(a, 250, 0.01, 6, mask=mask)
        if p is None or len(p) < 12:
            continue
        q, st, _ = cv2.calcOpticalFlowPyrLK(a, b, p, None, winSize=(21, 21), maxLevel=3)
        g = st.flatten() == 1
        if g.sum() < 12:
            continue
        M, inl = cv2.estimateAffinePartial2D(p[g], q[g], method=cv2.RANSAC, ransacReprojThreshold=1.5)
        if M is None or inl.sum() < .45 * g.sum():
            continue
        tx[t], ty[t], sc[t] = M[0, 2], M[1, 2], np.hypot(M[0, 0], M[1, 0]) - 1
    move = np.maximum(np.hypot(tx, ty), np.abs(sc) * W / 2)
    cuts = [t for t in range(2, N - 2) if diff[t] > max(18, 4 * np.median(diff[max(0, t - 5):t + 6]))]
    act = move > .25
    moves, t = 0, 0
    while t < N:
        if act[t]:
            e = t
            while e + 1 < N and (act[e + 1] or (e + 2 < N and act[e + 2])):
                e += 1
            moves += e - t >= 2
            t = e + 1
        else:
            t += 1
    # colour, 2 fps, masked
    R = []
    for c in C[::7]:
        h = cv2.cvtColor(c[keep], cv2.COLOR_BGR2HSV).reshape(-1, 3).astype(float)
        hue = h[:, 0] * 2
        m = h[:, 1] > 70
        R.append((h[:, 2].mean() / 255, h[:, 1].mean() / 255, (((hue < 70) | (hue > 330)) & m).mean(),
                  (((hue > 170) & (hue < 280)) & m).mean()))
    R = np.array(R)
    n = len(R)
    dec = np.array([R[int(n * p / 10):int(n * (p + 1) / 10)].mean(axis=0) for p in range(10)])
    wc = dec[:, 2] - dec[:, 3]
    a = cv2.calcHist([C[8]], [0, 1, 2], None, [8] * 3, [0, 256] * 3)
    b = cv2.calcHist([C[-8]], [0, 1, 2], None, [8] * 3, [0, 256] * 3)
    return dict(dur=round(dur, 1), cuts=len(cuts), hold_pct=round(float((move < .25).mean() * 100), 1),
                move_pct=round(float((move >= 2).mean() * 100), 1), moves_10s=round(moves / dur * 10, 1),
                frame_change=round(float(diff[1:].mean()), 2), open_change=round(float(diff[1:31].mean()), 2), brightness=round(float(R[:, 0].mean()), 3),
                saturation=round(float(R[:, 1].mean()), 3),
                edges=round(float(np.mean([cv2.Canny(g, 80, 180)[keep].mean() / 255 for g in F[::7]])), 3),
                dip_60=round(float(dec[5:7, 0].mean() - dec[:, 0].mean()), 3),
                cool_shift_60=round(float(wc[5:7].mean() - wc.mean()), 3),
                warm_return_80=round(float(wc[7:9].mean() - wc[5:7].mean()), 3),
                bookend=round(float(cv2.compareHist(cv2.normalize(a, None).flatten(), cv2.normalize(b, None).flatten(), cv2.HISTCMP_CORREL)), 3))


def stems(f, sdir):
    name = os.path.splitext(os.path.basename(f))[0]
    d = f'{sdir}/htdemucs/{name}'
    if not os.path.exists(f'{d}/vocals.wav'):
        wav = f'{sdir}/{name}.wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-ar', '44100', '-ac', '2', wav], check=True)
        r = subprocess.run([sys.executable, '-m', 'demucs', '-n', 'htdemucs', '-d', 'mps', '--segment', '7',
                            '-o', sdir, wav], capture_output=True, text=True)
        if r.returncode:
            sys.exit('demucs failed: ' + r.stderr[-400:])
        os.remove(wav)
    return d


def sound(f, sdir):
    d = stems(f, sdir)
    rd = lambda n: sf.read(f'{d}/{n}.wav')
    V, sr = rd('vocals')
    bed = sum(rd(n)[0] for n in ('drums', 'bass', 'other')).mean(axis=1)
    v = V.mean(axis=1)
    tmp = tempfile.mkdtemp()
    sf.write(f'{tmp}/v.wav', v, sr)
    sf.write(f'{tmp}/b.wav', bed, sr)
    rms = lambda x: 20 * np.log10(librosa.feature.rms(y=x, frame_length=2048, hop_length=441)[0] + 1e-7)
    Rv, Rb = rms(v), rms(bed)
    on = Rv > -38
    t = np.arange(len(Rv)) * .01
    last = t[len(on) - 1 - np.argmax(on[::-1])]
    k, gaps = 0, []
    while k < len(on):
        if not on[k]:
            e = k
            while e + 1 < len(on) and not on[e + 1]:
                e += 1
            if k > 5 and e < len(on) - 5:
                gaps.append((e - k + 1) * .01)
            k = e + 1
        else:
            k += 1
    y = librosa.resample(v, orig_sr=sr, target_sr=16000)[:16000 * 30]
    f0 = librosa.yin(y, fmin=65, fmax=450, sr=16000, frame_length=1024)
    r = librosa.feature.rms(y=y, frame_length=1024, hop_length=256)[0]
    n = min(len(f0), len(r))
    f0 = f0[:n][r[:n] > np.percentile(r, 55)]
    c = librosa.feature.spectral_centroid(y=y, sr=16000)[0]
    vb = librosa.resample(bed, orig_sr=sr, target_sr=22050)
    hits = librosa.onset.onset_detect(y=vb, sr=22050, hop_length=256, units='time', delta=.25, wait=6)
    return dict(first_word=round(float(t[np.argmax(on)]), 2), tail=round(float(t[-1] - last), 2),
                voiced_pct=round(float(on.mean() * 100), 1), gaps_gt150=sum(g > .15 for g in gaps),
                voice_lufs=loud(f'{tmp}/v.wav')[0], bed_lufs=loud(f'{tmp}/b.wav')[0],
                voice_over_bed=round(float(np.median((Rv - Rb)[on])), 1), voice_f0=round(float(np.median(f0)), 1),
                voice_st_range=round(float(12 * np.log2(np.percentile(f0, 90) / np.percentile(f0, 10))), 1),
                voice_centroid=round(float(np.median(c))), hits_10s=round(len(hits) / t[-1] * 10, 1),
                hook_hits=int((hits < 3).sum()))


def metrics(f, sdir):
    m = picture(f)
    i, l, p = loud(f)
    m.update(lufs=i, lra=l, true_peak=p)
    m.update(sound(f, sdir))
    a = art_metrics.video(f)
    m.update({k: a[k] for k in ('detail', 'palette', 'flat_share', 'value_range')})
    return m


# metric: (label, direction) direction: band | min | max
CHECKS = {'cuts': ('hard cuts', 'max'), 'frame_change': ('picture change per frame', 'min'),
          'move_pct': ('% frames in real camera move', 'min'), 'moves_10s': ('camera moves per 10 s', 'min'),
          'brightness': ('mean brightness', 'band'), 'saturation': ('saturation', 'band'), 'edges': ('line density', 'min'),
          'dur': ('duration s', 'band'), 'first_word': ('first word s', 'max'), 'tail': ('tail after last word s', 'max'),
          'voiced_pct': ('% of time voiced', 'min'), 'gaps_gt150': ('voice gaps > 150 ms', 'max'),
          'lufs': ('LUFS', 'band'), 'lra': ('LRA', 'band'), 'voice_over_bed': ('voice over bed dB', 'band'),
          'voice_f0': ('voice pitch Hz', 'band'), 'voice_centroid': ('voice brightness Hz', 'min'),
          'hits_10s': ('bed transients per 10 s', 'min'), 'hook_hits': ('bed transients in first 3 s', 'min'),
          'dip_60': ('brightness dip at 50-70 %', 'max'),
          'detail': ('ART surface detail', 'min'), 'palette': ('ART colour richness', 'min'), 'flat_share': ('ART flat areas', 'max'), 'value_range': ('ART value range', 'min')}


def bands(rows):
    out = {}
    for k in CHECKS:
        v = np.array([r[k] for r in rows], float)
        out[k] = dict(low=round(float(np.percentile(v, 10)), 3), med=round(float(np.median(v)), 3), high=round(float(np.percentile(v, 90)), 3))
    return out


def judge(m, B):
    res = []
    for k, (lab, kind) in CHECKS.items():
        b = B[k]
        ok = (kind == 'min' and m[k] >= b['low']) or (kind == 'max' and m[k] <= b['high']) or (kind == 'band' and b['low'] <= m[k] <= b['high'])
        res.append((k, lab, m[k], b, ok))
    return res


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('videos', nargs='+')
    ap.add_argument('--extract')
    ap.add_argument('--stems', default=None)
    ap.add_argument('--bands', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'references', 'data', 'bands.json'))
    a = ap.parse_args()
    sdir = a.stems or tempfile.mkdtemp()
    os.makedirs(sdir, exist_ok=True)
    if a.extract:
        rows = []
        for v in a.videos:
            m = metrics(v, sdir)
            m['id'] = os.path.splitext(os.path.basename(v))[0]
            rows.append(m)
            print(m['id'], m['frame_change'], m['cuts'], flush=True)
            json.dump(rows, open(a.extract, 'w'), indent=0)
        sys.exit()
    if a.bands == 'katoon':   # Katoon Original: bands from our own 8 most-viewed shorts (see _katoon_original/ORIGINAL.md)
        a.bands = os.path.expanduser('~/.claude/skills/_katoon_original/data/katoon_bands.json')
    B = json.load(open(a.bands))
    B.pop('_meta', None)
    for v in a.videos:
        m = metrics(v, sdir)
        R = judge(m, B)
        print(f'\n{os.path.basename(v)}  score {sum(r[4] for r in R)}/{len(R)}')
        for k, lab, val, b, ok in R:
            print(f"  {'ok  ' if ok else 'MISS'} {lab:32} {val:>8}   ref {b['low']} / {b['med']} / {b['high']}")
        # First 2 s (user rule 2026-11-13): not part of the /24 score. Howrah 20 % swiped away, Sydney 41 %.
        oc = m.get('open_change')
        if oc is not None:
            print(f"  {'ok  ' if oc <= OPEN_MAX else 'OPEN'} {'picture change per frame 0-2 s':32} {oc:>8}   "
                  f"max {OPEN_MAX} (measured: Howrah 28.5 / Sydney 39.9), info only; it cannot see a missing face, see SKILL.md First 2 seconds")
