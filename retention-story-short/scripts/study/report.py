import json,statistics as st,re,sys
import numpy as np
SP=sys.argv[1]
def load(s):
    return {k:json.load(open(f'{SP}/{s}/{k}.json')) for k in('metrics','camera','stems','asr')}
R,O=load('rick'),load('ours')
def by(d): return {x['id']:x for x in d}
def rows(D):
    c,s,a=by(D['camera']),by(D['stems']),by(D['asr']); out=[]
    for m in D['metrics']:
        i=m['id']; w=a[i]['words']; d=m['dur']
        txt=' '.join(x['w'] for x in w)
        first=w[0]['s'] if w else None
        # hook = first sentence
        hk=[];
        for x in w:
            hk.append(x)
            if re.search(r'[.?!]$',x['w']): break
        low=[(x['w'].lower().strip('.,?!"'),x['s']) for x in w]
        piv=[t for k,(q,t) in enumerate(low[:-1]) if q=='you' and low[k+1][0]=='see']
        wait=[t for q,t in low if q=='wait']
        gaps=[w[k+1]['s']-w[k]['e'] for k in range(len(w)-1)]
        m2=dict(m); m2.update({'c':c[i],'s':s[i],'n_words':len(w),'wps2':round(len(w)/max(1,(w[-1]['e']-w[0]['s'])),2) if w else 0,'first':first,'hook_words':len(hk),'hook_dur':round(hk[-1]['e']-hk[0]['s'],2) if hk else 0,'hook':' '.join(x['w'] for x in hk),
          'piv':[round(t/d*100) for t in piv],'wait':[round(t/d*100) for t in wait],'gap_gt100':sum(g>.1 for g in gaps),'gap_max2':round(max(gaps),2) if gaps else 0,'end_after':round(d-w[-1]['e'],2) if w else 0,'last':' '.join(x['w'] for x in w[-6:]),'txt':txt})
        out.append(m2)
    return out
r=rows(R); o=rows(O)
med=lambda L,f:round(float(np.median([f(x) for x in L if f(x) is not None])),2)
rng=lambda L,f:(round(float(min(f(x) for x in L if f(x) is not None)),2),round(float(max(f(x) for x in L if f(x) is not None)),2))
F={'dur':lambda x:x['dur'],'LUFS':lambda x:x['lufs'],'LRA':lambda x:x['lra'],'TP':lambda x:x['tp'],'wps':lambda x:x['wps2'],'first_word':lambda x:x['first'],'hook_words':lambda x:x['hook_words'],'hook_dur':lambda x:x['hook_dur'],'tail':lambda x:x['end_after'],'gap_gt100':lambda x:x['gap_gt100'],
'hold%':lambda x:x['c']['hold_pct'],'drift%':lambda x:x['c']['drift_pct'],'move%':lambda x:x['c']['move_pct'],'cuts':lambda x:x['c']['n_cuts'],'dissolves':lambda x:x['c']['n_diss'],'diss_dur':lambda x:x['c']['diss_med'],'moves/10s':lambda x:x['c']['moves_per10s'],'events/10s':lambda x:x['c']['events_per10s'],'first_move':lambda x:x['c']['first_move'],'peak_early%':lambda x:x['c']['peak_early_pct'],'tracked':lambda x:x['c']['tracked'],
'voiceLUFS':lambda x:x['s']['voice_lufs'],'bedLUFS':lambda x:x['s']['bed_lufs'],'V-bed dB':lambda x:x['s']['voice_over_bed_db'],'sfx/10s':lambda x:x['s']['sfx_hits_per10s'],'voiced%':lambda x:x['s']['voiced_pct'],'bedDrops':lambda x:len(x['s']['bed_dropouts']),'sat':lambda x:x['sat'],'val':lambda x:x['val'],'dark':lambda x:x['dark'],'edges':lambda x:x['edges'],'centroid':lambda x:x['centroid'],'motion':lambda x:x['motion']}
print(f"{'metric':12}{'RICK med':>10}  {'range':18}{'OURS med':>10}  range")
for k,f in F.items(): print(f"{k:12}{med(r,f):>10}  {str(rng(r,f)):18}{med(o,f):>10}  {rng(o,f)}")
print()
for x in r: print(x['n'],x['first'],f"{x['hook_words']}w {x['hook_dur']}s",'piv%',x['piv'],'wait%',x['wait'],'|',x['hook'][:90],'||END:',x['last'])
print()
for x in r: print(x['n'],'tempo',x['s']['tempo'],x['s']['key'],x['s']['key_conf'],'flat',x['s']['other_flatness'],'kinds',x['s']['sfx_kinds'],'drops',len(x['s']['bed_dropouts']),'arc',x['s']['bed_arc'],'cam',x['c']['kinds'],'in/out',x['c']['zoom_in'],x['c']['zoom_out'])
print()
for x in o: print(x['id'],x['first'],x['hook_words'],x['hook'][:80],'cam',x['c']['kinds'],'arc',x['s']['bed_arc'])
# correlations with log views (age-limited sample: drop 3 newest)
from scipy.stats import spearmanr
keep=[x for x in r if x['n']>3]
y=[np.log10(x['views']) for x in keep]
print('\nSpearman vs log views, n=',len(keep))
res=[]
for k,f in F.items():
    v=[f(x) for x in keep]
    if None in v or len(set(v))<4: continue
    rho,p=spearmanr(v,y); res.append((abs(rho),k,round(float(rho),2),round(float(p),3)))
for _,k,a,b in sorted(res,reverse=True)[:12]: print(k,a,b)
json.dump([{k:v for k,v in x.items() if k not in('c','s','cuts','transcript','txt')} for x in r],open(f'{SP}/rick/summary.json','w'),default=str)
