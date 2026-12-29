# nieuwams.py UIT breedte samples STAND : beelden van Nieuw-Amsterdam / New York (nagebouwd naar de Castello-kaart)
from stad import *
def kerk(h0=6.3):
    """St. Nicolaaskerk in het fort (1642): natuursteen, ongeveer 52 bij 72 voet, twee kappen naast elkaar met eikenhouten spanen en een torentje ertussen (nagebouwd)"""
    H=huizen;b=H.Vorm();xa,xb,ya,yb=-12.6,4.7,-21.4,1.1;zg,zk=5.1,10.4;W=(xb-xa)/2;st=(.86,.82,.76)
    b.doos(xa,xa+.55,ya,yb,-.8,zg,H.STE,st);b.doos(xb-.55,xb,ya,yb,-.8,zg,H.STE,st)
    def raam_(as_,v,c,z0,z1,w,s):
        """hoog raam met ronde boog; as_ 'x': in een muur met vlak x=v, 'y': in een muur met vlak y=v; s = kant naar buiten"""
        pt=(lambda a,z,d:(v+s*d,c+a,z)) if as_=='x' else (lambda a,z,d:(c+a,v+s*d,z));boog=[(w/2*cos(q/10*pi),z1+w/2*sin(q/10*pi)) for q in range(11)];L=[(-w/2,z0),(w/2,z0)]+boog;keer=(s>0)==(as_=='x')
        for d,k,m,col in((.03,1.22,H.STE,(1.25,1.2,1.12)),(.06,1.,H.GLA,1.)):
            P=[pt(a*k,z0+(z-z0)*(1+(k-1)*.35)-(k-1)*.25,d) for a,z in L];b.veel(P if keer else P[::-1],m,col,(0,1,0) if as_=='x' else (1,0,0),(0,0,1))
        for a0,a1,z_0,z_1 in((-.035,.035,z0,z1+w/2*.98),(-w/2,w/2,z0+(z1-z0)*.33,z0+(z1-z0)*.33+.06),(-w/2,w/2,z0+(z1-z0)*.66,z0+(z1-z0)*.66+.06),(-w/2,w/2,z1,z1+.06)):P=[pt(a0,z_0,.09),pt(a1,z_0,.09),pt(a1,z_1,.09),pt(a0,z_1,.09)];b.veel(P if keer else P[::-1],H.HOU,.9,(0,1,0) if as_=='x' else (1,0,0),(0,0,1))
    for i in range(5):
        y=ya+2.5+i*4.35;raam_('x',xa,y,1.1,3.55,1.35,-1);raam_('x',xb,y,1.1,3.55,1.35,1)
    for k in(0,1):
        x0=xa+k*W;x1=x0+W;xm=(x0+x1)/2
        for y,s in((ya,-1),(yb,1)):
            b.doos(x0,x1,min(y,y-s*.55),max(y,y-s*.55),-.8,zg,H.STE,st);P=[(x0,y,zg),(x1,y,zg),(xm,y,zk+.1)];b.veel(P if s<0 else [P[1],P[0],P[2]],H.STE,st,(1,0,0),(0,0,1));Q=[(q[0],y-s*.55,q[2]) for q in P];b.veel([Q[1],Q[0],Q[2]] if s<0 else Q,H.STE,st,(1,0,0),(0,0,1));raam_('y',y,xm,1.3,4.4,1.7,s)
            if s>0 and k==0:b.doos(x1-1.1,x1+1.1,y-.02,y+.10,-.8,2.5,H.HOU,.45);b.doos(x1-1.35,x1-1.1,y-.02,y+.18,-.8,2.8,H.STE,1.2);b.doos(x1+1.1,x1+1.35,y-.02,y+.18,-.8,2.8,H.STE,1.2);b.doos(x1-1.35,x1+1.35,y-.02,y+.18,2.5,2.8,H.STE,1.2)
        for s in(-1,1):
            buiten=(k==0)==(s<0);xe=(x0-.38 if s<0 else x1+.38) if buiten else (x0 if s<0 else x1);ze=zg-(zk-zg)/(W/2)*.38 if buiten else zg;Y0,Y1=ya-.28,yb+.28;A_=[(xe,Y1,ze),(xe,Y0,ze),(xm,Y0,zk+.12),(xm,Y1,zk+.12)] if s<0 else [(xe,Y0,ze),(xe,Y1,ze),(xm,Y1,zk+.12),(xm,Y0,zk+.12)];b.vier(*A_,H.DAK,(lambda q:(q,q,q))(1. if s<0 else .94))
            if buiten:b.vier((xe,A_[0][1],ze-.14),(xe,A_[1][1],ze-.14),(xe,A_[1][1],ze),(xe,A_[0][1],ze),H.HOU,.7)
        b.doos(xm-.14,xm+.14,ya-.28,yb+.28,zk+.02,zk+.22,H.DAK,.72)
    # torentje met galmgaten en spits
    xm=xa+W;ym=-10.15;q=1.55;b.doos(xm-q,xm+q,ym-q,ym+q,zg,13.3,H.HOU,.86)
    for dx,dy in((1,0),(-1,0),(0,1),(0,-1)):
        for i in range(6):
            z=11.1+i*.29
            if dx:b.doos(xm+dx*q-.02,xm+dx*q+.05,ym-.62,ym+.62,z,z+.20,H.HOU,.16 if i%2==0 else .5)
            else:b.doos(xm-.62,xm+.62,ym+dy*q-.02,ym+dy*q+.05,z,z+.20,H.HOU,.16 if i%2==0 else .5)
    b.doos(xm-q-.18,xm+q+.18,ym-q-.18,ym+q+.18,13.2,13.38,H.HOU,.95,ond=1);r_=q+.30;top=(xm,ym,18.2);H4=[(xm-r_,ym-r_,13.38),(xm+r_,ym-r_,13.38),(xm+r_,ym+r_,13.38),(xm-r_,ym+r_,13.38)]
    for i in range(4):b.veel([H4[i],H4[(i+1)%4],top],H.DAK,.92,(1,0,0) if i%2==0 else (0,1,0),(0,0,1))
    b.doos(xm-.035,xm+.035,ym-.035,ym+.035,18.0,19.6,H.YZR,1.);b.doos(xm-.02,xm+.55,ym-.02,ym+.02,19.1,19.45,H.YZR,1.)
    o=bpy.data.objects.new('kerk',b.maak('kerk',H.mats('rood','spaan','grijs')));o.location=(0,0,h0);C().link(o);return o
