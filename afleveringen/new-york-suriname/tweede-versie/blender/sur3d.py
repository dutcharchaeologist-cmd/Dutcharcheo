# sur3d.py UIT breedte samples STAND : de Suriname met het fort (vijf bastions, 1667 half af), regenwoud, houten huizen en suikervelden, nagebouwd in Blender. 1 eenheid = 1 meter, fort bij de rivier
from stad import *
N_=700;X0=-2100.;ST_=6.
_a=np.fromfile(((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'bin_/sur.bin'),np.float32);SH,SK,SO=[_a[i*N_*N_:(i+1)*N_*N_].reshape(N_,N_)[::-1] for i in range(3)];SB=np.fromfile(((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'bin_/sur_b.bin'),np.float32).reshape(-1,3)
# de rivier was in het oude model 660 m breed; bij het fort was hij in 1667 ongeveer een kilometer (Warren): de overkant schuift 330 m op
RX,RS,RB=470.,260.,330.;_x=X0+np.arange(N_)*ST_;_xs=np.where(_x<RX,_x,np.where(_x<RX+RS+RB,RX+(_x-RX)*RS/(RS+RB),_x-RB));_i=np.clip((_xs-X0)/ST_,0,N_-1.001);_i0=_i.astype(int);_u=(_i-_i0).astype(np.float32);SH,SK,SO=[A[:,_i0]*(1-_u)+A[:,_i0+1]*_u for A in(SH,SK,SO)];import cv2 as _cv;SH,SK=[_cv.GaussianBlur(A.astype(np.float32),(0,0),1.7) for A in(SH,SK)];SB=SB.copy();SB[:,0]=np.where(SB[:,0]<RX,SB[:,0],np.where(SB[:,0]<RX+RS,RX+(SB[:,0]-RX)*(RS+RB)/RS,SB[:,0]+RB))
class SGrond:
    def _p(s,A,x,y,uit):
        x=np.asarray(x,float);y=np.asarray(y,float);i=(x-X0)/ST_;j=(y-X0)/ST_;ok=(i>0)&(j>0)&(i<N_-1)&(j<N_-1);a=np.clip(i,0,N_-2).astype(int);b=np.clip(j,0,N_-2).astype(int);u=np.clip(i-a,0,1);v=np.clip(j-b,0,1);q=(A[b,a]*(1-u)+A[b,a+1]*u)*(1-v)+(A[b+1,a]*(1-u)+A[b+1,a+1]*u)*v;return np.where(ok,q,uit)
    def hoogte(s,x,y):return s._p(SH,x,y,2.)
    def kust(s,x,y):return s._p(SK,x,y,200.)
FC=V((112.,-6.));FR,FB=20.5,33. # midden van het fort, straal binnen en tot de punt van een bastion
def surmat():
    m=bpy.data.materials.new('surgrond');N,L,b=knopen(m);b.inputs['Roughness'].default_value=.95;b.inputs['Specular IOR Level'].default_value=.12;geo=N.new('ShaderNodeNewGeometry')
    def T(p,sx,rot=0.):q=N.new('ShaderNodeMapping');q.inputs['Scale'].default_value=(sx,sx,sx);q.inputs['Rotation'].default_value=(0,0,rot);L.new(geo.outputs['Position'],q.inputs[0]);t=N.new('ShaderNodeTexImage');t.image=img(P+'tex/'+p+'_diff_2k.jpg');L.new(q.outputs[0],t.inputs[0]);return t.outputs[0]
    def ruis(s,d=4):n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=s;n.inputs['Detail'].default_value=d;L.new(geo.outputs['Position'],n.inputs['Vector']);return n.outputs[0]
    def mix(f,a,c,bl='MIX'):
        q=N.new('ShaderNodeMix');q.data_type='RGBA';q.blend_type=bl
        for i,x in((0,f),(6,a),(7,c)):
            if isinstance(x,(int,float)):q.inputs[i].default_value=x
            elif isinstance(x,tuple):q.inputs[i].default_value=(*x,1)
            else:L.new(x,q.inputs[i])
        return q.outputs[2]
    def trap(x,a,c):q=N.new('ShaderNodeMapRange');q.interpolation_type='SMOOTHSTEP';q.inputs[1].default_value=a;q.inputs[2].default_value=c;L.new(x,q.inputs[0]);return q.outputs[0]
    def at(n):q=N.new('ShaderNodeAttribute');q.attribute_name=n;return q.outputs['Fac']
    gras=mix(trap(ruis(.045,4),.36,.62),mix(1.,T('leafy_grass',.143),(.50,.74,.26),'MULTIPLY'),mix(1.,T('forrest_ground_01',.117,.9),(.70,.86,.36),'MULTIPLY'));gras=mix(.5,gras,mix(1.,T('leafy_grass',.61,1.3),(.62,.86,.34),'MULTIPLY'));TT=lambda p,s1,s2,r1,r2:mix(trap(ruis(.17,4),.42,.58),T(p,s1,r1),T(p,s2,r2));aarde=mix(1.,mix(trap(ruis(.055,5),.38,.62),TT('grass_path_2',.17,.105,.4,2.1),TT('coast_sand_01',.23,.14,1.1,2.7)),(1.0,.74,.50),'MULTIPLY');bos_=mix(1.,T('forrest_ground_01',.25),(.42,.50,.26),'MULTIPLY');k=mix(at('open'),bos_,mix(trap(ruis(.07,5),.42,.66),gras,aarde));k=mix(at('fort'),k,mix(trap(ruis(.22,5),.35,.62),aarde,mix(.4,aarde,gras)));od=N.new('ShaderNodeMath');od.operation='SUBTRACT';od.inputs[0].default_value=1.;L.new(trap(at('kust'),1.,9.),od.inputs[1]);k=mix(od.outputs[0],k,mix(1.,T('brown_mud_dry' if os.path.exists(P+'tex/brown_mud_dry_diff_2k.jpg') else 'grass_path_2',.4),(.72,.55,.38),'MULTIPLY'));L.new(k,b.inputs['Base Color']);bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.6;bp.inputs['Distance'].default_value=.12;L.new(ruis(2.1,8),bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal']);return m
def grond_neer(s=2):
    i,j=np.meshgrid(np.arange(0,N_,s),np.arange(0,N_,s),indexing='xy');x=X0+i*ST_;y=X0+j*ST_;h=SH[j,i];m=x.shape[0];a=(np.arange(m-1)[:,None]*m+np.arange(m-1)[None]).ravel();F=np.stack([a,a+1,a+m+1,a+m],1);d=np.hypot(x-FC.x,y-FC.y);h=h+np.clip(1-(d-46)/30,0,1)*(1.9-h)*(SK[j,i]>-2);netje('surland',np.stack([x.ravel(),y.ravel(),h.ravel()],1),F,surmat(),None,1,{'kust':SK[j,i].ravel(),'open':SO[j,i].ravel(),'fort':np.clip(1-(d-55)/45,0,1).ravel()})
def palm(hoog=13,zaad=1,bladen=17,lengte=4.6,naam='palm'):
    r=random.Random(zaad);v,f,mi,tt=[],[],[],[]
    def q4(a,b,c,d,m,t):n=len(v);v.extend([tuple(a),tuple(b),tuple(c),tuple(d)]);f.append((n,n+1,n+2,n+3));mi.append(m);tt.append(t)
    b1,b2=r.uniform(-.8,.8),r.uniform(-.8,.8);as_=lambda z:V((b1*(z/hoog)**2*1.6,b2*(z/hoog)**2*1.6,z));S=8;K=18
    for i in range(K):
        z0,z1=hoog*i/K,hoog*(i+1)/K;p,q=as_(z0-.2),as_(z1);d0,d1=[.24-.10*z/hoog+.03*(j%2) for j,z in((i,z0),(i,z1))]
        for a in range(S):w,x=a/S*tau,(a+1)/S*tau;q4(p+V((cos(w)*d0,sin(w)*d0,0)),p+V((cos(x)*d0,sin(x)*d0,0)),q+V((cos(x)*d1,sin(x)*d1,0)),q+V((cos(w)*d1,sin(w)*d1,0)),0,0)
    top=as_(hoog)
    for k in range(bladen):
        a=k*2.399+r.random()*.4;op=.95-1.55*(k/bladen)+r.uniform(-.12,.12);L_=lengte*r.uniform(.85,1.12);n=22;p=top.copy();h=V((cos(a),sin(a),0));P_=[p.copy()];hk=op
        for i in range(n):hk-=.075+.045*i/n;p=p+(h*cos(hk)+V((0,0,sin(hk))))*(L_/n);P_.append(p.copy())
        zij=V((-sin(a),cos(a),0))
        for i in range(2,n):
            u=i/n;t=(P_[i+1]-P_[i-1]).normalized() if i<n else (P_[i]-P_[i-1]).normalized();lb=1.05*sin(pi*min(1,u*.86+.12))**.7*(lengte/4.6)
            for s in(-1,1):e=(zij*s*.86+t*.50+V((0,0,-.30-.25*r.random()))).normalized();c=P_[i]+e*lb;br=.055*(lengte/4.6);nr=t*br;q4(P_[i]-nr,P_[i]+nr,c+nr*.35,c-nr*.35,1,.35+.5*u+r.uniform(-.15,.15))
        for i in range(n):q4(P_[i]-zij*.03,P_[i]+zij*.03,P_[i+1]+zij*.02,P_[i+1]-zij*.02,1,.2)
    me=bpy.data.meshes.new(naam);me.from_pydata(v,[],f);me.polygons.foreach_set('material_index',mi);me.attributes.new('tint','FLOAT','FACE').data.foreach_set('value',tt);me.update();return me
def oerwoud():
    ba=eff('bast_t',(.16,.135,.105),.95);g=[bomen.bladmat('t1',(.012,.032,.008),(.070,.125,.020),licht=.34),bomen.bladmat('t2',(.016,.036,.010),(.105,.150,.026),licht=.34),bomen.bladmat('t3',(.010,.028,.012),(.050,.100,.030),licht=.34),bomen.bladmat('t4',(.030,.045,.010),(.150,.175,.035),licht=.36)];R={'reus':[],'kroon':[],'onder':[],'palm':[]}
    for i,(h,k,vf,n,mt,q) in enumerate([(27,8.2,'breed',10000,.62,0),(24,6.4,'rond',9000,.56,1),(30,7.6,'breed',10000,.62,2)]):R['reus'].append(bomen.boom(h,k,.42,n,mt,101+i,vf,3,'reus%d'%i));[R['reus'][-1].materials.append(x) for x in(ba,g[q])]
    for i,(h,k,vf,n,mt,q) in enumerate([(17,5.2,'rond',7000,.50,1),(19,5.6,'breed',7500,.52,0),(15,4.6,'rond',6500,.46,3),(18,5.4,'breed',7000,.50,2)]):R['kroon'].append(bomen.boom(h,k,.20,n,mt,111+i,vf,3,'kroon%d'%i));[R['kroon'][-1].materials.append(x) for x in(ba,g[q])]
    for i,(h,k,n,q) in enumerate([(5.5,2.7,3600,3),(4.2,2.3,3000,1),(6.8,2.6,3600,0)]):R['onder'].append(bomen.boom(h,k,.03,n,.36,121+i,'rond',2,'onder%d'%i));[R['onder'][-1].materials.append(x) for x in(ba,g[q])]
    for i,(h,l) in enumerate([(13,4.6),(16,4.9),(10,4.2)]):R['palm'].append(palm(h,131+i,17+i,l,'palm%d'%i));[R['palm'][-1].materials.append(x) for x in(ba,g[(1,3,0)[i]])]
    return R
def rand_lijnen(veld,niveau,min_=140.,glad=5):
    """hoogtelijnen van een rooster als lijnen in meters"""
    import cv2
    m=(veld>niveau).astype(np.uint8);C_,_=cv2.findContours(m,cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE);R=[]
    for c in C_:
        p=c[:,0].astype(float);n=len(p)
        if n*ST_<min_:continue
        k=np.ones(glad)/glad;q=np.stack([np.convolve(np.concatenate([p[-glad:,i],p[:,i],p[:glad,i]]),k,'same')[glad:-glad] for i in(0,1)],1);bin_=(q[:,0]>3)&(q[:,1]>3)&(q[:,0]<N_-4)&(q[:,1]<N_-4);stuk=[]
        for ok,(i,j) in zip(bin_,q):
            if ok:stuk.append((X0+i*ST_,X0+j*ST_))
            elif len(stuk)>8:R.append(stuk);stuk=[]
            else:stuk=[]
        if len(stuk)>8:R.append(stuk)
    return [r[::2] for r in R]
W_ONDER=[]
def woud(G,W,zaad=3,vrij_=None,rand3d=0):
    """regenwoud: echte 3D-bomen, uitgeknipte bomen en palmen ertussen, doorlopende bosranden langs de rivier en de open plek, en een gesloten kronendak voor veraf"""
    U=json.load(open(HFM+'knip.json'));r=np.random.default_rng(zaad);n=0;W_ONDER[:]=W['onder'];x,y,s=SB.T;vrij=(np.hypot(x-FC.x,y-FC.y)>105)&(G.kust(x,y)>5);kw=dict(hel=1.45,verz=1.05,licht=.38)
    KB=[kaartboom('kb%d'%i,g['naam'],h,g['b'],g['h'],**kw) for i,(g,h) in enumerate(zip(U['bomen'],(31,19,23,33,24,11)))];KP=[kaartboom('kp%d'%i,g['naam'],h,g['b'],g['h'],**kw) for i,(g,h) in enumerate(zip(U['palmen'],(14,15,18,15,4.6,3.2,6.5,2.6)))]
    X=np.concatenate([x[vrij]]+[x[vrij]+r.normal(0,7.5,vrij.sum()) for _ in range(2)]);Y=np.concatenate([y[vrij]]+[y[vrij]+r.normal(0,7.5,vrij.sum()) for _ in range(2)]);ok=(G._p(SO,X,Y,0)<.45)&(G.kust(X,Y)>4)&(np.hypot(X-FC.x,Y-FC.y)>100)&~(vrij_(X,Y) if vrij_ else np.zeros(len(X),bool));X,Y=X[ok],Y[ok];i=r.permutation(len(X));X,Y=X[i],Y[i];m=len(X)
    d=[(W['reus'][0],.06),(W['reus'][1],.06),(W['reus'][2],.05),(W['kroon'][0],.20),(W['kroon'][1],.20),(W['kroon'][2],.17),(W['kroon'][3],.15),(W['palm'][0],.05),(W['palm'][1],.04)];a=0
    for j,(me,q) in enumerate(d):b=min(m,a+int(q*m));n+=planten(G,X[a:b],Y[a:b],me,.75,1.25,zaad+j);a=b
    # extra echte bomen in een brede strook aan deze kant van de rivier: hoog bos met een lage zoom langs het water
    q=r.uniform(-480,330,60000);p=r.uniform(-800,800,60000);kd=G.kust(q,p);ok=(G._p(SO,q,p,0)<.42)&(kd>9)&(np.hypot(q-FC.x,p-FC.y)>100);ok&=~vrij_(q,p) if vrij_ else True;q,p,kd=q[ok],p[ok],kd[ok];h=min(len(q),9500);q,p,kd=q[:h],p[:h],kd[:h];laag=kd<24
    for j,(me,u0,u1) in enumerate(((W['kroon'][0],0,.22),(W['kroon'][1],.22,.42),(W['kroon'][2],.42,.60),(W['kroon'][3],.60,.76),(W['reus'][0],.76,.84),(W['reus'][2],.84,.90),(W['palm'][0],.90,1.))):m_=int((~laag).sum());n+=planten(G,q[~laag][int(u0*m_):int(u1*m_)],p[~laag][int(u0*m_):int(u1*m_)],me,.72,1.22,zaad+60+j)
    m_=int(laag.sum())
    for j,(me,u0,u1,s0,s1) in enumerate(((W['kroon'][2],0,.30,.45,.75),(W['onder'][0],.30,.55,1.,1.9),(W['onder'][2],.55,.80,1.,1.8),(W['palm'][2],.80,1.,.5,.9))):n+=planten(G,q[laag][int(u0*m_):int(u1*m_)],p[laag][int(u0*m_):int(u1*m_)],me,s0,s1,zaad+70+j)
    # doorlopende randen: laag en dicht aan het water, hoog bos daarachter, en rond de open plek
    B_=(U['bosrand']['b'],U['bosrand']['h']);M_=(U['mangrove']['b'],U['mangrove']['h']);v=lambda x,y:max(.2,float(G.hoogte(x,y)))
    weg=lambda p:(p[0]<330 and -760<p[1]<760) or hypot(p[0]-FC.x,p[1]-FC.y)<100 or bool(vrij_ and vrij_(np.array([p[0]]),np.array([p[1]]))[0])
    def delen(L):
        for l in L:
            st=[]
            for p in l:
                if weg(p):
                    if len(st)>4:yield st
                    st=[]
                else:st.append(p)
            if len(st)>4:yield st
    k=0
    for niv,h,pl,(b,hh),hel in((7,11.,'mangrove_strook.png',M_,1.5),(20,24.,'bosrand_strook.png',B_,1.35),(46,29.,'bosrand_strook.png',B_,1.15)):
        for l in delen(rand_lijnen(SK,niv)):strook('rand%d_%d'%(niv,k),l,h,b,hh,v,start=k*.37,plaat=pl,hel=hel,verz=1.08,licht=.30);k+=1
    dicht=(SK>4)&(SO<.45);import cv2;dicht=cv2.morphologyEx(dicht.astype(np.uint8),cv2.MORPH_OPEN,np.ones((7,7),np.uint8)).astype(float);dicht=cv2.GaussianBlur(dicht,(0,0),1.5)
    for niv,h,hel in((.35,21.,1.35),(.8,27.,1.15)):
        if rand3d:# rond de open plek echte bomen langs de bosrand in plaats van een beeldstrook
            Q=np.array([(p[0],p[1]) for l in rand_lijnen(dicht,niv,240.,9) for p in l]);Q=Q[(np.hypot(Q[:,0]-FC.x,Q[:,1]-FC.y)<1100)];m_=len(Q);q=np.concatenate([Q+r.normal(0,s_,(m_,2)) for s_ in(5.,8.,11.)]);r.shuffle(q)
            for j,(me,u0,u1,s0,s1) in enumerate(((W['kroon'][0],0,.18,.7,1.2),(W['kroon'][1],.18,.36,.7,1.2),(W['kroon'][2],.36,.52,.7,1.15),(W['kroon'][3],.52,.66,.7,1.2),(W['reus'][1],.66,.73,.7,1.05),(W['onder'][0],.73,.86,1.1,2.1),(W['palm'][1],.86,1.,.6,1.05))):i0,i1=int(u0*len(q)),int(u1*len(q));n+=planten(G,q[i0:i1,0],q[i0:i1,1],me,s0,s1,zaad+int(niv*100)+j)
        for l in [l for l in rand_lijnen(dicht,niv,240.,9) if not rand3d or min(hypot(p[0]-FC.x,p[1]-FC.y) for p in l)>1100]:strook('open%d_%d'%(int(niv*100),k),l,h,B_[0],B_[1],v,start=k*.29,plaat='bosrand_strook.png',hel=hel,verz=1.08,licht=.30);k+=1
    # lage planten langs het water en aan de voet van de bosrand
    q=r.uniform(-2000,2000,70000);p=r.uniform(-1500,2050,70000);kd=G.kust(p,q);ok=(kd>1.)&(kd<15)&(np.hypot(p-FC.x,q-FC.y)>58)&~((p<260)&(q>-60)&(q<330)&(r.random(70000)<.80));p,q=p[ok],q[ok];L_=[W['onder'][0],W['onder'][1],W['onder'][2],pisang(5),pisang(6),W['onder'][0]];h=len(p)//len(L_)
    for i,me in enumerate(L_):n+=planten(G,p[i*h:(i+1)*h],q[i*h:(i+1)*h],me,.7,1.35,zaad+30+i)
    # kronendak veraf: gesloten bos van boven gezien
    s_=3;ii,jj=np.meshgrid(np.arange(0,N_,s_),np.arange(0,N_,s_),indexing='xy');mk=(SK>60)&(SO<.2);R3=2.4;g=np.linspace(-R3,R3,260);gx,gy=np.meshgrid(g*2100,g*2100);kd=G.kust(gx,gy);op=G._p(SO,gx,gy,0.);buiten=(np.abs(gx)>2090)|(np.abs(gy)>2090);hoog=np.array([noise.noise(V((a*.011,b*.011,3.))) for a,b in zip(gx.ravel(),gy.ravel())]).reshape(gx.shape)*4.5+13.5;goed=(kd>70)&(op<.12)&(np.hypot(gx-FC.x,gy-FC.y)>230);hoog=np.where(goed,hoog,-30.);M=gx.shape[0];a=(np.arange(M-1)[:,None]*M+np.arange(M-1)[None]).ravel();F=np.stack([a,a+1,a+M+1,a+M],1);ok=goed.ravel()[F].all(1);kr=bpy.data.materials.new('kronendak');N1,L1,b1=knopen(kr);tc=N1.new('ShaderNodeTexCoord');mp=N1.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1/230,)*3;L1.new(tc.outputs['Object'],mp.inputs[0]);t=N1.new('ShaderNodeTexImage');t.image=img(HFM+'bos_boven.jpg');L1.new(mp.outputs[0],t.inputs[0]);hs=N1.new('ShaderNodeHueSaturation');hs.inputs['Value'].default_value=1.25;L1.new(t.outputs[0],hs.inputs['Color']);L1.new(hs.outputs[0],b1.inputs['Base Color']);b1.inputs['Roughness'].default_value=.95;b1.inputs['Specular IOR Level'].default_value=.1;bw=N1.new('ShaderNodeRGBToBW');L1.new(t.outputs[0],bw.inputs[0]);bp=N1.new('ShaderNodeBump');bp.inputs['Strength'].default_value=1.;bp.inputs['Distance'].default_value=4.;L1.new(bw.outputs[0],bp.inputs['Height']);L1.new(bp.outputs[0],b1.inputs['Normal']);netje('kronendak',np.stack([gx.ravel(),gy.ravel(),hoog.ravel()],1),F[ok],kr,None,1);return n,KB,KP
# ---- losse hulpstukken
_GB=None
def gh(x,y):
    """hoogte van het gebouwde landoppervlak op een plek (straal van boven op het landmodel)"""
    global _GB
    if _GB is None:
        from mathutils.bvhtree import BVHTree
        me=bpy.data.objects['surland'].data;n=len(me.vertices);v=np.empty(n*3,np.float32);me.vertices.foreach_get('co',v);m=len(me.polygons);f=np.empty(m*4,np.int32);me.loops.foreach_get('vertex_index',f);_GB=BVHTree.FromPolygons([tuple(q) for q in v.reshape(-1,3).tolist()],f.reshape(-1,4).tolist())
    h=_GB.ray_cast(V((x,y,500.)),V((0,0,-1.)));return h[0].z if h[0] else 0.
def dekmat(naam,tex,sch,tint,ruis_=1.6,drempel=.42):
    """laag die met een rafelige rand over de grond ligt (pad, as, erf); dekking uit het punt-attribuut 'dek'"""
    m=bpy.data.materials.new(naam);N,L,b=knopen(m);b.inputs['Roughness'].default_value=.95;b.inputs['Specular IOR Level'].default_value=.1;geo=N.new('ShaderNodeNewGeometry')
    if tex:
        q=N.new('ShaderNodeMapping');q.inputs['Scale'].default_value=(sch,)*3;L.new(geo.outputs['Position'],q.inputs[0]);t=N.new('ShaderNodeTexImage');t.image=img(P+'tex/'+tex+'_diff_2k.jpg');L.new(q.outputs[0],t.inputs[0]);mx=N.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1.;L.new(t.outputs[0],mx.inputs[6]);mx.inputs[7].default_value=(*tint,1);L.new(mx.outputs[2],b.inputs['Base Color'])
    else:b.inputs['Base Color'].default_value=(*tint,1)
    n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=ruis_;n.inputs['Detail'].default_value=5;L.new(geo.outputs['Position'],n.inputs['Vector']);a=N.new('ShaderNodeAttribute');a.attribute_name='dek';s=N.new('ShaderNodeMath');s.operation='ADD';L.new(a.outputs['Fac'],s.inputs[0]);L.new(n.outputs[0],s.inputs[1]);r=N.new('ShaderNodeMapRange');r.interpolation_type='SMOOTHSTEP';r.inputs[1].default_value=.62+drempel;r.inputs[2].default_value=.92+drempel;L.new(s.outputs[0],r.inputs[0]);tr=N.new('ShaderNodeBsdfTransparent');ms=N.new('ShaderNodeMixShader');L.new(r.outputs[0],ms.inputs[0]);L.new(tr.outputs[0],ms.inputs[1]);L.new(b.outputs[0],ms.inputs[2]);o=next(x for x in N if x.type=='OUTPUT_MATERIAL');L.new(ms.outputs[0],o.inputs[0]);m['alfa']=ms.name;return m
def pad(punten_,b=3.,mat=None,naam='pad'):
    """uitgelopen pad over het land, met rafelige kanten"""
    P_=[V((*p,0)) for p in punten_];K_=[]
    for a,c in zip(P_,P_[1:]):n=max(2,int((c-a).length/1.5));K_+=[a.lerp(c,i/n) for i in range(n)]
    K_.append(P_[-1]);v,f,d=[],[],[]
    for i,p in enumerate(K_):
        t=(K_[min(i+1,len(K_)-1)]-K_[max(0,i-1)]).normalized();n=V((-t.y,t.x,0));p=p+n*(1.1*noise.noise(V((i*.13,2.,1.))))
        for j in range(7):u=(j/6-.5)*b;q=p+n*u;v.append((q.x,q.y,gh(q.x,q.y)+.05));d.append(1.-abs(j/6-.5)*1.7)
    for i in range(len(K_)-1):
        for j in range(6):a=i*7+j;f.append((a,a+1,a+8,a+7))
    return netje(naam,np.array(v,np.float32),np.array(f),mat,None,1,{'dek':np.array(d)})
def vlek(x,y,rx,ry,hoek,mat,naam='vlek'):
    """onregelmatige vlek op de grond"""
    v,f,d=[(x,y,gh(x,y)+.06)],[],[1.];n=26
    for q in range(1,5):
        for i in range(n):a=i/n*tau;u=V((cos(a)*rx*q/4,sin(a)*ry*q/4,0));u.rotate(Matrix.Rotation(hoek,3,'Z').to_quaternion());v.append((x+u.x,y+u.y,gh(x+u.x,y+u.y)+.06));d.append(1.-.85*(q/4)**2.2)
    for q in range(4):
        for i in range(n):
            j=(i+1)%n
            if q==0:f.append((0,1+i,1+j,1+j))
            else:a=1+(q-1)*n;f.append((a+i,a+n+i,a+n+j,a+j))
    me=bpy.data.meshes.new(naam);me.from_pydata(v,[],[t if len(set(t))==4 else t[:3] for t in f]);me.attributes.new('dek','FLOAT','POINT').data.foreach_set('value',np.array(d,np.float32));me.materials.append(mat);o=bpy.data.objects.new(naam,me);C().link(o);return o
def _paalmesh(naam,mat,r1=.16,r2=.10):
    me=bpy.data.meshes.get(naam)
    if me:return me
    v,f=[],[];S=8
    for k,(z,r) in enumerate(((-1.5,r1),(-.4,r1*.93),(.6,(r1+r2)/2),(1.5,r2))):v+=[(cos(i/S*tau)*r+.02*k%.03,sin(i/S*tau)*r,z) for i in range(S)]
    for k in range(3):f+=[(k*S+i,k*S+(i+1)%S,(k+1)*S+(i+1)%S,(k+1)*S+i) for i in range(S)]
    f+=[tuple(range(3*S,4*S)),tuple(reversed(range(S)))];me=bpy.data.meshes.new(naam);me.from_pydata(v,[],f);uv=me.uv_layers.new(name='UVMap')
    for l in me.loops:c=me.vertices[l.vertex_index].co;uv.data[l.index].uv=(atan2(c.y,c.x)/tau*2,c.z)
    me.materials.append(mat);return me
def houtmat():return bpy.data.materials.get('surpaal') or foto('surpaal',('rough_wood_diff_4k.jpg','rough_wood_nor_gl_4k.jpg','rough_wood_rough_4k.jpg'),(.5,1.5),(.80,.62,.46),(.6,1),1.,hel=1.2,verz=.8)
def paal(a,b,d=1.,zwart=0):
    a,b=V(a),V(b);r_=b-a;me=_paalmesh('paal_zwart' if zwart else 'paal_hout',(bpy.data.materials.get('verkoold') or eff('verkoold',(.014,.013,.012),.95)) if zwart else houtmat());o=bpy.data.objects.new('paal',me);o.matrix_world=Matrix.Translation((a+b)/2)@r_.to_track_quat('Z','Y').to_matrix().to_4x4()@Matrix.Diagonal((d,d,r_.length/3.,1));C().link(o);return o
def steenmesh(i):
    me=bpy.data.meshes.get('brok%d'%i)
    if me:return me
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1.);o=bpy.context.active_object;me=o.data;me.name='brok%d'%i
    for v in me.vertices:n=v.co.normalized();k=1+.42*noise.noise(n*1.3+V((i*7.,1,2)))+.16*noise.noise(n*3.1+V((i*3.,4,2)));v.co=V((v.co.x*k*1.15,v.co.y*k*.9,v.co.z*k*.68))
    me.materials.clear();me.materials.append(bpy.data.materials.get('brokmat') or foto('brokmat',fm('old_stone_wall'),(.8,.8),(1.0,.86,.68),(.8,1),1.2,gen=1,hel=1.0,verz=.7));bpy.data.objects.remove(o);return me
def steenhoop(x,y,r_,n,z0=None,zaad=1):
    r=random.Random(zaad)
    for i in range(n):a=r.random()*tau;d=r_*sqrt(r.random());h=max(0,(1-d/r_))*r_*.52*r.random();o=bpy.data.objects.new('brok',steenmesh(i%5));z=(gh(x+cos(a)*d,y+sin(a)*d) if z0 is None else z0);o.matrix_world=Matrix.Translation((x+cos(a)*d,y+sin(a)*d,z+h+.08))@Euler3(r.random()*6,r.random()*6,r.random()*6)@Matrix.Scale(r.uniform(.22,.46),4);C().link(o)
def Euler3(a,b,c):return Matrix.Rotation(a,4,'X')@Matrix.Rotation(b,4,'Y')@Matrix.Rotation(c,4,'Z')
def houtstapel(x,y,a,n=4,l=5.,z0=None,d=1.):
    """balken in een stapel"""
    z=gh(x,y) if z0 is None else z0;u=V((cos(a),sin(a),0));w=V((-sin(a),cos(a),0))
    for k in range(n):
        for i in range(n-k):p=V((x,y,z+.16+k*.27))+w*((i-(n-k-1)/2)*.32);paal(p-u*l/2,p+u*l/2,d)
# ---- suikerriet als echte planten
def rietpol(zaad=1,stok=11,R_=.62):
    """pol suikerriet: stengels van twee tot drie meter met lange overhangende bladeren en hier en daar een pluim"""
    r=random.Random(zaad);v,f,mi,tt=[],[],[],[]
    def q4(a,b,c,d,m,t):n=len(v);v.extend([tuple(a),tuple(b),tuple(c),tuple(d)]);f.append((n,n+1,n+2,n+3));mi.append(m);tt.append(min(1,max(0,t)))
    for s in range(stok):
        a=r.random()*tau;d=R_*r.random()**.6;p=V((cos(a)*d,sin(a)*d,0));h=r.uniform(1.8,2.7);kn=V((cos(a)*r.uniform(0,.4),sin(a)*r.uniform(0,.4),h));w=.026
        for k in range(3):b0,b1=k/3*tau,(k+1)/3*tau;e0,e1=V((cos(b0)*w,sin(b0)*w,0)),V((cos(b1)*w,sin(b1)*w,0));q4(p+e0,p+e1,p+kn+e1*.8,p+kn+e0*.8,0,r.uniform(.3,.8))
        for i in range(8):
            z=.30+.70*i/7;pr=p+kn*z;az=r.random()*tau;L_=r.uniform(.95,1.55);br=r.uniform(.030,.046);hk=r.uniform(.95,1.42);ri=V((cos(az),sin(az),0));zij=V((-sin(az),cos(az),0));n=5
            for j in range(n):hk-=.26+.17*j;nx=pr+(ri*cos(hk)+V((0,0,sin(hk))))*(L_/n);b0=br*(.6 if j==0 else 1-(j/n)**2.2);b1=br*(1-((j+1)/n)**2.2);q4(pr-zij*b0,pr+zij*b0,nx+zij*b1,nx-zij*b1,1,.18+.70*z+r.uniform(-.2,.2));pr=nx
        if r.random()<.065:
            t=p+kn;h2=r.uniform(.45,.70)
            for k in range(3):b0=k/3*pi;e=V((cos(b0)*.075,sin(b0)*.075,0));m_=t+V((0,0,h2*.35));q4(t-e*.15,t+e*.15,m_+e,m_-e,2,.5);q4(m_-e,m_+e,t+V((0,0,h2))+e*.1,t+V((0,0,h2))-e*.1,2,.5)
    me=bpy.data.meshes.new('riet%d'%zaad);me.from_pydata(v,[],f);me.polygons.foreach_set('material_index',mi);me.attributes.new('tint','FLOAT','FACE').data.foreach_set('value',tt);me.update()
    for m in((bpy.data.materials.get('rietstok') or eff('rietstok',(.22,.23,.07),.6)),(bpy.data.materials.get('rietblad') or bomen.bladmat('rietblad',(.030,.060,.010),(.200,.290,.050),licht=.44)),(bpy.data.materials.get('rietpluim_') or eff('rietpluim_',(.36,.30,.22),.95))):me.materials.append(m)
    return me
def graspol(zaad=1,n=30):
    """pol hoog gras"""
    r=random.Random(zaad);v,f,tt=[],[],[]
    for s in range(n):
        a=r.random()*tau;d=.34*sqrt(r.random());pr=V((cos(a)*d,sin(a)*d,-.03));h=r.uniform(.28,.78);az=r.random()*tau;hk=r.uniform(1.12,1.52);ri=V((cos(az),sin(az),0));zij=V((-sin(az),cos(az),0));b=r.uniform(.009,.016);K=4;t=r.uniform(-.2,.25)
        for j in range(K):hk-=.14+.13*j;nx=pr+(ri*cos(hk)+V((0,0,sin(hk))))*(h/K);b0,b1=b*(1-j/K),b*(1-(j+1)/K)+.001;k=len(v);v+=[tuple(pr-zij*b0),tuple(pr+zij*b0),tuple(nx+zij*b1),tuple(nx-zij*b1)];f.append((k,k+1,k+2,k+3));tt.append(min(1,max(0,.25+.6*j/K+t)));pr=nx
    me=bpy.data.meshes.new('gras%d'%zaad);me.from_pydata(v,[],f);me.attributes.new('tint','FLOAT','FACE').data.foreach_set('value',tt);me.update();me.materials.append(bpy.data.materials.get('grasblad') or bomen.bladmat('grasblad',(.070,.085,.020),(.270,.270,.080),licht=.45));return me
def hooggras(G,oog,paden=(),vlekken=(),n=95000,R=230.,zaad=21):
    """ruig gras rond de camera: dicht en fijn vooraan, dunner en groter verderop; paden en brandplekken blijven vrij"""
    r=np.random.default_rng(zaad);d=R*r.random(n)**.72;a=r.random(n)*tau;x=oog[0]+np.cos(a)*d;y=oog[1]+np.sin(a)*d;k=(G._p(SO,x,y,0)>.08)&(G.kust(x,y)>4.5)&(np.hypot(x-FC.x,y-FC.y)>45);x,y,d=x[k],y[k],d[k];ru=np.array([noise.noise(V((p*.035,q*.035,3.)))+.5*noise.noise(V((p*.14,q*.14,8.))) for p,q in zip(x,y)]);k=ru>-.30+.25*r.random(len(x))
    for P_,b in paden:
        for (ax,ay),(bx,by) in zip(P_,P_[1:]):dx,dy=bx-ax,by-ay;t=np.clip(((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy+1e-6),0,1);k&=np.hypot(x-ax-t*dx,y-ay-t*dy)>b
    for vx,vy,vr in vlekken:k&=np.hypot(x-vx,y-vy)>vr*(.86+.2*r.random(len(x)))
    x,y,d=x[k],y[k],d[k];o=np.argsort(d);x,y=x[o],y[o];m=len(x);t=0
    for i,(u0,u1,s0,s1) in enumerate(((0,.34,.55,1.05),(.34,.67,.8,1.4),(.67,1.,1.1,2.0))):
        for j in range(3):q=np.arange(int(u0*m),int(u1*m))[j::3];t+=planten(G,x[q],y[q],graspol(301+j),s0,s1,zaad+i*3+j)
    print('graspollen',t,flush=True)
def pisang(zaad=1,h=1.9,n=9):
    """bakbanaan: korte stam met grote gescheurde bladeren (voedselgrond)"""
    r=random.Random(zaad);v,f,mi,tt=[],[],[],[]
    def q4(a,b,c,d,m,t):k=len(v);v.extend([tuple(a),tuple(b),tuple(c),tuple(d)]);f.append((k,k+1,k+2,k+3));mi.append(m);tt.append(min(1,max(0,t)))
    for i in range(7):a,b=i/7*tau,(i+1)/7*tau;q4((cos(a)*.13,sin(a)*.13,-.1),(cos(b)*.13,sin(b)*.13,-.1),(cos(b)*.08,sin(b)*.08,h),(cos(a)*.08,sin(a)*.08,h),0,.5)
    for i in range(n):
        az=i*2.4+r.random()*.5;hk=r.uniform(.7,1.35);L_=r.uniform(1.7,2.5);ri=V((cos(az),sin(az),0));zij=V((-sin(az),cos(az),0));p=V((0,0,h));K=9
        for j in range(K):
            hk-=.13+.045*j;q=p+(ri*cos(hk)+V((0,0,sin(hk))))*(L_/K);b0,b1=[.34*sin(pi*min(1,max(0,(x-.1)/.95)))**.6 if x>.12 else .02 for x in(j/K,(j+1)/K)]
            for s in(-1,1):o=V((0,0,-.35));gat=r.uniform(.0,.05);q4(p,q-(q-p)*gat,q-(q-p)*gat+zij*s*b1+o*b1,p+zij*s*b0+o*b0,1,.35+.4*j/K+r.uniform(-.2,.2))
            p=q
    me=bpy.data.meshes.new('pisang%d'%zaad);me.from_pydata(v,[],f);me.polygons.foreach_set('material_index',mi);me.attributes.new('tint','FLOAT','FACE').data.foreach_set('value',tt);me.update()
    for m in((bpy.data.materials.get('pisangstam') or eff('pisangstam',(.16,.17,.07),.7)),(bpy.data.materials.get('pisangblad') or bomen.bladmat('pisangblad',(.028,.062,.012),(.150,.260,.045),licht=.45))):me.materials.append(m)
    return me
def stronk(zaad=1):
    r=random.Random(zaad);S=11;v,f=[],[];top=[r.uniform(.45,.95) for _ in range(S)]
    for k,(z,d) in enumerate(((-.2,.62),(.12,.44),(.45,.36))):v+=[(cos(i/S*tau)*d*(1+.16*sin(i*3+k)),sin(i/S*tau)*d*(1+.16*sin(i*3+k)),z) for i in range(S)]
    v+=[(cos(i/S*tau)*.33,sin(i/S*tau)*.33,top[i]) for i in range(S)]+[(0,0,.42)]
    for k in range(3):f+=[(k*S+i,k*S+(i+1)%S,(k+1)*S+(i+1)%S,(k+1)*S+i) for i in range(S)]
    f+=[(3*S+i,3*S+(i+1)%S,4*S) for i in range(S)];me=bpy.data.meshes.new('stronk%d'%zaad);me.from_pydata(v,[],f);me.materials.append(bpy.data.materials.get('stronkmat') or eff('stronkmat',(.050,.038,.028),.95));return me
def boomstam(zaad=1):
    r=random.Random(zaad);S=9;v,f=[],[];K=8;b1=r.uniform(-.3,.3)
    for k in range(K+1):u=k/K;d=.34*(1-.45*u);v+=[(-3.6+7.2*u,b1*sin(u*3)+cos(i/S*tau)*d,.22+sin(i/S*tau)*d) for i in range(S)]
    for k in range(K):f+=[(k*S+i,k*S+(i+1)%S,(k+1)*S+(i+1)%S,(k+1)*S+i) for i in range(S)]
    f+=[tuple(range(S)),tuple(reversed(range(K*S,(K+1)*S)))];me=bpy.data.meshes.new('stam%d'%zaad);me.from_pydata(v,[],f);me.polygons.foreach_set('use_smooth',[True]*len(f));me.materials.append(bpy.data.materials.get('stronkmat') or eff('stronkmat',(.050,.038,.028),.95));return me
# stand per veld: 1 rijp riet, .45 jong riet, 0 pas ontgonnen grond met stronken
VSTAND=[1,.45,1,1,1,1,1,1,0,1,1,1,.45,1,1]
def _bocht(x,y):
    """de akkers liggen niet langs een liniaal: alles schuift een paar meter mee met een zachte bocht"""
    return x+6.*np.sin(y*.013+.6)+2.6*np.sin(y*.041+x*.017),y+5.*np.sin(x*.015+1.2)+2.2*np.sin(x*.047+y*.02)
def rietvelden(G,oog):
    """alle velden met echte rietpollen in rijen; dichtbij fijner dan veraf"""
    J=json.load(open(TX+'sur.json'));r=np.random.default_rng(3);PL=[rietpol(201+i) for i in range(4)];tot=0;X=[[] for _ in range(12)];S0=[]
    onder=eff('rietonder',(.030,.046,.012),.95);kaal=dekmat('kaal','brown_mud_dry',.13,(.86,.62,.44),.5,.10);ST=[];LG_=[]
    for i,(a,b,c,d) in enumerate(J['velden']):
        st=VSTAND[i%len(VSTAND)];af=hypot((a+c)/2-oog[0],(b+d)/2-oog[1])
        if st==0:
            x=r.uniform(a,c,46);y=r.uniform(b,d,46);ST.append((x,y));x=r.uniform(a,c,22);y=r.uniform(b,d,22);LG_.append((x,y));bx,by=_bocht((a+c)/2,(b+d)/2);vlek(bx,by,62,60,0.,kaal,'ontgonnen');continue
        rx,ry,k=(1.35,.82,1.) if af<330 else (1.9,1.25,1.32);nx=int((c-a)/rx);ny=int((d-b)/ry);x,y=np.meshgrid(a+(np.arange(nx)+.5)*rx,b+(np.arange(ny)+.5)*ry);x=x.ravel()+r.normal(0,.16,nx*ny);y=y.ravel()+r.normal(0,.22,nx*ny)
        n1=np.array([noise.noise(V((p*.05,q*.05,i+.5))) for p,q in zip(x,y)]);kr=1.6+2.4*n1;rand=np.minimum(np.minimum(x-a,c-x),np.minimum(y-b,d-y))-kr;ok=(rand>0)&(r.random(len(x))>.05);x,y,n1=x[ok],y[ok],n1[ok];bx,by=_bocht(x,y);q=r.permutation(len(bx));bx,by=bx[q],by[q]
        for j,me in enumerate(PL):s=slice(j*len(bx)//4,(j+1)*len(bx)//4);tot+=planten(G,bx[s],by[s],me,.80*st*k,1.16*st*k,900+i*4+j)
        # donkere onderlaag, zodat er geen kale grond door het riet schemert
        gx,gy=np.meshgrid(np.linspace(a+4.5,c-4.5,52),np.linspace(b+4.5,d-4.5,50));hx,hy=_bocht(gx,gy);ra=np.minimum(np.minimum(gx-a,c-gx),np.minimum(gy-b,d-gy));z=G.hoogte(hx,hy)+np.clip((ra-5.)/4.,0,1)*1.30*st-.25;q=(np.arange(49)[:,None]*52+np.arange(51)[None]).ravel();netje('rietonder%d'%i,np.stack([hx.ravel(),hy.ravel(),z.ravel()],1),np.stack([q,q+1,q+53,q+52],1),onder)
    # stronken en geblakerde stammen: het land was pas uit het bos gehakt
    x=r.uniform(-440,170,420);y=r.uniform(-640,-190,420);bx,by=x,y;vrij=np.ones(len(x),bool)
    for a,b,c,d in J['velden']:vrij&=~((x>a+2)&(x<c-2)&(y>b+2)&(y<d-2))
    vrij&=~((x>-96)&(x<12)&(y>-522)&(y<-330));ST.append((bx[vrij][:90],by[vrij][:90]));LG_.append((bx[vrij][90:128],by[vrij][90:128]));x=np.concatenate([q[0] for q in ST]);y=np.concatenate([q[1] for q in ST]);h=len(x)//3
    for j in range(3):planten(G,x[j*h:(j+1)*h],y[j*h:(j+1)*h],stronk(j+1),.7,1.6,700+j)
    x=np.concatenate([q[0] for q in LG_]);y=np.concatenate([q[1] for q in LG_]);h=len(x)//2
    for j in range(2):planten(G,x[j*h:(j+1)*h],y[j*h:(j+1)*h],boomstam(j+1),.6,1.5,710+j)
    x=r.uniform(-440,175,5200);y=r.uniform(-645,-185,5200);vrij=np.ones(len(x),bool);ux,uy=x-(_bocht(x,y)[0]-x),y-(_bocht(x,y)[1]-y)
    for a,b,c,d in J['velden']:vrij&=~((ux>a+1)&(ux<c-1)&(uy>b+1)&(uy<d-1))
    vrij&=~((x>-90)&(x<8)&(y>-520)&(y<-345));x,y=x[vrij],y[vrij];h=len(x)//3
    for j,(me,s0,s1) in enumerate(((W_ONDER[0],.10,.26),(W_ONDER[1],.10,.30),(rietpol(207,7,.4),.30,.62))):planten(G,x[j*h:(j+1)*h],y[j*h:(j+1)*h],me,s0,s1,730+j)
    print('rietpollen',tot,flush=True)
def hutmesh(zaad=1):
    """eenvoudige hut: palen, lemen vlechtwerk, laag ruig palmdak, een deuropening en geen ramen"""
    H=huizen;r=random.Random(zaad);b=H.Vorm();w,d,h=r.uniform(3.4,4.1)/2,r.uniform(4.8,6.0)/2,r.uniform(1.55,1.85);le=(lambda q:(q*1.05,q*.74,q*.50))(r.uniform(.26,.38));nk=h+r.uniform(1.5,1.9)
    b.doos(-w,w,-d,-d+.14,-.2,h,H.KAL,le);b.doos(-w,-w+.14,-d,d,-.2,h,H.KAL,le);b.doos(w-.14,w,-d,d,-.2,h,H.KAL,le);b.doos(-w,-.42,d-.14,d,-.2,h,H.KAL,le);b.doos(.42,w,d-.14,d,-.2,h,H.KAL,le);b.doos(-.42,.42,d-.5,d-.42,-.2,h-.05,H.HOU,.07)
    for x in(-w,-w/3,w/3,w):
        for y in(-d,d):b.doos(x-.06,x+.06,y-.06,y+.06,-.2,h+.05,H.HOU,.55)
    for y in(-d/2,0,d/2):
        for x in(-w,w):b.doos(x-.06,x+.06,y-.06,y+.06,-.2,h+.05,H.HOU,.55)
    # ruig dak in drie lagen met rafelige onderrand
    for k in range(3):
        o_=.55-.06*k;z0=h-.42+.10*k;N=12
        for s in(-1,1):
            for i in range(N):
                y0,y1=-d-.45+(2*d+.9)*i/N,-d-.45+(2*d+.9)*(i+1)/N;e0,e1=r.uniform(-.16,.12),r.uniform(-.16,.12);A=[(s*(w+o_+e0*.6),y0,z0-e0),(s*(w+o_+e1*.6),y1,z0-e1),(0,y1,nk+.05*k),(0,y0,nk+.05*k)];q=(.62+.10*k)*r.uniform(.86,1.1);b.vier(*(A if s>0 else [A[1],A[0],A[3],A[2]]),H.DAK,(q,q*.93,q*.82))
    for y,s in((-d-.40,-1),(d+.40,1)):P_=[(-w-.3,y,h-.35),(w+.3,y,h-.35),(0,y,nk)];b.veel(P_ if s<0 else [P_[1],P_[0],P_[2]],H.DAK,(.5,.46,.40),(1,0,0),(0,0,1))
    me=b.maak('hut%d'%zaad,H.mats('rood','riet','bruin'));me.materials[H.KAL]=bpy.data.materials.get('leem') or foto('leem',fm('brown_mud_dry'),(.45,.45),(1.10,.84,.62),(.85,1),1.2,gen=1,hel=.95,verz=.8);return me
def kalkhoop(x,y,r_=2.2,zaad=1,z0=None):
    """hoop gebluste kalk: onregelmatig, met uitgelopen voet en een natte plek"""
    r=random.Random(zaad);z=gh(x,y) if z0 is None else z0;S,K=34,11;v,f=[],[]
    for k in range(K):
        u=k/(K-1);R_=r_*(1.28-1.22*u**.8);h=r_*.50*u**1.25
        for i in range(S):a=i/S*tau;p=V((cos(a)*R_,sin(a)*R_,h));n=noise.noise(p*.9+V((zaad,0,0)))*.42+noise.noise(p*2.6+V((zaad,3,0)))*.20;q=1+n*(1-.5*u);v.append((x+p.x*q,y+p.y*q*.86,z+max(-.04,h*(1+n*.8)+.05*r.random()*(u>.1))))
    for k in range(K-1):f+=[(k*S+i,k*S+(i+1)%S,(k+1)*S+(i+1)%S,(k+1)*S+i) for i in range(S)]
    f.append(tuple(range((K-1)*S,K*S)));m=bpy.data.materials.get('kalkhoop')
    if not m:m=bpy.data.materials.new('kalkhoop');N_,L,b=knopen(m);n=N_.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=1.7;n.inputs['Detail'].default_value=9;ge=N_.new('ShaderNodeNewGeometry');L.new(ge.outputs['Position'],n.inputs['Vector']);cr=N_.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.36;cr.color_ramp.elements[0].color=(.30,.25,.18,1);cr.color_ramp.elements[1].position=.62;cr.color_ramp.elements[1].color=(.58,.53,.44,1);L.new(n.outputs[0],cr.inputs[0]);L.new(cr.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.95;bp=N_.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.8;bp.inputs['Distance'].default_value=.10;n2=N_.new('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=9.;n2.inputs['Detail'].default_value=8;L.new(ge.outputs['Position'],n2.inputs['Vector']);L.new(n2.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal'])
    return maas('kalkhoop',v,f,m,1)
# ---- het suikerwerk
def plantage(G):
    """suikerwerk zoals op prenten uit de tijd: molen onder een rond rieten dak op een lage heuvel, het kookhuis er direct naast (open kant met ketels en stookgaten), droogloods, opslag, huis van de planter, de hutten van de slaafgemaakte arbeiders met hun voedselgrond. Zonder mensen in beeld."""
    H=huizen;mt=H.mats('rood','riet','bruin');kx,ky,hk=-30.,-420.,.10;g0=gh(kx,ky);aarde=dekmat('erf','grass_path_2',.13,(1.05,.76,.52),.35,.06);vlek(-42,-414,48,40,.1,aarde,'erf');vlek(-40,-486,46,15,.03,aarde,'erf2')
    # heuvel en molen
    mx,my=kx-25.5,ky+.5;v,f=[],[];n=40
    for R_,h in((17.5,-.4),(14.,.55),(11.6,1.32),(10.4,1.4),(0.01,1.42)):v+=[(mx+cos(i/n*tau)*R_*(1+.03*sin(i*1.7)),my+sin(i/n*tau)*R_*(1+.03*cos(i*2.3)),g0+h) for i in range(n)]
    for k in range(4):f+=[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for i in range(n)]
    maas('molenheuvel',v,f,foto('heuvel',fm('grass_path_2'),(.5,.5),(.95,.78,.50),(.85,1),1.2,gen=1),1);b=H.Vorm();R_=9.5;n=20;zz=g0+1.4
    for i in range(n):
        a0,a1=i/n*tau,(i+1)/n*tau;p0=(cos(a0)*R_,sin(a0)*R_,3.5);p1=(cos(a1)*R_,sin(a1)*R_,3.5);t=(0,0,9.8);b.veel([p0,p1,t],H.DAK,1.,(cos((a0+a1)/2+pi/2),sin((a0+a1)/2+pi/2),0),(0,0,1.6));b.veel([p1,p0,(0,0,9.5)],H.HOU,.55);q0=(p0[0]*.985,p0[1]*.985,3.15);q1=(p1[0]*.985,p1[1]*.985,3.15);b.veel([q0,q1,p1,p0],H.DAK,.75,(cos((a0+a1)/2+pi/2),sin((a0+a1)/2+pi/2),0),(0,0,1.));x,y=cos(a0)*8.6,sin(a0)*8.6;b.doos(x-.15,x+.15,y-.15,y+.15,-.2,3.9,H.HOU,.75)
    for dx in(-1.05,0,1.05):b.doos(dx-.42,dx+.42,-.42,.42,.5,2.4,H.HOU,.50)
    b.doos(-2.1,2.1,-.85,.85,0,.5,H.HOU,.7);b.doos(-1.9,1.9,-.30,.30,2.4,2.7,H.HOU,.6);b.doos(-.16,.16,-.16,.16,2.4,8.6,H.HOU,.6)
    for a in(.35,2.45,4.55):b.doos(0,7.0,-.09,.09,2.85,3.03,H.HOU,.62,rot=Matrix.Rotation(a,3,'Z'))
    o=bpy.data.objects.new('molen',b.maak('molen',mt));o.location=(mx,my,zz);C().link(o)
    # kookhuis: lange kant naar de camera open, gemetselde bank met vijf koperen ketels en stookgaten
    L_,B_=30.,9.;b=H.Vorm();dz=3.3;nk=7.6
    for x in np.linspace(-L_/2,L_/2,9):
        for y in(-B_/2,B_/2):b.doos(x-.14,x+.14,y-.14,y+.14,-.4,dz+.2,H.HOU,.72)
    b.doos(-L_/2,L_/2,B_/2-.10,B_/2+.02,-.3,dz,H.HOU,.8);b.doos(L_/2-.05,L_/2+.07,-B_/2,B_/2,-.3,dz,H.HOU,.8);b.doos(-L_/2-.07,-L_/2+.05,-B_/2+2.5,B_/2,-.3,dz,H.HOU,.8)
    for s in(-1,1):
        x=s*(L_/2+.02);b.veel([(x,-B_/2,dz),(x,B_/2,dz),(x,0,nk-.3)][::s],H.HOU,.78,(0,1,0),(0,0,1));e=s*(B_/2+1.0);X0_,X1_=-L_/2-.8,L_/2+.8;A_=[(X0_,e,dz-.55),(X1_,e,dz-.55),(X1_,0,nk),(X0_,0,nk)];lg=hypot(B_/2+1,nk-dz+.55);uv=[(0,0),(X1_-X0_,0),(X1_-X0_,lg),(0,lg)];b.vier(*(A_ if s<0 else [A_[1],A_[0],A_[3],A_[2]]),H.DAK,1.,uv=uv);A2=[(p[0],p[1],p[2]-.32) for p in A_];b.vier(*([A2[1],A2[0],A2[3],A2[2]] if s<0 else A2),H.HOU,.45);b.vier(*([A2[0],A2[1],A_[1],A_[0]] if s<0 else [A2[1],A2[0],A_[0],A_[1]]),H.DAK,.7,uv=[(0,0),(32,0),(32,.32),(0,.32)])
    b.doos(X0_,X1_,-.35,.35,nk-.12,nk+.16,H.DAK,.72);b.doos(-11.5,11.5,-B_/2+.5,-B_/2+2.9,-.2,1.15,H.BAK,(.80,.72,.66));P_=[];ka=Matrix.Rotation(hk,4,'Z');ko=eff('koper',(.62,.30,.16),.35,.85);gl=bpy.data.materials.new('gloed');N,L,bs=knopen(gl);bs.inputs['Base Color'].default_value=(.02,.01,.01,1);bs.inputs['Emission Color'].default_value=(1.,.30,.06,1);bs.inputs['Emission Strength'].default_value=2.2
    for i in range(5):
        x=-9.+i*4.5;b.doos(x-.62,x+.62,-B_/2+.44,-B_/2+.52,-.05,.78,H.HOU,.08);q=V((x,-B_/2+1.7,1.15));bpy.ops.mesh.primitive_torus_add(major_radius=.98-.07*i,minor_radius=.10,major_segments=28,minor_segments=8);k=bpy.context.active_object;k.data.materials.append(ko);k.matrix_world=Matrix.Translation((kx,ky,g0))@ka@Matrix.Translation(q);bpy.ops.mesh.primitive_circle_add(vertices=28,radius=.95-.07*i,fill_type='NGON');k=bpy.context.active_object;k.data.materials.append(eff('sap%d'%i,(.16,.10,.045),.25));k.matrix_world=Matrix.Translation((kx,ky,g0))@ka@Matrix.Translation(q+V((0,0,-.03)));bpy.ops.mesh.primitive_plane_add(size=1);k=bpy.context.active_object;k.data.materials.append(gl);k.matrix_world=Matrix.Translation((kx,ky,g0))@ka@Matrix.Translation((x,-B_/2+.40,.30))@Matrix.Rotation(pi/2,4,'X')@Matrix.Diagonal((.95,.42,1,1));w=Matrix.Translation((kx,ky,g0))@ka@V((x,-B_/2-.3,1.5));P_.append(tuple(w))
    o=bpy.data.objects.new('kookhuis',b.maak('kookhuis',H.mats('rood','riet','grijs')));o.matrix_world=Matrix.Translation((kx,ky,g0))@ka;C().link(o)
    # goot van de molen naar het kookhuis
    a_=V((mx+3.,my-.2,g0+2.35));c_=V((kx-L_/2+1.,ky+.3,g0+1.75))
    for dy in(-.16,.16):paal(a_+V((0,dy,0)),c_+V((0,dy,0)),.42)
    paal(a_+V((0,0,-.1)),c_+V((0,0,-.1)),.7);houtstapel(kx-8,ky-10.5,.12,5,3.2);houtstapel(kx+3.5,ky-11.2,.05,4,3.2);houtstapel(kx+11,ky-10.4,.2,4,3.)
    for i,(x,y,a,w,d,h,q,vd) in enumerate(((6,-440,.10+pi/2,8,18,3.6,'grijs',0),(-70,-448,.25,6,11,3.1,'bruin',0),(-64,-372,.10,8,13,4.3,'licht',1),(-8,-376,1.45,6,10,3.0,'grijs',0))):o=bpy.data.objects.new('opslag',H.huis(w=w,d=d,h=h,soort='hout',trap=0,verd=vd,luik=H.BRUIN,zaad=80+i,stoep=0,schoor=0).maak('opslag%d'%i,H.mats('rood','riet',q)));o.location=(x,y,gh(x,y)-.05);o.rotation_euler=(0,0,a);C().link(o)
    # de hutten van de slaafgemaakte arbeiders, met hun voedselgrond ernaast
    hut=[hutmesh(i+1) for i in range(6)];r=random.Random(12)
    for i in range(14):x=-82+(i%7)*13.2+r.uniform(-1.4,1.4);y=-481-(i//7)*12.5+r.uniform(-1.2,1.2);y+=r.uniform(-1.6,1.6);o=bpy.data.objects.new('hut',hut[(i*5+i//6)%6]);o.location=(x,y,gh(x,y)-.05);o.rotation_euler=(0,0,r.uniform(-.34,.34)+pi*(i%3==1)+pi/2*(i%5==2));o.scale=(r.uniform(.9,1.1),r.uniform(.9,1.12),r.uniform(.92,1.08));C().link(o)
    q=np.random.default_rng(8);x,y=np.meshgrid(np.arange(-90,-44,2.6),np.arange(-519,-502,2.7));x=x.ravel()+q.normal(0,.3,x.size);y=y.ravel()+q.normal(0,.3,y.size);h=len(x)//2;planten(G,x[::2],y[::2],pisang(1),.8,1.25,61);planten(G,x[1::2],y[1::2],pisang(2),.8,1.25,62);x,y=np.meshgrid(np.arange(-40,6,1.5),np.arange(-519,-502,1.5));x=x.ravel()+q.normal(0,.2,x.size);y=y.ravel()+q.normal(0,.2,y.size);planten(G,x,y,W_ONDER[0],.16,.30,63)
    zd=dekmat('padgrond','grass_path_2',.17,(1.10,.80,.55),.9,.10)
    for p,b_ in(([(-40,-405),(20,-416),(70,-416),(125,-412),(172,-404)],5.),([(-44,-432),(-46,-470),(-46,-498)],3.4),([(-99,-640),(-99,-560),(-99,-500),(-88,-440),(-60,-425)],4.5),([(-99,-500),(-99,-420),(-99,-310)],4.),([(-86,-487),(4,-487)],3.)):pad([tuple(float(w) for w in _bocht(np.float64(a),np.float64(c))) if a<=-99 else (a,c) for a,c in p],b_,zd)
    return P_
# ---- het fort
PADEN=[]
def surfort(G,half=1,vl='UNIE',t=0.,hoogte=1.):
    """vijfhoekig fort aan het water. half=1: februari 1667 volgens het verslag van gouverneur Byam: alleen een bastion en een muur aan de rivierkant af, de rest kale muren van ongeveer tien voet (een stuk aan de rivier acht of negen voet), lage geschutsvloeren, planken op stenen als omloop, twaalf stukken op hun affuit en negen lopen zonder. half=0: af, zoals in oktober 1667"""
    F=[]
    for i in range(5):
        a=i/5*tau
        for R_,b in((FR,-.33),(FB*.88,-.20),(FB,0),(FB*.88,.20),(FR,.33)):F.append(V((FC.x+cos(a+b)*R_,FC.y+sin(a+b)*R_)))
    n=len(F);h0=1.9;RK={}
    def off(k):
        if k in RK:return RK[k]
        R=[]
        for i in range(n):p,a,b=F[i],F[i-1],F[(i+1)%n];u=(p-a).normalized();v=(b-p).normalized();n1=V((u.y,-u.x));n2=V((v.y,-v.x));m=(n1+n2).normalized();R.append(p+m*(k/max(.5,m.dot(n1))))
        RK[k]=R;return R
    AF=[(1.9,-2.2),(1.1,2.6),(.75,4.55),(.55,5.2),(-.1,5.35),(-.6,5.25),(-.85,4.2),(-3.4,4.1),(-4.2,3.4),(-6.0,.4),(-6.5,-.2)]
    LG=lambda h:[(1.9,-2.2),(1.2,h*.5),(1.05,h-.42),(.95,h),(.42,h+.03),(-.12,h),(-.26,h-.42),(-.40,h*.45),(-.5,.22),(-1.6,.12),(-6.5,-.2)]
    v,f,uv,ma_=[],[],[],[];kol=[];HW={}
    for i in range(n):m=max(2,int((F[(i+1)%n]-F[i]).length/.7));kol+=[(i,q/m) for q in range(m)]
    M=len(kol);B=len(AF);is_af=lambda i:(not half) or i<5
    for ci,(i,a) in enumerate(kol):
        af=is_af(i);hh=(2.6 if i>=20 else 3.05)+.30*round(1.25*noise.noise(V((ci*.17,3.3,.7))));HW.setdefault(i,[]).append(hh)
        for j,(k,h) in enumerate(AF if af else LG(hh)):p=off(k)[i].lerp(off(k)[(i+1)%n],a);q=V((p.x*.5,p.y*.5,h));r=noise.noise(q)*.20+noise.noise(q*3.7)*.10;g=(.7 if 2<j<9 else .2) if af else .32;v.append((p.x+r*.5,p.y+noise.noise(q+V((9,3,1)))*.2,h0+h+r*g));uv.append((ci*.7,j*.9))
    for ci in range(M):
        af=is_af(kol[ci][0])
        for j in range(B-1):a,b=ci*B+j,((ci+1)%M)*B+j;f.append((a,b,b+1,a+1));ma_.append((0 if j<2 else 2 if j in(6,7) else 1) if af else (0 if j<8 else 2))
    st=foto('surmuur',fm('old_stone_wall'),(.36,.36),(.92,.80,.64),(.7,1),1.8,gen=1,hel=.92,verz=.85);zo=foto('surzode',fm('leafy_grass'),(.42,.42),(.55,.80,.30),(.85,1),1.4,gen=1);pd=foto('surpad',fm('grass_path_2'),(.17,.17),(1.05,.78,.54),(.8,1),1.0,gen=1);o=maas('surfort',v,f,None,1);[o.data.materials.append(x) for x in(st,zo,pd)];o.data.polygons.foreach_set('material_index',ma_);import mathutils
    q=off(-5.8);t_=mathutils.geometry.tessellate_polygon([[V((a.x,a.y,0)) for a in q]]);maas('surplein',[(a.x,a.y,h0+.18) for a in q],[tuple(x) for x in t_],pd,0);H=huizen;r=random.Random(9)
    for (x,y,a,w,d,h,z) in((-6.5,2.5,.31,5,11,3.2,41),(6.5,4,-.95,4.6,9,3.0,43),(2.5,-8.,1.5,4.4,7,2.8,45)):me=H.huis(w=w,d=d,h=h,soort='hout',trap=0,verd=0,luik=H.BRUIN,zaad=z,stoep=0,schoor=0).maak('surhuis%d'%z,H.mats('rood','riet','bruin'));o=bpy.data.objects.new('surhuis',me);o.location=(FC.x+x,FC.y+y,h0+.1);o.rotation_euler=(0,0,a);C().link(o)
    L_=[o for o in laad(P+'cannon_01/cannon_01_4k.blend',lambda n:n.startswith('cannon_01') and 'ball' not in n)]
    def stuk(a,b,R_,z,dr=None):
        x,y=FC.x+cos(a+b)*R_,FC.y+sin(a+b)*R_;MM=Matrix.Translation((x,y,h0+z))@Matrix.Rotation((a+b*2.2 if dr is None else dr)+pi/2,4,'Z')@Matrix.Scale(1.25,4)
        for o in L_:q=bpy.data.objects.new('surstuk',o.data);q.matrix_world=MM@Matrix.Translation(o.location);C().link(q)
    for i in range(5):
        a=i/5*tau;z=4.25
        if half and i:
            hv=(2.6 if i==4 else 3.05)-.52;z=hv+.02;b=H.Vorm();[b.doos(-4.6,3.9,-4.2+j*.42,-4.2+j*.42+.39,hv-.16+.012*(j%3),hv+.012*(j%3),H.HOU,(.30+.10*((j*7)%5)/4,.25+.09*((j*7)%5)/4,.20+.07*((j*7)%5)/4),ond=1) for j in range(20)]
            for x in(-4.3,-1.5,1.3,3.6):
                for y in(-3.9,0,3.9):b.doos(x-.13,x+.13,y-.13,y+.13,-.2,hv-.14,H.HOU,.7)
            o=bpy.data.objects.new('vloer',b.maak('vloer%d'%i,H.mats('rood','riet','bruin')));o.matrix_world=Matrix.Translation((FC.x+cos(a)*24.3,FC.y+sin(a)*24.3,h0))@Matrix.Rotation(a,4,'Z');C().link(o)
        for b in(-.105,.105):stuk(a,b,FB*(.86 if not(half and i) else .815),z)
    if half:
        for b in(-.12,.12):stuk(tau/10,b,FR*.82,4.12,tau/10)
        loop=next(o for o in L_ if 'barrel' in o.name)
        for k in range(9):q=bpy.data.objects.new('loop',loop.data);q.matrix_world=Matrix.Translation((FC.x-2.6+k*.72,FC.y+9.6+.12*(k%2),h0+.42))@Matrix.Rotation(.15+.05*r.uniform(-1,1),4,'Z')@Matrix.Scale(.78,4);C().link(q)
        for y in(9.0,10.2):paal((FC.x-3.2,FC.y+y,h0+.24),(FC.x+3.8,FC.y+y,h0+.24),.7)
        # omloop van planken op stapels steen achter de lage muren
        b=H.Vorm()
        for i in(9,14,19,24):
            p,q=off(-1.15)[i],off(-1.15)[(i+1)%n];l=(q-p).length;u=(q-p).normalized();w=V((-u.y,u.x));k=int(l/2.6)
            for j in range(k):
                c=p.lerp(q,(j+.5)/k);an=atan2(u.y,u.x)+r.uniform(-.03,.03);R3=Matrix.Rotation(an,3,'Z');om=V((c.x,c.y,h0));b.doos(c.x-1.42,c.x+1.42,c.y-.55,c.y+.55,h0+1.52,h0+1.62,H.HOU,(lambda q:(q,q*.84,q*.66))(r.uniform(.30,.42)),ond=1,rot=R3,om=om)
                for z in range(4):s=bpy.data.objects.new('brok',steenmesh((j+z)%5));e=p.lerp(q,j/k);s.matrix_world=Matrix.Translation((e.x,e.y,h0+.25+z*.38))@Euler3(r.random()*.5,r.random()*.5,r.random()*6)@Matrix.Scale(.42,4);C().link(s)
        o=bpy.data.objects.new('omloop',b.maak('omloop',H.mats('rood','riet','bruin')));C().link(o)
        # bouwplaats: hopen steen, kalk, balken, een driepoot met steen aan het touw, steigers tegen de muur
        for i,(a,R_,rr,m) in enumerate(((1.95,40,3.4,54),(2.75,41,2.8,40),(3.35,39,3.2,46),(4.35,40,2.6,34),(1.55,13,1.7,18),(3.9,14.5,1.5,14))):steenhoop(FC.x+cos(a)*R_,FC.y+sin(a)*R_,rr,m,h0+.05,31+i)
        for q_,(a,R_) in enumerate(((2.02,37.5),(3.7,40))):kalkhoop(FC.x+cos(a)*R_,FC.y+sin(a)*R_,2.1,q_+3,h0+.02)
        for a,R_,an in((2.15,46,.4),(3.05,45,1.9),(4.05,45,2.7)):houtstapel(FC.x+cos(a)*R_,FC.y+sin(a)*R_,an,4,6.,h0)
        a=2/5*tau;tx,ty=FC.x+cos(a)*37.5,FC.y+sin(a)*37.5;tp=V((tx,ty,h0+8.2))
        for k in range(3):paal((tx+cos(a+k*tau/3)*2.7,ty+sin(a+k*tau/3)*2.7,h0),tp+V((cos(a+k*tau/3)*-.25,sin(a+k*tau/3)*-.25,.4)),1.05)
        paal(tp,tp-V((0,0,3.6)),.16);s=bpy.data.objects.new('brok',steenmesh(2));s.matrix_world=Matrix.Translation(tp-V((0,0,3.95)))@Matrix.Scale(.62,4);C().link(s)
        for i in(9,14):
            p,q=off(2.6)[i],off(2.6)[(i+1)%n];l=(q-p).length;k=int(l/2.4);b=H.Vorm()
            for j in range(k+1):c=p.lerp(q,j/k);paal((c.x,c.y,h0-.3),(c.x+r.uniform(-.1,.1),c.y,h0+r.uniform(3.9,4.8)),.62);d=off(1.1)[i].lerp(off(1.1)[(i+1)%n],j/k);paal((c.x,c.y,h0+1.75),(d.x,d.y,h0+1.75),.5)
            paal((p.x,p.y,h0+3.3),(q.x,q.y,h0+3.3),.5);u=(q-p).normalized();c=p.lerp(q,.5);an=atan2(u.y,u.x);m_=off(1.9)[i].lerp(off(1.9)[(i+1)%n],.5)
            for e in(-.28,.05,.36):b.doos(m_.x-l*.46,m_.x+l*.46,m_.y+e-.14,m_.y+e+.14,h0+1.86,h0+1.93,H.HOU,(lambda q:(q,q*.84,q*.66))(r.uniform(.32,.45)),ond=1,rot=Matrix.Rotation(an,3,'Z'),om=V((m_.x,m_.y,h0)))
            o=bpy.data.objects.new('steigerplank',b.maak('steigerplank%d'%i,H.mats('rood','riet','bruin')));C().link(o)
    # poort aan de landkant, met een opening in de palissade
    p,q=off(1.25)[9],off(1.25)[10];c=p.lerp(q,.5);an=atan2((q-p).y,(q-p).x);b=H.Vorm();b.doos(-1.7,1.7,-.25,.20,-.3,2.75,H.HOU,.42);b.doos(-2.1,-1.7,-.45,.35,-.3,3.2,H.HOU,.8);b.doos(1.7,2.1,-.45,.35,-.3,3.2,H.HOU,.8);b.doos(-2.3,2.3,-.45,.35,2.75,3.2,H.HOU,.8);o=bpy.data.objects.new('poort',b.maak('poort',H.mats('rood','riet','bruin')));o.matrix_world=Matrix.Translation((c.x,c.y,h0))@Matrix.Rotation(an,4,'Z');C().link(o)
    Q=off(8.5);pm=_paalmesh('paal_hout',houtmat());gt=Q[9].lerp(Q[10],.5)
    for i in range(n):
        a,b=Q[i],Q[(i+1)%n];L2=(b-a).length
        for j in range(int(L2/.36)):
            p=a.lerp(b,j*.36/L2)
            if float(G.kust(p.x,p.y))<2.5 or r.random()<.02 or (p-gt).length<2.4:continue
            o=bpy.data.objects.new('surpaal',pm);o.matrix_world=Matrix.Translation((p.x,p.y,h0+1.05+r.uniform(-.12,.14)))@Matrix.Rotation(r.uniform(-.05,.05),4,'X')@Matrix.Rotation(r.uniform(-.05,.05),4,'Y');C().link(o)
    mx,my=FC.x-FR*.55,FC.y+FR*.75;bpy.ops.mesh.primitive_cylinder_add(radius=.17,depth=25,location=(mx,my,h0+12));bpy.context.active_object.data.materials.append(H.mats()[3]);zd=dekmat('fortpad','grass_path_2',.17,(1.10,.80,.55),.9,.10);d_=(gt-V(FC.xy)).normalized();g1=gt-d_*7;g2=gt+d_*26
    for q_,b_ in(([tuple(g1),tuple(gt),tuple(g2),(108,118),(96,150),(84,200),(80,250)],3.6),([tuple(g2),(128,66),(141,70)],3.2)):pad(q_,b_,zd);PADEN.append((q_,b_*.42))
    if vl:o=vlag(vl,10.5,6.4,t,0.,nx=60,ny=26);o.matrix_world=Matrix.Translation((mx,my,h0+24.3*hoogte))@Matrix.Rotation(radians(200),4,'Z')
def fortvolk(half=1,aanval=0,zaad=3):
    """soldaten in en bij het fort: schildwachten op de geschutsvloeren, een paar man bij de poort, bij de vlaggenmast en bij de stukken"""
    r=random.Random(zaad);h0=1.9;n=0
    def zet_(x,y,z,a):
        nonlocal n;soldaat(x,y,z,a-pi/2,n*3+1,jas=n%6);n+=1
    for i in range(5):
        a=i/5*tau;z=h0+(4.25 if(i==0 or not half) else (2.6 if i==4 else 3.05)-.50)
        for b,R_ in((-.20,.70),(.19,.72),(.02,.66))[:3 if aanval else 1+(i%2)]:zet_(FC.x+cos(a+b)*FB*R_,FC.y+sin(a+b)*FB*R_,z,a+r.uniform(-.5,.5))
    g=V(FC.xy)+V((cos(1.88),sin(1.88)))*30.
    for dx,dy,a in((-2.2,1.,1.9),(2.4,.6,1.9),(-.6,4.4,-1.3),(.9,5.1,-1.6)):zet_(g.x+dx,g.y+dy,h0+.05,a)
    mx,my=FC.x-FR*.55,FC.y+FR*.75
    for k in range(5):a=k/5*tau+.3;zet_(mx+cos(a)*2.3-1.,my+sin(a)*2.1-2.4,h0+.15,a+pi)
    for x,y,a in((-1.,3.8,.4),(.6,4.6,2.9),(9.5,-3.,1.2),(-10.,-7.,.2),(3.4,8.2,-1.5)):zet_(FC.x+x,FC.y+y,h0+.15,a)
    return n
DORP=[(60,120,.2),(85,128,.2),(110,133,.2),(135,138,.2),(48,168,.2),(76,176,3.3),(106,182,3.3),(133,188,3.3),(66,225,.2),(100,232,.2),(130,238,.3),(20,60,1.6),(14,90,1.6)]
VLK=[]
def surdorp(G,brand=0):
    """houten huizen bij het fort; brand=1: vlak voor de aanval door de Engelsen zelf neergehaald en verbrand (Byam)"""
    H=huizen;rr=random.Random(6);P_=[]
    if brand:
        as_=dekmat('as','brown_mud_dry',.35,(.36,.33,.31),1.5,.20)
        for i,(e,q,a) in enumerate(DORP):
            x,y=e+rr.uniform(-5,5),q+rr.uniform(-5,5);a+=rr.uniform(-.25,.25);vlek(x,y,5.6,7.6,a,as_,'as');u=V((cos(a),sin(a)));w=V((-sin(a),cos(a)))
            for k in range(14):
                if rr.random()<.28:continue
                s=[(-3,-4.5+k*1.8) if k<6 else (3,-4.5+(k-6)*1.8) if k<12 else ((k-12.5)*2.4,4.5)][0];p=V((x,y))+u*s[0]+w*s[1];z=gh(p.x,p.y);paal((p.x,p.y,z-.2),(p.x+rr.uniform(-.25,.25),p.y+rr.uniform(-.25,.25),z+rr.choice((.5,.9,1.3,2.1,2.7))),.85,1)
            for k in range(5):p=V((x,y))+u*rr.uniform(-2.6,2.6)+w*rr.uniform(-4,4);z=gh(p.x,p.y);b=rr.random()*tau;paal((p.x-cos(b)*1.9,p.y-sin(b)*1.9,z+.15),(p.x+cos(b)*1.9,p.y+sin(b)*1.9,z+rr.uniform(.2,1.1)),.8,1)
            VLK.append((x,y,6.2))
            if i%4==1:P_.append((x,y,gh(x,y)+.4))
        return P_
    R=[H.huis(w=6,d=9,h=3,soort='hout',trap=0,verd=0,luik=k,zaad=z,stoep=0,schoor=0).maak('dorp%d'%z,H.mats('rood','riet',q)) for k,z,q in((H.BRUIN,51,'grijs'),(H.GROEN,53,'bruin'),(H.OKER,55,'licht'))]
    for i,(e,q,a) in enumerate(DORP):o=bpy.data.objects.new('dorpshuis',R[i%3]);x,y=e+rr.uniform(-5,5),q+rr.uniform(-5,5);o.location=(x,y,gh(x,y)-.05);o.rotation_euler=(0,0,a+rr.uniform(-.25,.25));C().link(o)
    return P_
