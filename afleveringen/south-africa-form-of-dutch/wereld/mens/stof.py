# kleding: vorm uit afstandsvelden rond het lichaam in rust, daarna echte stofberekening in Blender terwijl het lichaam in de houding zakt
import numpy as np,math,time
from scipy.spatial import cKDTree
from skimage import measure
import bpy
from mh import *
import houding as Hd
ARMB=[NRB[b] for b in BONES if any(b.startswith(q) for q in('upperarm','lowerarm','wrist','metacarpal','finger'))]
BEENB=[NRB[b] for b in BONES if any(b.startswith(q) for q in('upperleg','lowerleg','foot','toe'))]
HOOFDB=[NRB[b] for b in BONES if b in('neck02','neck03','head') or any(b.startswith(q) for q in('oculi','oris','orbic','risor','levator','temporalis','jaw','special','tongue','eye'))]
def ss(x,a,b):x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
class Lijf:
    """meetbare omgeving rond het lichaam in ruststand"""
    def __init__(s,V):
        s.V=V;f=BF[BG=='body'];t=driehoek(f);s.t=t;N=normaal(V,t);b=np.unique(t);s.b=b;P=V[b];s.N=N[b];s.T=cKDTree(P);s.P=P;s.W=WM[b];s.arm=s.W[:,ARMB].sum(1);s.kop=s.W[:,HOOFDB].sum(1);s.J=joints(V)
        # plek langs de arm: 0 schouder, 1 elleboog, 2 pols
        s.la=np.zeros(len(P))
        for z,y in(('.L',1),('.R',-1)):
            a,e,p=s.J['upperarm01'+z][0],s.J['lowerarm01'+z][0],s.J['wrist'+z][0];m=(P[:,0]*y>0)
            for q0,q1,o in((a,e,0),(e,p,1)):
                u=q1-q0;k=((P-q0)@u)/(u@u);sel=m&(k>0 if o else k<=1.0)
                s.la[sel]=np.where(o,np.maximum(s.la[sel],1+np.clip(k[sel],0,1.6)),np.clip(k[sel],0,1))
        s.la*=(s.arm>.25)
    def afst(s,Q):
        d,i=s.T.query(Q,k=5);w=1/(d+1e-3)**2;w/=w.sum(1,keepdims=True);P=s.P[i];N=s.N[i];v=((Q[:,None]-P)*N).sum(-1);sg=(v*w).sum(1);d0=d[:,0];r=np.where(d0>.35,np.sign(sg)*np.sqrt(np.maximum(d0**2-.0,0)),sg)
        return r,(s.arm[i]*w).sum(1),(s.la[i]*w).sum(1),(s.kop[i]*w).sum(1)
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k):return -smin(-a,-b,k)
def kleed(L,f,lo,hi,h=.15):
    """f(Q) -> (d, snij): oppervlak d=0, en overal waar snij>0 is de stof weg"""
    g=[np.arange(lo[k],hi[k]+h,h) for k in range(3)];sh=tuple(len(q) for q in g);Q=np.stack(np.meshgrid(*g,indexing='ij'),-1).reshape(-1,3);d=np.concatenate([f(Q[i:i+200000])[0] for i in range(0,len(Q),200000)]).reshape(sh);d=np.pad(d,1,constant_values=5.)
    v,t,_,_=measure.marching_cubes(d,0.);v=(v-1)*h+np.array(lo);t=t[:,::-1]
    # gelijkmatiger maken: een paar keer gladstrijken langs het oppervlak
    for _ in range(6):
        n=np.zeros_like(v);c=np.zeros(len(v))
        for a,b in((0,1),(1,2),(2,0)):np.add.at(n,t[:,a],v[t[:,b]]);np.add.at(c,t[:,a],1);np.add.at(n,t[:,b],v[t[:,a]]);np.add.at(c,t[:,b],1)
        m=n/np.maximum(c,1)[:,None];N=normaal(v,t);dv=m-v;dv-=N*(dv*N).sum(1,keepdims=True);v=v+.55*dv
    v,t=knip(v,t,f(v)[1])
    # alleen het grootste stuk houden en losse punten weg
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
    e=np.concatenate([t[:,[0,1]],t[:,[1,2]]]);_,lb=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(v),len(v))),directed=False);c=np.bincount(lb[t[:,0]]);t=t[c[lb[t[:,0]]]>.12*c.max()]
    u,i=np.unique(t,return_inverse=True);v=v[u];t=i.reshape(-1,3);N=normaal(v,t);r=L.T.query(v.mean(0)[None]);  # normaal naar buiten
    if (N*L.N[L.T.query(v)[1]]).sum(1).mean()<0:t=t[:,::-1]
    return v,t
