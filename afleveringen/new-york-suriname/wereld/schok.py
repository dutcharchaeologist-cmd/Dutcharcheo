# schok.py MAP VAN TOT : zoekt sprongen in beeld: verschil tussen opeenvolgende beelden vergeleken met de buren
import sys,cv2,numpy as np
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');M,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);p=None;V=[]
for f in range(a,b):
    im=cv2.imread(D+'%s/%05d.jpg'%(M,f),0)
    if im is None:V.append(np.nan);continue
    im=cv2.GaussianBlur(cv2.resize(im,(320,180),interpolation=cv2.INTER_AREA).astype(np.float32),(0,0),1.2)
    V.append(np.abs(im-p).mean() if p is not None else np.nan);p=im
V=np.array(V);print('verschil per halve seconde:',' '.join('%.1f'%np.nanmean(V[i:i+12]) for i in range(0,len(V),12)))
for i in range(3,len(V)-3):
    n=np.r_[V[i-3:i],V[i+1:i+4]]
    if V[i]>1.0 and V[i]>1.75*np.nanmedian(n)+.6:print('sprong bij beeld',a+i,'(%.2f s)'%((a+i)/24),'%.1f tegen %.1f'%(V[i],np.nanmedian(n)))
