"""Narration for a universe-3d episode: one take per script line, silences squeezed, tempo applied,
word times from speech recognition aligned to the script words, scripted beats inserted. Settings: voice_config.py.
usage: voice_rec.py [--redo 3,7] [--take 2] [--skip-gen]
  --take N    which new take --redo asks for (each N is another seed)
  --skip-gen  use the voice/line_XX.wav files already there (48 kHz mono).
voice_config.ENGINE picks ElevenLabs or the local VoiceStudio app.
Writes voice/{line_XX.wav, voice.wav, words.json, lines.json}. The API key is read from ENV_FILE, never printed.
English narration only: the word aligner drops non-Latin letters."""
import os, sys, re, json, argparse, subprocess, tempfile, difflib, concurrent.futures as cf
import numpy as np, soundfile as sf, librosa

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
D = f'{HERE}/voice'; os.makedirs(D, exist_ok=True)
import voice_config as C
SCRIPT, VOICE, LINES, BEATS = C.SCRIPT, C.VOICE, C.LINES, C.BEATS
SR = 48000

ap = argparse.ArgumentParser(); ap.add_argument('--redo', default=''); ap.add_argument('--skip-gen', action='store_true'); ap.add_argument('--take', type=int, default=1)
A = ap.parse_args(); redo = {int(x) for x in A.redo.split(',') if x}
text = [l.strip() for l in open(SCRIPT) if l.strip()]
assert len(text) == len(LINES), f'{SCRIPT} has {len(text)} lines, voice_config.LINES has {len(LINES)}: one entry per line'


def gen(i):
    out = f'{D}/line_{i:02d}.wav'
    if A.skip_gen or (os.path.exists(out) and i not in redo):
        assert os.path.exists(out), f'--skip-gen but {out} is missing'
        return
    seed = C.SEED + (31 * i + A.take if i in redo else 0)
    if C.ENGINE == 'voicestudio':  # local app; delivery tags are ElevenLabs-only and are not sent
        v = C.VOICESTUDIO
        with tempfile.TemporaryDirectory() as td:
            code = subprocess.run(['curl', '-s', '-m', '1200', '-X', 'POST', 'localhost:3900/generate', '--form-string', f'text={text[i]}',
                                   '-F', 'language=en', '-F', f"profile_id={v['profile']}", '-F', f'seed={seed}', '-F', f"num_step={v['num_step']}",
                                   '-F', f"speed={v['speed']}", '-o', f'{td}/raw.wav', '-w', '%{http_code}'], capture_output=True, text=True).stdout
            assert code == '200', f'VoiceStudio /generate failed on line {i}: HTTP {code} (is the app running? curl localhost:3900/health)'
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{td}/raw.wav', '-ac', '1', '-ar', str(SR), out], check=True)
        return
    assert C.ENGINE == 'elevenlabs', f'unknown ENGINE {C.ENGINE!r}'
    from dotenv import load_dotenv; load_dotenv(C.ENV_FILE)
    from elevenlabs import ElevenLabs, VoiceSettings
    c = ElevenLabs(api_key=os.environ.get('ELEVENLABS_API_KEY'))
    audio = c.text_to_speech.convert(text=f'{LINES[i][0]} {text[i]}', voice_id=VOICE, model_id=C.MODEL, output_format='mp3_44100_128',
                                     language_code='en', voice_settings=VoiceSettings(**C.SETTINGS), seed=seed)
    with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as f:
        for ch in audio: f.write(ch)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f.name, '-ac', '1', '-ar', str(SR), out], check=True); os.remove(f.name)


with cf.ThreadPoolExecutor(1 if C.ENGINE == 'voicestudio' else 4) as ex: list(ex.map(gen, range(len(text))))


def tighten(y, cap=0.09):
    iv = librosa.effects.split(y, top_db=40, frame_length=1024, hop_length=128)
    out = []
    for k, (a, b) in enumerate(iv):
        if k == 0: a = max(0, a - int(0.015 * SR))
        if k == len(iv) - 1: b = min(len(y), b + int(0.07 * SR))
        if k: out.append(np.zeros(min(a - iv[k - 1][1], int(cap * SR))))
        out.append(y[a:b])
    return np.concatenate(out)


def tempo(y, t):
    with tempfile.TemporaryDirectory() as td:
        sf.write(f'{td}/a.wav', y, SR)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{td}/a.wav', '-af', f'atempo={t},loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', str(SR), f'{td}/b.wav'], check=True)
        return sf.read(f'{td}/b.wav')[0]


