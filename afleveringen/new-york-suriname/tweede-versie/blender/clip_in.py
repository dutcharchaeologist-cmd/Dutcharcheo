# clip_in.py SHOT clip.mp4 [begin_s] [snelheid] : zet een bewegend shot om in filmbeelden (1920x1080, precies het juiste aantal, vloeiend hertijd waar nodig) in de map van de film
import cv2,sys,os,json,subprocess,numpy as np
S_,F=sys.argv[1],sys.argv[2];T0=float(sys.argv[3]) if len(sys.argv)>3 else 0.;V=sys.argv[4] if len(sys.argv)>4 else 'pas';N=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');UIT=os.environ.get('UIT',N+'hdf/')
R={l.split()[0]:list(map(int,l.split()[1:])) for l in open(((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'../blender/shots.txt'))}
if S_ not in R:
    r=next(r for r in json.load(open(N+'shotlijst.json')) if '%d%s'%(r['m'],r['id'])==S_);R[S_]=[r['m'],round(r['t0']*24),round(r['t1']*24)]
m,a,b=R[S_];c=cv2.VideoCapture(F);fps=c.get(5);n=int(c.get(7));w,h=int(c.get(3)),int(c.get(4));B=[]
while 1:
    ok,i=c.read()
    if not ok:break
    B.append(i)
n=len(B);nodig=b-a;t0=T0*fps
# snelheid: 'pas' = het hele shot past precies (nooit sneller dan echt); getal = zelf gekozen
v=min(fps/24.,(n-1-t0)/(nodig-1)) if V=='pas' else float(V)*fps/24.
G={}
def grijs(i):
    if i not in G:G[i]=cv2.cvtColor(cv2.resize(B[i],(960,540),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
    return G[i]
D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);yy,xx=np.mgrid[0:1080,0:1920].astype(np.float32)
def groot(i):return cv2.resize(B[i],(1920,1080),interpolation=cv2.INTER_AREA if w>1920 else cv2.INTER_LANCZOS4).astype(np.float32)
os.makedirs(UIT,exist_ok=True);r=np.random.default_rng(7);tussen=0
for k in range(nodig):
    p=min(t0+k*v,n-1);i=int(p);f=p-i
    if f<.03 or i+1>=n:o=groot(i)
    elif f>.97:o=groot(i+1)
    else:
        q=D.calc(grijs(i),grijs(i+1),None);q=cv2.resize(q,(1920,1080))*2.;A=cv2.remap(groot(i),xx-q[...,0]*f,yy-q[...,1]*f,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);C=cv2.remap(groot(i+1),xx+q[...,0]*(1-f),yy+q[...,1]*(1-f),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);o=A*(1-f)+C*f;tussen+=1
    for g in [g for g in G if g<i-1]:G.pop(g)
    n_=cv2.GaussianBlur(r.standard_normal((1080,1920)).astype(np.float32),(0,0),.7)*1.6;L=o.mean(2,keepdims=True)/255.;o=o+n_[...,None]*1.5*(1.1-.6*L);cv2.imwrite(UIT+'%05d.jpg'%(a+k),np.clip(o,0,255).astype(np.uint8),[1,96])
print(S_,'beelden %d..%d'%(a,b-1),'clip %dx%d %.2f fps %d beelden'%(w,h,fps,n),'snelheid %.3f'%(v*24/fps),'tussenbeelden',tussen)
