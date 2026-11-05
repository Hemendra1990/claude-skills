# contact sheet: first 3 s dense (6 frames), then every ~4 s; hard cap 24 frames
import sys,subprocess,json,os
from PIL import Image
root=sys.argv[1]
ids=[l.strip().split('/')[-1] for l in open(f'{root}/urls.txt')]
os.makedirs(f'{root}/sheets',exist_ok=True)
for n,i in enumerate(ids,1):
    f=f'{root}/raw/{i}.mp4'
    d=float(json.load(open(f'{root}/raw/{i}.info.json'))['duration'])
    ts=[0.0,0.5,1.0,1.5,2.2,3.0]; t=5.0
    step=max(3.0,(d-5)/17)
    while t<d-0.2 and len(ts)<23: ts.append(round(t,2)); t+=step
    ts.append(round(d-0.25,2))
    tiles=[]
    for t in ts:
        o=f'{root}/sheets/_t.png'
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',f,'-frames:v','1','-vf','scale=216:-2',o],check=True)
        tiles.append(Image.open(o).copy())
    W,H=tiles[0].size; cols=8; rows=(len(tiles)+cols-1)//cols
    s=Image.new('RGB',(cols*W,rows*H))
    for k,im in enumerate(tiles): s.paste(im,((k%cols)*W,(k//cols)*H))
    s.save(f'{root}/sheets/{n:02d}_{i}.jpg',quality=82)
os.remove(f'{root}/sheets/_t.png')
