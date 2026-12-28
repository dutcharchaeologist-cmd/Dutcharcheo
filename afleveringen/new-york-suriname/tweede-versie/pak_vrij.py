# pak_vrij.py : pakt elk klaar en goedgekeurd shot in: controle op dubbele beelden en sprongen, bronregel erop, stukje film, en daarna de losse beelden weg
import sys,os,json,time,subprocess,numpy as np,cv2
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');PY=sys.executable;SG=D+'seg/';os.makedirs(SG,exist_ok=True);cv2.setNumThreads(1)
def zeg(*a):print(time.strftime('%H:%M:%S'),*a,flush=True)
def lijst():
    L={'%d%s'%(r['m'],r['id']):r for r in json.load(open(D+'hdbron/shotlijst.json'))};wacht=open(D+'pak_wacht.txt').read().split() if os.path.exists(D+'pak_wacht.txt') else [];uit=[]
    for k in open(D+'vrij.txt').read().split():
        if k in L and k not in wacht:r=L[k];uit.append((k,r['m'],r['id'],round(r['t0']*24),round(r['t1']*24)))
    return uit
bl=lambda n:D+'hdf/%05d.jpg'%n
def keur(a,b):
    F=[cv2.resize(cv2.imread(bl(n),cv2.IMREAD_REDUCED_COLOR_4),(320,180),interpolation=cv2.INTER_AREA).astype(np.float32) for n in range(a,b)];d=[float(np.abs(F[i]-F[i-1]).mean()) for i in range(1,len(F))];uit=[]
    for i in range(len(d)):
        if d[i]<.12:uit.append('dubbel %d'%(a+i+1))
        bu=[d[j] for j in range(max(0,i-3),min(len(d),i+4)) if j!=i]
        if bu and d[i]>3.0*max(np.median(bu),1.3):uit.append('sprong %d (%.1f)'%(a+i+1,d[i]))
    return uit,float(np.mean([f.mean() for f in F]))
def doe(k,m,s,a,b):
    u=SG+'%05d_p%d_%s.mp4'%(a,m,s);w,li=keur(a,b)
    r=subprocess.run(['nice','-n','4',PY,D+'maak.py','hdf',u+'.deel.mp4',str(a),str(b),'-','1920','18','bronregels_film.csv'],capture_output=True,text=True,env={**os.environ,'PRE':'fast','MAXR':'12M'},cwd=D)
    n=subprocess.run(['ffprobe','-v','error','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',u+'.deel.mp4'],capture_output=True,text=True).stdout.strip()
    if n!=str(b-a) or 'zonder eigen beeld: 0' not in r.stdout:zeg('FOUT',k,a,b,n,r.stdout[-200:],r.stderr[-300:]);return False
    os.replace(u+'.deel.mp4',u);open(SG+'controle.txt','a').write('%s p%d %s %d-%d %s licht %.0f\n'%(time.strftime('%H:%M:%S'),m,s,a,b,'; '.join(w[:8]) or 'goed',li));zeg('p%d %s %d beelden %s'%(m,s,b-a,'; '.join(w[:4]) or 'goed'))
    for q in range(a,b):os.remove(bl(q))
    return True
leeg=0
while not os.path.exists(SG+'STOP'):
    kl=[r for r in lijst() if not os.path.exists(SG+'%05d_p%d_%s.mp4'%(r[3],r[1],r[2])) and os.path.exists(bl(r[4]-1)) and all(os.path.exists(bl(n)) for n in range(r[3],r[4]))]
    for r in kl:
        if not doe(*r):time.sleep(20)
    if not kl:time.sleep(12)
zeg('gestopt')
