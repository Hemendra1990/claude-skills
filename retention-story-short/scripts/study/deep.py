import json,sys,subprocess,os,re
import numpy as np, librosa, soundfile as sf, cv2
SP=sys.argv[1]
def ids(s): return [l.strip().split('/')[-1] for l in open(f'{SP}/{s}/urls.txt')]
def load(s,k): return {x['id']:x for x in json.load(open(f'{SP}/{s}/{k}.json'))}
out={}
def voice(s,i):
    y,sr=sf.read(f'{SP}/{s}/stems/htdemucs/{i}/v.wav'); y=librosa.resample(y,orig_sr=sr,target_sr=16000)
    r=librosa.feature.rms(y=y)[0]; v=r>np.percentile(r,40)
    c=librosa.feature.spectral_centroid(y=y,sr=16000)[0]; c=np.median(c[:len(v)][v[:len(c)]])
    seg=y[:16000*25]; f0,vf,_=librosa.pyin(seg,fmin=70,fmax=400,sr=16000,frame_length=1024); f=f0[~np.isnan(f0)]
    return round(float(c)),round(float(np.median(f))),round(float(np.percentile(f,90)-np.percentile(f,10)))
def bedstat(s,i,hits,moves):
    y,sr=sf.read(f'{SP}/{s}/stems/htdemucs/{i}/bed.wav'); hop=441
    r=20*np.log10(librosa.feature.rms(y=y,frame_length=2048,hop_length=hop)[0]+1e-7); med=np.median(r)
    pk=[r[int(t*100):int(t*100)+15].max()-med for t,_ in hits if int(t*100)+15<len(r)]
    ht=np.array([t for t,_ in hits]); big=[m['t'] for m in moves if m['peak']>4]; dur=len(r)/100
    def sync(ts):
        if not len(ts) or not len(ht): return None
        return np.mean([np.min(np.abs(ht-t))<.12 for t in ts])
    obs=sync(big); rng=np.random.default_rng(1); ch=np.mean([sync(rng.uniform(0,dur,len(big))) for _ in range(200)]) if big else None
    hook=sum(t<3 for t in ht)
    return round(float(np.median(pk)),1) if pk else None, round(float(np.percentile(pk,90)),1) if pk else None, None if obs is None else round(float(obs),2), None if ch is None else round(float(ch),2), int(hook)
def colour(s,i):
    cap=cv2.VideoCapture(f'{SP}/{s}/raw/{i}.mp4'); fps=cap.get(5); st=int(fps/2); k=0;R=[]
    while True:
        ok,f=cap.read()
        if not ok: break
        if k%st==0:
            f=cv2.resize(f,(135,240)); f=np.vstack([f[:140],f[190:]]); h=cv2.cvtColor(f,cv2.COLOR_BGR2HSV).reshape(-1,3).astype(float); m=h[:,1]>70
            H=h[:,0]*2; warm=((H<70)|(H>330))&m; cool=((H>170)&(H<280))&m; R.append((h[:,2].mean()/255,h[:,1].mean()/255,warm.mean(),cool.mean()))
        k+=1
    cap.release(); R=np.array(R); n=len(R); dec=[R[int(n*p/10):int(n*(p+1)/10)].mean(axis=0) for p in range(10)]
    wc=R[:,2]/(R[:,2]+R[:,3]+1e-6); sm=np.convolve(wc,np.ones(5)/5,'same'); flips=int(((sm[1:]>.5)!=(sm[:-1]>.5)).sum())
    return [round(float(d[0]),2) for d in dec],[round(float(d[2]-d[3]),2) for d in dec],flips,round(float(R[:,3].mean()),2),round(float(R[:,2].mean()),2)
for s in('rick','ours'):
    st,cam=load(s,'stems'),load(s,'camera'); L=[]
    for i in ids(s):
        L.append({'id':i,'voice':voice(s,i),'bed':bedstat(s,i,st[i]['sfx_hits'],cam[i]['moves']),'col':colour(s,i)}); print(s,i,L[-1]['voice'],L[-1]['bed'],L[-1]['col'][2:],flush=True)
    out[s]=L
json.dump(out,open(f'{SP}/deep.json','w'))
med=lambda L,f:round(float(np.median([f(x) for x in L if f(x) is not None])),2)
for s in out:
    L=out[s]; print('\n',s,'voice centroid',med(L,lambda x:x['voice'][0]),'f0',med(L,lambda x:x['voice'][1]),'f0 range',med(L,lambda x:x['voice'][2]),'sfx peak over bed',med(L,lambda x:x['bed'][0]),'p90',med(L,lambda x:x['bed'][1]),'sync',med(L,lambda x:x['bed'][2]),'chance',med(L,lambda x:x['bed'][3]),'hook hits',med(L,lambda x:x['bed'][4]),'flips',med(L,lambda x:x['col'][2]),'cool',med(L,lambda x:x['col'][3]),'warm',med(L,lambda x:x['col'][4]))
    print(' val arc',[round(float(np.median([x['col'][0][p] for x in L])),2) for p in range(10)]); print(' warm-cool arc',[round(float(np.median([x['col'][1][p] for x in L])),2) for p in range(10)])
# reused music? chroma xcorr across 'other' stems
ii=ids('rick'); C={}
for i in ii:
    y,sr=sf.read(f'{SP}/rick/stems/htdemucs/{i}/other.wav'); y=librosa.resample(y.mean(axis=1),orig_sr=sr,target_sr=11025)
    c=librosa.feature.chroma_cens(y=y,sr=11025,hop_length=1024); C[i]=(c-c.mean())/(c.std()+1e-9)
best=[]
for a in range(20):
    for b in range(a+1,20):
        A,B=C[ii[a]],C[ii[b]]; n=min(A.shape[1],B.shape[1]);v=0
        for k in range(12):
            x=np.fft.irfft(np.fft.rfft(A[k],2*n)*np.conj(np.fft.rfft(B[k],2*n))); v=v+x if k else x
        best.append((round(float(v.max()/(12*n)),3),a+1,b+1))
print('\nchroma xcorr top',sorted(best,reverse=True)[:6],'median',round(float(np.median([x[0] for x in best])),3))
