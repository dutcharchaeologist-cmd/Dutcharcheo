# eindkeur.py film.mp4 : vellen van de echte film voor de eindkeuring (een beeld per 1,5 s, 24 op een vel, met tijd en shotnaam) en per vel de gesproken tekst en bijschriften
import cv2,numpy as np,json,csv,sys,os
from concurrent.futures import ThreadPoolExecutor
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');F=sys.argv[1];S=sorted(json.load(open(D+'shotlijst.json')),key=lambda r:r['t0']);st=1.5;per=24
sec=lambda s:sum(float(x)*60**i for i,x in enumerate(reversed(s.split(':'))));fm=lambda t:'%d:%04.1f'%(t//60,t%60)
L=[(sec(r[0]),sec(r[1]),[x for x in r[2:] if x and x!='R']) for r in csv.reader(open(D+'bronregels_film.csv')) if r and r[0][0].isdigit()]
W=json.load(open(D+'../langston/woorden_video.json'))
def vel(q):
    c=cv2.VideoCapture(F);R=[]
    for k in range(per):
        t=q*per*st+k*st+.4
        if t>=790:break
        c.set(0,t*1000);ok,b=c.read()
        if not ok:break
        b=cv2.resize(b,(480,270),interpolation=cv2.INTER_AREA);r=next((r for r in S if r['t0']<=t<r['t1']),S[-1]);tx='%s  %d%s'%(fm(t),r['m'],r['id']);cv2.rectangle(b,(0,0),(8+9*len(tx),19),(0,0,0),-1);cv2.putText(b,tx,(4,14),0,.46,(0,255,255),1,cv2.LINE_AA);R.append(b)
    while len(R)%4:R.append(R[0]*0)
    cv2.imwrite(D+'eind/vel_%02d.jpg'%(q+1),np.vstack([np.hstack(R[a:a+4]) for a in range(0,len(R),4)]),[1,86]);return len(R)
n=int(np.ceil(790/(per*st)))
with ThreadPoolExecutor(3) as p:print(n,'vellen',sum(p.map(vel,range(n))),'beelden')
with open(D+'eind/lijst.txt','w') as f:
    for r in S:
        f.write('%s-%s shot %d%s\n'%(fm(r['t0']),fm(r['t1']),r['m'],r['id']))
        f.write('    spoken: %s\n'%' '.join(w[0] for w in W if r['t0']<=w[1]<r['t1']))
        for a,b,x in L:
            if a<r['t1'] and b>r['t0'] and max(a,r['t0'])==a:f.write('    label %s-%s: %s\n'%(fm(a),fm(b),' / '.join(x)))
print('lijst klaar')
