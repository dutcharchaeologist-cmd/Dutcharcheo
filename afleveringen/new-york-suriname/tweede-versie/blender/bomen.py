# bomen.py : bomen met echte takken en losse bladeren (geen doorzichtige plaatjes), licht genoeg om er duizenden van neer te zetten
from bl import *
def fm_(n):return (n+'_diff_2k.jpg',n+'_nor_gl_2k.jpg',n+'_rough_2k.jpg')
def boom(hoog=9.,kroon=3.6,start=.28,blad=9000,maat=.20,zaad=1,vorm='rond',takken=3,naam='boom'):
    """hoog = hoogte, kroon = straal; vorm: rond, breed, spits, palm"""
    r=np.random.default_rng(zaad);random.seed(zaad);sv,sf,kn=[],[],[]
    def buis(p,q,a,b,S=6):
        t=(q-p);L=t.length
        if L<1e-4:return
        t/=L;e=t.orthogonal().normalized();g=t.cross(e);n=len(sv)
        for (c,rr) in((p,a),(q,b)):
            for i in range(S):w=i/S*tau;sv.append(tuple(c+(e*cos(w)+g*sin(w))*rr))
        for i in range(S):j=(i+1)%S;sf.append((n+i,n+j,n+S+j,n+S+i))
    def tak(p,d,L,dik,diep):
        n=5 if diep else 7;q=p;dd=d.normalized();S=6 if diep<2 else 4
        for i in range(n):
            f=i/n;dd=(dd+V((random.gauss(0,.12),random.gauss(0,.12),random.gauss(.04 if diep else 0,.07)))*(1. if diep else .45)).normalized();e=q+dd*(L/n);buis(q,e,dik*(1-.72*f),dik*(1-.72*(f+1/n)),S)
            if diep<takken and f>=(start if diep==0 else .22):
                for k in range(2 if diep==0 else 1+(random.random()<.6)):
                    a=random.random()*tau;zij=dd.orthogonal().normalized();zij=Matrix.Rotation(a,3,dd)@zij;op={'rond':.55,'breed':.25,'spits':.8}.get(vorm,.5);nd=(dd*(op+.15*random.random())+zij*(1-.35*op)).normalized();lf={'rond':(1-.55*abs(f-.45)),'breed':(1.15-.4*f),'spits':(1.05-.85*f)}.get(vorm,1.) if diep==0 else 1.;tak(e,nd,(kroon*1.02*lf if diep==0 else L*.56)*random.uniform(.8,1.15),dik*(1-.72*f)*.55,diep+1)
            if diep>=takken-1:kn.append((e,dd))
            q=e
        kn.append((q,dd))
    tak(V((0,0,-.3)),V((.03,.02,1)),hoog*.90,hoog*.022+.05,0)
    K=np.array([tuple(k[0]) for k in kn]);n=blad;i=r.integers(0,len(K),n);P=K[i]+r.normal(0,1,(n,3))*np.array([.42,.42,.34])*(kroon/3.6)**.8;P[:,2]=np.maximum(P[:,2],hoog*.14)
    # losse blaadjes: geknikte vierhoekjes, buitenkant van de kroon iets meer naar buiten gericht
    mid=np.array([0,0,hoog*.55]);N=P-mid;N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-6;N=N*.7+r.normal(0,.75,(n,3))+np.array([0,0,.35]);N/=np.linalg.norm(N,axis=1,keepdims=True);T=np.cross(N,r.normal(0,1,(n,3)));T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9;B=np.cross(N,T);s=(maat*r.uniform(.6,1.35,n))[:,None];a=P-T*s*.5;b=P+B*s*.36+N*s*.10;c=P+T*s*.62;d=P-B*s*.36+N*s*.10;Q=np.stack([a,b,c,d],1).reshape(-1,3)
    k0=len(sv);v=sv+[tuple(x) for x in Q];f=sf+[(k0+4*j,k0+4*j+1,k0+4*j+2,k0+4*j+3) for j in range(n)];me=bpy.data.meshes.new(naam);me.from_pydata(v,[],f);me.polygons.foreach_set('material_index',[0]*len(sf)+[1]*n)
    kl=me.attributes.new('tint','FLOAT','FACE');z=(P[:,2]-hoog*.2)/(hoog*.8);diepte=np.linalg.norm((P-mid)/np.array([kroon,kroon,hoog*.45]),axis=1);kl.data.foreach_set('value',np.concatenate([np.zeros(len(sf)),np.clip(.30+.45*diepte+.20*z+r.normal(0,.12,n),0,1.2)]).astype(np.float32));me.polygons.foreach_set('use_smooth',[True]*len(sf)+[False]*n);me.update();return me