def knip(v,t,s):
    """snij het weefsel precies langs s=0 af: gladde zomen"""
    s=np.where(np.abs(s)<1e-4,1e-4,s);b=s[t]>0;n=b.sum(1);uit=[t[n==0]];nv=[v];o=len(v);E={}
    def rand(a,c):
        nonlocal o
        k=(min(a,c),max(a,c))
        if k not in E:
            q=s[a]/(s[a]-s[c]);E[k]=o;nv.append((v[a]+(v[c]-v[a])*np.clip(q,.08,.92))[None]);o+=1
        return E[k]
    ex=[]
    for i in np.where((n==1)|(n==2))[0]:
        T=t[i];m=b[i]
        if n[i]==1:k=int(np.argmax(m));a,c,d=T[k],T[(k+1)%3],T[(k+2)%3];p,q=rand(a,c),rand(a,d);ex+=[[p,c,d],[p,d,q]]
        else:k=int(np.argmin(m));a,c,d=T[k],T[(k+1)%3],T[(k+2)%3];p,q=rand(a,c),rand(a,d);ex+=[[a,p,q]]
    if ex:uit.append(np.array(ex))
    return np.concatenate(nv),np.concatenate(uit)
BL=lambda v:np.stack([v[:,0],-v[:,2],v[:,1]],1)*.1        # dm, y omhoog -> meter, z omhoog
TB=lambda v:np.stack([v[:,0],v[:,2],-v[:,1]],1)*10.
def schoon():
    for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
    for m in list(bpy.data.meshes):bpy.data.meshes.remove(m)
def obj(naam,v,t):
    me=bpy.data.meshes.new(naam);me.from_pydata(v.tolist(),[],t.tolist());me.update();o=bpy.data.objects.new(naam,me);bpy.context.scene.collection.objects.link(o);return o
def vormen(o,FR,tijd):
    """beweging als vormsleutels: FR = lijst van puntenlijsten, tijd = beeldnummer van elke lijst"""
    o.shape_key_add(name='b');n=len(FR)
    for i,v in enumerate(FR):
        k=o.shape_key_add(name=f'k{i}');k.data.foreach_set('co',v.astype(np.float32).ravel());k.slider_max=1
        for q,w in((i-1,0),(i,1),(i+1,0)):
            if 0<=q<n:k.value=w;k.keyframe_insert('value',frame=tijd[q])
    act=o.data.shape_keys.animation_data.action
    try:fcs=act.fcurves
    except AttributeError:fcs=[f for l in act.layers for s_ in l.strips for cb in s_.channelbags for f in cb.fcurves]
    for f in fcs:
        for p in f.keyframe_points:p.interpolation='LINEAR'
def bots(o,dik=.004,wrijf=20):
    o.modifiers.new('c','COLLISION');c=o.collision;c.thickness_outer=dik;c.thickness_inner=.02;c.cloth_friction=wrijf;c.damping=.6
def simuleer(kl,botsers,stap,nk,na=26,massa=.22,stijf=18,buig=.35,kw=6,vast=None,grond=None,demp=2.,zelf=True,rek=None,neem=None,schrik=0.):
    """kl=(v,t) in dm (rust). botsers: [(frames,t,dik)]. vast: gewicht 0..1 per punt voor meebewegen met frames 'rek' (lijst per sleutel)"""
    t0=time.time();schoon();sc=bpy.context.scene;sc.gravity=(0,0,-9.81);sc.render.fps=24;tijd=[1+i*stap for i in range(nk)] if np.isscalar(stap) else list(stap);ns=tijd[-1];n_=ns+na;sc.frame_start=1;sc.frame_end=n_
    for i,(FR,t,dik) in enumerate(botsers):
        o=obj(f'b{i}',BL(FR[0]),t);vormen(o,[BL(q) for q in FR],tijd);bots(o,dik)
    if grond is not None:
        g=obj('grond',np.array([[-3,-3,grond*.1],[3,-3,grond*.1],[3,3,grond*.1],[-3,3,grond*.1]],float),np.array([[0,1,2],[0,2,3]]));bots(g,.003,40)
    v,t=kl;o=obj('stof',BL(v),t)
    if vast is not None and vast.max()>0:
        vormen(o,[BL(q) for q in rek],tijd);vg=o.vertex_groups.new(name='vast')
        for w in np.unique(np.round(vast,2)):
            if w>0:vg.add(np.where(np.round(vast,2)==w)[0].tolist(),float(w),'REPLACE')
    m=o.modifiers.new('stof','CLOTH');s=m.settings;s.quality=kw;s.mass=massa;s.tension_stiffness=stijf;s.compression_stiffness=stijf;s.shear_stiffness=stijf*.35;s.bending_model='ANGULAR';s.bending_stiffness=buig;s.tension_damping=6;s.compression_damping=6;s.shear_damping=6;s.bending_damping=.6;s.air_damping=demp;s.shrink_min=schrik
    if vast is not None and vast.max()>0:s.vertex_group_mass='vast';s.pin_stiffness=1.
    c=m.collision_settings;c.collision_quality=3;c.distance_min=.0035;c.use_self_collision=zelf;c.self_distance_min=.0030;c.self_friction=6;m.point_cache.frame_start=1;m.point_cache.frame_end=n_
    uit=[];dg=bpy.context.evaluated_depsgraph_get()
    for f in range(1,n_+1):
        sc.frame_set(f)
        if (f in neem if isinstance(neem,(set,list)) else bool(neem) and (f-1)%neem==0) or (f==n_ and not isinstance(neem,(set,list))):
            e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=e.to_mesh();q=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',q);uit.append(TB(q.reshape(-1,3).astype(float)));e.to_mesh_clear()
    print('   stof',len(v),'punten',round(time.time()-t0,1),'s',flush=True);return uit if neem else uit[-1]
