# beeld.py UIT.jpg BEELD [x y breed hoog] : haalt een vol beeld (1920x1080) of een uitsnede uit de film; BEELD is het beeldnummer (24 per seconde)
import sys,json,subprocess,os,numpy as np,cv2
D=os.path.dirname(os.path.abspath(__file__))+'/';U=sys.argv[1];f=int(sys.argv[2]);K=[int(x) for x in sys.argv[3:7]];m,a,b=next(q for q in json.load(open(D+'stukken.json')) if q[1]<=f<q[2]);p=D+'hd_%s/%05d.jpg'%(m,f)
if os.path.exists(p):i=cv2.imread(p)
else:
    r=subprocess.run(['ffmpeg','-v','error','-ss','%.4f'%((f-a+.02)/24),'-i',D+'seg/%s.mp4'%m,'-frames:v','1','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout;i=np.frombuffer(r,np.uint8).reshape(1080,1920,3)
if len(K)==4:x,y,w,h=K;i=i[max(0,y):y+h,max(0,x):x+w]
cv2.imwrite(U,i,[1,92]);print(U,i.shape,m)
