import json,glob,re,os,numpy as np
S=re.compile(r'(डाउनलोड|download|sponsor|स्पॉन्सर|लिंक|\blink\b|ऐप|डिस्क्रिप्शन|description|प्रोमो|कूपन|डुओलिंगो|बिनमो|हैपन|मैटिक्स|इंस्टॉल|प्ले स्टोर)',re.I)
def cues(i):
    for p in (f'raw/{i}.hi-orig.vtt',f'raw/{i}.hi.vtt'):
        if os.path.exists(p):
            t=open(p,encoding='utf8').read(); out=[]
            for a,c in re.findall(r'(\d\d:\d\d:\d\d\.\d+) --> [^\n]*\n(.*?)(?:\n\n|\Z)',t,re.S):
                h,m,s=a.split(':'); c=re.sub(r'<[^>]+>','',c).strip().split('\n')[-1]
                if c and (not out or out[-1][1]!=c): out.append((int(h)*3600+int(m)*60+float(s),c))
            return out
    return []
rows=[]
for f in sorted(glob.glob('raw/*.info.json')):
    d=json.load(open(f)); i=d['id']; cs=cues(i); h=d.get('heatmap'); ad=[t for t,c in cs if S.search(c)]
    if not h: print('noheat',d['title'][:30],[int(a) for a in ad][:5]); continue
    v=np.array([x['value'] for x in h]); t=np.array([x['start_time'] for x in h]); D=d['duration']; m=t>D*.05
    p=t[np.argmax(v*m)]; adwin=(min(ad),max(ad)) if ad else None
    near=bool(ad) and min(abs(a-p) for a in ad)<45
    # region after ad: heat level without ads
    mask=m&(t<D*.92)
    if ad: mask&=~((t>min(ad)-30)&(t<max(ad)+45))
    rows.append((near,float(p/D)))
    print(f"{d['title'][:30]:30} D{int(D)} peak {int(p)} ({p/D:.0%}) ad {[int(a) for a in ad][:4]} near={near} rest_top {[int(x) for x in t[mask][np.argsort(-v[mask])[:3]]]}")
print('peak near sponsor line:',sum(r[0] for r in rows),'of',len(rows))
