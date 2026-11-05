#!/usr/bin/env python3
"""Word-anchored timeline: reads voice_vs/words.json + TIMELINE below, writes edl.json + captions.json for the composition.
Re-run after any new voice take: picture, captions and sound all follow the words."""
import json, os, re, sys
OUT = os.path.expanduser(sys.argv[1]); HERE = os.path.dirname(os.path.abspath(__file__))
W = json.load(open(f'{HERE}/voice_vs/words.json'))
toks = [re.sub(r"[^a-z0-9']", '', x['word'].lower()).replace('macarthur', 'mcarthur').replace('inc', 'ink') for x in W]
# phrase that starts the segment -> original scene frames
TIMELINE = [('he robbed', 0, 40), ('no mask', 41, 143), ("and he wasn't", 146, 200), ('his friend', 201, 271), ('so rub', 271, 332), ("mcarthur wasn't", 332, 403),
  ('so he rubbed', 403, 493), ('and he took', 518, 558), ('the photo', 558, 608), ('mcarthur had', 678, 725), ('so he walked', 725, 854), ('then he robbed', 854, 896),
  ('and the cameras', 896, 996), ('months later', 996, 1076), ('within an', 1076, 1104), ('police were', 1104, 1141), ('they showed', 1141, 1243), ('luckily', 1243, 1349),
  ('you see', 608, 678), ('invisible ink', 1400, 1503), ('he got', 1503, 1556), ('then a', 1556, 1689), ('so he tested', 1689, 1854), ('so the man', 1854, 1969)]
def find(ph, cur):
    p = ph.split()
    for i in range(cur, len(toks)):
        if toks[i:i + len(p)] == p: return i
    sys.exit(f'phrase not found after word {cur}: {ph}')
idx, cur = [], 0
for ph, _, _ in TIMELINE:
    i = find(ph, cur); idx.append(i); cur = i + 1
fr = lambda t: round(t * 30)
total = fr(W[-1]['end'] + 0.3)
st = [fr(W[i]['start']) for i in idx]; st[0] = 0
edl = [[st[k], st[k + 1] if k + 1 < len(st) else total, TIMELINE[k][1], TIMELINE[k][2]] for k in range(len(st))]
mark = {'dimA': st[[t[0] for t in TIMELINE].index('within an')], 'reveal': st[[t[0] for t in TIMELINE].index('you see')], 'warmEnd': st[[t[0] for t in TIMELINE].index('then a')]}
json.dump({'edl': edl, 'total': total, **mark}, open(f'{OUT}/edl.json', 'w'))
json.dump({'edl': edl, 'total': total, **mark}, open(f'{HERE}/audio/edl.json', 'w'))
short = set('a an the he his it in on at to of and so was be is her my i no not all up who how can had were but'.split())
wd = []
for x in W:
    t = x['word']
    if t.lower().rstrip('.,?!') == 'macarthur': t = 'McArthur' + t[9:]
    wd.append((t, fr(x['start'])))
caps, i = [], 0
while i < len(wd):
    t, s = wd[i]; j = i + 1
    if t.lower().rstrip('.,?!') in short and not re.search(r'[.,?!]$', t) and j < len(wd):
        t += ' ' + wd[j][0]; j += 1
    caps.append({'f': s, 't': t}); i = j
for k, c in enumerate(caps): c['e'] = caps[k + 1]['f'] if k + 1 < len(caps) else total
json.dump(caps, open(f'{OUT}/captions.json', 'w'))
print('total', total, round(total / 30, 2), 's; segments', len(edl), mark)
