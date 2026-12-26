# kijkdier.py : snelle grijze voorvertoning van een vorm, van opzij, schuin en van voren
import sys;sys.path.insert(0,'/tmp/claude-0/s/482401277063/scratchpad/kaap/mens')
from dier import *
from PIL import Image
def plaat(v,t,N,az,el=8,br=960,ho=720,sch=300,mid=(.25,.75,0)):
    a,e=math.radians(az),math.radians(el);f=np.array([math.cos(e)*math.sin(a),math.sin(e),math.cos(e)*math.cos(a)]);r=np.cross([0,1.,0],f);r/=np.linalg.norm(r);u=np.cross(f,r);p=v-np.array(mid);X=(p@r)*sch+br/2;Y=ho/2-(p@u)*sch;Z=p@f;im=np.full((ho,br),-9.,F);co=np.zeros((ho,br),F);L=np.array([.35,.75,.55])@np.stack([r,u,f]);L/=np.linalg.norm(L);sh=np.clip(N@L,0,1)*.8+.16+.10*np.clip(N@u,0,1)
    # dichte puntenwolk per driehoek
    W3=[(i/k,j/k,1-(i+j)/k) for k in((3 if sch<600 else 7),) for i in range(k+1) for j in range(k+1-i)]
    for w in W3:
        x=(X[t]*w).sum(1).astype(int);y=(Y[t]*w).sum(1).astype(int);z=(Z[t]*w).sum(1);c=(sh[t]*w).sum(1);k=(x>=0)&(x<br)&(y>=0)&(y<ho);o=np.argsort(z[k]);xx,yy,zz,cc=x[k][o],y[k][o],z[k][o],c[k][o];b=zz>=im[yy,xx]-1e-4;im[yy[b],xx[b]]=zz[b];co[yy[b],xx[b]]=cc[b]
    return Image.fromarray((np.clip(np.where(im>-8,co,.93),0,1)*255).astype(np.uint8))
if __name__=='__main__':
    t0=time.time();v,q=rund_vorm(.009);V,T=v.net();N=v.normaal(V);print(len(V),len(T),round(time.time()-t0,1),'s')
    for z in(1,-1):
        b=q(.000,-.040,.086*z);P=[b,b+[-.02,-.005,.16*z],b+[.02,.05,.33*z],b+[.07,.19,.46*z],b+[.09,.36,.50*z]];hv,ht,hn,_=buis(P,[.037,.034,.028,.019,.007],ring=.03);T=np.concatenate([T,ht+len(V)]);V=np.concatenate([V,hv]);N=np.concatenate([N,hn])
        ov,ot,on,_=bol(q(.176,-.058,.0905*z),.0235);T=np.concatenate([T,ot+len(V)]);V=np.concatenate([V,ov]);N=np.concatenate([N,on])
    s=Image.new('L',(1920,1440));s.paste(plaat(V,T,N,0),(0,0));s.paste(plaat(V,T,N,42),(960,0));s.paste(plaat(V,T,N,90,mid=(0,.75,0)),(0,720));s.paste(plaat(V,T,N,20,10,sch=900,mid=(1.30,1.28,0)),(960,720));s.save('/tmp/claude-0/s/482401277063/scratchpad/kaap/film/volkvel.jpg',quality=90)
