# alle delen achter elkaar, model maar een keer laden:  hooralles.py 2 3 5
import os as _os;WERK=_os.environ.get('NY_WERK',_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'..','..','..','werkmap',''))
import sys,re,difflib,json,numpy as np
from faster_whisper import WhisperModel
M=WERK+'ny/voice/model'
m=WhisperModel(M,device='cpu',compute_type='int8',cpu_threads=4);n=lambda t:re.sub(r"[^a-z0-9]","",t.lower())
for i in sys.argv[1:]:
    s,_=m.transcribe(np.fromfile(f'deel-{i}.raw',np.float32),language='en',word_timestamps=True,beam_size=2,condition_on_previous_text=False);W=[(w.word.strip(),round(float(w.start),2),round(float(w.end),2),round(float(w.probability),2)) for q in s for w in q.words];json.dump(W,open(f'deel-{i}.json','w'))
    T=[q for q in open(f'deel-{i}.txt').read().replace('-',' ').split() if n(q)];H=[(p,)+tuple(w[1:]) for w in W for p in w[0].replace('-',' ').split() if n(p)]
    for o,p,j,k,l in difflib.SequenceMatcher(None,[n(q) for q in T],[n(q[0]) for q in H],autojunk=False).get_opcodes():
        if o!='equal': print(i,o,'|',' '.join(T[p:j]),'|->|',' '.join(q[0] for q in H[k:l]),'| op',H[min(k,len(H)-1)][1],flush=True)
    print(i,'klaar',len(T),len(H),'eind',H[-1][:3],flush=True)
