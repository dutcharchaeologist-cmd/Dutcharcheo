# sur3d.py UIT breedte samples STAND : de Suriname met het fort (vijf bastions, 1667 half af), regenwoud, houten huizen en suikervelden, nagebouwd in Blender. 1 eenheid = 1 meter, fort bij de rivier
from stad import *
N_=700;X0=-2100.;ST_=6.
_a=np.fromfile(((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'bin_/sur.bin'),np.float32);SH,SK,SO=[_a[i*N_*N_:(i+1)*N_*N_].reshape(N_,N_)[::-1] for i in range(3)];SB=np.fromfile(((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'bin_/sur_b.bin'),np.float32).reshape(-1,3)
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
    gras=mix(trap(ruis(.045,4),.36,.62),mix(1.,T('leafy_grass',.143),(.50,.74,.26),'MULTIPLY'),mix(1.,T('forrest_ground_01',.117,.9),(.70,.86,.36),'MULTIPLY'));gras=mix(.5,gras,mix(1.,T('leafy_grass',.61,1.3),(.62,.86,.34),'MULTIPLY'));aarde=mix(1.,T('grass_path_2',.55,.4),(1.15,.78,.50),'MULTIPLY');bos_=mix(1.,T('forrest_ground_01',.25),(.42,.50,.26),'MULTIPLY');k=mix(at('open'),bos_,mix(trap(ruis(.07,5),.42,.66),gras,aarde));k=mix(at('fort'),k,mix(trap(ruis(.22,5),.35,.62),aarde,mix(.4,aarde,gras)));od=N.new('ShaderNodeMath');od.operation='SUBTRACT';od.inputs[0].default_value=1.;L.new(trap(at('kust'),1.,9.),od.inputs[1]);k=mix(od.outputs[0],k,mix(1.,T('brown_mud_dry' if os.path.exists(P+'tex/brown_mud_dry_diff_2k.jpg') else 'grass_path_2',.4),(.72,.55,.38),'MULTIPLY'));L.new(k,b.inputs['Base Color']);bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.6;bp.inputs['Distance'].default_value=.12;L.new(ruis(2.1,8),bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal']);return m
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
    for i,(h,k,vf,n,mt,q) in enumerate([(17,5.2,'rond',7000,.50,1),(19,5.6,'breed',7500,.52,0),(15,4.6,'rond',6500,.46,3),(18,4.4,'spits',6500,.48,2)]):R['kroon'].append(bomen.boom(h,k,.20,n,mt,111+i,vf,3,'kroon%d'%i));[R['kroon'][-1].materials.append(x) for x in(ba,g[q])]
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
def woud(G,W,zaad=3):
    """regenwoud: echte 3D-bomen, uitgeknipte bomen en palmen ertussen, doorlopende bosranden langs de rivier en de open plek, en een gesloten kronendak voor veraf"""
    U=json.load(open(HFM+'knip.json'));r=np.random.default_rng(zaad);n=0;x,y,s=SB.T;vrij=(np.hypot(x-FC.x,y-FC.y)>105)&(G.kust(x,y)>5);kw=dict(hel=1.45,verz=1.05,licht=.38)
    KB=[kaartboom('kb%d'%i,g['naam'],h,g['b'],g['h'],**kw) for i,(g,h) in enumerate(zip(U['bomen'],(31,19,23,33,24,11)))];KP=[kaartboom('kp%d'%i,g['naam'],h,g['b'],g['h'],**kw) for i,(g,h) in enumerate(zip(U['palmen'],(14,15,18,15,4.6,3.2,6.5,2.6)))]
    X=np.concatenate([x[vrij]]+[x[vrij]+r.normal(0,7.5,vrij.sum()) for _ in range(2)]);Y=np.concatenate([y[vrij]]+[y[vrij]+r.normal(0,7.5,vrij.sum()) for _ in range(2)]);ok=(G._p(SO,X,Y,0)<.45)&(G.kust(X,Y)>4)&(np.hypot(X-FC.x,Y-FC.y)>100);X,Y=X[ok],Y[ok];i=r.permutation(len(X));X,Y=X[i],Y[i];m=len(X)
    d=[(W['reus'][0],.05),(W['reus'][1],.05),(W['reus'][2],.04),(W['kroon'][0],.17),(W['kroon'][1],.17),(W['kroon'][2],.15),(W['kroon'][3],.13),(W['palm'][0],.04),(W['palm'][1],.03),(KB[0],.03),(KB[1],.03),(KB[2],.035),(KB[3],.03),(KB[4],.03),(KP[0],.01),(KP[2],.01)];a=0
    for j,(me,q) in enumerate(d):b=min(m,a+int(q*m));n+=planten(G,X[a:b],Y[a:b],me,.75,1.25,zaad+j);a=b
    # doorlopende randen: laag en dicht aan het water, hoog bos daarachter, en rond de open plek
    B_=(U['bosrand']['b'],U['bosrand']['h']);M_=(U['mangrove']['b'],U['mangrove']['h']);v=lambda x,y:max(.2,float(G.hoogte(x,y)))
    weg=lambda p:(p[0]<290 and -60<p[1]<340) or hypot(p[0]-FC.x,p[1]-FC.y)<100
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
        for l in rand_lijnen(dicht,niv,240.,9):strook('open%d_%d'%(int(niv*100),k),l,h,B_[0],B_[1],v,start=k*.29,plaat='bosrand_strook.png',hel=hel,verz=1.08,licht=.30);k+=1
    # lage planten langs het water en aan de voet van de bosrand
    q=r.uniform(-2000,2000,70000);p=r.uniform(-1500,2050,70000);kd=G.kust(p,q);ok=(kd>1.)&(kd<15)&(np.hypot(p-FC.x,q-FC.y)>58)&~((p<260)&(q>-60)&(q<330)&(r.random(70000)<.80));p,q=p[ok],q[ok];L_=[W['onder'][0],W['onder'][1],KP[5],KP[6],KP[7],KP[4]];h=len(p)//len(L_)
    for i,me in enumerate(L_):n+=planten(G,p[i*h:(i+1)*h],q[i*h:(i+1)*h],me,.7,1.35,zaad+30+i)
    # kronendak veraf: gesloten bos van boven gezien
    s_=3;ii,jj=np.meshgrid(np.arange(0,N_,s_),np.arange(0,N_,s_),indexing='xy');mk=(SK>60)&(SO<.2);R3=2.4;g=np.linspace(-R3,R3,260);gx,gy=np.meshgrid(g*2100,g*2100);kd=G.kust(gx,gy);op=G._p(SO,gx,gy,0.);buiten=(np.abs(gx)>2090)|(np.abs(gy)>2090);hoog=np.array([noise.noise(V((a*.011,b*.011,3.))) for a,b in zip(gx.ravel(),gy.ravel())]).reshape(gx.shape)*4.5+13.5;goed=(kd>70)&(op<.12)&(np.hypot(gx-FC.x,gy-FC.y)>230);hoog=np.where(goed,hoog,-30.);M=gx.shape[0];a=(np.arange(M-1)[:,None]*M+np.arange(M-1)[None]).ravel();F=np.stack([a,a+1,a+M+1,a+M],1);ok=goed.ravel()[F].all(1);kr=bpy.data.materials.new('kronendak');N1,L1,b1=knopen(kr);tc=N1.new('ShaderNodeTexCoord');mp=N1.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1/230,)*3;L1.new(tc.outputs['Object'],mp.inputs[0]);t=N1.new('ShaderNodeTexImage');t.image=img(HFM+'bos_boven.jpg');L1.new(mp.outputs[0],t.inputs[0]);hs=N1.new('ShaderNodeHueSaturation');hs.inputs['Value'].default_value=1.25;L1.new(t.outputs[0],hs.inputs['Color']);L1.new(hs.outputs[0],b1.inputs['Base Color']);b1.inputs['Roughness'].default_value=.95;b1.inputs['Specular IOR Level'].default_value=.1;bw=N1.new('ShaderNodeRGBToBW');L1.new(t.outputs[0],bw.inputs[0]);bp=N1.new('ShaderNodeBump');bp.inputs['Strength'].default_value=1.;bp.inputs['Distance'].default_value=4.;L1.new(bw.outputs[0],bp.inputs['Height']);L1.new(bp.outputs[0],b1.inputs['Normal']);netje('kronendak',np.stack([gx.ravel(),gy.ravel(),hoog.ravel()],1),F[ok],kr,None,1);return n,KB,KP
def plantage(G,rook_=1,wind=(-.86,-.45)):
    """suikerwerk tussen de rietvelden: molen onder een rond rieten dak, kookhuis met schoorstenen, opslag en het huis van de planter. Zonder mensen in beeld."""
    H=huizen;mt=H.mats('rood','riet','bruin');z=lambda x,y:float(G.hoogte(x,y))
    # molen: rond dak op palen
    b=H.Vorm();cx,cy=-38.,-372.;R_=9.5;n=18
    for i in range(n):
        a0,a1=i/n*tau,(i+1)/n*tau;p0=(cx+cos(a0)*R_,cy+sin(a0)*R_,4.0);p1=(cx+cos(a1)*R_,cy+sin(a1)*R_,4.0);t=(cx,cy,10.4);b.veel([p0,p1,t],H.DAK,1.,(cos((a0+a1)/2+pi/2),sin((a0+a1)/2+pi/2),0),(0,0,1.6));b.veel([p1,p0,(cx,cy,10.1)],H.HOU,.6);x,y=cx+cos(a0)*8.7,cy+sin(a0)*8.7;b.doos(x-.16,x+.16,y-.16,y+.16,0,4.3,H.HOU,.75)
    for dx in(-1.1,0,1.1):b.doos(cx+dx-.42,cx+dx+.42,cy-.42,cy+.42,.5,2.5,H.HOU,.55)
    b.doos(cx-2.2,cx+2.2,cy-.9,cy+.9,0,.5,H.HOU,.7);o=bpy.data.objects.new('molen',b.maak('molen',mt));o.location=(0,0,z(cx,cy)-.05);C().link(o)
    # kookhuis
    me=H.huis(w=10,d=30,h=4.2,soort='hout',trap=0,verd=0,luik=H.BRUIN,zaad=71,stoep=0,schoor=0).maak('kookhuis',H.mats('rood','riet','grijs'));o=bpy.data.objects.new('kookhuis',me);kx,ky=-20.,-418.;o.location=(kx,ky,z(kx,ky)-.05);o.rotation_euler=(0,0,pi/2+.12);C().link(o);b=H.Vorm();P_=[]
    for dx in(-9,-3,3):
        x,y=kx+dx*cos(.12),ky+dx*sin(.12)-1.2;b.doos(x-.7,x+.7,y-.7,y+.7,3.,11.4,H.BAK,(.62,.56,.54));b.doos(x-.82,x+.82,y-.82,y+.82,11.4,11.6,H.STE,.8,ond=1);P_.append((x,y,z(kx,ky)+11.5))
    o=bpy.data.objects.new('schoorstenen',b.maak('schoorstenen',mt));o.location=(0,0,z(kx,ky)-.05);C().link(o)
    for i,(x,y,a,w,d,h,q) in enumerate(((-66,-404,.2,6,12,3.2,'grijs'),(-64,-352,1.7,6,9,3.0,'bruin'),(6,-352,.1,7,14,4.6,'licht'),(-8,-456,1.5,5,8,2.8,'grijs'))):
        o=bpy.data.objects.new('opslag',H.huis(w=w,d=d,h=h,soort='hout',trap=0,verd=1 if h>4 else 0,luik=H.BRUIN,zaad=80+i,stoep=0,schoor=1 if h>4 else 0).maak('opslag%d'%i,H.mats('rood','riet',q)));o.location=(x,y,z(x,y)-.05);o.rotation_euler=(0,0,a);C().link(o)
    return P_
def riet_dak(G):
    """de bovenkant van elk rietveld: een onregelmatig bladerdek met rijen en donkere plekken, en losse pluimen erbovenuit"""
    J=json.load(open(TX+'sur.json'));U=json.load(open(HFM+'knip.json'))['riet'];m=bpy.data.materials.new('rietdak');N,L,b=knopen(m);geo=N.new('ShaderNodeNewGeometry');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(.19,.19,.19);mp.inputs['Rotation'].default_value=(0,0,.5);L.new(geo.outputs['Position'],mp.inputs[0]);t=N.new('ShaderNodeTexImage');t.image=img(P+'tex/leafy_grass_diff_2k.jpg');L.new(mp.outputs[0],t.inputs[0]);bw=N.new('ShaderNodeRGBToBW');L.new(t.outputs[0],bw.inputs[0]);at=N.new('ShaderNodeAttribute');at.attribute_name='rij';ad=N.new('ShaderNodeMath');ad.operation='MULTIPLY';L.new(bw.outputs[0],ad.inputs[0]);ad.inputs[1].default_value=1.6;a2=N.new('ShaderNodeMath');a2.operation='MULTIPLY';L.new(ad.outputs[0],a2.inputs[0]);L.new(at.outputs['Fac'],a2.inputs[1]);cr=N.new('ShaderNodeValToRGB');e=cr.color_ramp.elements;e[0].position=.05;e[0].color=(.010,.030,.006,1);e[1].position=.62;e[1].color=(.150,.300,.040,1);q=cr.color_ramp.elements.new(.34);q.color=(.060,.150,.020,1);L.new(a2.outputs[0],cr.inputs[0]);L.new(cr.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.6;b.inputs['Specular IOR Level'].default_value=.3;bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=1.;bp.inputs['Distance'].default_value=.5;L.new(a2.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal'])
    pl=kaartboom('rietpluim','riet_strook.png',3.3,U['b']*.16,U['h'],2,hel=1.25,verz=1.,licht=.4);me_=pl;uv=me_.uv_layers[0].data
    for l in uv:l.uv=(l.uv[0]*.16+.3,l.uv[1])
    r=np.random.default_rng(3);X_,Y_=[],[]
    for i,(a,b_,c,d) in enumerate(J['velden']):
        h=(2.45,2.7,1.15,2.55)[i%4];nx=int((c-a)/.40);ny=int((d-b_)/.9);x,y=np.meshgrid(np.linspace(a,c,nx),np.linspace(b_,d,ny));n1=lambda f,z_:np.array([noise.noise(V((p*f,q*f,z_))) for p,q in zip(x.ravel(),y.ravel())]).reshape(x.shape);g=n1(.045,i);g2=n1(.35,i+9.);kr=1.6*np.sin(y*.07+i)+2.2*n1(.02,i+4.);rij=.5+.5*np.sin((x+.6*g2)*2*pi/1.5);rand=np.minimum(np.minimum(x-a+kr*.5,c-x-kr*.5),np.minimum(y-b_+kr*.4,d-y-kr*.4));vol=np.clip(rand/2.6,0,1)**.6;z=G.hoogte(x,y)+(h+.42*rij+.30*g+.34*g2)*vol-.25;k=(np.arange(ny-1)[:,None]*nx+np.arange(nx-1)[None]).ravel();F=np.stack([k,k+1,k+nx+1,k+nx],1);ok=(rand.ravel()[F]>-.4).all(1);netje('rietdak%d'%i,np.stack([x.ravel(),y.ravel(),z.ravel()],1),F[ok],m,None,1,{'rij':(.30+.50*rij+.30*(g*.5+.5)+.25*g2).ravel()*np.clip(.35+.65*vol.ravel(),0,1)})
        if h>2:
            n_=1500;px=r.uniform(a+1,c-1,n_);py=r.uniform(b_+1,d-1,n_);X_.append(px);Y_.append(py)
    planten(G,np.concatenate(X_),np.concatenate(Y_),pl,.55,.95,77)
def riet(G):
    """suikerrietvelden: randen van echt riet, rijen erboven op"""
    J=json.load(open(TX+'sur.json'));U=json.load(open(HFM+'knip.json'))['riet'];v=lambda x,y:max(.5,float(G.hoogte(x,y)));k=0
    for i,(a,b,c,d) in enumerate(J['velden']):
        h=(3.1,3.4,1.6,3.2)[i%4];kw=dict(plaat='riet_strook.png',hel=(1.25,1.1,1.4,1.2)[i%4],verz=1.,licht=.4)
        for q in(b+1.2,d-1.2):strook('riet%d'%k,[(a+j*(c-a)/14,q+.7*sin(j*1.3+k)) for j in range(15)],h,U['b'],U['h'],v,start=k*.31,**kw);k+=1
        for q in(a+1.2,c-1.2):strook('riet%d'%k,[(q+.7*sin(j*1.1+k),b+j*(d-b)/14) for j in range(15)],h,U['b'],U['h'],v,start=k*.31,**kw);k+=1
def surfort(G,half=1,vl='UNIE',t=0.,hoogte=1.):
    """vijfhoekig fort van aarde en steen aan het water; in februari 1667 nog half af (nagebouwd, naar latere plattegronden)"""
    F=[]
    for i in range(5):
        a=i/5*tau+.0
        for R_,b in((FR,-.33),(FB*.88,-.20),(FB,0),(FB*.88,.20),(FR,.33)):F.append(V((FC.x+cos(a+b)*R_,FC.y+sin(a+b)*R_)))
    n=len(F);h0=1.9
    def off(k):
        R=[]
        for i in range(n):p,a,b=F[i],F[i-1],F[(i+1)%n];u=(p-a).normalized();v=(b-p).normalized();n1=V((u.y,-u.x));n2=V((v.y,-v.x));m=(n1+n2).normalized();R.append(p+m*(k/max(.5,m.dot(n1))))
        return R
    PR=[(1.9,-2.2),(1.1,2.6),(.75,4.55),(.55,5.2),(-.1,5.35),(-.6,5.25),(-.85,4.2),(-3.4,4.1),(-4.2,3.4),(-6.0,.4),(-6.5,-.2)];RI=[off(k) for k,_ in PR];v,f,uv,ma_=[],[],[],[];kol=[]
    for i in range(n):m=max(2,int((F[(i+1)%n]-F[i]).length/.7));kol+=[(i,q/m) for q in range(m)]
    M=len(kol);B=len(PR)
    for ci,(i,a) in enumerate(kol):
        for j,(k,h) in enumerate(PR):p=RI[j][i].lerp(RI[j][(i+1)%n],a);q=V((p.x*.5,p.y*.5,h));r=noise.noise(q)*.20+noise.noise(q*3.7)*.10;v.append((p.x+r*.5,p.y+noise.noise(q+V((9,3,1)))*.2,h0+h+r*(.7 if 2<j<9 else .2)));uv.append((ci*.7,j*.9))
    for ci in range(M):
        for j in range(B-1):a,b=ci*B+j,((ci+1)%M)*B+j;f.append((a,b,b+1,a+1));ma_.append(0 if j<2 else 2 if j in(6,7) else 1)
    st=foto('surmuur',fm('old_stone_wall'),(.36,.36),(.86,.72,.55),(.7,1),1.8,gen=1,hel=.80,verz=.9);zo=foto('surzode',fm('leafy_grass'),(.42,.42),(.55,.80,.30),(.85,1),1.4,gen=1);pd=foto('surpad',fm('grass_path_2'),(.6,.6),(1.12,.80,.54),(.8,1),1.2,gen=1);o=maas('surfort',v,f,None,1);[o.data.materials.append(x) for x in(st,zo,pd)];o.data.polygons.foreach_set('material_index',ma_);import mathutils
    q=off(-5.8);t_=mathutils.geometry.tessellate_polygon([[V((a.x,a.y,0)) for a in q]]);maas('surplein',[(a.x,a.y,h0+.18) for a in q],[tuple(x) for x in t_],pd,0)
    # houten gebouwen binnen
    H=huizen
    for (x,y,a,w,d,h,z) in((-6.5,2.5,.31,5,11,3.6,41),(6.5,4,-.95,4.6,9,3.4,43),(2.5,-8.,1.5,4.4,7,3,45)):
        me=H.huis(w=w,d=d,h=h,soort='hout',trap=0,verd=0,luik=H.BRUIN,zaad=z,stoep=0).maak('surhuis%d'%z,H.mats('rood','riet','bruin'));o=bpy.data.objects.new('surhuis',me);o.location=(FC.x+x,FC.y+y,h0+.1);o.rotation_euler=(0,0,a);C().link(o)
    # stukken op de bastions, over de muur
    zw=eff('surkanon',(.030,.029,.028),.45,.6);L_=[o for o in laad(P+'cannon_01/cannon_01_4k.blend',lambda n:n.startswith('cannon_01') and 'ball' not in n)]
    for i in range(5):
        a=i/5*tau
        for b,R_ in((-.10,.86),(.10,.86)):
            x,y=FC.x+cos(a+b)*FB*R_,FC.y+sin(a+b)*FB*R_;MM=Matrix.Translation((x,y,h0+4.25))@Matrix.Rotation(a+b*2.2+pi/2,4,'Z')@Matrix.Scale(1.25,4)
            for o in L_:
                q=bpy.data.objects.new('surstuk',o.data);q.matrix_world=MM@(Matrix.Translation(o.location));C().link(q)
    r=random.Random(9);pm=foto('surpaal',('rough_wood_diff_4k.jpg','rough_wood_nor_gl_4k.jpg','rough_wood_rough_4k.jpg'),(.5,1.5),(.80,.62,.46),(.6,1),1.,hel=1.2,verz=.8);bpy.ops.mesh.primitive_cone_add(vertices=7,radius1=.16,radius2=.10,depth=3.0,location=(0,0,-900));pp=bpy.context.active_object;pp.data.materials.append(pm);Q=off(8.5);Q=[q for q in Q]
    for i in range(n):
        a,b=Q[i],Q[(i+1)%n];L2=(b-a).length
        for j in range(int(L2/.36)):
            p=a.lerp(b,j*.36/L2)
            if float(G.kust(p.x,p.y))<2.5 or r.random()<.02:continue
            o=bpy.data.objects.new('surpaal',pp.data);o.matrix_world=Matrix.Translation((p.x,p.y,h0+1.05+r.uniform(-.12,.14)))@Matrix.Rotation(r.uniform(-.05,.05),4,'X')@Matrix.Rotation(r.uniform(-.05,.05),4,'Y');C().link(o)
    if half:# steigerhout, balken en hopen steen: het fort was nog niet af
        for i in range(26):
            a=2.2+r.uniform(-.5,.5);R_=FB+r.uniform(3,7);x,y=FC.x+cos(a)*R_,FC.y+sin(a)*R_;q=bpy.data.objects.new('balk',pp.data);q.matrix_world=Matrix.Translation((x,y,h0+.35+.3*r.random()))@Matrix.Rotation(r.random()*tau,4,'Z')@Matrix.Rotation(pi/2,4,'Y')@Matrix.Scale(r.uniform(1.2,2.2),4,(0,0,1));C().link(q)
        for i in range(9):
            a=1.75+i*.13;x,y=FC.x+cos(a)*(FB+.2-3*(i%2)),FC.y+sin(a)*(FB+.2-3*(i%2))
            for dx in(-.6,.6):q=bpy.data.objects.new('steiger',pp.data);q.matrix_world=Matrix.Translation((x+dx,y,h0+3.4))@Matrix.Scale(2.4,4,(0,0,1))@Matrix.Scale(.7,4,(1,0,0));C().link(q)
    mx,my=FC.x-FR*.55,FC.y+FR*.75;bpy.ops.mesh.primitive_cylinder_add(radius=.17,depth=25,location=(mx,my,h0+12));bpy.context.active_object.data.materials.append(H.mats()[3])
    if vl:o=vlag(vl,10.5,6.4,t,0.,nx=60,ny=26);o.matrix_world=Matrix.Translation((mx,my,h0+24.3*hoogte))@Matrix.Rotation(radians(200),4,'Z')
def surdorp(G):
    H=huizen;R=[H.huis(w=6,d=9,h=3,soort='hout',trap=0,verd=0,luik=k,zaad=z,stoep=0,schoor=0).maak('dorp%d'%z,H.mats('rood','riet',q)) for k,z,q in((H.BRUIN,51,'grijs'),(H.GROEN,53,'bruin'),(H.OKER,55,'licht'))]
    for i,(e,q,a) in enumerate([(60,120,.2),(85,128,.2),(110,133,.2),(135,138,.2),(48,168,.2),(76,176,3.3),(106,182,3.3),(133,188,3.3),(66,225,.2),(100,232,.2),(130,238,.3),(20,60,1.6),(14,90,1.6)]):o=bpy.data.objects.new('dorpshuis',R[i%3]);x,y=e+random.uniform(-5,5),q+random.uniform(-5,5);o.location=(x,y,float(G.hoogte(x,y))-.05);o.rotation_euler=(0,0,a+random.uniform(-.25,.25));C().link(o)
