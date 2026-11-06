import json,glob,re,subprocess,os,numpy as np
from PIL import Image
R={r['id']:r for r in json.load(open('rick_style.json'))}
def cues(i):
    p=[f'raw/{i}.hi-orig.vtt',f'raw/{i}.hi.vtt']; p=[x for x in p if os.path.exists(x)]
    if not p: return []
    t=open(p[0],encoding='utf8').read(); out=[]
    for a,c in re.findall(r'(\d\d:\d\d:\d\d\.\d+) --> [^\n]*\n(.*?)(?:\n\n|\Z)',t,re.S):
        h,m,s_=a.split(':'); c=re.sub(r'<[^>]+>','',c).strip().split('\n')[-1]
        tt=int(h)*3600+int(m)*60+float(s_)
        if c and (not out or out[-1][1]!=c): out.append((tt,c))
    return out
def text(cs,a,b): return ' '.join(c for t,c in cs if a<=t<b)
S=re.compile(r'(डाउनलोड|download|sponsor|स्पॉन्सर|लिंक|link|app\b|ऐप|डिस्क्रिप्शन|description|subscribe|सब्सक्राइब|लाइक|like कर|कमेंट|comment|बेल आइकन)',re.I)
for f in sorted(glob.glob('raw/*.info.json')):
    d=json.load(open(f)); i=d['id']; cs=cues(i); h=d.get('heatmap')
    print('\n#',d['title'][:50],d['upload_date'],'cues',len(cs),'chapters',len(d.get('chapters') or []))
    print(' OPEN:',text(cs,0,22)[:230])
    print(' END :',text(cs,d['duration']-20,d['duration']+1)[-200:])
    sp=[(int(t),c[:50]) for t,c in cs if S.search(c)]
    print(' CTA :',sp[:7])
    if h:
        v=np.array([x['value'] for x in h]); t=np.array([x['start_time'] for x in h]); m=t>d['duration']*.05; p=t[np.argmax(v*m)]
        print(f' PEAK {int(p)}s:',text(cs,p-14,p+24)[:260])
