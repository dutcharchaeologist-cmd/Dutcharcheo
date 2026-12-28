# nieuwams.py UIT breedte samples STAND : beelden van Nieuw-Amsterdam / New York (nagebouwd naar de Castello-kaart)
from stad import *
def fortdelen(vl='WIC',t=0.,hoogte=1.,wind=(.88,.47)):
    A=lijst()
    fort_bouw()
    bouwdeel(A[684],'fort684');Hz=huizen
    for (x,y,w,d,h,a,mt,lk,z) in((-3.,10.9,9,16,5.8,0.,('rood','rood','grijs'),Hz.GROEN,31),(-37.,.4,9,33,4.4,0.,('rood','oud','grijs'),Hz.ROOD,33),(-26.5,22.8,7,11,5.,pi/2,('bruin','donker','grijs'),Hz.BRUIN,34),(-18.,-22.6,5,5.5,3.2,0.,('rood','donker','grijs'),Hz.GROEN,35)):
        o=bpy.data.objects.new('forthuis',Hz.huis(w=w,d=d,h=h,trap=0 if h<4 else 1,achter=1,luik=lk,zaad=z,verd=0).maak('forthuis%d'%z,Hz.mats(*mt)));o.location=(x,y,6.3);o.rotation_euler=(0,0,a+.03);C().link(o)
    zw=eff('kanonijzer',(.030,.029,.028),.45,.6)
    for i,mt in((692,zw),(693,_hm())):
        r=A[i];P_=punten(r,0);F=pak(r,'ix',np.uint32).reshape(-1,3);o0=netje('stuk',P_,F,mt,None,1);me=o0.data;C().unlink(o0)
        for m in exemplaren(r):o=bpy.data.objects.new('stuk',me);o.matrix_world=Matrix(m);C().link(o)
    P_=punten(A[689]);mid=P_.mean(0);z0,z1=P_[:,2].min(),P_[:,2].max();bpy.ops.mesh.primitive_cylinder_add(radius=.17,depth=z1-z0,location=(mid[0],mid[1],(z0+z1)/2));bpy.context.active_object.data.materials.append(_hm())
    if vl:o=vlag(vl,10.5,6.6 if vl!='UNIE' else 6.4,t,0.,nx=60,ny=26);o.matrix_world=Matrix.Translation((mid[0],mid[1],z0+(z1-z0)*hoogte-.3))@Matrix.Rotation(atan2(wind[1],wind[0]),4,'Z')
def _hm():return huizen.mats()[3]
def rest():
    A=lijst()
    for i,n in((11,'hekken'),(24,'poort'),(25,'poort2'),(26,'kade'),(27,'brug'),(28,'brug'),(29,'brug'),(30,'steiger')):bouwdeel(A[i],n)
    r=A[23];P_=punten(r,0);F=pak(r,'ix',np.uint32).reshape(-1,3);o0=netje('paal',P_,F,foto('paal',('rough_wood_diff_4k.jpg','rough_wood_nor_gl_4k.jpg','rough_wood_rough_4k.jpg'),(.4,2.),(1.0,.86,.66),(.6,1),1.,hel=1.5,verz=.7),None,1);me=o0.data;C().unlink(o0)
    for m in exemplaren(r):o=bpy.data.objects.new('paal',me);o.matrix_world=Matrix(m);C().link(o)
def alles(vl='WIC',t=0.,ver=1,planten_=26000,fort=1,wind=(.88,.47),hoogte=1.):
    G=Grond();B=bomen.soorten();terrein();n=huizen_neer(G);rest();fort and fortdelen(vl,t,hoogte,wind);b=bos(G,B,ver);b+=ver_bos(G,B) if ver else 0;x,y=tuinen(B,planten_);p=planten(G,x,y,B['struik'][1],.22,.62) if planten_ else 0;mn=mensen();print('huizen',n,'mensen',mn,'bomen',b,'planten',p,flush=True);return G,B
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
