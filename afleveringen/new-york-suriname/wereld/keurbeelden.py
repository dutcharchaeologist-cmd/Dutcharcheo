# keurbeelden.py FILM START UIT [stap] [beeld per vel] : contactvellen voor de keurders. elke seconde een beeld op 640 breed, met tijd en de gesproken zin eronder
import sys,os,json,subprocess,numpy as np,cv2
D=os.path.dirname(os.path.abspath(__file__))+'/';F,A,U=sys.argv[1],int(sys.argv[2]),sys.argv[3];ST=float(sys.argv[4]) if len(sys.argv)>4 else 1.;K=int(sys.argv[5]) if len(sys.argv)>5 else 12;os.makedirs(U,exist_ok=True)
Z=json.load(open(D+'zinnen.json'));n=int(subprocess.run(['ffprobe','-v','error','-count_packets','-select_streams','v','-show_entries','stream=nb_read_packets','-of','csv=p=0',F],capture_output=True,text=True).stdout.strip().strip(','));s=int(round(ST*24));off=(-A)%s
p=subprocess.Popen(['ffmpeg','-v','error','-i',F,'-vf',"select='not(mod(n-%d\\,%d))',scale=640:360:flags=area"%(off,s),'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE);V=[];f=A+off;i=0
def leg(V):
    R=[]
    for f,b in V:
        t=f/24;z=next((q['tekst'] for q in Z if q['van']-.15<=t<=q['tot']+.25),'(stilte)');b=cv2.copyMakeBorder(b,0,44,2,2,cv2.BORDER_CONSTANT,value=(24,24,24));cv2.putText(b,'%d:%05.2f'%(t//60,t%60),(6,378),0,.5,(110,235,255),1,cv2.LINE_AA);cv2.putText(b,z[:78],(76,378),0,.42,(235,235,235),1,cv2.LINE_AA);cv2.putText(b,z[78:160],(76,396),0,.42,(235,235,235),1,cv2.LINE_AA);R.append(b)
    while len(R)%3:R.append(np.zeros_like(R[0]))
    return np.vstack([np.hstack(R[j:j+3]) for j in range(0,len(R),3)])
while True:
    b=p.stdout.read(640*360*3)
    if len(b)<640*360*3:break
    V.append((f,np.frombuffer(b,np.uint8).reshape(360,640,3)));f+=s
    if len(V)==K:t=V[0][0]/24;cv2.imwrite('%s/%04d.jpg'%(U,int(round(t))),leg(V),[1,88]);V=[];i+=1
if V:t=V[0][0]/24;cv2.imwrite('%s/%04d.jpg'%(U,int(round(t))),leg(V),[1,88]);i+=1
print(i,'vellen in',U)
