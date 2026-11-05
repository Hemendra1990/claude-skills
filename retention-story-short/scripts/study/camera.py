# global camera motion, dissolve + picture-change events. analysis size 270x480, 15 fps, caption band masked.
import sys,json,subprocess,os
import numpy as np, cv2
root=sys.argv[1]; ids=[l.strip().split('/')[-1] for l in open(f'{root}/urls.txt')]
W,H=270,480; res=[]
def frames(f):
    p=subprocess.Popen(['ffmpeg','-v','error','-i',f,'-vf',f'fps=15,scale={W}:{H}','-f','rawvideo','-pix_fmt','gray','-'],stdout=subprocess.PIPE)
    while True:
        b=p.stdout.read(W*H)
        if len(b)<W*H: break
        yield np.frombuffer(b,np.uint8).reshape(H,W)
mask=np.ones((H,W),np.uint8)*255; mask[int(.60*H):int(.78*H),:]=0
for n,i in enumerate(ids):
    F=list(frames(f'{root}/raw/{i}.mp4')); N=len(F); dur=N/15
    tx=np.zeros(N);ty=np.zeros(N);sc=np.zeros(N);ro=np.zeros(N);ok=np.zeros(N,bool);diff=np.zeros(N)
    for t in range(1,N):
        a,b=F[t-1],F[t]; diff[t]=cv2.absdiff(a,b).mean()
        p=cv2.goodFeaturesToTrack(a,250,0.01,6,mask=mask)
        if p is None or len(p)<12: continue
        q,st,_=cv2.calcOpticalFlowPyrLK(a,b,p,None,winSize=(21,21),maxLevel=3)
        g=st.flatten()==1
        if g.sum()<12: continue
        M,inl=cv2.estimateAffinePartial2D(p[g],q[g],method=cv2.RANSAC,ransacReprojThreshold=1.5)
        if M is None or inl.sum()<0.45*g.sum(): continue
        s=np.hypot(M[0,0],M[1,0]); tx[t],ty[t],sc[t],ro[t]=M[0,2],M[1,2],s-1,np.degrees(np.arctan2(M[1,0],M[0,0])); ok[t]=True
    speed=np.hypot(tx,ty)                          # px/frame at 270 wide, 15 fps
    zoomspeed=np.abs(sc)*W/2                       # edge px/frame
    move=np.maximum(speed,zoomspeed)
    # hard cuts: big diff spike, 3x neighbours
    med=np.median(diff[diff>0]) if (diff>0).any() else 1
    cuts=[t for t in range(2,N-2) if diff[t]>max(18,4*np.median(diff[max(0,t-5):t+6]))]
    # dissolves: frame t ~ mean(t-2,t+2) while endpoints differ a lot
    dis=np.zeros(N,bool)
    for t in range(2,N-2):
        A,B,C=F[t-2].astype(float),F[t].astype(float),F[t+2].astype(float)
        d=np.abs(A-C).mean()
        if d>14 and np.abs(B-(A+C)/2).mean()<0.33*d: dis[t]=True
    # group events
    ev=[];t=0
    while t<N:
        if dis[t]:
            e=t
            while e+1<N and (dis[e+1] or (e+2<N and dis[e+2])): e+=1
            if e-t>=2: ev.append((round(t/15,2),round((e-t+1)/15,2)))
            t=e+1
        else: t+=1
    # moves: contiguous spans above 0.25 px/frame
    act=move>0.25; moves=[];t=0
    while t<N:
        if act[t]:
            e=t
            while e+1<N and (act[e+1] or (e+2<N and act[e+2])): e+=1
            if e-t>=2:
                seg=move[t:e+1]; moves.append({'t':round(t/15,2),'d':round((e-t+1)/15,2),'peak':round(float(seg.max()),2),'peak_at':round(float(seg.argmax()/max(1,len(seg)-1)),2),
                   'kind':'zoom' if zoomspeed[t:e+1].sum()>speed[t:e+1].sum() else ('pan' if np.abs(tx[t:e+1]).sum()>=np.abs(ty[t:e+1]).sum() else 'tilt'),
                   'zdir':int(np.sign(sc[t:e+1].sum())),'roll':round(float(np.abs(ro[t:e+1]).sum()),2)})
            t=e+1
        else: t+=1
    fast=speed>6
    # first visual event time
    firstmove=moves[0]['t'] if moves else None
    # hold / drift / move shares
    tracked=ok.mean()
    res.append({'id':i,'dur':round(dur,1),'tracked':round(float(tracked),3),'hold_pct':round(float((move<0.25).mean()*100),1),'drift_pct':round(float(((move>=0.25)&(move<2)).mean()*100),1),
      'move_pct':round(float((move>=2).mean()*100),1),'cuts':[round(c/15,2) for c in cuts],'n_cuts':len(cuts),'dissolves':ev,'n_diss':len(ev),'diss_med':float(np.median([e[1] for e in ev])) if ev else None,
      'n_moves':len(moves),'moves_per10s':round(len(moves)/dur*10,1),'first_move':firstmove,
      'kinds':{k:sum(m['kind']==k for m in moves) for k in('pan','tilt','zoom')},'zoom_in':sum(m['kind']=='zoom' and m['zdir']>0 for m in moves),'zoom_out':sum(m['kind']=='zoom' and m['zdir']<0 for m in moves),
      'peak_early_pct':round(float(np.mean([m['peak_at']<0.35 for m in moves])*100),0) if moves else None,'med_move_dur':round(float(np.median([m['d'] for m in moves])),2) if moves else None,
      'events_per10s':round((len(cuts)+len(ev)+sum(m['peak']>6 for m in moves))/dur*10,1),'moves':moves})
    print(n+1,i,res[-1]['hold_pct'],res[-1]['n_cuts'],res[-1]['n_diss'],res[-1]['moves_per10s'],res[-1]['events_per10s'],flush=True)
    json.dump(res,open(f'{root}/camera.json','w'))
