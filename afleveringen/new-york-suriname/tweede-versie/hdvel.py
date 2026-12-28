# hdvel.py UIT.jpg KOLOMMEN BREEDTE tijd|van-tot/stap [...] [snij=x0,y0,x1,y1] : beelden uit de definitieve stukjes film (met bronregels), op een vel met tijdcode. tijden in seconden of m:ss.d
import cv2,numpy as np,sys,os,re
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');U,kol,W=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);A=sys.argv[4:];sn=[a for a in A if a.startswith('snij=')];A=[a for a in A if not a.startswith('snij=')];C=list(map(float,sn[0][5:].split(','))) if sn else [0,0,1,1]
sec=lambda s:sum(float(x)*60**i for i,x in enumerate(reversed(s.split(':'))));T=[]
for a in A:
    m=re.fullmatch(r'([\d:.]+)-([\d:.]+)/([\d.]+)',a)
    if m:t=sec(m[1]);T+=[t+i*float(m[3]) for i in range(int((sec(m[2])-t)/float(m[3])+1e-6)+1)]
    else:T.append(sec(a))
S=sorted((int(f[:5]),f) for f in os.listdir(D+'seg') if f.endswith('.mp4') and '.deel' not in f);R=[];op={}
for t in T:
    n=round(t*24);q=[s for s in S if s[0]<=n]
    if not q:continue
    a,f=q[-1]
    if f not in op:
        for c in op.values():c.release()
        op={f:cv2.VideoCapture(D+'seg/'+f)}
    c=op[f];k=int(c.get(cv2.CAP_PROP_FRAME_COUNT))
    if n-a>=k:i=np.zeros((1080,1920,3),np.uint8);cv2.putText(i,'nog niet klaar',(600,540),0,2,(255,255,255),3)
    else:c.set(cv2.CAP_PROP_POS_FRAMES,n-a);ok,i=c.read()
    h,w=i.shape[:2];i=i[int(C[1]*h):int(C[3]*h),int(C[0]*w):int(C[2]*w)];i=cv2.resize(i,(W,int(round(W*i.shape[0]/i.shape[1]))),interpolation=cv2.INTER_AREA);s='%d  %d:%05.2f'%(n,t//60,t%60);cv2.rectangle(i,(0,0),(9*len(s)+4,17),(0,0,0),-1);cv2.putText(i,s,(4,13),0,.45,(110,235,255),1,cv2.LINE_AA);R.append(i)
while len(R)%kol:R.append(np.zeros_like(R[0]))
cv2.imwrite(U,np.vstack([np.hstack(R[j:j+kol]) for j in range(0,len(R),kol)]),[1,90]);print(len(T),'beelden',U)
