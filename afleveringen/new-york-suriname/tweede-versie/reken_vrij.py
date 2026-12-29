# reken_vrij.py : berekent in volle kwaliteit alleen shots die zijn goedgekeurd (vrij.txt), vanaf de vaste kopie in hdbron/, zodat ik de scènes intussen kan verbeteren
import os,json,subprocess,time,shutil,sys
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');B=D+'hdbron/';NP=subprocess.run(['npm','root','-g'],capture_output=True,text=True).stdout.strip();fout={}
NW=int(os.environ.get('NW','3'))
def zeg(*a):print(time.strftime('%H:%M:%S'),*a,flush=True)
def open_():
    L={'%d%s'%(r['m'],r['id']):r for r in json.load(open(B+'shotlijst.json'))};F=[x for x in os.listdir(D+'seg') if x.endswith('.mp4') and '.deel' not in x] if os.path.isdir(D+'seg') else [];uit=[]
    for k in open(D+'vrij.txt').read().split():
        if k not in L:continue
        r=L[k];a,b=round(r['t0']*24),round(r['t1']*24)
        if any(x=='%05d_p%d_%s.mp4'%(a,r['m'],r['id']) for x in F):continue
        n=[q for q in range(a,b) if not os.path.exists(D+'hdf/%05d.jpg'%q)]
        if n and fout.get(k,0)<6:uit.append((k,r['m'],n))
    return uit
while not os.path.exists(D+'hdf/STOP'):
    q=open_()
    if not q:time.sleep(20);continue
    vrij=shutil.disk_usage('/tmp').free
    if vrij<500e6:zeg('weinig ruimte, wachten: %.0f MB'%(vrij/1e6));time.sleep(45);continue
    m=q[0][1];mijn=[x for x in q if x[1]==m];fr=[];ks=[]
    for k,_,n in mijn:
        if fr and len(fr)+len(n)>1100:break
        fr+=n;ks.append(k)
    zeg('scene',m,ks,len(fr),'beelden');t=time.time();P=[]
    for w in range(min(NW,len(fr))):
        P.append(subprocess.Popen(['nice','-n','12','node','render.js','p%d'%m,D+'hdf',','.join(map(str,fr[w::NW])),'1920'],cwd=B,env={**os.environ,'NODE_PATH':NP},stdout=open(D+'hdf.%d.log'%w,'w'),stderr=subprocess.STDOUT))
    for p in P:p.wait()
    rest=sum(1 for n in fr if not os.path.exists(D+'hdf/%05d.jpg'%n));zeg('scene',m,'klaar in %.1f min,'%((time.time()-t)/60),'over:',rest)
    if rest:
        for k in ks:fout[k]=fout.get(k,0)+1
        time.sleep(10)
zeg('gestopt')
