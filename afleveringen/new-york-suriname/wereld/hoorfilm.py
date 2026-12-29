# hoorfilm.py FILM [draden] : spraakherkenning op het geluid van de film zelf (stem met alle geluiden eronder). vergelijkt elk woord met het script en de tijd van elk woord met de ondertitels
import sys,os,re,json,difflib,subprocess,numpy as np
from faster_whisper import WhisperModel
D=os.path.dirname(os.path.abspath(__file__))+'/';F=sys.argv[1];m=WhisperModel(D+'../voice/model',device='cpu',compute_type='int8',cpu_threads=int(sys.argv[2]) if len(sys.argv)>2 else 4)
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',F,'-vn','-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout,np.float32);k=lambda t:re.sub(r"[^a-z0-9]","",t.lower())
H=[]
for s in range(0,int(len(a)/16000)+1,120):   # in stukken van twee minuten, met wat overlap
    x=a[s*16000:(s+126)*16000]
    if len(x)<16000:break
    S,_=m.transcribe(x,language='en',beam_size=2,word_timestamps=True,condition_on_previous_text=False)
    for q in S:
        for w in q.words:
            t=s+w.start
            if (t>=s+3 or s==0) and t<s+123:H+=[(p,round(t,2)) for p in w.word.strip().replace('-',' ').split() if k(p)]
    print(s,len(H),flush=True)
W=json.load(open(D+'woorden.json'));T=[(p,w[1]) for w in W for p in w[0].replace('-',' ').split() if k(p)]
V=[];dt=[]
for o,p,j,l,n in difflib.SequenceMatcher(None,[k(q[0]) for q in T],[k(q[0]) for q in H],autojunk=False).get_opcodes():
    if o=='equal':dt+=[H[l+i][1]-T[p+i][1] for i in range(j-p)]
    else:V.append([' '.join(q[0] for q in T[p:j]),' '.join(q[0] for q in H[l:n]),round((T[p] if p<len(T) else T[-1])[1],1)])
dt=np.array(dt);R=dict(woorden=len(T),gehoord=len(H),gelijk=int(len(dt)),verschillen=V,midden=round(float(np.median(dt)),3),p95=round(float(np.percentile(np.abs(dt),95)),2),grootst=round(float(np.abs(dt).max()),2));json.dump(R,open(D+'meting_spraak.json','w'),ensure_ascii=False,indent=1);print({q:v for q,v in R.items() if q!='verschillen'});print(*V,sep='\n')
