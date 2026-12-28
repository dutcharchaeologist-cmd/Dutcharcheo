# kijkvel.py UIT.jpg KOLOMMEN BREEDTE FILM START t [t...] : beelden uit een (deel)film op filmtijd, met tijd erbij. START = eerste beeld van dat deel
import sys,subprocess,numpy as np,cv2
U,K,B,F,A=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],int(sys.argv[5]);T=[float(x) for x in sys.argv[6:]];R=[];h=B*9//16
for t in T:
    n=int(round(t*24))-A;b=subprocess.run(['ffmpeg','-v','error','-ss','%.4f'%((n+.02)/24),'-i',F,'-frames:v','1','-vf','scale=%d:%d:flags=area'%(B,h),'-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    i=np.frombuffer(b,np.uint8).reshape(h,B,3).copy() if len(b)==B*h*3 else np.zeros((h,B,3),np.uint8);q='%d:%05.2f'%(t//60,t%60);cv2.rectangle(i,(0,0),(78,20),(0,0,0),-1);cv2.putText(i,q,(4,15),0,.5,(110,235,255),1,cv2.LINE_AA);R.append(i)
while len(R)%K:R.append(np.zeros_like(R[0]))
cv2.imwrite(U,np.vstack([np.hstack(R[j:j+K]) for j in range(0,len(R),K)]),[1,90])
