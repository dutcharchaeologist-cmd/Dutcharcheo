# seg.py MAP SEGMAP modules... : wacht tot een shot helemaal berekend is, controleert het, zet de bronregel erop, maakt er een stukje film van en ruimt daarna de beelden op
import sys,os,json,time,subprocess,numpy as np,cv2
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');M,SG=sys.argv[1],sys.argv[2];MOD=[int(x) for x in sys.argv[3:]];PY=sys.executable;os.makedirs(D+SG,exist_ok=True);cv2.setNumThreads(1)
HOUD='--houd' in os.environ.get('SEGOPT','')
def lijst():return [(r['m'],r['id'],round(r['t0']*24),round(r['t1']*24)) for r in sorted(json.load(open(D+'shotlijst.json')),key=lambda r:r['t0']) if r['m'] in MOD]
bl=lambda n:D+M+'/%05d.jpg'%n
def keur(a,b):
    F=[cv2.resize(cv2.imread(bl(n),cv2.IMREAD_REDUCED_COLOR_4),(320,180),interpolation=cv2.INTER_AREA).astype(np.float32) for n in range(a,b)];d=[float(np.abs(F[i]-F[i-1]).mean()) for i in range(1,len(F))];uit=[]
    for i in range(len(d)):
        if d[i]<.12:uit.append('dubbel %d'%(a+i+1))
        bu=[d[j] for j in range(max(0,i-3),min(len(d),i+4)) if j!=i]
        if bu and d[i]>3.0*max(np.median(bu),1.3):uit.append('sprong %d (%.1f)'%(a+i+1,d[i]))
    return uit,float(np.mean([f.mean() for f in F]))
def doe(m,s,a,b):
    u=D+SG+'/%05d_p%d_%s.mp4'%(a,m,s);w,li=keur(a,b)
    r=subprocess.run(['nice','-n','4',PY,D+'maak.py',M,u+'.deel.mp4',str(a),str(b),'-','1920','18','bronregels_film.csv'],capture_output=True,text=True,env={**os.environ,'PRE':'fast','MAXR':'12M'})
    n=subprocess.run(['ffprobe','-v','error','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',u+'.deel.mp4'],capture_output=True,text=True).stdout.strip()
    if n!=str(b-a) or 'zonder eigen beeld: 0' not in r.stdout:print('FOUT',m,s,a,b,n,r.stdout[-200:],r.stderr[-300:],flush=True);return False
    os.replace(u+'.deel.mp4',u);open(D+SG+'/controle.txt','a').write('%s p%d %s %d-%d %s licht %.0f\n'%(time.strftime('%H:%M:%S'),m,s,a,b,'; '.join(w[:8]) or 'goed',li));print('p%d %s %d beelden %s'%(m,s,b-a,'; '.join(w[:4]) or 'goed'),flush=True)
    if not HOUD:
        for q in range(a,b):os.remove(bl(q))
    return True
while True:
    open_=[r for r in lijst() if not os.path.exists(D+SG+'/%05d_p%d_%s.mp4'%(r[2],r[0],r[1]))]
    if not open_:print('alle shots klaar',flush=True);break
    kl=[r for r in open_ if all(os.path.exists(bl(n)) for n in (r[2],r[3]-1)) and all(os.path.exists(bl(n)) for n in range(r[2],r[3]))]
    for r in kl:
        if not doe(*r):time.sleep(20)
    if not kl:
        if os.path.exists(D+SG+'/STOP'):print('gestopt',flush=True);break
        time.sleep(15)
