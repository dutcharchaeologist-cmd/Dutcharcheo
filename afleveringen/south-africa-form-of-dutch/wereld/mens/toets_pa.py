# alleen de handen: doorsnede van de greep (geen lichaam in beeld)
import volkmens_pa as Q,maak,numpy as np,sys
from mh import *
class St(Exception):pass
def stop(s):
    raise St(s)
maak.Figuur.klaar=stop
Q.mens.naam='gr5pa'
try:Q.KL['gr5pa']()
except St as e:g=e.args[0]
m=g.m;m.P.reken();q=1/m.K
f=lambda o:np.stack([o[...,2]*q,(o[...,1]-m.y0)*q,-o[...,0]*q],-1)
o=f(Q.huid(m.P.M,g.V,WM)) if hasattr(Q,'huid') else None
from PIL import Image as I,ImageDraw as Dr
im=I.new('RGB',(1600,800),'white');d=Dr.Draw(im)
import stof
t=stof.Lijf(g.V).t if hasattr(stof,'Lijf') else maak.Lijf(g.V).t
for j,z in enumerate('RL'):
    p=lambda b:f(m.P.punt(b+z))
    print(z,'schouder',p('upperarm01.').round(4),'elleboog',p('lowerarm01.').round(4),'pols',p('wrist.').round(4),'knokkels',[p(f'finger{i}-1.').round(4).tolist() for i in(2,3,4,5)],'lid2',[p(f'finger{i}-2.').round(4).tolist() for i in(2,3,5)],'lid3',[p(f'finger{i}-3.').round(4).tolist() for i in(2,3,5)])
    g0=p('finger3-1.');S=8000;ox,oy=400+800*j,300
    for i in range(-5,6):d.line([(ox+i*80,0),(ox+i*80,800)],fill=(225,225,225));d.line([(ox-400,oy+i*80),(ox+400,oy+i*80)],fill=(225,225,225))
    for c,off in(('red',-.016),('green',0.),('blue',.012)):
        zz=g0[2]+off;T=o[t];a=T[:,:,2]-zz;k=(a.min(1)<0)&(a.max(1)>0)&(np.linalg.norm(T[:,0]-g0,axis=1)<.06)
        for w,v in zip(T[k],a[k]):
            P=[]
            for u,x in((0,1),(1,2),(2,0)):
                if v[u]*v[x]<0:h=v[u]/(v[u]-v[x]);P.append(w[u]+(w[x]-w[u])*h)
            if len(P)==2:d.line([(ox+(P[0][0]-g0[0])*S,oy-(P[0][1]-g0[1])*S),(ox+(P[1][0]-g0[0])*S,oy-(P[1][1]-g0[1])*S)],fill=c,width=2)
for ox in(400,1200):d.ellipse([ox-90-52,300+165-52,ox-90+52,300+165+52],outline='black',width=2)
im.save('/tmp/claude-0/s/482401277063/scratchpad/kaap/film/pa_greep'+(sys.argv+[''])[1]+'.png')