from faster_whisper import WhisperModel
asr = WhisperModel(C.ASR_MODEL, compute_type='int8')
norm = lambda s: re.sub(r"[^a-z0-9' ]", ' ', s.lower().replace('-', ' ')).split()


def word_times(y, line):
    """Times for every script word (hyphenated words split), from ASR; unmatched words are interpolated."""
    y16 = librosa.resample(y.astype(np.float32), orig_sr=SR, target_sr=16000)
    res, _ = asr.transcribe(y16, language='en', word_timestamps=True, initial_prompt=line)
    heard = []
    for s in res:
        for w in s.words:
            parts = norm(w.word) or []
            for k, p in enumerate(parts):
                d = (w.end - w.start) / len(parts); heard.append((p, w.start + k * d, w.start + (k + 1) * d))
    want = norm(line); T = [None] * len(want)
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, want, [h[0] for h in heard], autojunk=False).get_opcodes():
        if op == 'equal':
            for k in range(i2 - i1): T[i1 + k] = heard[j1 + k][1:]
        elif op == 'replace' and j2 > j1:  # numbers etc: spread the heard span over the script words
            a, b = heard[j1][1], heard[j2 - 1][2]; d = (b - a) / (i2 - i1)
            for k in range(i2 - i1): T[i1 + k] = (a + k * d, a + (k + 1) * d)
    dur = len(y) / SR
    for k in range(len(want)):
        if T[k] is None:
            a = T[k - 1][1] if k else 0.0
            nxt = next((T[j][0] for j in range(k + 1, len(want)) if T[j]), dur)
            T[k] = (a, min(nxt, a + .2))
    mism = [(' '.join(want[i1:i2]), ' '.join(h[0] for h in heard[j1:j2])) for op, i1, i2, j1, j2 in
            difflib.SequenceMatcher(None, want, [h[0] for h in heard], autojunk=False).get_opcodes() if op != 'equal']
    return want, T, mism


def quiet_point(y, t, win=.09):
    a, b = max(0, int((t - win) * SR)), min(len(y), int((t + win) * SR))
    n = int(.012 * SR)
    e = [np.sum(y[i:i + n] ** 2) for i in range(a, max(a + 1, b - n), n // 3)]
    return (a + int(np.argmin(e)) * (n // 3) + n // 2) / SR


segs, lines, words, t, allm = [], [], [], 0.0, []
for i, line in enumerate(text):
    y, sr = sf.read(f'{D}/line_{i:02d}.wav'); assert sr == SR
    tags, tp, after = LINES[i]
    y = tempo(tighten(y), tp)
    want, T, mism = word_times(y, line)
    allm += [(i, *m) for m in mism]
    ins = []
    for phrase, secs in BEATS.get(i, []):
        p = norm(phrase)
        k = next(k for k in range(len(want)) if want[k:k + len(p)] == p)
        cut = quiet_point(y, (T[k - 1][1] + T[k][0]) / 2 if k else T[k][0])
        ins.append((cut, secs))
    ins.sort()
    parts, prev = [], 0
    for cut, secs in ins:
        c = int(cut * SR); seg = y[prev:c].copy(); n = int(.008 * SR); seg[-n:] *= np.linspace(1, 0, n)
        parts += [seg, np.zeros(int(secs * SR))]; prev = c
    tail = y[prev:].copy()
    if ins: n = int(.008 * SR); tail[:n] *= np.linspace(0, 1, n)
    parts.append(tail); y = np.concatenate(parts)
    shift = lambda x: x + sum(s for c, s in ins if x >= c - .02)
    for w, (a, b) in zip(want, T):
        words.append({'w': w, 'line': i, 's': round(t + shift(a), 3), 'e': round(t + shift(a) + (b - a), 3)})
    d = len(y) / SR
    lines.append({'i': i, 'text': line, 'start': round(t, 3), 'end': round(t + d, 3), 'w_per_s': round(len(want) / d, 2)})
    segs += [y, np.zeros(int(after * SR))]; t += d + after

v = np.concatenate(segs)
sf.write(f'{D}/voice.wav', v, SR)
json.dump(lines, open(f'{D}/lines.json', 'w'), indent=1)
json.dump(words, open(f'{D}/words.json', 'w'), indent=1)
for l in lines: print(f"{l['i']:2d} {l['start']:6.2f}-{l['end']:6.2f}  {l['w_per_s']:4.2f} w/s  {l['text'][:70]}")
print(f'DUR {len(v) / SR:.2f} s, words {len(words)}')
print('ASR MISMATCHES', len(allm))
for m in allm: print(' ', m)
