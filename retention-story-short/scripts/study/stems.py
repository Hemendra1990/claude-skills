import sys,json,subprocess,os,glob,re
import numpy as np, librosa, soundfile as sf
root=sys.argv[1]; ids=[l.strip().split('/')[-1] for l in open(f'{root}/urls.txt')]
os.makedirs(f'{root}/stems',exist_ok=True); res=[]
PY=sys.executable
def lufs(p):
    e=subprocess.run(f'ffmpeg -nostats -i "{p}" -af ebur128=peak=true -f null -',shell=True,capture_output=True,text=True).stderr
    s=e[e.rfind('Summary'):]; m=re.search(r'I:\s+(-?[\d.]+) LUFS',s); l=re.search(r'LRA:\s+([\d.]+)',s); return float(m.group(1)) if m else None,float(l.group(1)) if l else None
for n,i in enumerate(ids):
    wav=f'{root}/stems/{i}.wav'; d=f'{root}/stems/htdemucs/{i}'
    if not os.path.isdir(d):
        subprocess.run(['ffmpeg','-v','error','-y','-i',f'{root}/raw/{i}.mp4','-ar','44100','-ac','2',wav],check=True)
        r=subprocess.run([PY,'-m','demucs','-n','htdemucs','-d','mps','--segment','7','-o',f'{root}/stems',wav],capture_output=True,text=True)
        if r.returncode!=0: print('FAIL',i,r.stderr[-400:],flush=True); continue
        os.remove(wav)
    V,sr=sf.read(f'{d}/vocals.wav'); D,_=sf.read(f'{d}/drums.wav'); B,_=sf.read(f'{d}/bass.wav'); O,_=sf.read(f'{d}/other.wav')
    v,dr,ba,ot=[x.mean(axis=1) for x in (V,D,B,O)]; bed=dr+ba+ot
    sf.write(f'{d}/bed.wav',bed,sr); sf.write(f'{d}/v.wav',v,sr)
    lv,lrav=lufs(f'{d}/v.wav'); lb,lrab=lufs(f'{d}/bed.wav')
    hop=441; # 10 ms
    rms=lambda x: 20*np.log10(librosa.feature.rms(y=x,frame_length=2048,hop_length=hop)[0]+1e-7)
    Rv,Rb,Rd,Ro,Rba=rms(v),rms(bed),rms(dr),rms(ot),rms(ba)
    voiced=Rv>-38
    t=np.arange(len(Rv))*.01
    # voice gaps
    gaps=[];k=0
    while k<len(voiced):
        if not voiced[k]:
            e=k
            while e+1<len(voiced) and not voiced[e+1]: e+=1
            gaps.append(((e-k+1)*.01,k*.01)); k=e+1
        else: k+=1
    inner=[g for g,s in gaps if s>0.05 and s+g<t[-1]-0.05]
    first_voice=float(t[np.argmax(voiced)]); last_voice=float(t[len(voiced)-1-np.argmax(voiced[::-1])])
    # bed level
    bedvoice=float(np.median((Rv-Rb)[voiced]))
    bed_abs=float(np.median(Rb[voiced]))
    # bed dropouts: bed falls >9 dB under its own 3 s median for >=0.25 s while voice active
    from scipy.ndimage import median_filter
    base=median_filter(Rb,size=301); drop=(Rb<base-9)
    drops=[];k=0
    while k<len(drop):
        if drop[k]:
            e=k
            while e+1<len(drop) and drop[e+1]: e+=1
            if (e-k)*.01>=.25: drops.append(round(k*.01,2))
            k=e+1
        else: k+=1
    # SFX: bed transients - rise >8 dB in 30 ms above local median
    y=librosa.resample(bed,orig_sr=sr,target_sr=22050)
    oenv=librosa.onset.onset_strength(y=y,sr=22050,hop_length=256)
    on=librosa.onset.onset_detect(onset_envelope=oenv,sr=22050,hop_length=256,units='time',backtrack=False,delta=0.25,wait=6)
    # classify each transient by band in 120 ms after
    S=np.abs(librosa.stft(y,n_fft=1024,hop_length=256))**2; fr=librosa.fft_frequencies(sr=22050,n_fft=1024); tt=librosa.frames_to_time(np.arange(S.shape[1]),sr=22050,hop_length=256)
    kinds={'low':0,'mid':0,'high':0}; hits=[]
    for x in on:
        a=np.searchsorted(tt,x); b=np.searchsorted(tt,x+.12); E=S[:,a:b].sum(axis=1)+1e-9
        c=(E*fr).sum()/E.sum(); k_='low' if c<500 else ('mid' if c<2500 else 'high'); kinds[k_]+=1; hits.append((round(float(x),2),k_))
    # music: tempo, key, tonal vs noise on 'other' stem
    y2=librosa.resample(ot,orig_sr=sr,target_sr=22050)
    tempo=float(np.atleast_1d(librosa.feature.tempo(y=y2+0.5*librosa.resample(dr,orig_sr=sr,target_sr=22050),sr=22050))[0])
    ch=librosa.feature.chroma_cqt(y=y2,sr=22050).mean(axis=1); names='C C# D D# E F F# G G# A A# B'.split()
    Tmaj=np.array([6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88]);Tmin=np.array([6.33,2.68,3.52,5.38,2.60,3.53,2.54,4.75,3.98,2.69,3.34,3.17])
    best=max([(np.corrcoef(np.roll(Tmaj,r),ch)[0,1],names[r]+' maj') for r in range(12)]+[(np.corrcoef(np.roll(Tmin,r),ch)[0,1],names[r]+' min') for r in range(12)])
    flat=float(np.median(librosa.feature.spectral_flatness(y=y2)))
    # bed loudness arc in 10 % slices
    arc=[round(float(np.median(Rb[int(len(Rb)*p/10):int(len(Rb)*(p+1)/10)])),1) for p in range(10)]
    r={'id':i,'voice_lufs':lv,'voice_lra':lrav,'bed_lufs':lb,'bed_lra':lrab,'voice_over_bed_db':round(bedvoice,1),'bed_abs_db':round(bed_abs,1),
       'first_voice':round(first_voice,2),'tail_after_voice':round(float(t[-1]-last_voice),2),'gap_n_gt150ms':sum(g>.15 for g in inner),'gap_max':round(max(inner),2) if inner else 0,'gap_total_gt150':round(sum(g for g in inner if g>.15),2),
       'voiced_pct':round(float(voiced.mean()*100),1),'bed_dropouts':drops,'sfx_hits_per10s':round(len(on)/t[-1]*10,1),'sfx_kinds':kinds,'sfx_hits':hits,'tempo':round(tempo,1),'key':best[1],'key_conf':round(float(best[0]),2),'other_flatness':round(flat,4),
       'bed_arc':arc,'rms_drums':round(float(np.median(Rd)),1),'rms_bass':round(float(np.median(Rba)),1),'rms_other':round(float(np.median(Ro)),1)}
    res.append(r); print(n+1,i,lv,lb,r['voice_over_bed_db'],r['sfx_hits_per10s'],r['tempo'],r['key'],flush=True)
    json.dump(res,open(f'{root}/stems.json','w'),indent=0)
