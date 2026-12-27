# rijder.py N [lijst] : rekent alles uit rij.txt af (regel: module map van tot [extra]); nieuwe regels mogen er tijdens het rekenen bij
import sys,os,subprocess,time,threading
os.chdir(os.path.dirname(os.path.abspath(__file__)));N=int(sys.argv[1]);LST=sys.argv[2] if len(sys.argv)>2 else 'rij.txt';env=dict(os.environ,NODE_PATH=subprocess.run(['npm','root','-g'],capture_output=True,text=True).stdout.strip());LOG=open('rijder.log','a');slot=threading.Lock();bezig=set();keer={};klaar=set()
P='/tmp/claude-0/s/482401277063/scratchpad/map3d/v/bin/python'
def log(*a):print(time.strftime('%T'),*a,file=LOG,flush=True)
def zwart(u,L):
    r=subprocess.run([P,'-c','''
import sys,os
from PIL import Image,ImageStat
for p in sys.argv[1:]:
    if os.path.exists(p):
        try:
            im=Image.open(p);im.draft("L",(240,135));m=ImageStat.Stat(im.convert("L").resize((96,54))).mean[0]
        except Exception:m=0
        if m<2.5:print(p)
''']+[f'{u}/{f:05d}.jpg' for f in L],capture_output=True,text=True);return r.stdout.split()
def pak():
    with slot:
        for r in open(LST):
            q=r.split()
            if len(q)<4 or r[0]=='#':continue
            m,u,a,b=q[0],q[1],int(q[2]),int(q[3]);os.makedirs(u,exist_ok=True);h=set(os.listdir(u));mis=[f for f in range(a,b) if f'{f:05d}.jpg' not in h and (u,f) not in bezig and keer.get((u,f),0)<4]
            if mis:
                L=[mis[0]]
                for f in mis[1:]:
                    if len(L)>=int(open('rij.stuk').read() or 28) or f>L[0]+90:break
                    L.append(f)
                for f in L:bezig.add((u,f));keer[(u,f)]=keer.get((u,f),0)+1
                return m,u,L,q[4:],len(mis)
            k=(m,u,a,b)
            if k not in klaar and not any((u,f) in bezig for f in range(a,b)):klaar.add(k);log('AF',m,u,a,b,'mist',[f for f in range(a,b) if f'{f:05d}.jpg' not in h][:8])
    return None
def werk(i):
    time.sleep(i*3)
    while not os.path.exists(LST+'.stop'):
        q=pak()
        if not q:time.sleep(4);continue
        m,u,L,ex,n=q;t=time.time()
        try:subprocess.run(['nice','-n','3','node','render.js',m,u,','.join(map(str,L)),'1920',*ex],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=90+len(L)*45)
        except subprocess.TimeoutExpired:log('te traag',m,L[0])
        if keer.get((u,L[0]),0)<3:
            for p in zwart(u,L):os.remove(p);log('zwart, opnieuw',p)
        with slot:
            for f in L:bezig.discard((u,f))
        log(m,u,L[0],len(L),'%.0f s'%(time.time()-t),'nog',n-len(L))
T=[threading.Thread(target=werk,args=(i,)) for i in range(N)]
for t in T:t.start()
for t in T:t.join()
log('gestopt')