def fortdelen(vl='WIC',t=0.,hoogte=1.,wind=(.88,.47)):
    A=lijst()
    fort_bouw()
    kerk();Hz=huizen
    for (x,y,w,d,h,a,mt,lk,z) in((-3.,10.9,9,16,5.8,0.,('rood','rood','grijs'),Hz.GROEN,31),(-37.,.4,9,33,4.4,0.,('rood','oud','grijs'),Hz.ROOD,33),(-26.5,22.8,7,11,5.,pi/2,('bruin','donker','grijs'),Hz.BRUIN,34),(-18.,-22.6,5,5.5,3.2,0.,('rood','donker','grijs'),Hz.GROEN,35)):
        o=bpy.data.objects.new('forthuis',Hz.huis(w=w,d=d,h=h,trap=0 if h<4 else 1,achter=1,luik=lk,zaad=z,verd=0).maak('forthuis%d'%z,Hz.mats(*mt)));o.location=(x,y,6.3);o.rotation_euler=(0,0,a+.03);C().link(o)
    # de zestien stukken op de bastions: echt kanon op rolpaard, op een lage houten bedding zodat de loop over de borstwering wijst
    L_=[o for o in laad(P+'cannon_01/cannon_01_4k.blend',lambda n:n.startswith('cannon_01') and 'ball' not in n)];b=Hz.Vorm();mdn=V((-20.7,1.2))
    for m in exemplaren(A[692]):
        p=V((m[0,3],m[1,3]));d=V((m[0,1],m[1,1]));d=d.normalized() if d.length>1e-6 else (p-mdn).normalized();d=d if d.dot(p-mdn)>0 else -d;a=atan2(d.y,d.x);p=p-d*1.0;R3=Matrix.Rotation(a,3,'Z')
        for j in range(8):b.doos(p.x-1.9,p.x+1.5,p.y-1.2+j*.30,p.y-1.2+j*.30+.28,10.75,11.42+.01*(j%2),Hz.HOU,(lambda q:(q,q*.86,q*.70))(.42+.05*(j%3)),rot=R3,om=V((p.x,p.y,11.)))
        MM=Matrix.Translation((p.x,p.y,11.42))@Matrix.Rotation(a+pi/2,4,'Z')@Matrix.Scale(1.25,4)
        for o in L_:q=bpy.data.objects.new('fortstuk',o.data);q.matrix_world=MM@Matrix.Translation(o.location);C().link(q)
    o=bpy.data.objects.new('bedding',b.maak('bedding',Hz.mats('rood','rood','bruin')));C().link(o)
    P_=punten(A[689]);mid=P_.mean(0);z0,z1=P_[:,2].min(),P_[:,2].max();bpy.ops.mesh.primitive_cylinder_add(radius=.17,depth=z1-z0,location=(mid[0],mid[1],(z0+z1)/2));bpy.context.active_object.data.materials.append(_hm())
    if vl:o=vlag(vl,10.5,6.6 if vl!='UNIE' else 6.4,t,0.,nx=60,ny=26);o.matrix_world=Matrix.Translation((mid[0],mid[1],z0+(z1-z0)*hoogte-.3))@Matrix.Rotation(atan2(wind[1],wind[0]),4,'Z')
