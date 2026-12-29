# segvel.py UIT.jpg KOLOMMEN BREEDTE deel shot... : per ingepakt shot een beeld (deel 0..1) met de bijschriften zoals in de film
import cv2,numpy as np,glob,sys,re
D=((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'seg/');U,K,B,Q=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]);R=[]
for s in sys.argv[5:]:
    m,i=re.match(r'(\d+)(.+)',s).groups();p=glob.glob(D+'*_p%s_%s.mp4'%(m,i))
    if not p:print(s,'niet ingepakt');continue
    c=cv2.VideoCapture(p[0]);n=int(c.get(7));c.set(1,int(n*Q));b=c.read()[1];b=cv2.resize(b,(B,B*9//16),interpolation=cv2.INTER_AREA);cv2.putText(b,s,(8,24),0,.7,(0,255,255),2);R.append(b)
while len(R)%K:R.append(R[0]*0)
cv2.imwrite(U,np.vstack([np.hstack(R[a:a+K]) for a in range(0,len(R),K)]),[1,90])
