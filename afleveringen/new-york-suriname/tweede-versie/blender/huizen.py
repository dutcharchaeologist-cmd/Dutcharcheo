# huizen.py : Hollandse huizen van rond 1660 in detail (nagebouwd): trapgevels met dekplaten, kruiskozijnen met luiken, pannendaken, schoorstenen, stoepen, houten huizen. Maten in meters, voorkant naar -y
from bl import *
BAK,PLK,DAK,HOU,GLA,STE,VRF,KAL,YZR=range(9)
class Vorm:
    def __init__(s):s.v=[];s.f=[];s.u=[];s.m=[];s.k=[]
    def vier(s,a,b,c,d,m,k=1.,uv=None,o=(0,0)):
        A,B,C_,D_=map(V,(a,b,c,d));w=(B-A).length;h=(D_-A).length;n=len(s.v);s.v+=[tuple(A),tuple(B),tuple(C_),tuple(D_)];s.f.append((n,n+1,n+2,n+3));s.u.append(uv or [(o[0],o[1]),(o[0]+w,o[1]),(o[0]+w,o[1]+h),(o[0],o[1]+h)]);s.m.append(m);s.k.append(k if hasattr(k,'__len__') else (k,k,k))
    def veel(s,P,m,k=1.,ux=(1,0,0),uy=(0,0,1),o=(0,0)):
        n=len(s.v);X,Y=V(ux),V(uy);s.v+=[tuple(p) for p in P];s.f.append(tuple(range(n,n+len(P))));s.u.append([(V(p).dot(X)+o[0],V(p).dot(Y)+o[1]) for p in P]);s.m.append(m);s.k.append(k if hasattr(k,'__len__') else (k,k,k))
    def doos(s,x0,x1,y0,y1,z0,z1,m,k=1.,ond=0,rot=None,om=(0,0,0)):
        p=lambda x,y,z:tuple(V(om)+rot@(V((x,y,z))-V(om))) if rot else (x,y,z);o=(random.random()*3,random.random()*3)
        s.vier(p(x0,y0,z0),p(x1,y0,z0),p(x1,y0,z1),p(x0,y0,z1),m,k,o=(x0+o[0]*(m not in(BAK,)),z0));s.vier(p(x1,y1,z0),p(x0,y1,z0),p(x0,y1,z1),p(x1,y1,z1),m,k,o=(x0,z0));s.vier(p(x1,y0,z0),p(x1,y1,z0),p(x1,y1,z1),p(x1,y0,z1),m,k,o=(y0,z0));s.vier(p(x0,y1,z0),p(x0,y0,z0),p(x0,y0,z1),p(x0,y1,z1),m,k,o=(y0,z0));s.vier(p(x0,y0,z1),p(x1,y0,z1),p(x1,y1,z1),p(x0,y1,z1),m,k,o=(x0,y0))
        if ond:s.vier(p(x0,y1,z0),p(x1,y1,z0),p(x1,y0,z0),p(x0,y0,z0),m,k,o=(x0,y0))
    def maak(s,naam,mats,bev=0):
        me=bpy.data.meshes.new(naam);me.from_pydata(s.v,[],s.f);uv=me.uv_layers.new(name='UVMap');i=0
        U=np.array([q for u in s.u for q in u],np.float32);uv.data.foreach_set('uv',U.ravel());ca=me.color_attributes.new('kleur','FLOAT_COLOR','CORNER');K=np.array([(*k,1) for k,u in zip(s.k,s.u) for _ in u],np.float32);ca.data.foreach_set('color',K.ravel())
        for m in mats:me.materials.append(m)
        me.polygons.foreach_set('material_index',s.m);me.update();me.validate();return me