def _hm():return huizen.mats()[3]
def molen(hoek=205.,stand=22.):
    """standerdmolen bij het noordwestelijke bastion (stond er rond 1660, naar de Castello-kaart); de wieken staan stil. Nagebouwd."""
    H=huizen;x,y=json.load(open(TX+'stad1660.json'))['molen'];x-=9.;y+=9.;G=Grond();z=float(G.hoogte(x,y));b=H.Vorm();h=.72
    for a in(0,90):R3=Matrix.Rotation(radians(a),3,'Z');b.doos(-3.6,3.6,-.22,.22,.2,.62,H.HOU,h,rot=R3)
    for a in(0,90,180,270):b.vier(*[tuple(Matrix.Rotation(radians(a),3,'Z')@V(q)) for q in((3.3,-.16,.6),(3.3,.16,.6),(.35,.16,3.5),(.35,-.16,3.5))],H.HOU,h);b.vier(*[tuple(Matrix.Rotation(radians(a),3,'Z')@V(q)) for q in((3.0,.16,.6),(3.0,-.16,.6),(.05,-.16,3.5),(.05,.16,3.5))],H.HOU,h*.7)
    b.doos(-.36,.36,-.36,.36,.4,5.2,H.HOU,h);RB=Matrix.Rotation(radians(hoek),3,'Z');Z=lambda p:tuple(RB@V(p));w,d,z0,z1,zk=2.15,2.9,4.1,9.6,11.6      # d = naar de wieken toe
    def vl(P_,m,k,u=(1,0,0),v=(0,0,1)):b.veel([Z(p) for p in P_],m,k,tuple(RB@V(u)),v)
    vl([(-d,-w,z0),(d,-w,z0),(d,-w,z1),(-d,-w,z1)],H.HOU,.95);vl([(d,w,z0),(-d,w,z0),(-d,w,z1),(d,w,z1)],H.HOU,.95)
    vl([(d,-w,z0),(d,w,z0),(d,w,z1),(d,0,zk),(d,-w,z1)],H.HOU,1.05,(0,1,0));vl([(-d,w,z0),(-d,-w,z0),(-d,-w,z1),(-d,0,zk),(-d,w,z1)],H.HOU,.9,(0,1,0));vl([(-d,w,z0),(d,w,z0),(d,-w,z0),(-d,-w,z0)],H.HOU,.5,(1,0,0),(0,1,0))
    for s in(-1,1):P_=[(-d-.3,s*(w+.25),z1-.22),(d+.3,s*(w+.25),z1-.22),(d+.3,0,zk+.12),(-d-.3,0,zk+.12)];vl(P_ if s<0 else [P_[1],P_[0],P_[3],P_[2]],H.DAK,.95,(1,0,0),(0,s*-.75,.66))
    vl([(-d-.02,-.55,z0+.1),(-d-.02,-1.35,z0+.1),(-d-.02,-1.35,z0+2.),(-d-.02,-.55,z0+2.)],H.HOU,.35,(0,1,0));o=bpy.data.objects.new('molenkast',b.maak('molenkast',H.mats('rood','spaan','grijs')));o.location=(x,y,z);C().link(o);hm=bpy.data.materials.get('ra') or eff('ra',(.13,.085,.05),.7);lh=foto('molenhout',('rough_wood_diff_4k.jpg','rough_wood_nor_gl_4k.jpg','rough_wood_rough_4k.jpg'),(.5,1.5),(1.05,.92,.74),(.6,1),1.,gen=1,hel=1.5,verz=.6);W3=lambda p:V((x,y,z))+RB@V(p)
    for s in(-.45,.45):C().link(stang(W3((-d,s,z0+.1)),W3((-d-5.4,s,.15)),.09,.09,lh,'trapboom'))
    for i in range(12):u=(i+.5)/12;q=V((-d-5.4*u,0,z0+.1-(z0-.05)*u));C().link(stang(W3(q+V((0,-.5,0))),W3(q+V((0,.5,0))),.05,.05,lh,'tree',S=6,K=1))
    C().link(stang(W3((-d,0,z0+.6)),W3((-d-7.8,0,.5)),.14,.10,lh,'staart'));as_=V((d+.75,0,9.1));C().link(stang(W3((d-.4,0,9.0)),W3(as_+V((.25,0,.03))),.22,.20,hm,'as'))
    for k in range(4):
        a=radians(stand+90*k);e=V((0,cos(a),sin(a)));n=V((0,-sin(a),cos(a)));C().link(stang(W3(as_),W3(as_+e*8.6),.13,.06,lh,'roede'))
        for i in range(15):r_=1.5+i*.50;C().link(stang(W3(as_+e*r_-n*.25),W3(as_+e*r_+n*1.55+V((.10,0,0))),.022,.018,lh,'heklat',S=5,K=1))
        for u in(.55,1.05,1.55):C().link(stang(W3(as_+e*1.5+n*u+V((.05+.03*u,0,0))),W3(as_+e*8.5+n*u+V((.05+.03*u,0,0))),.024,.020,lh,'zoom',S=5,K=1))
    return x,y
