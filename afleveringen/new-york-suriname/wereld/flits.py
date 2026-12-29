# flits.py MAP VAN TOT : zoekt beelden die een tel lang anders zijn dan hun buren, en maakt een overzichtsvel
import sys,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');M,A,B=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
L=lambda f:cv2.resize(cv2.imread(D+M+'/%05d.jpg'%f,cv2.IMREAD_REDUCED_COLOR_4),(320,180),interpolation=cv2.INTER_AREA).astype(np.float32)
with ThreadPoolExecutor(4) as e:I=list(e.map(L,range(A,B)))
R=[]
for i in range(1,len(I)-1):
    a,b,c=I[i-1],I[i],I[i+1];x=np.abs(b-(a+c)/2).mean(2);y=np.abs(a-c).mean(2)
    # blokken van 20x20: verschilt dit beeld veel terwijl de buren op elkaar lijken?
    X=cv2.resize(x,(16,9),interpolation=cv2.INTER_AREA);Y=cv2.resize(y,(16,9),interpolation=cv2.INTER_AREA);R.append(float((X-Y*.75).max()))
R=np.array(R);k=np.argsort(-R)[:12];print('verdachte beelden (hoger dan 12 is vreemd):',[(int(q)+A+1,round(float(R[q]),1)) for q in k])
V=[];st=max(1,(B-A)//63)
for f in range(A,B,st):
    i=I[f-A].astype(np.uint8).copy();cv2.putText(i,'%d %d:%04.1f'%(f,f//1440,f/24%60),(4,14),0,.42,(0,0,0),3);cv2.putText(i,'%d %d:%04.1f'%(f,f//1440,f/24%60),(4,14),0,.42,(90,230,255),1);V.append(i)
while len(V)%8:V.append(np.zeros_like(V[0]))
cv2.imwrite(D+'seg/'+M+'_vel.jpg',np.vstack([np.hstack(V[q:q+8]) for q in range(0,len(V),8)]),[1,84])
