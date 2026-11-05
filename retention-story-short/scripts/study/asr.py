import sys,json,os
from faster_whisper import WhisperModel
root=sys.argv[1]; ids=[l.strip().split('/')[-1] for l in open(f'{root}/urls.txt')]
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=4); out=[]
for n,i in enumerate(ids,1):
    p=f'{root}/stems/htdemucs/{i}/v.wav'
    segs,info=m.transcribe(p,language='en',word_timestamps=True,vad_filter=False,beam_size=5,condition_on_previous_text=False)
    w=[];
    for s in segs:
        for x in s.words: w.append({'w':x.word.strip(),'s':round(x.start,2),'e':round(x.end,2)})
    out.append({'id':i,'words':w}); print(n,i,len(w),' '.join(x['w'] for x in w)[-60:],flush=True)
    json.dump(out,open(f'{root}/asr.json','w'))