def raam(b,x,y,z,w,h,luik=1,kk=(1,1,1),s=-1,open_=1,midden=1):
    """kruiskozijn in de voor- of achtergevel; s=-1 is voorgevel (naar -y)"""
    f=.11;Y=lambda d:(y+s*d);d0,d1=sorted((Y(-.05),Y(.07)))
    b.doos(x-w/2-f,x-w/2,d0,d1,z-f,z+h+f,HOU);b.doos(x+w/2,x+w/2+f,d0,d1,z-f,z+h+f,HOU);b.doos(x-w/2,x+w/2,d0,d1,z+h,z+h+f,HOU);a0,a1=sorted((Y(-.05),Y(.13)));b.doos(x-w/2-f-.04,x+w/2+f+.04,a0,a1,z-f-.03,z,HOU,ond=1)
    g=Y(.012);q=[(x-w/2,g,z),(x+w/2,g,z),(x+w/2,g,z+h),(x-w/2,g,z+h)];b.vier(*(q if s<0 else [q[1],q[0],q[3],q[2]]),GLA)
    e0,e1=sorted((Y(-.02),Y(.055)))
    if midden:b.doos(x-.05,x+.05,e0,e1,z,z+h,HOU)
    b.doos(x-w/2,x+w/2,e0,e1,z+h*.54,z+h*.54+.09,HOU)
    if luik:
        for t in (-1,1):
            lw=w/2*.96
            if open_:c=x+t*(w/2+f+lw/2+.03);l0,l1=sorted((Y(.02),Y(.075)))
            else:c=x+t*w/4;l0,l1=sorted((Y(.05),Y(.095)))
            b.doos(c-lw/2,c+lw/2,l0,l1,z-.02,z+h*.55,VRF,kk);p0,p1=sorted((Y(.07),Y(.10)));b.doos(c-lw/2+.02,c+lw/2-.02,p0,p1,z+h*.10,z+h*.15,YZR);b.doos(c-lw/2+.02,c+lw/2-.02,p0,p1,z+h*.42,z+h*.47,YZR)
def zijraam(b,y,x,z,w,h,s,kk,luik=1):
    f=.10;X=lambda d:x+s*d;d0,d1=sorted((X(-.05),X(.06)));b.doos(d0,d1,y-w/2-f,y+w/2+f,z-f,z,HOU,ond=1);b.doos(d0,d1,y-w/2-f,y+w/2+f,z+h,z+h+f,HOU);b.doos(d0,d1,y-w/2-f,y-w/2,z,z+h,HOU);b.doos(d0,d1,y+w/2,y+w/2+f,z,z+h,HOU);g=X(.012);q=[(g,y-w/2,z),(g,y+w/2,z),(g,y+w/2,z+h),(g,y-w/2,z+h)];b.vier(*(q if s>0 else [q[1],q[0],q[3],q[2]]),GLA);b.doos(*sorted((X(0),X(.05))),y-.04,y+.04,z,z+h,HOU)
    if luik:
        for t in(-1,1):b.doos(*sorted((X(.02),X(.07))),y+t*(w/2+f+w*.27)-w*.24,y+t*(w/2+f+w*.27)+w*.24,z,z+h*.95,VRF,kk)
