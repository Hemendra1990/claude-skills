import json,sys,re,subprocess,os,glob
import numpy as np, cv2, librosa
root=sys.argv[1]; out=[]
ids=[l.strip().split('/')[-1] for l in open(f'{root}/urls.txt')]
def sh(c): return subprocess.run(c,shell=True,capture_output=True,text=True)
def vtt_words(p):
    if not p: return [],''
    t=open(p,encoding='utf8').read()
    cues=re.findall(r'(\d\d:\d\d:\d\d\.\d+) --> (\d\d:\d\d:\d\d\.\d+)[^\n]*\n(.*?)(?:\n\n|\Z)',t,re.S)
    seen=[];txt=[]
    for a,b,c in cues:
        c=re.sub(r'<[^>]+>','',c).strip()
        for line in c.split('\n'):
            line=line.strip()
            if line and (not txt or line!=txt[-1]): txt.append(line)
    return cues,' '.join(txt)
for n,i in enumerate(ids):
    f=f'{root}/raw/{i}.mp4'; info=json.load(open(f'{root}/raw/{i}.info.json'))
    r={'n':n+1,'id':i,'title':info.get('title'),'date':info.get('upload_date'),'dur':info.get('duration'),
       'views':info.get('view_count'),'likes':info.get('like_count'),'comments':info.get('comment_count'),
       'w':info.get('width'),'h':info.get('height'),'fps':info.get('fps'),'desc':(info.get('description') or '')[:300],
       'tags':info.get('tags'),'subs':info.get('channel_follower_count')}
    # loudness
    e=sh(f'ffmpeg -nostats -i "{f}" -af ebur128=peak=true -f null - 2>&1').stdout
    s=e[e.rfind('Summary'):] if 'Summary' in e else e
    m=re.search(r'I:\s+(-?[\d.]+) LUFS',s); r['lufs']=float(m.group(1)) if m else None
    m=re.search(r'LRA:\s+([\d.]+) LU',s); r['lra']=float(m.group(1)) if m else None
    m=re.search(r'Peak:\s+(-?[\d.]+) dBFS',s); r['tp']=float(m.group(1)) if m else None
    # silence
    e=sh(f'ffmpeg -nostats -i "{f}" -af silencedetect=noise=-35dB:d=0.15 -f null - 2>&1').stdout
    d=[float(x) for x in re.findall(r'silence_duration: ([\d.]+)',e)]
    r['sil_n']=len(d); r['sil_total']=round(sum(d),2); r['sil_max']=max(d) if d else 0
    # shots
    e=sh(f'ffmpeg -nostats -i "{f}" -filter:v "select=\'gt(scene,0.28)\',showinfo" -an -f null - 2>&1').stdout
    cuts=[round(float(x),3) for x in re.findall(r'pts_time:([\d.]+)',e)]
    r['cuts']=cuts; dur=r['dur'] or 1
    r['asl']=round(dur/(len(cuts)+1),2)
    # first cuts
    r['first_cut']=cuts[0] if cuts else None
    # audio features
    wav=f"{root}/_a.wav"; subprocess.run(["ffmpeg","-v","error","-y","-i",f,"-ac","1","-ar","22050",wav],check=True); y,sr=librosa.load(wav,sr=None,mono=True)
    c=librosa.feature.spectral_centroid(y=y,sr=sr)[0]; r['centroid']=int(np.median(c))
    o=librosa.onset.onset_detect(y=y,sr=sr,units='time'); r['onsets_s']=round(len(o)/dur,2)
    tempo=librosa.beat.tempo(y=y,sr=sr)[0] if hasattr(librosa.beat,'tempo') else librosa.feature.tempo(y=y,sr=sr)[0]; r['tempo']=round(float(tempo),1)
    h,p=librosa.effects.hpss(y); r['perc_ratio']=round(float(np.sum(p**2)/(np.sum(y**2)+1e-9)),3)
    rms=librosa.feature.rms(y=y,frame_length=2048,hop_length=512)[0]; db=20*np.log10(rms+1e-6)
    r['rms_p10']=round(float(np.percentile(db,10)),1); r['rms_p90']=round(float(np.percentile(db,90)),1)
    # low-end, music bed vs voice band
    S=np.abs(librosa.stft(y,n_fft=2048))**2; fr=librosa.fft_frequencies(sr=sr,n_fft=2048)
    tot=S.sum()
    r['b_sub100']=round(float(S[fr<100].sum()/tot),3); r['b_voice']=round(float(S[(fr>=200)&(fr<4000)].sum()/tot),3); r['b_hi']=round(float(S[fr>=4000].sum()/tot),3)
    # visuals at 4 fps
    cap=cv2.VideoCapture(f); fps=cap.get(cv2.CAP_PROP_FPS) or 30; step=max(1,int(round(fps/4)))
    W=int(cap.get(3));H=int(cap.get(4)); r['W'],r['H'],r['realfps']=W,H,round(fps,2)
    sats=[];vals=[];hs=[];diffs=[];edge=[];prev=None;idx=0;pix=[];darks=[]
    while True:
        ok,fr_=cap.read()
        if not ok: break
        if idx%step==0:
            sm=cv2.resize(fr_,(160,284),interpolation=cv2.INTER_AREA)
            hsv=cv2.cvtColor(sm,cv2.COLOR_BGR2HSV).reshape(-1,3).astype(float)
            sats.append(hsv[:,1].mean()/255); vals.append(hsv[:,2].mean()/255); darks.append((hsv[:,2]<40).mean())
            g=cv2.cvtColor(sm,cv2.COLOR_BGR2GRAY)
            if prev is not None: diffs.append(cv2.absdiff(g,prev).mean())
            prev=g; edge.append(cv2.Canny(g,80,180).mean()/255)
            if len(pix)<4000: pix.append(sm.reshape(-1,3)[::97])
        idx+=1
    cap.release()
    r['sat']=round(np.mean(sats),3); r['val']=round(np.mean(vals),3); r['dark']=round(np.mean(darks),3)
    r['motion']=round(float(np.median(diffs)),2); r['motion_p90']=round(float(np.percentile(diffs,90)),2); r['edges']=round(np.mean(edge),3)
    px=np.vstack(pix).astype(np.float32)
    _,lab,cen=cv2.kmeans(px,6,None,(cv2.TERM_CRITERIA_EPS+cv2.TERM_CRITERIA_MAX_ITER,20,1.0),3,cv2.KMEANS_PP_CENTERS)
    cnt=np.bincount(lab.flatten(),minlength=6)/len(lab); o_=np.argsort(-cnt)
    r['palette']=['#%02x%02x%02x(%d)'%(int(cen[k][2]),int(cen[k][1]),int(cen[k][0]),round(cnt[k]*100)) for k in o_]
    # subs
    vt=glob.glob(f'{root}/raw/{i}.en*.vtt'); r['sub_files']=[os.path.basename(x) for x in vt]
    cues,txt=vtt_words(vt[0] if vt else None); r['transcript']=txt; r['words']=len(txt.split()); r['wps']=round(r['words']/dur,2)
    out.append(r); print(n+1,i,r['dur'],r['lufs'],r['asl'],r['wps'],flush=True)
    json.dump(out,open(f'{root}/metrics.json','w'),indent=1)
