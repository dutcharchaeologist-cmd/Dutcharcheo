# overzicht.py : een klein beeld van elk shot (uit de klare stukjes film of uit de testbeelden) op twee vellen
import cv2,json,os,numpy as np,glob
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');S=json.load(open(D+'shotlijst.json'));P={int(f[:5]):f for f in os.listdir(D+'seg') if f.endswith('.mp4') and '.deel' not in f};T={}
for d in glob.glob(D+'w_p*')+glob.glob(D+'u*')+glob.glob(D+'hdf'):
    for f in glob.glob(d+'/*.jpg'):
        b=os.path.basename(f)[:-4]
        if b.isdigit():T.setdefault(int(b),f)
R=[]
for s in S:
    a,b=round(s['t0']*24),round(s['t1']*24);i=None;m=(a+b)//2
    if a in P:c=cv2.VideoCapture(D+'seg/'+P[a]);c.set(1,m-a);ok,i=c.read()
    if i is None:
        k=sorted((abs(q-m),q) for q in T if a<=q<b)
        if k:i=cv2.imread(T[k[0][1]])
    if i is None:i=np.zeros((180,320,3),np.uint8)
    i=cv2.resize(i,(270,152),interpolation=cv2.INTER_AREA);t='%d%s %df'%(s['m'],s['id'],b-a);cv2.rectangle(i,(0,0),(8*len(t)+4,15),(0,0,0),-1);cv2.putText(i,t,(3,12),0,.42,(110,235,255) if a in P else (255,180,110),1,cv2.LINE_AA);R.append(i)
while len(R)%192:R.append(np.zeros_like(R[0]))
for q in (0,1):
    r=R[96*q:96*q+96];cv2.imwrite(D+'kijk%s.jpg'%('' if not q else '2'),np.vstack([np.hstack(r[j:j+9]) if len(r[j:j+9])==9 else np.hstack(r[j:j+9]+[np.zeros_like(r[0])]*(9-len(r[j:j+9]))) for j in range(0,96,9)]),[1,88])
print(len(S))
