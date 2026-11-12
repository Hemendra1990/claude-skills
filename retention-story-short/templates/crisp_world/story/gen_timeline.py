#!/usr/bin/env python3
"""Word-anchored beats for the langur men short: writes beats.json + captions.json into the Remotion folder and audio/.
usage: gen_timeline.py <remotion src/videos/langur dir>   (re-run after any new voice take)"""
import json, os, re, sys
OUT = os.path.expanduser(sys.argv[1]); HERE = os.path.dirname(os.path.abspath(__file__))
W = json.load(open(f'{HERE}/voice_vs/words.json'))
toks = [re.sub(r"[^a-z0-9']", '', x['word'].lower()) for x in W]
SEQ = """fired=fired monkey=monkey hired=hired forty=40|forty men=men scream=scream place=place this=this delhi=delhi parliament=parliament president=president tens=tens
thousands=thousands monkeys=monkeys they1=they lunches=lunches they2=they phones=phones they3=they shred=shred files=files they5=they strolled=strolled into=into prime=prime office=office
nobody=nobody dare=dares|dare hurt=hurt sacred=sacred so1=so hired2=hired onething=one fear=fear bigger=bigger called=called langur=lungor about=about thirty=30|thirty
patrolled=patrolled capital=capitol|capital ran=ran then=then fired2=fired every=every single=single langur2=lungor wait=wait what=what plan=plan working=working see=see protected=protected
wildlife=wildlife keeping=keeping leash=one three=three|3 jail=jail best=best guard=guard illegal=illegal so2=so kept=kept job=job replaced=replaced monkey2=monkey forty2=40|forty men2=men
hoot=hoot bark=bark screech=screech like=like worked=worked temp=until thieves=men back=went home=home for=for summit=summit added=added life=life cutouts=cutouts
officials=officials sit=sit top=top so3=so year=year plan2=plan out=out hire=more screaming=screaming time=time bring=one real=real langur3=lungor fourteen=14|fourteen years=years
firing=firing delhi2=deli|delhi wants=wants back2=back turns=turns best2=best man=man job2=job was=was amonkey=monkey""".split()
out, cur = {}, 0
for item in SEQ:
    k, alts = item.split('='); found = None
    for i in range(cur, len(toks)):
        if toks[i] in alts.split('|'): found = i; break
    if found is None: sys.exit(f'not found: {k} after token {cur}: {" ".join(toks[cur:cur + 12])}')
    out[k] = round(W[found]['start'] * 30); cur = found + 1
REF_TAIL = 2.6   # the real-reference end card (user request 2026-11-11)
out['end'] = round(W[-1]['end'] * 30)
total = out['end'] + round(REF_TAIL * 30)
out['total'] = total
json.dump(out, open(f'{OUT}/beats.json', 'w')); os.makedirs(f'{HERE}/audio', exist_ok=True); json.dump(out, open(f'{HERE}/audio/beats.json', 'w'))
FIX = {'Lungoers': 'langurs', 'lunches,': 'lunches.', 'phones,': 'phones.', 'files,': 'files.', 'sized': 'size', 'lungor': 'langur', 'they': 'They', 'home,': 'home.', 'out,': 'out.', 'Lungor.': 'langur.', 'Lungor': 'langur', 'Lungors': 'langurs', 'lungors.': 'langurs.', 'lungor.': 'langur.', 'Deli': 'Delhi', 'gray': 'grey', 'capitol': 'capital', 'tall': 'Tall,', 'parliament,': 'Parliament,', 'president,': 'President,', 'place': 'place.'}
wd = []
for i, x in enumerate(W):
    t = x['word'].strip()
    if t == 'so' and i and W[i - 1]['word'].strip().endswith('.'): t = 'So'
    wd.append((FIX.get(t, t), round(x['start'] * 30)))
short = set('a an the he his it in on at to of and so was be is her my i no not all up who how can had were but its for or one by'.split())
caps, i = [], 0
while i < len(wd):
    t, s = wd[i]; j = i + 1
    if t.lower().rstrip('.,?!') in short and not re.search(r'[.,?!]$', t) and j < len(wd): t += ' ' + wd[j][0]; j += 1
    caps.append({'f': s, 't': t}); i = j
for k, c in enumerate(caps): c['e'] = caps[k + 1]['f'] if k + 1 < len(caps) else out['end'] + 5
json.dump(caps, open(f'{OUT}/captions.json', 'w'))
print('total', total, round(total / 30, 2)); print(out); print(' | '.join(c['t'] for c in caps))
