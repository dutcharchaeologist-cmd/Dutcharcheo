# python vel.py MAP UIT.jpg KOLOMMEN BREEDTE [frames,...] : beelden op een vel met tijd
import cv2,numpy as np,sys,os,glob
m,u,k,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);L=sorted(glob.glob(m+'/*.jpg'))
if len(sys.argv)>5:L=['%s/%05d.jpg'%(m,int(q)) for q in sys.argv[5].split(',') if os.path.exists('%s/%05d.jpg'%(m,int(q)))]
R=[]
for p in L:
    i=cv2.imread(p);i=cv2.resize(i,(b,int(round(b*9/16))),interpolation=cv2.INTER_AREA);n=int(os.path.basename(p)[:5]);t=n/24;q='%d  %d:%05.2f'%(n,t//60,t%60);cv2.rectangle(i,(0,0),(9*len(q),17),(0,0,0),-1);cv2.putText(i,q,(4,13),0,.45,(110,235,255),1,cv2.LINE_AA);R.append(i)
while len(R)%k:R.append(np.zeros_like(R[0]))
cv2.imwrite(u,np.vstack([np.hstack(R[j:j+k]) for j in range(0,len(R),k)]),[1,90]);print(len(L))
