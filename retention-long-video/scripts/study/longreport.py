import json,glob,re,numpy as np,sys
from scipy.stats import spearmanr
R=json.load(open('rick_style.json')); O=json.load(open('ours.json'))
I={}
for f in glob.glob('raw/*.info.json'):
    d=json.load(open(f)); I[d['id']]=d
for r in R:
    d=I[r['id']]; r['views']=d.get('view_count') or 0; r['title']=d['title']; r['date']=d['upload_date']; r['likes']=d.get('like_count') or 0
keys=['dur','lufs','lra','cuts_min','asl','asl_p90','longest_shot','cut_cv','weakest_bin_cuts','frozen_pct','change','move_pct','longest_still','sat','val','detail','palette','voiced_pct','weakest_bin_voiced','f0_med','pitch_var_st','voice_switch_min','rms_p10_p90','sfx_min']
print(f"{'metric':20}{'p10':>8}{'med':>8}{'p90':>8}   "+' '.join(f"{o['id'][:7]:>8}" for o in O))
for k in keys:
    a=[r[k] for r in R if r[k] is not None]; print(f"{k:20}{np.percentile(a,10):8.2f}{np.median(a):8.2f}{np.percentile(a,90):8.2f}   "+' '.join(f"{(o[k] if o[k] is not None else 0):8.2f}" for o in O))
print()
for r in sorted(R,key=lambda x:x['date'],reverse=True): print(r['date'],r['dur'],f"{r['views']/1e6:.1f}M",'cuts/min',r['cuts_min'],'voiced',r['voiced_pct'],'pitch',r['pitch_var_st'],'sw',r['voice_switch_min'],'sfx',r['sfx_min'],r['title'][:40])
keep=[r for r in R if r['date']<'20261010']
y=[np.log10(r['views']) for r in keep]; res=[]
for k in keys:
    v=[r[k] for r in keep]
    if None in v or len(set(v))<5: continue
    a,b=spearmanr(v,y); res.append((abs(a),k,round(float(a),2),round(float(b),3)))
print('n',len(keep)); print(sorted(res,reverse=True)[:7])
# curves over relative time
def rel(c,n=10):
    c=np.array(c,float); return [float(c[int(i*len(c)/n):max(int(i*len(c)/n)+1,int((i+1)*len(c)/n))].mean()) for i in range(n)]
for k in ['curve_cuts','curve_change','curve_voiced','curve_pitch','curve_sat']:
    print(k,'rick',[round(float(np.median([rel(r[k])[i] for r in R])),1) for i in range(10)],'ours',[round(float(np.median([rel(o[k])[i] for o in O])),1) for o in O[:1] for i in range(10)])
# heatmap
H=[]
for r in R:
    h=I[r['id']].get('heatmap')
    if not h: continue
    v=np.array([x['value'] for x in h]); t=np.array([x['start_time'] for x in h]); d=r['dur']
    # sample in 10 % slices
    s=[float(v[(t/d>=i/10)&(t/d<(i+1)/10)].mean()) for i in range(10)]
    H.append(s); r['heat']=(t,v)
    # top peaks (excluding first 5 %)
    m=(t/d>.05); idx=np.argsort(-v*m)[:3]; print(r['title'][:32],'first',round(float(v[0]),2),'med',round(float(np.median(v)),2),'p90',round(float(np.percentile(v,90)),2),'peaks',[(int(t[i]),round(float(v[i]),2)) for i in idx],'end',round(float(v[-1]),2))
print('heat n',len(H),'median curve',[round(float(x),2) for x in np.median(H,axis=0)])
# do peaks line up with cuts / pace
a=[];b=[]
for r in R:
    if 'heat' not in r: continue
    t,v=r['heat']; c=np.array(r['cuts_t']); bin=t[1]-t[0]
    n=np.array([((c>=x)&(c<x+bin)).sum()/bin*60 for x in t]); m=(t>30)&(t<r['dur']-30)
    a.append(spearmanr(n[m],v[m])[0])
print('within-video heat vs cut rate rho, median',round(float(np.median(a)),2),[round(float(x),2) for x in a])