def rest():
    A=lijst()
    for i,n in((11,'hekken'),(24,'poort'),(25,'poort2'),(26,'kade'),(27,'brug'),(28,'brug'),(29,'brug'),(30,'steiger')):bouwdeel(A[i],n)
    r=A[23];P_=punten(r,0);F=pak(r,'ix',np.uint32).reshape(-1,3);o0=netje('paal',P_,F,foto('paal',('rough_wood_diff_4k.jpg','rough_wood_nor_gl_4k.jpg','rough_wood_rough_4k.jpg'),(.4,2.),(1.05,.92,.74),(.6,1),1.,hel=1.75,verz=.6),None,1);me=o0.data;C().unlink(o0)
    for m in exemplaren(r):o=bpy.data.objects.new('paal',me);o.matrix_world=Matrix(m)@Matrix.Diagonal((1.35,1.35,1.0,1));C().link(o)
def alles(vl='WIC',t=0.,ver=1,planten_=26000,fort=1,wind=(.88,.47),hoogte=1.):
    G=Grond();wl=lijnaf(json.load(open(TX+'stad1660.json'))['wal']);VRIJ_BOS.append(lambda x,y:wl(x,y)<17.)      # langs de stadswal blijft het open, zodat je hem ziet
    B=bomen.soorten();terrein();n=huizen_neer(G);rest();fort and fortdelen(vl,t,hoogte,wind);gras_rond(G);b=bos(G,B,ver);b+=ver_bos(G,B) if ver else 0;x,y=tuinen(B,planten_);p=planten(G,x,y,B['struik'][1],.22,.62) if planten_ else 0;mn=mensen();print('huizen',n,'mensen',mn,'bomen',b,'planten',p,flush=True);return G,B
STAND={'haven':((-95,-395,46),(95,20,8),35,'WIC'),'fort':((-215,-150,78),(-5,20,6),38,'UNIE'),'straat':((150,-150,46),(60,120,6),32,'WIC')}
if __name__=='__main__':
    U_=sys.argv[1];W=int(sys.argv[2]);SP=int(sys.argv[3]);st=sys.argv[4];p,q,l,vl=STAND[st];T=0.
    t0=time.time();sc=leeg();G,B=alles(vl);print('stad %.0f s'%(time.time()-t0),flush=True);hemel('kloppenheim_06_puresky_4k.hdr',float(sys.argv[5]) if len(sys.argv)>5 else 100,1.0);zon((.74,.36,-.40),5.2,(1,.76,.52),1.)
    co=camera(p,q,l);Z=golven.Zee(.45,7.5,radians(40),1.05,2);w=zee(co,Z,3.+T,W,W*9//16,zeemat(),kust=G.kust);SP_=[]
    if st=='haven':
        col,U,DO=pinas_vast('p',1.,1.);col2,U2,_=pinas_vast('q',0.,1.);zeildoek()
        for i,(x,y,k,c,u,vv) in enumerate([(-10,-262,28,col,U,'NL'),(150,-232,196,col2,U2,'NL'),(285,-170,40,col2,U2,'NL')]):M=zet(c,(x,y,-2.5),k,1.2);vlaggen(M,u,vv,(.8,.5),T,i*1.9);SP_.append(((x,y,0),k,1. if c is col else .25))
        boegwater(w,SP_)
    instel(U_,W,W*9//16,SP,.15,dr=4);heiig(5200,(.40,.47,.56));reken()
