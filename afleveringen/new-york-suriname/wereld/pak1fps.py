# pak1fps.py UITMAP STUK... : haalt uit de ingepakte stukken elke seconde een beeld (960 breed), met het echte beeldnummer als naam
import sys,json,subprocess,os,numpy as np,cv2
D=os.path.dirname(os.path.abspath(__file__))+'/';U=D+sys.argv[1]+'/';os.makedirs(U,exist_ok=True);S={m:(a,b) for m,a,b in json.load(open(D+'stukken.json'))}
for m in sys.argv[2:]:
    a,b=S[m];s=(-a)%24;p=subprocess.Popen(['ffmpeg','-v','error','-i',D+'seg/%s.mp4'%m,'-an','-vf',"select='eq(mod(n\\,24)\\,%d)',scale=960:540:flags=area"%s,'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE);k=960*540*3;f=a+s;n=0
    while True:
        q=p.stdout.read(k)
        if len(q)<k:break
        cv2.imwrite(U+'%05d.jpg'%f,np.frombuffer(q,np.uint8).reshape(540,960,3),[1,90]);f+=24;n+=1
    print(m,n,'beelden')
