#!/usr/bin/env python3
"""Check a ToonStudio production_plan.json for retention risks before anything is rendered.
usage: plan_check.py production_plan.json [general|family|kids]     exit 1 on a HARD failure
The opening rules are HARD: viewers who leave in the first minute never see the rest."""
import json, sys, statistics as st

d = json.load(open(sys.argv[1]))
AUD = sys.argv[2] if len(sys.argv) > 2 else 'general'
P = dict(kids=dict(cpm=(12, 20), o30=8), family=dict(cpm=(15, 26), o30=10), general=dict(cpm=(20, 36), o30=12))[AUD]
S = [s for c in d['scenes'] for s in c['shots']]
L = {l['line_id']: l for l in d['lines']}
T = sum(s['duration_s'] for s in S)
dur = [s['duration_s'] for s in S]
R = []
def rule(kind, ok, msg): R.append((kind, ok, msg))
cpm = len(S) / T * 60
rule('HARD', max(dur) <= 15, f'longest shot <= 15 s: {max(dur):.1f} s ({S[dur.index(max(dur))]["shot_id"]})')
rule('SOFT', P['cpm'][0] <= cpm <= P['cpm'][1], f"{cpm:.1f} shots per minute ({AUD} target {P['cpm'][0]}-{P['cpm'][1]}; expression and prop changes also count on screen)")
# ---- the first minute
first_v = min([s['start_s'] + t for s in S for t in (s.get('voice_at') or {}).values()] or [99])
rule('HARD', first_v <= 0.5, f'first word by 0.5 s: {first_v:.1f} s')
rule('HARD', str(S[0].get('framing')) not in ('extreme_wide', 'establishing', 'long take') and len(S[0].get('characters') or []) > 0, f"first shot is a person doing something, not scenery: {S[0].get('framing')}, {len(S[0].get('characters') or [])} characters")
tt = [s['start_s'] for s in S if isinstance(s.get('post'), dict) and s['post'].get('title')]
rule('HARD', not tt or tt[0] >= 20, f'no title card in the first 20 s: {tt[0] if tt else "none"}')
n30 = sum(1 for s in S if s['start_s'] < 30)
rule('HARD', n30 >= P['o30'], f"at least {P['o30']} shots in the first 30 s: {n30} (reference median 16 changes)")
rule('HARD', max([s['duration_s'] for s in S if s['start_s'] < 60] or [0]) <= 6, f"no shot over 6 s in the first minute: {max([s['duration_s'] for s in S if s['start_s'] < 60] or [0]):.1f} s")
rule('SOFT', st.median(dur) <= 5, f'median shot {st.median(dur):.1f} s (target <= 5 s)')
# windows with no new shot, voice or sound
evs = []
for s in S:
    evs.append(s['start_s'])
    for k, t in (s.get('voice_at') or {}).items(): evs.append(s['start_s'] + t)
evs = sorted(evs); gaps = [(b - a, a) for a, b in zip(evs, evs[1:])]
g, at = max(gaps)
rule('HARD', g <= 10, f'no 10 s window without a new shot or line: longest {g:.1f} s at {at:.0f} s')
# voice covers about 0.075 s per character, an estimate until takes exist
speech = sum(len(l.get('text_en') or l['text']) * .075 for l in L.values())
rule('SOFT', speech / T >= .75, f'estimated speech {speech / T:.0%} of runtime (target >= 75 % on this rough estimate; real takes should reach 85 %+)')
sfx = sum(len(s.get('sfx') or []) for s in S) / T * 60
rule('SOFT', sfx >= 8, f'{sfx:.1f} planned sound effects per minute (target >= 8)')
# dead minutes
b = {}
for s in S:
    m = int(s['start_s'] // 60); b.setdefault(m, 0); b[m] += 1
weak = [m for m, n in sorted(b.items())[:-1] if n < 8]
rule('SOFT', not weak, f'every minute has >= 8 shots (weak minutes: {weak})')
for c in d['scenes']:
    if c['duration_s'] > 90: rule('SOFT', False, f"scene {c['scene_id']} runs {c['duration_s']:.0f} s: needs a turn inside it every 60-90 s")
print(f"{d.get('title')}: {T:.0f} s, {len(S)} shots, {len(d['scenes'])} scenes")
for k, ok, m in R: print(f"{'ok  ' if ok else 'FAIL'} {k} {m}")
sys.exit(1 if any(k == 'HARD' and not ok for k, ok, _ in R) else 0)