def huis(w=6.5,d=10,h=4.8,soort='steen',dak=.62,trap=1,achter=0,luik=(.10,.16,.11),deur=None,hijs=0,schoor=1,verd=1,zaad=0,stoep=1,uitbouw=0,gevel=None):
    """soort: steen (baksteen met trapgevel) of hout (planken met windveren)"""
    random.seed(zaad*7+3);b=Vorm()
    if gevel:h,r=gevelmaat(gevel,w);dak=(r-h)/w;trap=0
    x,y=w/2,d/2;r=h+w*dak;mu=BAK if soort=='steen' else PLK;deur=deur or luik;kr=lambda:random.uniform(.9,1.08);g=kr()
    # plint en zijmuren (iets boller/scheef: oud werk)
    if mu==BAK:b.doos(-x-.07,x+.07,-y-.07,y+.07,-.6,.45,STE,.8)
    else:b.doos(-x-.05,x+.05,-y-.05,y+.05,-.6,.28,STE,.7)
    b.vier((x,-y,0),(x,y,0),(x,y,h),(x,-y,h),mu,g,o=(0,0));b.vier((-x,y,0),(-x,-y,0),(-x,-y,h),(-x,y,h),mu,g,o=(3,0))
    for s in(-1,1):
        Y=s*y;P=[(-x,Y,0),(x,Y,0),(x,Y,h),(0,Y,r),(-x,Y,h)];b.veel(P if s<0 else [P[1],P[0],P[4],P[3],P[2]],mu,g)
    # topgevels
    if gevel:
        F=gevel['punten'];H=w/gevel['b']*gevel['h'];t0,t1=-y-.12,-y+.24;P=[((a-.5)*w*1.02,q*H-.12) for a,q in F];b.veel([(a,t0,q) for a,q in P],9,1.);b.u[-1]=[(a,q) for a,q in F];b.veel([(a,t1,q) for a,q in P][::-1],mu,g)
        for i in range(len(P)):(a,q),(c,e)=P[i],P[(i+1)%len(P)];b.vier((a,t1,q),(c,t1,e),(c,t0,e),(a,t0,q),BAK if mu==BAK else HOU,.9)
    for s in ((-1,1) if achter else (-1,)):
        if not trap:continue
        t=.36;ya,yb=sorted((s*(y+.04),s*(y+.04-t)));n=6 if w<8 else 8;z1=h*.93;zt=r+.65;hh=(zt-z1)/n;b.doos(-x-.05,x+.05,ya,yb,.45,z1,BAK,g)
        for i in range(n):
            hw=(x+.05)*(1-(i+.30)/n);z0=z1+i*hh;b.doos(-hw,hw,ya,yb,z0,z0+hh,BAK,g);c=.06;nh=(x+.05)*(1-(i+1.30)/n) if i<n-1 else .42
            for q in(-1,1):b.doos(*sorted((q*(hw+c),q*(nh+.005))),ya-c,yb+c,z0+hh+.002,z0+hh+.085,STE,ond=1)
        b.doos(-.42,.42,ya,yb,zt,zt+.62,BAK,g);b.doos(-.52,.52,ya-.08,yb+.08,zt+.62,zt+.74,STE,ond=1)
        for q in (h-.25,h*.52):# muurankers
            for a in(-.80,-.27,.27,.80):b.doos(a*x-.035,a*x+.035,*sorted((s*(y+.04),s*(y+.10))),q-.28,q+.28,YZR)
        for z in(h*.98,):b.doos(-x-.09,x+.09,*sorted((s*(y+.02),s*(y+.11))),z-.05,z+.05,STE,ond=1)
    if not trap:# windveren
        for s in((1,) if gevel else (-1,1)):
            for t in(-1,1):A=V((t*(x+.34),s*(y+.30),h-.34*dak*2+.10));B=V((0,s*(y+.30),r+.16));q=V((0,0,.26));e=V((0,-s*.05,0));p=[A,B,B+q,A+q];p=p if s*t<0 else [p[1],p[0],p[3],p[2]];b.vier(*p,HOU,.9);b.vier(*[z_+e for z_ in (p[1],p[0],p[3],p[2])],HOU,.9)
        if not gevel:b.doos(-x-.03,x+.03,-y-.05,-y+.02,h-.05,h+.09,HOU)
    # dak: licht doorgezakt en met dikte
    ov,dy=.34,.34*dak*2;ye=y-.30 if trap else y+.30;ya_=-(y-.20) if (trap or gevel) else -(y+.30);yb_=(y-.30) if (trap and achter) else (y+.30);nx,ny=6,10
    for t in(-1,1):
        L=hypot(x+ov,r-h+dy);G=[]
        for i in range(ny+1):
            yy=ya_+(yb_-ya_)*i/ny;rij=[]
            for j in range(nx+1):q=j/nx;zak=.10*sin(pi*q)*(.6+.4*sin(i*1.7+zaad))+.05*sin(pi*i/ny);rij.append((t*(x+ov)*(1-q),yy,h-dy+(r-h+dy)*q-zak+.13+.02*noise.noise(V((yy,q*4,zaad)))))
            G.append(rij)
        for i in range(ny):
            for j in range(nx):
                p=[G[i][j],G[i+1][j],G[i+1][j+1],G[i][j+1]];a0,a1=(i/ny)*(yb_-ya_),((i+1)/ny)*(yb_-ya_);c0,c1=j/nx*L,(j+1)/nx*L;u=[(a0,c0),(a1,c0),(a1,c1),(a0,c1)]
                if t<0:p=p[::-1];u=u[::-1]
                b.vier(*p,DAK,1.,uv=u)
        # dikte aan de voet, en gootplank
        for i in range(ny):p=[G[i][0],G[i+1][0]];q=[(a[0],a[1],a[2]-.13) for a in p];o=[q[0],q[1],p[1],p[0]];b.vier(*(o if t>0 else [o[1],o[0],o[3],o[2]]),HOU,.75)
        b.doos(*sorted((t*(x+ov-.02),t*(x+.02))),ya_,yb_,h-dy-.05,h-dy+.03,HOU,.8,ond=1)
        for e,yy in((0,ya_),(1,yb_)):
            for j in range(nx):p=[G[-e][j],G[-e][j+1]] if e else [G[0][j],G[0][j+1]];q=[(a[0],a[1],a[2]-.13) for a in p];o=[q[0],q[1],p[1],p[0]];b.vier(*(o if (t<0)==(e==0) else [o[1],o[0],o[3],o[2]]),HOU,.75)
    # nokvorsten
    n=int((yb_-ya_)/.42)
    for i in range(n):
        y0=ya_+(yb_-ya_)*i/n;y1=ya_+(yb_-ya_)*(i+.96)/n;zz=r+.12-.05*sin(pi*(i+.5)/n)
        pr=[(-.17,-.08),(-.10,.05),(0,.09),(.10,.05),(.17,-.08)]
        for (a,c),(e,f) in zip(pr,pr[1:]):b.vier((a,y0,zz+c),(e,y0,zz+f),(e,y1,zz+f),(a,y1,zz+c),DAK,.72,uv=[(0,0),(.15,0),(.15,.4),(0,.4)])
    # schoorstenen
    if schoor:
        for (cy,cw) in ([(y-1.5,.52)] if not achter else [(y*.45,.52)])+([(-y*.35,.45)] if zaad%4==1 else []):
            top=r+1.25+.25*(zaad%3);b.doos(-cw+.1,cw+.1,cy-cw,cy+cw,r-1.1,top,BAK,(.62,.56,.54));b.doos(-cw+.02,cw+.18,cy-cw-.08,cy+cw+.08,top,top+.14,STE,.8,ond=1);b.doos(-cw+.18,cw+.02,cy-cw+.08,cy+cw-.08,top+.14,top+.34,YZR,.7)
    # deur, stoep, luifel
    dx=x*.0 if w<5.6 else random.choice([-.0,-.32,.32])*x;dw=.56;dk=tuple(c*.85 for c in deur);Yf=-y-(.04 if trap else .0)
    if not gevel:b.doos(dx-dw-.12,dx+dw+.12,Yf-.10,Yf+.05,.12,2.95,HOU);b.doos(dx-dw,dx+dw,Yf-.135,Yf,.20,1.18,VRF,dk);b.doos(dx-dw,dx+dw,Yf-.135,Yf,1.21,2.25,VRF,dk);b.vier((dx-dw,Yf-.112,2.36),(dx+dw,Yf-.112,2.36),(dx+dw,Yf-.112,2.84),(dx-dw,Yf-.112,2.84),GLA);b.doos(dx+dw-.16,dx+dw-.09,Yf-.17,Yf-.13,1.05,1.12,YZR)
    if gevel:dx=0;Yf=-y-.12
    if stoep and not gevel:b.doos(dx-1.15,dx+1.15,Yf-1.25,Yf,-.4,.20,STE,.9);b.doos(dx-.8,dx+.8,Yf-1.65,Yf-1.25,-.4,.05,STE,.85);[b.doos(dx+t*1.02-.09,dx+t*1.02+.09,Yf-1.2,Yf-.05,.20,.62,HOU,.8) for t in(-1,1)]
    if zaad%3!=1 and not gevel:
        z=3.02;b.vier((dx-1.35,Yf-1.0,z),(dx+1.35,Yf-1.0,z),(dx+1.35,Yf,z+.38),(dx-1.35,Yf,z+.38),PLK,.8);b.vier((dx+1.35,Yf-1.0,z-.05),(dx-1.35,Yf-1.0,z-.05),(dx-1.35,Yf,z+.33),(dx+1.35,Yf,z+.33),PLK,.6);[b.doos(dx+t*1.2-.04,dx+t*1.2+.04,Yf-.8,Yf-.0,z-.10,z,HOU) for t in(-1,1)]
    # ramen
    rw=min(1.25,w*.17)
    pl=[q for q in (-x*.60,0.,x*.60) if abs(q-dx)>1.35+rw*.3] if abs(dx)>.1 or w>8 else [-x*.60,x*.60]
    for q in ([] if gevel else pl):raam(b,q,Yf,.95,rw,min(1.85,h*.40),1,luik,-1,random.random()<.85)
    if verd and h>4.0 and not gevel:
        for q in((-x*.52,0,x*.52) if w>6.2 else(-x*.42,x*.42)):raam(b,q,Yf,h*.68,rw*.80,min(1.25,h*.26),0,luik,-1,1,0)
    if not gevel:raam(b,0,Yf,h+.75,rw*.75,.95,1 if hijs else 0,luik,-1,1,0)
    if r-h>3.3 and not gevel:raam(b,0,Yf,h+2.45,.5,.55,0,luik,-1,1,0)
    if achter:
        for q in(-x*.5,x*.5):raam(b,q,y+.04,1.0,rw,min(1.7,h*.38),1,luik,1)
        raam(b,0,y+.04,h+.7,rw*.7,.9,0,luik,1,1,0)
    for s in(-1,1):
        for q in(-.26,.20):zijraam(b,q*d+.4*random.random(),s*x,1.15,.85,1.25,s,luik,random.random()<.7)
    if hijs and not gevel:b.doos(-.09,.09,-y-1.45,-y+.2,r-.62,r-.42,HOU,.6,ond=1);b.doos(-.015,.015,-y-1.32,-y-1.29,r-1.9,r-.6,YZR);b.doos(-.07,.07,-y-1.37,-y-1.23,r-2.1,r-1.9,YZR)
    if uitbouw:# houten schuurtje achter
        a=x*.62;L=2.6;b.vier((a,y,0),(a,y+L,0),(a,y+L,1.9),(a,y,2.7),PLK,.8);b.vier((-a,y+L,0),(-a,y,0),(-a,y,2.7),(-a,y+L,1.9),PLK,.8);b.vier((a,y+L,0),(-a,y+L,0),(-a,y+L,1.9),(a,y+L,1.9),PLK,.8);b.vier((-a-.2,y+L+.25,1.85),(-a-.2,y,2.80),(a+.2,y,2.80),(a+.2,y+L+.25,1.85),PLK,.65)
        b.vier((a+.2,y+L+.25,1.85),(a+.2,y,2.80),(-a-.2,y,2.80),(-a-.2,y+L+.25,1.85),PLK,.65)
    # regenton
    if zaad%2:
        cx,cy,cr=x+.45,-y+.7,.34;S=10;R_=[(.0,.86),(.45,1.),(.95,.86)]
        for (z0,q0),(z1,q1) in zip(R_,R_[1:]):
            for i in range(S):a0,a1=i/S*tau,(i+1)/S*tau;b.vier((cx+cr*q0*cos(a0),cy+cr*q0*sin(a0),z0-.1),(cx+cr*q0*cos(a1),cy+cr*q0*sin(a1),z0-.1),(cx+cr*q1*cos(a1),cy+cr*q1*sin(a1),z1-.1),(cx+cr*q1*cos(a0),cy+cr*q1*sin(a0),z1-.1),HOU,.55)
        b.veel([(cx+cr*.80*cos(i/S*tau),cy+cr*.80*sin(i/S*tau),.80) for i in range(S)],YZR,.4,(1,0,0),(0,1,0))
    return b
