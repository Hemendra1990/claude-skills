#!/usr/bin/env python3
"""Word-anchored beats for The Rats With No Tails: writes beats.json + captions.json; re-run after any new voice take."""
import json, os, re, sys
OUT = os.path.expanduser(sys.argv[1]); HERE = os.path.dirname(os.path.abspath(__file__))
W = json.load(open(f'{HERE}/voice_vs/words.json'))
toks = [re.sub(r"[^a-z0-9']", '', x['word'].lower()) for x in W]
B = dict(cutting='cutting the', tails='tails off', letting='letting them', gov='and the government', paying='was paying', hanoi='hanoi had', sewers='sewers the', pride='the pride',
  loved='rats loved', came='rats came', pipes='the pipes', toilets='of the', french='french toilets', houses='in french', plague='plague was', hired='and hired', one='one day', killed='they killed',
  kept='the rats kept', walked='then the catchers', official='so one', idea='brilliant idea', pay='pay everyone', cent='one cent', proud='he was', nobody='nobody wants', bring='so just', poured='tails poured',
  plan='the plan', ran='then a', alive='alive', notail='and with', another='then another', wait='wait what', see='you see', dead='a dead', makes='a rat', baby='and every', why='so why',
  insp='then inspectors', farms='and found', ratf='rat farms', hunting='nobody was', raising='they were', cancel='so the', city='and the city', ever='ended up')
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
wd = [(x['word'], round(x['start'] * 30)) for x in W]
caps, i = [], 0
while i < len(wd):
    t, s = wd[i]; j = i + 1
    if t == '20' and j < len(wd) and wd[j][0].startswith(','): t = '20,000'; j += 1
    if t.lower().rstrip('.,?!') in short and not re.search(r'[.,?!]$', t) and j < len(wd):
        t += ' ' + wd[j][0]; j += 1
    caps.append({'f': s, 't': t}); i = j
for k, c in enumerate(caps): c['e'] = caps[k + 1]['f'] if k + 1 < len(caps) else total
json.dump(caps, open(f'{OUT}/captions.json', 'w'))
print('total', total, round(total / 30, 2), out)
