# keurvellen.py MAP UIT : vellen van 12 beelden (640 breed) met tijd, plus een tekstbestand met wat er op dat moment gezegd wordt en welke bronregel er staat
import cv2,glob,json,sys,os,numpy as np
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');M,U=sys.argv[1],sys.argv[2];os.makedirs(U,exist_ok=True);F=sorted(glob.glob(D+M+'/*.jpg'));Z=json.load(open(D+'zinnen.json'));T=json.load(open(D+'teksten.json'));k=12;n=0
for s in range(0,len(F),k):
    V=[];L=[]
    for i,f in enumerate(F[s:s+k]):
        q=int(f[-9:-4]);t=q/24;im=cv2.resize(cv2.imread(f),(640,360),interpolation=cv2.INTER_AREA);c=np.zeros((384,640,3),np.uint8);c[:360]=im;cv2.putText(c,'%d   %d:%04.1f'%(q,t//60,t%60),(6,378),0,.55,(90,230,255),1,cv2.LINE_AA);V.append(c)
        z=next((x['tekst'] for x in Z if x.get('stem_van',x['van'])-.3<=t<=x.get('stem_tot',x['tot'])+.4),'(no voice)');l=[' / '.join(x) for a,b,_,x in T if a<=t<=b];L.append('%d  %d:%04.1f | voice: %s | on-screen source label: %s'%(q,t//60,t%60,z,l[0] if l else '-'))
    while len(V)<k:V.append(np.zeros((384,640,3),np.uint8))
    cv2.imwrite(U+'/vel_%02d.jpg'%n,np.vstack([np.hstack(V[i:i+3]) for i in range(0,k,3)]),[1,88]);open(U+'/vel_%02d.txt'%n,'w').write('\n'.join(L)+'\n');n+=1
print(n,'vellen')
