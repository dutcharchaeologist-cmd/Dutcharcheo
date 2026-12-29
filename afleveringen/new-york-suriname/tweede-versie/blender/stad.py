# stad.py : Nieuw-Amsterdam rond 1660 in Blender. Zelfde plattegrond, huizen, bomen en kust als onze stad uit de film (naar de Castello-kaart), nu met detailhuizen, echte bomen, tuinen, een graszodenfort en fotomateriaal. 1 eenheid = 1 meter, +x oost, +y noord
from bl import *
import json,glob,huizen,bomen
from huizen import fm
Q=D+'stad3d/';TX=((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'tex/')
_L=None
def lijst():
    global _L,_B
    if _L is None:_L=json.load(open(Q+'lijst.json'));_B=np.concatenate([np.fromfile(f,np.uint8) for f in sorted(glob.glob(Q+'deel*.bin'))])
    return _L
def pak(r,k,t=np.float32):p,n=r['pl'][k];return np.frombuffer(_B[p:p+4*n].tobytes(),t)
def punten(r,wereld=1):
    P=pak(r,'position').reshape(-1,3).astype(np.float64)
    if wereld:M=np.array(r['mw']).reshape(4,4).T;P=P@M[:3,:3].T+M[:3,3]
    return np.stack([P[:,0],-P[:,2],P[:,1]],1)*100
KM=np.array([[1,0,0,0],[0,0,-1,0],[0,1,0,0],[0,0,0,1.]])
def exemplaren(r,schaal100=1):
    """plek van elk exemplaar als Blender-matrix"""
    I=pak(r,'im').reshape(-1,4,4).transpose(0,2,1).astype(np.float64);W=np.array(r['mw']).reshape(4,4).T;I=W@I;I[:,:3,3]*=100
    if not schaal100:I[:,:3,:3]*=100
    U=KM@I@np.linalg.inv(KM);return U
def netje(naam,P,F,mat=None,uv=None,glad=1,at=None):
    me=bpy.data.meshes.new(naam);n=len(P);me.vertices.add(n);me.vertices.foreach_set('co',P.astype(np.float32).ravel());k=F.shape[1];m=len(F);me.loops.add(m*k);me.loops.foreach_set('vertex_index',F.astype(np.int32).ravel());me.polygons.add(m);me.polygons.foreach_set('loop_start',np.arange(0,m*k,k,dtype=np.int32));me.polygons.foreach_set('use_smooth',np.full(m,bool(glad)));me.update()
    if uv is not None:me.uv_layers.new(name='UVMap').data.foreach_set('uv',uv[F.ravel()].astype(np.float32).ravel())
    for a,v in (at or {}).items():me.attributes.new(a,'FLOAT','POINT').data.foreach_set('value',v.astype(np.float32))
    if mat:me.materials.append(mat)
    o=bpy.data.objects.new(naam,me);C().link(o);return o
# ---- hoogte en afstand tot de kust als rooster (voor bomen, golven en schuim)
def kustglad(H,D,X):
    """geeft hoogte en kustafstand terug met een vloeiende waterlijn en een zachte strandhelling (de afstand sprong per roosterstap van -3 naar +3 m)"""
    import cv2
    st=lambda a:np.clip(a,0,1)**2*(3-2*np.clip(a,0,1));g=lambda a,s_=3.:cv2.GaussianBlur(a.astype(np.float32),(0,0),s_);D0=D;D=g(D,1.7);m=(D>15).astype(np.float32);gm=g(m);zs=np.where(gm>.002,g(H*m)/np.maximum(gm,1e-3),np.maximum(H,0));t=st((D-3)/14);zn=.15*D*(1-t)+zs*t;zn=np.where(D<0,.15*D+(H-.15*D)*st((-D-5)/9),np.where(D>20,H,np.where(D>17,zs+(H-zs)*(D-17)/3,zn)));wx=1-st((X-20)/25);return H*(1-wx)+zn*wx,D0*(1-wx)+D*wx
VRIJ_BOS=[];VRIJ_HUIS=[]      # zones (functies van x,y) die vrij blijven van bomen en planten, of van huizen
def lijnaf(L):
    """functie die de afstand tot een gebroken lijn geeft"""
    def f(x,y):
        x=np.asarray(x,float);y=np.asarray(y,float);d=np.full(x.shape,1e9)
        for (ax,ay),(bx,by) in zip(L,L[1:]):dx,dy=bx-ax,by-ay;t=np.clip(((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy+1e-9),0,1);d=np.minimum(d,np.hypot(x-ax-t*dx,y-ay-t*dy))
        return d
    return f
def fortaf():
    """afstand tot de fortwal; binnen het fort negatief"""
    import cv2;F=np.array(json.load(open(TX+'stad1660.json'))['fort'],np.float32).reshape(-1,1,2);return np.vectorize(lambda x,y:-cv2.pointPolygonTest(F,(float(x),float(y)),True))
class Grond:
    def __init__(s):
        A=lijst();s.R=[]
        for i,(x0,y0,st,nx,ny) in enumerate(((-760,-760,3.,601,667),(-1400,-2600,12.,500,460),(-7000,-9000,60.,300,330))):
            r=A[i];P=pak(r,'position').reshape(-1,3);H=P[:,1].reshape(ny,nx)*100;Dd=pak(r,'aD').reshape(ny,nx);H,Dd=kustglad(H,Dd,P[:,0].reshape(ny,nx)*100) if i==0 else (H,Dd);s.R.append((x0,y0,st,nx,ny,H[::-1],Dd[::-1]))
    def _p(s,x,y,w):
        x=np.asarray(x,float);y=np.asarray(y,float);uit=np.full(x.shape,-200. if w==6 else -6.);
        for x0,y0,st,nx,ny,H,Dd in s.R[::-1]:
            A=(H,Dd)[w-5];i=(x-x0)/st;j=(y-y0)/st;ok=(i>1)&(j>1)&(i<nx-2)&(j<ny-2);a=np.clip(i,0,nx-2).astype(int);b=np.clip(j,0,ny-2).astype(int);u=np.clip(i-a,0,1);v=np.clip(j-b,0,1);q=(A[b,a]*(1-u)+A[b,a+1]*u)*(1-v)+(A[b+1,a]*(1-u)+A[b+1,a+1]*u)*v;uit=np.where(ok,q,uit)
        return uit
    def hoogte(s,x,y):return s._p(x,y,5)
    def kust(s,x,y):return s._p(x,y,6)
def grondmat(vlak=0):
    """straten van zand, tuinen naar de ingekleurde kaart, gras, bosgrond en strand"""
    m=bpy.data.materials.new('grond%d'%vlak);N,L,b=knopen(m);b.inputs['Roughness'].default_value=.95;b.inputs['Specular IOR Level'].default_value=.15;geo=N.new('ShaderNodeNewGeometry')
    def mp(sx,rot=0.):q=N.new('ShaderNodeMapping');q.inputs['Scale'].default_value=(sx,sx,sx);q.inputs['Rotation'].default_value=(0,0,rot);L.new(geo.outputs['Position'],q.inputs[0]);return q.outputs[0]
    def T(p,sx,nc=0,rot=0.):t=N.new('ShaderNodeTexImage');t.image=img(p,nc);L.new(mp(sx,rot),t.inputs[0]);return t.outputs[0]
    def kaartje(p,nc=0):
        q=N.new('ShaderNodeMapping');q.vector_type='TEXTURE';q.inputs['Location'].default_value=(-480,-480,0);q.inputs['Scale'].default_value=(1228.8,1228.8,1);L.new(geo.outputs['Position'],q.inputs[0]);t=N.new('ShaderNodeTexImage');t.image=img(p,nc);t.extension='CLIP';L.new(q.outputs[0],t.inputs[0]);return t
    def ruis(s,det=4,r=.5):n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=s;n.inputs['Detail'].default_value=det;n.inputs['Roughness'].default_value=r;L.new(geo.outputs['Position'],n.inputs['Vector']);return n.outputs[0]
    def mix(f,a,c,bl='MIX'):
        q=N.new('ShaderNodeMix');q.data_type='RGBA';q.blend_type=bl
        for i,x in((0,f),(6,a),(7,c)):
            if isinstance(x,(int,float)):q.inputs[i].default_value=x
            elif isinstance(x,tuple):q.inputs[i].default_value=(*x,1)
            else:L.new(x,q.inputs[i])
        return q.outputs[2]
    def ma(op,a,c=None):
        q=N.new('ShaderNodeMath');q.operation=op
        for i,x in enumerate((a,c)):
            if x is None:continue
            if isinstance(x,(int,float)):q.inputs[i].default_value=x
            else:L.new(x,q.inputs[i])
        return q.outputs[0]
    def trap(x,a,c):q=N.new('ShaderNodeMapRange');q.interpolation_type='SMOOTHSTEP';q.inputs[1].default_value=a;q.inputs[2].default_value=c;L.new(x,q.inputs[0]);return q.outputs[0]
    def hel(x,v,s=1.):q=N.new('ShaderNodeHueSaturation');q.inputs['Value'].default_value=v;q.inputs['Saturation'].default_value=s;L.new(x,q.inputs['Color']);return q.outputs[0]
    at=N.new('ShaderNodeAttribute');at.attribute_name='kust';kd=at.outputs['Fac'];P_=P+'tex/'
    gras=mix(trap(ruis(.05,5),.35,.65),mix(1.,hel(T(P_+'leafy_grass_diff_2k.jpg',.31),1.0,1.1),(.62,.74,.36),'MULTIPLY'),mix(1.,hel(T(P_+'aerial_grass_rock_diff_2k.jpg',.053,0,.6),1.3,.9),((.95,.92,.60) if not vlak else (.50,.66,.30)),'MULTIPLY'))
    zand=mix(trap(ruis(.11,5),.3,.7),mix(1.,hel(T(P_+'coast_sand_01_diff_2k.jpg',.071),1.55,.9),(1.0,.88,.68),'MULTIPLY'),mix(1.,hel(T(P_+'grass_path_2_diff_2k.jpg',.61),1.25,.8),(1.0,.86,.64),'MULTIPLY'))
    k=mix(trap(ruis(.012,5),.44,.56),gras,mix(1.,hel(T(P_+'forrest_ground_01_diff_2k.jpg',.21),.75,.9),(.70,.72,.45),'MULTIPLY'))
    if not vlak:
        tu=kaartje(TX+'tuin.jpg');ta=kaartje(TX+'tuin_a.png',1);sp=N.new('ShaderNodeSeparateColor');sp.mode='HSV';L.new(tu.outputs[0],sp.inputs[0]);# licht en weinig kleur = straat; donker en groen = tuin
        straat=ma('MULTIPLY',trap(sp.outputs[2],.50,.68),ma('SUBTRACT',1.,trap(sp.outputs[1],.42,.62)));tuin=mix(1.,hel(tu.outputs[0],1.25,.95),mix(trap(ruis(1.3,6),.3,.7),(.62,.60,.50),(1.12,1.10,.92)),'MULTIPLY');tuin=mix(.45,tuin,mix(1.,hel(T(P_+'leafy_grass_diff_2k.jpg',.47),1.5,1.1),hel(tu.outputs[0],1.5,1.0),'MULTIPLY'));stad_=mix(straat,tuin,zand);k=mix(ta.outputs[0],k,stad_)
    # strand en natte rand
    kr=ma('ADD',kd,ma('MULTIPLY',ma('SUBTRACT',ruis(.09,4),.5),7.));k=mix(ma('SUBTRACT',1.,trap(kr,3.,9.5)),k,zand);k=mix(ma('SUBTRACT',1.,trap(kd,-.4,2.6)),k,mix(1.,zand,(.42,.39,.36),'MULTIPLY'));L.new(k,b.inputs['Base Color'])
    bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.6;bp.inputs['Distance'].default_value=.12;L.new(ma('ADD',ruis(2.2,8,.6),ma('MULTIPLY',ruis(.35,3),1.2)),bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal'])
    if not vlak:# de gracht: daar is geen grond maar water
        w=kaartje(TX+'grond_w.png',1);o=next(x for x in N if x.type=='OUTPUT_MATERIAL');tr=N.new('ShaderNodeBsdfTransparent');ms=N.new('ShaderNodeMixShader');L.new(ma('GREATER_THAN',w.outputs[0],.5),ms.inputs[0]);L.new(b.outputs[0],ms.inputs[1]);L.new(tr.outputs[0],ms.inputs[2]);L.new(ms.outputs[0],o.inputs[0])
    return m
def terrein():
    A=lijst()
    for i in range(3):
        r=A[i];P_=punten(r).copy();F=pak(r,'ix',np.uint32).reshape(-1,3).astype(np.int64);Dd=pak(r,'aD')
        if i==0:h_,Dd=kustglad(P_[:,2].reshape(667,601),Dd.reshape(667,601),P_[:,0].reshape(667,601));P_[:,2]=h_.ravel();Dd=Dd.ravel()
        else:x0,x1,y0,y1=((-742,1022,-742,1220),(-1376,4570,-2576,2890))[i-1];bi=(P_[:,0]>x0)&(P_[:,0]<x1)&(P_[:,1]>y0)&(P_[:,1]<y1);F=F[~bi[F].all(1)]      # het grove land alleen buiten het fijne
        netje('land%d'%i,P_,F,grondmat(1 if i else 0),None,1,{'kust':Dd})
def soortmats():
    """materiaal per soort vlak (steen, planken, pannen, hout, glas, natuursteen, kalk, spanen) voor losse bouwdelen uit de film"""
    k=lambda n,t,s,ti,h,z=1.,ruw=(.55,1),nor=1.2:foto(n,t,(s,s),ti,ruw,nor,rand=1.,hel=h,verz=z);RW=('rough_wood_diff_4k.jpg','rough_wood_nor_gl_4k.jpg','rough_wood_rough_4k.jpg')
    return [k('s0',fm('medieval_red_brick'),.5,(1.6,1.6,1.6),1.35),k('s1',fm('weathered_plank_siding'),.6,(1.7,1.6,1.45),2.0,.6),k('s2',fm('roof_09'),.29,(1.5,1.35,1.25),1.0,.8),k('s3',RW,.7,(1.7,1.6,1.4),1.7,.5),eff('s4',(.022,.028,.030),.08),k('s5',fm('old_stone_wall'),.5,(1.7,1.65,1.55),1.4,.5),k('s6',RW,.4,(1.8,1.8,1.7),1.9,.1),k('s7',fm('weathered_plank_siding'),.9,(1.5,1.4,1.3),1.7,.6)]
_sm=None
def bouwdeel(r,naam):
    """een los deel uit de film (hek, kade, brug, poort) met fotomateriaal, kleur uit het deel zelf"""
    global _sm
    _sm=_sm or soortmats();P_=punten(r);n=len(P_)//3;F=np.arange(n*3).reshape(-1,3);weg_=np.zeros(n,bool)
    if naam=='hekken':
        c_=P_[:n*3].reshape(-1,3,3).mean(1)
        for f_ in VRIJ_HUIS:weg_|=np.asarray(f_(c_[:,0],c_[:,1]),bool)
    F=F[~weg_];S=pak(r,'aS').reshape(-1,3)[:n,0][~weg_].astype(int);U=pak(r,'aU').reshape(-1,2);K=pak(r,'color').reshape(-1,3);o=netje(naam,P_,F,None,U,0);me=o.data
    for m in _sm:me.materials.append(m)
    me.polygons.foreach_set('material_index',S.astype(np.int32));me.color_attributes.new('kleur','FLOAT_COLOR','POINT').data.foreach_set('color',np.concatenate([K,np.ones((len(K),1),np.float32)],1).ravel());return o
def huizen_neer(H,zonder=None):
    R=huizen.reeks();n=0
    for k in range(6):
        r=lijst()[3+k];M=exemplaren(r)
        for j,m in enumerate(M):
            if any(bool(f_(m[0,3],m[1,3])) for f_ in VRIJ_HUIS):continue
            o=bpy.data.objects.new('huis',R[k][(j*7+j//3)%len(R[k])]);o.matrix_world=Matrix(m);C().link(o);n+=1
    # het stadhuis, het pakhuis en de losse delen
    for i in (9,10):bouwdeel(lijst()[i],'groot%d'%i)
    return n
def bos(G,B,ver=1,zaad=4):
    """boomgaarden op de plek van de oude prent, en het bos achter de muur"""
    r=np.random.default_rng(zaad);A=lijst();n=0
    for i in(18,19,20):
        M=exemplaren(A[i])
        for j,m in enumerate(M):
            if any(bool(f_(m[0,3],m[1,3])) for f_ in VRIJ_BOS):continue
            s=np.linalg.norm(m[:3,0])*100;x,y,z=m[:3,3];kl='struik' if s<2.2 else 'fruit' if s<4.4 else 'loof';me=B[kl][j%len(B[kl])];d=dict(struik=1.15,fruit=2.15,loof=4.3)[kl];f=max(.7,s/d*1.0);Mt=Matrix.Translation((x,y,z))@Matrix.Rotation(r.random()*tau,4,'Z')@Matrix.Diagonal((f*r.uniform(.9,1.15),f*r.uniform(.9,1.15),f*r.uniform(.85,1.15),1));o=bpy.data.objects.new('boom',me);o.matrix_world=Mt;C().link(o);n+=1
    if ver:
        for i in(12,13,14,15,16,17):
            for j,m in enumerate(exemplaren(A[i])):
                if any(bool(f_(m[0,3],m[1,3])) for f_ in VRIJ_BOS):continue
                s=np.linalg.norm(m[:3,0])*100;x,y,z=m[:3,3];kl='loof' if i<15 else 'struik' if s<2.4 else 'fruit';me=B[kl][(j+i)%len(B[kl])];f=max(.65,s/dict(struik=1.15,fruit=2.15,loof=4.4)[kl]);o=bpy.data.objects.new('boom',me);o.matrix_world=Matrix.Translation((x,y,z))@Matrix.Rotation(r.random()*tau,4,'Z')@Matrix.Diagonal((f,f,f*r.uniform(.85,1.2),1));C().link(o);n+=1
    return n
def tuinen(B,aantal=26000,zaad=8):
    """lage planten in de bedden: overal waar de ingekleurde kaart donkergroen is"""
    import cv2
    t=cv2.imread(TX+'tuin.jpg');a=cv2.imread(TX+'tuin_a.png',0);h=cv2.cvtColor(t,cv2.COLOR_BGR2HSV);n=t.shape[0];mk=(h[...,2]<118)&(h[...,1]>60);mk&=cv2.resize(a,(n,n))>200;ys,xs=np.nonzero(mk);r=np.random.default_rng(zaad);i=r.integers(0,len(xs),aantal);x=xs[i]/n*1228.8-480+r.uniform(-.15,.15,aantal);y=(1-ys[i]/n)*1228.8-480+r.uniform(-.15,.15,aantal);return x,y
def planten(G,x,y,me,s0=.35,s1=.9,zaad=3,op=None,z_=None):
    """veel kleine planten als exemplaren op punten (geometrie-knopen, weinig geheugen)"""
    r=np.random.default_rng(zaad);z=G.hoogte(x,y) if z_ is None else z_;k=(G.kust(x,y)>4) if z_ is None else np.ones(len(x),bool)
    if z_ is None:
        for f_ in VRIJ_BOS:k&=~np.asarray(f_(x,y),bool)
    x,y,z=x[k],y[k],z[k];pm=bpy.data.meshes.new('plantpunten');pm.vertices.add(len(x));pm.vertices.foreach_set('co',np.stack([x,y,z-.05],1).astype(np.float32).ravel());pm.attributes.new('maat','FLOAT','POINT').data.foreach_set('value',r.uniform(s0,s1,len(x)).astype(np.float32));pm.attributes.new('draai','FLOAT','POINT').data.foreach_set('value',(r.random(len(x))*tau).astype(np.float32));o=bpy.data.objects.new('planten',pm);C().link(o);bron_=bpy.data.objects.new('plantbron',me);C().link(bron_);bron_.hide_render=True;bron_.location=(0,0,-500)
    g=bpy.data.node_groups.new('strooi','GeometryNodeTree');g.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');g.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry');N,L=g.nodes,g.links;i,u=N.new('NodeGroupInput'),N.new('NodeGroupOutput');mp=N.new('GeometryNodeMeshToPoints');ip=N.new('GeometryNodeInstanceOnPoints');oi=N.new('GeometryNodeObjectInfo');oi.inputs[0].default_value=bron_;oi.inputs['As Instance'].default_value=True;L.new(i.outputs[0],mp.inputs[0]);L.new(mp.outputs[0],ip.inputs['Points']);L.new(oi.outputs['Geometry'],ip.inputs['Instance'])
    def at(n):q=N.new('GeometryNodeInputNamedAttribute');q.data_type='FLOAT';q.inputs[0].default_value=n;return q.outputs[0]
    cx=N.new('ShaderNodeCombineXYZ');L.new(at('draai'),cx.inputs[2]);e=N.new('FunctionNodeEulerToRotation');L.new(cx.outputs[0],e.inputs[0]);L.new(e.outputs[0],ip.inputs['Rotation']);L.new(at('maat'),ip.inputs['Scale']);L.new(ip.outputs[0],u.inputs[0]);md=o.modifiers.new('strooi','NODES');md.node_group=g;return len(x)

def graspol(zaad=1,n=30):
    """pol hoog gras"""
    r=random.Random(zaad);v,f,tt=[],[],[]
    for s in range(n):
        a=r.random()*tau;d=.34*sqrt(r.random());pr=V((cos(a)*d,sin(a)*d,-.03));h=r.uniform(.28,.78);az=r.random()*tau;hk=r.uniform(1.12,1.52);ri=V((cos(az),sin(az),0));zij=V((-sin(az),cos(az),0));b=r.uniform(.009,.016);K=4;t=r.uniform(-.2,.25)
        for j in range(K):hk-=.14+.13*j;nx=pr+(ri*cos(hk)+V((0,0,sin(hk))))*(h/K);b0,b1=b*(1-j/K),b*(1-(j+1)/K)+.001;k=len(v);v+=[tuple(pr-zij*b0),tuple(pr+zij*b0),tuple(nx+zij*b1),tuple(nx-zij*b1)];f.append((k,k+1,k+2,k+3));tt.append(min(1,max(0,.25+.6*j/K+t)));pr=nx
    me=bpy.data.meshes.new('gras%d'%zaad);me.from_pydata(v,[],f);me.attributes.new('tint','FLOAT','FACE').data.foreach_set('value',tt);me.update();me.materials.append(bpy.data.materials.get('grasblad') or bomen.bladmat('grasblad',(.070,.085,.020),(.270,.270,.080),licht=.45));return me
def gras_op(o,n,mat_i=0,s0=.35,s1=.75,zaad=5):
    """korte graspollen op de zoden van een wal, naar oppervlakte verdeeld"""
    me=o.data;nv=len(me.vertices);v=np.empty(nv*3,np.float32);me.vertices.foreach_get('co',v);v=v.reshape(-1,3);np_=len(me.polygons);mi=np.empty(np_,np.int32);me.polygons.foreach_get('material_index',mi);f=np.empty(np_*4,np.int32);me.loops.foreach_get('vertex_index',f);f=f.reshape(-1,4)[mi==mat_i];T=np.concatenate([f[:,[0,1,2]],f[:,[0,2,3]]]);A,B_,C_=v[T[:,0]],v[T[:,1]],v[T[:,2]];nn=np.cross(B_-A,C_-A);op=np.linalg.norm(nn,axis=1)/2;r=np.random.default_rng(zaad);i=r.choice(len(T),n,p=op/op.sum());a=r.random(n);b=r.random(n);k=a+b>1;a[k],b[k]=1-a[k],1-b[k];P_=A[i]+(B_[i]-A[i])*a[:,None]+(C_[i]-A[i])*b[:,None]
    for j in range(3):planten(None,P_[j::3,0],P_[j::3,1],graspol(311+j,22),s0,s1,zaad+j,z_=P_[j::3,2])
    return n
def gras_rond(G,n=26000,zaad=9):
    """losse pollen gras en onkruid op het zand en de weide rond het fort"""
    J=json.load(open(TX+'stad1660.json'));F=np.array(J['fort']);c=F.mean(0);r=np.random.default_rng(zaad);x=r.uniform(-112,120,n*2);y=r.uniform(-165,170,n*2);import cv2;bin_=np.array([cv2.pointPolygonTest(((F-c)*1.10+c).astype(np.float32).reshape(-1,1,2),(float(p),float(q)),True) for p,q in zip(x,y)]);ru=np.array([noise.noise(V((p*.045,q*.045,1.)))+.5*noise.noise(V((p*.17,q*.17,6.))) for p,q in zip(x,y)]);k=(bin_<-1.)&(G.kust(x,y)>13)&(ru>.02+.35*r.random(len(x)));x,y=x[k][:n],y[k][:n]
    for j in range(3):planten(G,x[j::3],y[j::3],graspol(321+j,20),.45,1.15,zaad+j)
    return len(x)
def fort_bouw(vloer=1):
    """aarden fort met graszoden naar de omtrek op de plattegrond: schuine buitenkant met stenen voet, borstwering, wandelgang, helling naar binnen (nagebouwd)"""
    import mathutils
    J=json.load(open(TX+'stad1660.json'));F=[V((a,b)) for a,b in J['fort']];n=len(F);A=sum(F[i].x*F[(i+1)%n].y-F[(i+1)%n].x*F[i].y for i in range(n))/2;F=F if A>0 else F[::-1];G_=Grond();c=sum(F,V((0,0)))/n;h0=float(G_.hoogte(c.x,c.y))
    def off(k):
        R=[]
        for i in range(n):
            p,a,b=F[i],F[i-1],F[(i+1)%n];u=(p-a).normalized();v=(b-p).normalized();n1=V((u.y,-u.x));n2=V((v.y,-v.x));m=(n1+n2).normalized();R.append(p+m*(k/max(.45,m.dot(n1))))
        return R
    PR=[(3.4,-1.6),(1.9,1.4),(.6,5.3),(.1,5.9),(-.5,6.05),(-1.6,6.0),(-2.0,5.7),(-2.3,4.75),(-3.6,4.6),(-6.2,4.55),(-7.4,3.9),(-9.6,.6),(-10.4,-.2)];RI=[off(k) for k,_ in PR];v,f,uv,ma_=[],[],[],[];st=1.0;kol=[]
    for i in range(n):
        L_=(F[(i+1)%n]-F[i]).length;m=max(2,int(L_/st))
        for q in range(m):kol.append((i,q/m))
    M=len(kol);boven=len(PR);l=0
    for ci,(i,a) in enumerate(kol):
        for j,(k,h) in enumerate(PR):
            p=RI[j][i].lerp(RI[j][(i+1)%n],a);q=V((p.x*.33,p.y*.33,h));r=noise.noise(q)*.32+noise.noise(q*3.1)*.13;d=1. if 0<j<boven-1 else .3;v.append((p.x+r*d*.7,p.y+noise.noise(q+V((9,3,1)))*.3*d,h0+h+r*d*(.55 if j in(4,5,8,9) else .8)));uv.append((ci*st,j*1.1))
    for ci in range(M):
        for j in range(boven-1):a,b=ci*boven+j,((ci+1)%M)*boven+j;f.append((a,b,b+1,a+1));ma_.append(1 if j<1 else 2 if j in(8,9) else 0)
    zode=foto('zode',fm('leafy_grass'),(.42,.42),(.60,.74,.34),(.85,1),1.4,gen=1,hel=.95,verz=1.15);voet=foto('voet',fm('old_stone_wall'),(.45,.45),(1.0,.95,.86),(.7,1),1.4,gen=1,hel=1.0,verz=.7);pad=foto('pad',fm('grass_path_2'),(.16,.16),(1.02,.86,.64),(.8,1),1.0,gen=1,hel=1.05,verz=.8)
    o=maas('fortwal',v,f,None,1);[o.data.materials.append(x) for x in(zode,voet,pad)];o.data.polygons.foreach_set('material_index',ma_);gras_op(o,60000)
    # bastions: aangestampte vloer met een paar planken onder de stukken
    for D4 in ([14,15,0,1],[2,3,4,5],[6,7,8,9],[10,11,12,13]):
        P4=[V(J['fort'][q]) for q in D4];m=sum(P4,V((0,0)))/4;q=[m+(p-m)*.86 for p in P4];nx=16;vv=[];ff=[]
        for i in range(nx+1):
            for j in range(nx+1):a=q[0].lerp(q[1],i/nx).lerp(q[3].lerp(q[2],i/nx),j/nx);vv.append((a.x,a.y,h0+4.62+.16*noise.noise(V((a.x*.3,a.y*.3,2)))))
        for i in range(nx):
            for j in range(nx):k=i*(nx+1)+j;ff.append((k,k+nx+1,k+nx+2,k+1))
        vl_=maas('bastion',vv,ff,pad,1)
        if vl_.data.polygons[0].normal.z<0:vl_.data.flip_normals()
    if vloer:# binnenplein
        q=off(-9.);t=mathutils.geometry.tessellate_polygon([[V((a.x,a.y,0)) for a in q]]);maas('plein',[(a.x,a.y,h0+.12) for a in q],[tuple(x) for x in t],pad,0)
    return c,h0
def ver_bos(G,B,aantal=26000,R=3600,zaad=5,mid=(200,300)):
    """bos op Manhattan achter de stad en op de overkant, tot een paar kilometer ver; niet in de stad en niet op het strand"""
    r=np.random.default_rng(zaad);k=int(aantal*3.2);a=r.random(k)*tau;d=np.sqrt(r.random(k))**.8*R;x=mid[0]+np.cos(a)*d;y=mid[1]+np.sin(a)*d;kd=G.kust(x,y);dicht=np.array([noise.noise(V((p*.0032,q*.0032,1.7))) for p,q in zip(x,y)]);stad_=(x>-150)&(x<640)&(y>-260)&(y<620);ok=(kd>9)&(dicht>-.16)&~stad_;x,y=x[ok][:aantal],y[ok][:aantal];h=len(x)//3;n=0
    for i in range(3):n+=planten(G,x[i*h:(i+1)*h],y[i*h:(i+1)*h],B['ver'][i],.7,1.35,zaad+i)
    return n

def volkmat():
    m=bpy.data.materials.get('volk')
    if not m:m=bpy.data.materials.new('volk');N,L,b=knopen(m);a=N.new('ShaderNodeAttribute');a.attribute_name='kleur';oi=N.new('ShaderNodeObjectInfo');mx=N.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1.;L.new(a.outputs['Color'],mx.inputs[6]);L.new(oi.outputs['Color'],mx.inputs[7]);L.new(mx.outputs[2],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.9
    return m
def figuren(r,naam='volk',schuif=(0,0,0)):
    """figuurtjes uit de film op hun eigen plek, elk met zijn eigen kleur"""
    P_=punten(r,0);K=pak(r,'color').reshape(-1,3) if 'color' in r['pl'] else np.ones((len(P_),3),np.float32);o0=netje(naam,P_,np.arange(len(P_)).reshape(-1,3),volkmat(),None,1);me=o0.data;C().unlink(o0);me.color_attributes.new('kleur','FLOAT_COLOR','POINT').data.foreach_set('color',np.concatenate([K,np.ones((len(K),1),np.float32)],1).ravel());ic=pak(r,'ic').reshape(-1,3) if 'ic' in r['pl'] else None;n=0
    for j,q in enumerate(exemplaren(r)):
        if np.linalg.norm(q[:3,0])<.3:continue
        o=bpy.data.objects.new(naam,me);o.matrix_world=Matrix.Translation(schuif)@Matrix(q);o.color=(*(ic[j] if ic is not None else (1,1,1)),1);C().link(o);n+=1
    return n
_so=None
JAS=[(.62,.55,.44),(.36,.42,.52),(.60,.30,.21),(.52,.46,.33),(.40,.44,.36),(.55,.52,.50)]
def soldaat(x,y,z,hoek,i=0,groot=1.,jas=None):
    """een soldaat uit de reeks van 600 (eigen figuur en jaskleur), op een vrij gekozen plek; hoek in radialen"""
    global _so
    if _so is None:
        r=next(q for q in lijst() if q.get('inst')==600);P_=punten(r,0);K=pak(r,'color').reshape(-1,3) if 'color' in r['pl'] else np.ones((len(P_),3),np.float32);o0=netje('soldaat',P_,np.arange(len(P_)).reshape(-1,3),volkmat(),None,1);me=o0.data;C().unlink(o0);me.color_attributes.new('kleur','FLOAT_COLOR','POINT').data.foreach_set('color',np.concatenate([K,np.ones((len(K),1),np.float32)],1).ravel());E_=exemplaren(r);_so=(me,pak(r,'ic').reshape(-1,3) if 'ic' in r['pl'] else np.ones((600,3)),float(np.mean([np.linalg.norm(m[:3,0]) for m in E_[:50]])),float(P_[:,2].min()))
    me,ic,s,z0=_so;o=bpy.data.objects.new('soldaat',me);o.matrix_world=Matrix.Translation((x,y,z-z0*s))@Matrix.Rotation(hoek,4,'Z')@Matrix.Scale(s*groot,4);q=random.Random(i*7+1);j=JAS[(jas if jas is not None else i)%len(JAS)] if q.random()<.8 else JAS[q.randrange(len(JAS))];k=q.uniform(.42,.80);o.color=(j[0]*k,j[1]*k,j[2]*k,1);C().link(o);return o
def compagnie(G,mx,my,hoek,man=100,files=14,df=1.0,dr=1.5,zaad=0,vaan='NL',t=0.,wind=(1,.3),hz=None):
    """een compagnie in rijen, kijkend in de richting hoek (graden), met de vaandrig voorop"""
    r=random.Random(zaad);a=radians(hoek);f=V((cos(a),sin(a)));w=V((-f.y,f.x));hz=hz or (lambda x,y:float(G.hoogte(x,y)));rijen=ceil(man/files)
    for i in range(man):c=i%files;q=i//files;p=V((mx,my))+w*((c-(files-1)/2)*df+r.gauss(0,.07))-f*((q-(rijen-1)/2)*dr+r.gauss(0,.10));soldaat(p.x,p.y,hz(p.x,p.y),a-pi/2+r.gauss(0,.10),zaad*101+i,r.uniform(.95,1.05),jas=zaad)
    if vaan:p=V((mx,my))+f*((rijen/2+.9)*dr);z=hz(p.x,p.y);soldaat(p.x,p.y,z,a-pi/2,zaad+3);k=p+w*.45;C().link(stang((k.x,k.y,z+.6),(k.x,k.y,z+4.3),.03,.02,bpy.data.materials.get('ra') or eff('ra',(.13,.085,.05),.7),'vaanstok'));o=vlag(vaan,1.9,1.35,t,zaad*1.3,nx=26,ny=14);o.matrix_world=Matrix.Translation((k.x,k.y,z+4.3))@Matrix.Rotation(atan2(wind[1],wind[0]),4,'Z')
def mensen(aandeel=1.):
    """stadsvolk op straat, op de plek uit de film (eenvoudige figuurtjes, alleen voor van veraf)"""
    return sum(figuren(lijst()[i]) for i in(681,682))
def schoorstenen(aantal=60,zaad=2):
    """plekken voor rook: willekeurige huizen"""
    r=random.Random(zaad);A=[]
    for k in range(6):
        for m in exemplaren(lijst()[3+k]):p=Matrix(m)@V((0,3.4,0));s=np.linalg.norm(m[:3,2]);A.append((p.x,p.y,m[2,3]+10.0*s))
    return r.sample(A,min(aantal,len(A)))

def kronendak(naam,gx,gy,goed,hoogte,grond=None,tegel=230.,hel=1.25,verz=1.,tint=(1,1,1)):
    """gesloten bos van boven voor veraf: een golvend dak van kruinen met een luchtfoto van bos erop (HF-afbeelding)"""
    M=gx.shape[0];N2=gx.shape[1];a=(np.arange(M-1)[:,None]*N2+np.arange(N2-1)[None]).ravel();F=np.stack([a,a+1,a+N2+1,a+N2],1);ok=goed.ravel()[F].all(1);kr=bpy.data.materials.get('kronendak_'+naam)
    if not kr:
        kr=bpy.data.materials.new('kronendak_'+naam);N1,L1,b1=knopen(kr);geo=N1.new('ShaderNodeNewGeometry');mp=N1.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1/tegel,)*3;L1.new(geo.outputs['Position'],mp.inputs[0]);t=N1.new('ShaderNodeTexImage');t.image=img(D+'hf/bos_boven.jpg');L1.new(mp.outputs[0],t.inputs[0]);hs=N1.new('ShaderNodeHueSaturation');hs.inputs['Value'].default_value=hel;hs.inputs['Saturation'].default_value=verz;L1.new(t.outputs[0],hs.inputs['Color']);mx=N1.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1.;L1.new(hs.outputs[0],mx.inputs[6]);mx.inputs[7].default_value=(*tint,1);L1.new(mx.outputs[2],b1.inputs['Base Color']);b1.inputs['Roughness'].default_value=.95;b1.inputs['Specular IOR Level'].default_value=.1;bw=N1.new('ShaderNodeRGBToBW');L1.new(t.outputs[0],bw.inputs[0]);bp=N1.new('ShaderNodeBump');bp.inputs['Strength'].default_value=1.;bp.inputs['Distance'].default_value=4.;L1.new(bw.outputs[0],bp.inputs['Height']);L1.new(bp.outputs[0],b1.inputs['Normal'])
    return netje('kronendak_'+naam,np.stack([gx.ravel(),gy.ravel(),hoogte.ravel()],1),F[ok],kr,None,1)
def ver_dak(G,R=6500.,stap=32.,mid=(600,900),zaad=1.7):
    """het bos rond New York tot aan de einder (vanaf een paar honderd meter buiten de stad)"""
    import cv2
    g=np.arange(-R,R+1,stap);gx,gy=np.meshgrid(mid[0]+g,mid[1]+g);kd=G.kust(gx,gy);h0=G.hoogte(gx,gy);n=np.array([noise.noise(V((a*.0032,b*.0032,zaad))) for a,b in zip(gx.ravel()[::1],gy.ravel()[::1])]).reshape(gx.shape);stad_=(gx>-260)&(gx<760)&(gy>-330)&(gy<760);goed=(kd>16)&(n>-.38)&~stad_;zacht=cv2.GaussianBlur(goed.astype(np.float32),(0,0),1.6);hb=np.array([noise.noise(V((a*.013,b*.013,3.))) for a,b in zip(gx.ravel(),gy.ravel())]).reshape(gx.shape)*3.5+13.;hoog=h0+hb*np.clip((zacht-.35)*2.2,0,1);return kronendak('ny',gx,gy,goed&(zacht>.42),hoog,tegel=260.,hel=1.05,verz=.82,tint=(.92,.95,.80))
