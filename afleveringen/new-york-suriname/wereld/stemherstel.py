# herstel.py : twee zinnen herstellen met stukjes van dezelfde opgenomen stem (geen nieuwe opname). maakt film/vo_h.wav; alle andere tijden blijven gelijk
# z053 "The second name on that list..." -> "One name on that list was Balthazar Stuyvesant."   ("One" uit z013)
# z076 "...seven ships to Suriname, under Abraham ..." -> "...seven ships to Suriname."          ("to Suriname." uit z190)
import numpy as np,subprocess
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');SR=48000
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',D+'vo.wav','-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).copy();s=lambda t:int(round(t*SR))
def las(a_eind,b_begin,zoek=.007,ov=.014):
    """plakt x[..a_eind] aan x[b_begin..] ; zoekt het begin van b waar de golf het best doorloopt. geeft (a_eind, b_begin) in monsters en de gelijkenis"""
    n=s(ov);A=x[s(a_eind)-n:s(a_eind)];best=(-2,0)
    for d in range(-s(zoek),s(zoek)):
        B=x[s(b_begin)+d-n:s(b_begin)+d];c=float((A*B).sum()/np.sqrt((A*A).sum()*(B*B).sum()+1e-12))
        if c>best[0]:best=(c,d)
    return n,s(b_begin)+best[1],best[0]
def plak(a0,a1,b0,b1,ov=.014,gelijk=True,zoek=.007):
    n,b,c=las(a1,b0,zoek,ov) if gelijk else (s(ov),s(b0),0.);A=x[s(a0):s(a1)].copy();B=x[b-n:s(b1)].copy();r=np.sqrt((A[-n*2:]**2).mean()/((B[:n*2]**2).mean()+1e-12)) if gelijk else 1.;k=np.linspace(0,1,n)
    # sterkte vloeiend laten overlopen
    g=np.ones(len(B));m=min(len(B),s(.06));g[:m]=1+(np.clip(r,.6,1.6)-1)*(1-np.linspace(0,1,m));B=B*g
    u=np.concatenate([A[:-n],A[-n:]*np.cos(k*np.pi/2)**2+B[:n]*np.sin(k*np.pi/2)**2,B[n:]]);return u.astype(np.float32),c,r
def leg(y,eind,wis):
    """legt y zo neer dat het laatste monster op tijd 'eind' valt, na het wissen van [wis0,wis1]"""
    x2[s(wis[0]):s(wis[1])]=0;i=s(eind)-len(y);x2[i:i+len(y)]=y;return i/SR
x2=x.copy()
beste=None
for a1 in np.arange(38.325,38.375,.004):
    for b0 in np.arange(206.125,206.165,.004):
        y,c,r=plak(38.10,a1,b0,209.20);q=c-.4*abs(np.log(r))
        if beste is None or q>beste[0]:beste=(q,a1,b0,c,r,y)
q,a1,b0,c,r,y=beste;m=s(.012);y[:m]*=np.linspace(0,1,m);t0=leg(y,209.20,(205.62,209.20));print('z053: One tot %.3f, name vanaf %.3f, golf gelijk %.2f, sterkte %.2f, begint nu op %.2f'%(a1,b0,c,r,t0+.05))
y,c,r=plak(313.30,314.128,707.888,708.75,ov=.006,gelijk=False);y[-s(.12):]*=np.linspace(1,0,s(.12));x2[s(313.30):s(316.95)]=0;x2[s(313.30):s(313.30)+len(y)]=y;print('z076: eindigt nu op %.2f'%(313.30+len(y)/SR-.12))
subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ac','1','-ar',str(SR),'-i','-','-c:a','pcm_s24le',D+'vo_h.wav'],input=x2.tobytes())
v=np.abs(x2-x)>1e-6;w=np.where(v)[0];print('gewijzigd tussen',[ (round(a/SR,2),round(b/SR,2)) for a,b in ((w[0],w[w<s(250)][-1]),(w[w>s(250)][0],w[-1]))])
for n,a,b in(('z053',205.2,209.4),('z076',309.3,315.4)):subprocess.run(['ffmpeg','-y','-v','error','-ss',str(a),'-t',str(b-a),'-i',D+'vo_h.wav',((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'../voice/h_%s.wav')%n])
