#!/usr/bin/env python3
"""Word-anchored beats for The Rats With No Tails: writes beats.json + captions.json; re-run after any new voice take."""
import json, os, re, sys
OUT = os.path.expanduser(sys.argv[1]); HERE = os.path.dirname(os.path.abspath(__file__))
W = json.load(open(f'{HERE}/voice_vs/words.json'))
toks = [re.sub(r"[^a-z0-9']", '', x['word'].lower()) for x in W]
CAP = {'ganga': 'Ganga', 'hindu': 'Hindu'}
B = dict(notb='not a bottle', bucket='not a bucket', giant='giant silver', filled='filled right', coins='14', melted='melted down', today='to this day', biggest='the biggest', eng='england has', surr='england is', care='he did', this='this was', invited='invited to', now='now this', showing='showing off', stranger='gets stranger', anyship='any ship', beef='no beef', god='his god', wait='wait what', needs='a king needs', see='you see', black='the black', caste='his caste', priests='his priests', meal='so every', drink='every drink', holy='holy ganga', reached='he reached', kings='kings had', ready='everything was', then2='then two', crown='the crown', surgery='was rushed', off='the whole', final='so the', came='came all', other='and the king', table='on the')
idx, cur, out = {}, 0, {}
for k, ph in B.items():
    p = ph.split()
    for i in range(cur, len(toks)):
        if toks[i:i + len(p)] == p: out[k] = round(W[i]['start'] * 30); cur = i; break
    else: sys.exit('not found: ' + ph)
total = round((W[-1]['end'] + 0.3) * 30)
out['total'] = total
json.dump(out, open(f'{OUT}/beats.json', 'w')); json.dump(out, open(f'{HERE}/audio/beats.json', 'w'))
short = set('a an the he his it in on at to of and so was be is her my i no not all up who how can had were but its for'.split())
wd = [(CAP.get(x['word'].lower().rstrip('.,?!'), '') + x['word'][len(x['word'].rstrip('.,?!')):] if x['word'].lower().rstrip('.,?!') in CAP else x['word'], round(x['start'] * 30)) for x in W]
caps, i = [], 0
while i < len(wd):
    t, s = wd[i]; j = i + 1
    if t == '14' and j < len(wd) and wd[j][0].startswith(','): t = '14,000'; j += 1
    if t.lower().rstrip('.,?!') in short and not re.search(r'[.,?!]$', t) and j < len(wd):
        t += ' ' + wd[j][0]; j += 1
    caps.append({'f': s, 't': t}); i = j
for k, c in enumerate(caps): c['e'] = caps[k + 1]['f'] if k + 1 < len(caps) else total
json.dump(caps, open(f'{OUT}/captions.json', 'w'))
print('total', total, round(total / 30, 2), out)