def bladmat(naam,k0,k1,k2=None,licht=.38):
    """k0 = schaduwkant, k1 = zonkant; per boom een eigen tint (wit licht wisselt mee)"""
    m=bpy.data.materials.new(naam);N,L,b=knopen(m);at=N.new('ShaderNodeAttribute');at.attribute_name='tint';cr=N.new('ShaderNodeMix');cr.data_type='RGBA';L.new(at.outputs['Fac'],cr.inputs[0]);cr.inputs[6].default_value=(*k0,1);cr.inputs[7].default_value=(*k1,1);oi=N.new('ShaderNodeObjectInfo');hs=N.new('ShaderNodeHueSaturation');mh=N.new('ShaderNodeMapRange');L.new(oi.outputs['Random'],mh.inputs[0]);mh.inputs[3].default_value=.468;mh.inputs[4].default_value=.522;L.new(mh.outputs[0],hs.inputs['Hue']);mv=N.new('ShaderNodeMapRange');mm=N.new('ShaderNodeMath');mm.operation='FRACT';m3=N.new('ShaderNodeMath');m3.operation='MULTIPLY';m3.inputs[1].default_value=7.31;L.new(oi.outputs['Random'],m3.inputs[0]);L.new(m3.outputs[0],mm.inputs[0]);L.new(mm.outputs[0],mv.inputs[0]);mv.inputs[3].default_value=.72;mv.inputs[4].default_value=1.25;L.new(mv.outputs[0],hs.inputs['Value']);L.new(cr.outputs[2],hs.inputs['Color']);L.new(hs.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.55;b.inputs['Specular IOR Level'].default_value=.35
    tr=N.new('ShaderNodeBsdfTranslucent');L.new(hs.outputs[0],tr.inputs[0]);ms=N.new('ShaderNodeMixShader');ms.inputs[0].default_value=licht;o=next(x for x in N if x.type=='OUTPUT_MATERIAL');L.new(b.outputs[0],ms.inputs[1]);L.new(tr.outputs[0],ms.inputs[2]);L.new(ms.outputs[0],o.inputs[0]);return m
def soorten():
    """loofbomen, fruitbomen en struiken voor Manhattan"""
    ba=eff('bast',(.10,.075,.055),.95);g1=bladmat('blad1',(.022,.042,.010),(.105,.155,.030));g2=bladmat('blad2',(.030,.046,.010),(.150,.170,.035));g3=bladmat('blad3',(.020,.036,.013),(.075,.115,.030));R={'loof':[],'fruit':[],'struik':[]}
    for i,(h,k,vf,n,mt,g) in enumerate([(13,4.6,'rond',13000,.33,g1),(15,5.0,'breed',14000,.35,g3),(11,3.9,'rond',11000,.30,g2),(14,3.6,'spits',10000,.30,g3)]):R['loof'].append(boom(h,k,.15,n,mt,11+i,vf,3,'loof%d'%i));[R['loof'][-1].materials.append(x) for x in(ba,g)]
    for i,(h,k,n,g) in enumerate([(4.6,2.1,5200,g2),(5.2,2.4,6000,g1),(4.0,1.9,4600,g2)]):R['fruit'].append(boom(h,k,.26,n,.17,31+i,'breed',3,'fruit%d'%i));[R['fruit'][-1].materials.append(x) for x in(ba,g)]
    for i in range(2):R['struik'].append(boom(1.7+.5*i,1.0+.2*i,.02,2200,.15,51+i,'rond',2,'struik%d'%i));[R['struik'][-1].materials.append(x) for x in(ba,(g3,g2)[i])]
    R['ver']=[]
    for i,(h,k,vf,g) in enumerate([(14,5.2,'rond',g3),(16,5.6,'breed',g1),(15,4.4,'spits',g3)]):R['ver'].append(boom(h,k,.10,1700,.95,71+i,vf,2,'ver%d'%i));[R['ver'][-1].materials.append(x) for x in(ba,g)]
    return R
def zaai(me,M,naam):
    """een vorm op veel plekken: lijst van matrices"""
    for m in M:o=bpy.data.objects.new(naam,me);o.matrix_world=m;C().link(o)
if __name__=='__main__':
    sc=leeg();R=soorten();x=-26
    for k in('loof','fruit','struik'):
        for me in R[k]:o=bpy.data.objects.new('b',me);C().link(o);o.location=(x,0,0);x+=9 if k=='loof' else 5.5
    print({m.name:len(m.polygons) for q in R.values() for m in q});bpy.ops.mesh.primitive_plane_add(size=400);bpy.context.active_object.data.materials.append(foto('gras',fm_('leafy_grass'),(120,120),(.75,.85,.55),(.8,1),1.,hel=1.0));hemel('kloppenheim_06_puresky_4k.hdr',215,1.0);zon((.72,.45,-.45),4.2,(1,.80,.58),1.);camera((-2,-34,8),(-1,0,5.),30);instel(D+'uit/b1.png',1280,560,16,.3);reken()
