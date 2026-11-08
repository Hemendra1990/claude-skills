#!/usr/bin/env python3
"""Word-anchored beats for the loop short: writes beats.json + captions.json into the code folder and audio/. Re-run after any new voice take."""
import json, os, re, sys
OUT = os.path.expanduser(sys.argv[1]); HERE = os.path.dirname(os.path.abspath(__file__))
W = json.load(open(f'{HERE}/voice_vs/words.json'))
toks = [re.sub(r"[^a-z0-9']", '', x['word'].lower()) for x in W]
B = dict(coney='coney island', ten='cents', gallery='a gallery', look='to look', goback='go back', circle='perfect circle', riders='riders whipped',
         two='two to', stagger='staggered off', necks='necks', wait='wait', smooth='the smoothest', hurting='hurting', plenty='plenty tried', never='never came',
         squeezed='squeezed their', oval='gentler oval', worked='that worked', insp='safety inspectors', onecar='one small car', tiny='one tiny car', riders2='hardly any',
         sold='so the owners', view='the view', even='even then', lost='lost money', closed='the ride closed', see='you see', bend='the bend', crest='cars must',
         seats='their seats', carry='carry that', bottom='at the bottom', crush='it crushes', six='six times', fix='the fix', teardrop='a teardrop', tight='tight at',
         slow='you are slow', wide='wide at', fast='you are fast', y1976='in 1976', built='built one', since='and almost', copied='copied it', today='today you',
         fortune='a fortune', line='stand in line', hour='for an hour', watching='watching other', ride='ride', coney2='so coney', honest='honest')
cur, out = 0, {}
for k, ph in B.items():
    p = ph.split()
    for i in range(cur, len(toks)):
        if toks[i:i + len(p)] == p: out[k] = round(W[i]['start'] * 30); cur = i; break
    else: sys.exit('not found: ' + ph)
out['end'] = round(W[-1]['end'] * 30); total = round((W[-1]['end'] + 0.3) * 30); out['total'] = total
json.dump(out, open(f'{OUT}/beats.json', 'w'), indent=0); os.makedirs(f'{HERE}/audio', exist_ok=True); json.dump(out, open(f'{HERE}/audio/beats.json', 'w'), indent=0)
CAP = {'coney': 'Coney', 'island': 'Island', 'werner': 'Werner', 'stengel': 'Stengel', 'ten': '10¢'}
short = set('a an the he his it in on at to of and so was be is her my i no not all up who how can had were but its for you are'.split())
def fix(t):
    core = t.rstrip('.,?!'); tail = t[len(core):]
    lc = core.lower()
    if lc in CAP: core = CAP[lc]
    return core + tail
wd = [(fix(x['word']), round(x['start'] * 30)) for x in W]
caps, i = [], 0
while i < len(wd):
    t, s = wd[i]; j = i + 1
    if t == '10¢' and j < len(wd) and wd[j][0].startswith('cents'): t = '10 cents' + wd[j][0][5:]; j += 1
    if t.lower().rstrip('.,?!') in short and not re.search(r'[.,?!]$', t) and j < len(wd):
        t += ' ' + wd[j][0]; j += 1
    caps.append({'f': s, 't': t.rstrip(',')}); i = j
for k, c in enumerate(caps): c['e'] = caps[k + 1]['f'] if k + 1 < len(caps) else total
json.dump(caps, open(f'{OUT}/captions.json', 'w'))
print('total', total, round(total / 30, 2)); print(out)