import json as _j
HF=D+'hf/';_K=None
def knip():
    global _K
    if _K is None:_K=_j.load(open(HF+'knip.json'))
    return _K
def gevelmaat(g,w):
    """goothoogte en nokhoogte die achter deze gevel passen"""
    import cv2
    H=w/g['b']*g['h'];m=np.zeros((600,500),np.uint8);cv2.fillPoly(m,[np.array([(a*480+10,(1-q)*598+1) for a,q in g['punten']],np.int32)],1);hw=m.sum(1)[::-1]/480.;ys=(np.arange(600)+.5)/600*H;v=np.nonzero(hw>.955)[0];h=min(ys[v[-1]] if len(v) else H*.5,H*.62);k=(ys>h+.35)&(ys<H*.90)&(hw>.16);r=h+(np.percentile((ys[k]-h)/np.maximum(1-hw[k],.05),12) if k.any() else H*.4);return float(h),float(min(max(r-.05,h+w*.38),H-.25))
def gevelmat(g):
    n='foto_'+g['naam']
    if n in bpy.data.materials:return bpy.data.materials[n]
    m=bpy.data.materials.new(n);N,L,b=knopen(m);t=N.new('ShaderNodeTexImage');t.image=img(HF+g['naam']);t.extension='EXTEND';h=N.new('ShaderNodeHueSaturation');h.inputs['Value'].default_value=.94;h.inputs['Saturation'].default_value=1.12;L.new(t.outputs[0],h.inputs['Color']);L.new(h.outputs[0],b.inputs['Base Color']);bw=N.new('ShaderNodeRGBToBW');L.new(t.outputs[0],bw.inputs[0]);mr=N.new('ShaderNodeMapRange');mr.inputs[1].default_value=.012;mr.inputs[2].default_value=.05;mr.inputs[3].default_value=.12;mr.inputs[4].default_value=.92;L.new(bw.outputs[0],mr.inputs[0]);L.new(mr.outputs[0],b.inputs['Roughness']);bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.45;bp.inputs['Distance'].default_value=.05;L.new(bw.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal']);return m
def fm(n):return (n+'_diff_2k.jpg',n+'_nor_gl_2k.jpg',n+'_rough_2k.jpg')
_m={}
def mats(steen='rood',dak='rood',hout='grijs'):
    """materiaalset voor een huis; elk materiaal wordt maar een keer gemaakt"""
    def g(k,f):
        if k not in _m:_m[k]=f()
        return _m[k]
    st={'rood':lambda:foto('b_rood',fm('medieval_red_brick'),(.5,.5),(.98,.70,.58),(.55,1),1.3,rand=1.,hel=1.12,verz=1.05),'geel':lambda:foto('b_geel',fm('yellow_brick'),(.5,.5),(.98,.90,.78),(.6,1),1.3,rand=1.,hel=1.05,verz=.9),'bruin':lambda:foto('b_bruin',fm('medieval_red_brick'),(.5,.5),(.80,.64,.56),(.55,1),1.3,rand=1.,hel=.98,verz=.85)}[steen]
    dk={'rood':lambda:foto('d_rood',fm('roof_09'),(.25*1.15,.25*1.15),(1.12,.58,.36),(.5,1),1.6,rand=1.,hel=.98,verz=1.35),'oud':lambda:foto('d_oud',fm('ceramic_roof_01'),(1/3.5*1.1,1/3.5*1.1),(1.02,.66,.46),(.5,1),1.5,rand=1.,hel=.92,verz=1.15),'grijs':lambda:foto('d_grijs',fm('grey_roof_tiles'),(.36,.36),(.95,.97,1.02),(.4,.95),1.5,rand=1.,hel=1.5,verz=.6),'donker':lambda:foto('d_donker',fm('roof_tiles_14'),(.62,.62),(1.05,.80,.70),(.5,1),1.5,rand=1.,hel=1.3,verz=1.1),'spaan':lambda:foto('d_spaan',fm('grey_roof_tiles'),(.42,.42),(.80,.68,.56),(.55,1),1.5,rand=1.,hel=1.25,verz=.75),'riet':lambda:foto('d_riet',fm('thatch_roof_angled'),(.9,.9),(1.0,.86,.66),(.8,1),1.4,rand=1.,hel=1.5,verz=.7)}[dak]
    ho={'grijs':lambda:foto('p_grijs',fm('weathered_plank_siding'),(.60,.60),(1.10,.98,.84),(.6,1),1.3,rand=1.,hel=2.3,verz=.75),'bruin':lambda:foto('p_bruin',fm('weathered_plank_siding'),(.60,.60),(1.0,.80,.60),(.6,1),1.3,rand=1.,hel=1.5,verz=1.),'licht':lambda:foto('p_licht',fm('raw_plank_wall'),(.55,.55),(.95,.86,.74),(.6,1),1.,rand=1.,hel=.95,verz=.6)}[hout]
    glas=lambda:eff('glas',(.022,.028,.030),.08,0.,Specular_IOR_Level=.8)
    return [g('b'+steen,st),g('p'+hout,ho),g('d'+dak,dk),g('kozijn',lambda:foto('kozijn',('rough_wood_diff_4k.jpg','rough_wood_nor_gl_4k.jpg','rough_wood_rough_4k.jpg'),(.6,.6),(1.55,1.42,1.18),(.5,.95),.5,rand=1.,hel=1.6,verz=.4)),g('glas',glas),g('steen',lambda:foto('steen',fm('old_stone_wall'),(.5,.5),(1.25,1.18,1.05),(.6,1),.6,rand=1.,hel=1.5,verz=.5)),g('verf',lambda:foto('verf',('rough_wood_diff_4k.jpg','rough_wood_nor_gl_4k.jpg','rough_wood_rough_4k.jpg'),(.7,.7),(2.6,2.6,2.6),(.35,.85),.5,rand=1.,hel=1.7,verz=0.)),g('kalk',lambda:eff('kalk',(.60,.55,.46),.95)),g('yzer',lambda:eff('yzer',(.035,.032,.030),.6,.3))]
GROEN=(.10,.17,.12);ROOD=(.30,.055,.035);BLAUW=(.10,.15,.22);OKER=(.42,.26,.09);BRUIN=(.17,.10,.06)
def fotohuizen():
    """huizen met een gevel uit de afbeeldingen, per soort"""
    K=knip();A,B_=K['gevels'],K['houten'];Z={0:[(A[0],'steen',('rood','rood','grijs'),GROEN),(A[2],'steen',('rood','oud','grijs'),OKER),(A[3],'steen',('rood','rood','bruin'),GROEN)],1:[(B_[0],'hout',('rood','riet','grijs'),BRUIN),(B_[6],'hout',('rood','oud','grijs'),BRUIN),(B_[5],'steen',('rood','rood','grijs'),BRUIN)],2:[(A[1],'steen',('geel','rood','grijs'),ROOD),(A[4],'steen',('geel','oud','grijs'),OKER),(A[6],'steen',('geel','rood','bruin'),ROOD)],3:[(B_[4],'hout',('rood','riet','grijs'),BRUIN),(B_[6],'hout',('rood','riet','grijs'),BRUIN),(B_[0],'hout',('rood','rood','grijs'),BRUIN)],4:[(A[5],'steen',('rood','donker','grijs'),GROEN),(A[7],'steen',('bruin','grijs','grijs'),GROEN),(B_[2],'steen',('rood','grijs','grijs'),BRUIN),(B_[7],'steen',('rood','rood','grijs'),BRUIN)],5:[(B_[1],'hout',('rood','donker','bruin'),BRUIN),(B_[3],'hout',('rood','rood','bruin'),BRUIN),(B_[2],'steen',('rood','rood','grijs'),BRUIN)]};R={}
    for k,l in Z.items():
        R[k]=[]
        for i,(g,so,mt,lk) in enumerate(l):me=huis(w=6.5,d=10,soort=so,luik=lk,zaad=60+k*5+i,gevel=g,schoor=0 if g['naam'] in('houten_0.jpg','houten_5.jpg','houten_6.jpg') else 1,uitbouw=(i==1)).maak('fotohuis_%d%d'%(k,i),mats(*mt)+[gevelmat(g)]);R[k].append(me)
    return R
def reeks(foto_=1):
    """de vaste reeks huizen waaruit de stad bestaat; sleutel = soort uit de plattegrond (0..5), elk met een paar varianten"""
    R={0:[dict(luik=GROEN,zaad=1),dict(luik=ROOD,zaad=2,w=6.5),dict(luik=BLAUW,zaad=4,uitbouw=1)],1:[dict(soort='hout',trap=0,luik=ROOD,zaad=5),dict(soort='hout',trap=0,luik=GROEN,zaad=6,uitbouw=1),dict(soort='hout',trap=0,luik=OKER,zaad=7)],2:[dict(luik=ROOD,zaad=8),dict(luik=GROEN,zaad=9,uitbouw=1),dict(luik=BRUIN,zaad=10)],3:[dict(soort='hout',trap=0,h=3.6,verd=0,luik=GROEN,zaad=11),dict(soort='hout',trap=0,h=3.6,verd=0,luik=BLAUW,zaad=12,uitbouw=1),dict(soort='hout',trap=0,h=3.6,verd=0,luik=BRUIN,zaad=13)],4:[dict(achter=1,luik=GROEN,zaad=14),dict(achter=1,luik=OKER,zaad=15),dict(achter=1,luik=ROOD,zaad=16)],5:[dict(h=6.2,achter=1,hijs=1,luik=GROEN,dak=.66,zaad=17),dict(h=6.2,achter=1,hijs=1,luik=ROOD,dak=.66,zaad=18),dict(h=6.2,achter=1,hijs=1,luik=BRUIN,dak=.66,zaad=19)]}
    Q={0:[('rood','rood','grijs'),('rood','oud','bruin'),('bruin','rood','grijs')],1:[('rood','riet','grijs'),('bruin','oud','bruin'),('rood','riet','licht')],2:[('geel','rood','grijs'),('geel','donker','bruin'),('geel','oud','grijs')],3:[('rood','rood','licht'),('bruin','riet','grijs'),('rood','riet','bruin')],4:[('bruin','grijs','grijs'),('rood','grijs','bruin'),('bruin','donker','grijs')],5:[('rood','donker','grijs'),('bruin','rood','grijs'),('rood','grijs','bruin')]}
    U={k:[huis(**{**dict(w=6.5,d=10,h=4.8),**p}).maak('huis_%d%d'%(k,i),mats(*Q[k][i])) for i,p in enumerate(v)] for k,v in R.items()};X=fotohuizen() if foto_ else {}
    return {k:[q for paar in zip(X[k],v) for q in paar]+X[k][len(v):] for k,v in U.items()} if foto_ else U
if __name__=='__main__':
    sc=leeg();R=reeks();i=0
    for k in(0,2,1,5,3,4):
        for j in(0,2):o=bpy.data.objects.new('h',R[k][j]);C().link(o);o.location=(i%6*9.2-23,0 if i<6 else 26,0);o.rotation_euler=(0,0,0 if i<6 else 0);i+=1
    print({n.name:len(n.polygons) for n in bpy.data.meshes if n.name.startswith('huis')});bpy.ops.mesh.primitive_plane_add(size=400);bpy.context.active_object.data.materials.append(foto('zand',fm('grass_path_2'),(200,200),(1.0,.9,.75),(.8,1),1.,hel=1.0));hemel('kloppenheim_06_puresky_4k.hdr',215,1.0);zon((.72,.45,-.45),4.2,(1,.80,.58),1.);camera((-8,-34,9.5),(-1,0,4.6),32);instel(D+'uit/h1.png',1280,720,int(sys.argv[1]) if len(sys.argv)>1 else 20,.3);reken()
