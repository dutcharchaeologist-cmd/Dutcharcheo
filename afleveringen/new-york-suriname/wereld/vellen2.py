import cv2,glob,numpy as np,json,sys
from PIL import Image
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');M=sys.argv[1];F=sorted(glob.glob(D+M+'/*.jpg'));k,n=6,36;v=int(sys.argv[2]) if len(sys.argv)>2 else 0;T=json.load(open(D+'teksten.json'))
for s in range(v*n,len(F),n):
    V=[]
    for f in F[s:s+n]:
        i=cv2.resize(cv2.imread(f),(430,242),interpolation=cv2.INTER_AREA);t=int(f[-9:-4])/24;c=np.zeros((262,430,3),np.uint8);c[:242]=i;lab=[r[0] for a,b,_,r in T if a<=t<=b];cv2.putText(c,'%d:%02d %s'%(t//60,t%60,lab[0][:52] if lab else ''),(3,257),0,.42,(90,230,255),1);V.append(c)
    while len(V)%k:V.append(np.zeros((262,430,3),np.uint8))
    cv2.imwrite(D+'%s_%02d.jpg'%(M,s//n),np.vstack([np.hstack(V[q:q+k]) for q in range(0,len(V),k)]),[1,84])
print(len(F),'beelden,',(len(F)+n-1)//n,'vellen')
