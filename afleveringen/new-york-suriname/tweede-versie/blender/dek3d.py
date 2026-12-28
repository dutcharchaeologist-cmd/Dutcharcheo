# dek3d.py : voorgrond met geschut: het dek van een Hollands oorlogsschip, of de wal van Fort Amsterdam (nagebouwd). Plaatselijk: +y = schietrichting, x = rechts, z = omhoog, vloer op 0, maten in meters
from bl import *
RW4=('rough_wood_diff_4k.jpg','rough_wood_nor_gl_4k.jpg','rough_wood_rough_4k.jpg')
class Hout:
    """losse planken en balken met eigen stuk nerf en tint"""
    def __init__(s):s.v=[];s.f=[];s.uv=[];s.k=[]
    def doos(s,c,h,kl=None,rot=None,lang=0,af=.008):
        """c = midden, h = halve maten; afgeschuinde randen; lang = as waar de nerf langs loopt"""
        q=random.uniform(.70,1.12);kl=kl or (q*random.uniform(.96,1.05),q,q*random.uniform(.92,1.02));k0=len(s.v);M=rot or Matrix.Identity(3);o=(random.random()*2,random.random()*2);af=min(af,min(h)*.4);C_=V(c);as_=[0,1,2];as_.remove(lang);a,b=as_
        ring=[(1,-1),(1,1),(-1,1),(-1,-1)];P=[]
        for sx,sy in ring:# acht hoekpunten van de doorsnede
            P+=[(sx*(h[a]-af*(1 if sy*sx<0 else 0)),sy*(h[b]-af*(1 if sy*sx>0 else 0))),(sx*(h[a]-af*(0 if sy*sx<0 else 1)),sy*(h[b]-af*(0 if sy*sx>0 else 1)))]
        P=[(h[a],-h[b]+af),(h[a],h[b]-af),(h[a]-af,h[b]),(-h[a]+af,h[b]),(-h[a],h[b]-af),(-h[a],-h[b]+af),(-h[a]+af,-h[b]),(h[a]-af,-h[b])];n=max(1,int(h[lang]*2/1.2));L=0;acc=[0]
        for i in range(8):L+=hypot(P[(i+1)%8][0]-P[i][0],P[(i+1)%8][1]-P[i][1]);acc.append(L)
        for j in range(n+1):
            t=-h[lang]+2*h[lang]*j/n
            for i in range(9):
                p=P[i%8];q=[0,0,0];q[a]=p[0];q[b]=p[1];q[lang]=t;s.v.append(tuple(C_+M@V(q)));s.uv.append((o[0]+acc[i],o[1]+t));s.k.append(kl)
        for j in range(n):
            for i in range(8):x=k0+j*9+i;s.f.append((x,x+1,x+10,x+9))
        for j,om in((0,1),(n,0)):
            r=[k0+j*9+i for i in range(8)];s.f.append(tuple(r[::-1] if om else r))
    def maak(s,naam,m,glad=40):
        me=bpy.data.meshes.new(naam);me.from_pydata(s.v,[],s.f);u=me.uv_layers.new(name='UVMap')
        for l in me.loops:u.data[l.index].uv=s.uv[l.vertex_index]
        me.color_attributes.new('kleur','FLOAT_COLOR','POINT').data.foreach_set('color',np.array([(*k,1) for k in s.k],np.float32).ravel());me.materials.append(m);bm_=me;me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.set_sharp_from_angle(angle=radians(glad));me.update()
        import bmesh;b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(me);b.free();o=bpy.data.objects.new(naam,me);C().link(o);return o
def touwmat():
    m=bpy.data.materials.get('touw')
    return m or eff('touw',(.32,.235,.14),.92)
def touw(pt,r=.014,spoed=.085,glad=1):
    """drie gedraaide strengen langs een lijn"""
    P3=[V(p) for p in pt];Q=[]
    for i in range(len(P3)-1):
        n=max(1,int((P3[i+1]-P3[i]).length/max(.012,r*.9)));Q+=[P3[i].lerp(P3[i+1],k/n) for k in range(n)]
    Q.append(P3[-1]);R=[]
    for s_ in range(3):
        c=bpy.data.curves.new('streng','CURVE');c.dimensions='3D';c.bevel_depth=r*.56;c.bevel_resolution=1;s=c.splines.new('POLY');s.points.add(len(Q)-1);l=0;co=[]
        e=None
        for i,q in enumerate(Q):
            t=(Q[min(i+1,len(Q)-1)]-Q[max(i-1,0)]).normalized();e=(t.orthogonal() if e is None else (e-t*e.dot(t))).normalized();g=t.cross(e);l+=(q-Q[i-1]).length if i else 0;a=l/spoed*tau+s_*tau/3;w=q+(e*cos(a)+g*sin(a))*r*.52;co+=[w.x,w.y,w.z,1]
        s.points.foreach_set('co',co);o=bpy.data.objects.new('touw',c);c.materials.append(touwmat());C().link(o);R.append(o)
    return R
def zak(a,b,d,n=16):a,b=V(a),V(b);return [a.lerp(b,i/n)-V((0,0,d*4*(i/n)*(1-i/n))) for i in range(n+1)]
_kn=None
def kanon(plek=(0,0,0),draai=pi,kogels=0):
    """vrij (CC0) kanon van Poly Haven; loop wijst naar +y"""
    global _kn
    if _kn is None:
        _kn=laad(P+'cannon_01/cannon_01_4k.blend',lambda n:n.startswith('cannon_01'))
        for o in _kn:
            for m in [m for m in o.modifiers if m.type=='ARMATURE']:o.modifiers.remove(m)
            o.animation_data_clear();o.parent=None
    M=Matrix.Translation(plek)@Matrix.Rotation(draai,4,'Z');R=[]
    for o in _kn:
        if 'ball' in o.name:continue
        q=bpy.data.objects.new('kanon',o.data);q.matrix_world=M@Matrix.LocRotScale(o.location,o.rotation_euler,o.scale);C().link(q);R.append(q)
    return R
def kogel(p):
    b=next(o for o in _kn if 'ball' in o.name);q=bpy.data.objects.new('kogel',b.data);q.matrix_world=Matrix.Translation(p)@Euler((random.random()*6,random.random()*6,0)).to_matrix().to_4x4()@Matrix.Scale(.95,4);C().link(q);return q
def lontstok(voet=(.9,-.2,0),top=(1.02,.1,1.42)):
    """lontstok met smeulende lont"""
    h=Hout();a,b=V(voet),V(top);L=(b-a).length;R=(b-a).to_track_quat('Z','X').to_matrix();h.doos((a+b)/2,(.017,.017,L/2),(.62,.55,.45),R,2,.008);h.maak('stok',mat_('stokhout',(1.0,.72,.46),1.1));zw=eff('stokijzer',(.035,.032,.03),.5,.6);pts=[b+V((0,0,.02)),b+V((.03,.01,.09)),b+V((.075,.01,.12)),b+V((.10,.01,.09)),b+V((.095,.01,.04))]
    c=bpy.data.curves.new('haak','CURVE');c.dimensions='3D';c.bevel_depth=.008;s=c.splines.new('NURBS');s.points.add(len(pts)-1);[setattr(s.points[i],'co',(*p,1)) for i,p in enumerate(pts)];s.use_endpoint_u=True;c.materials.append(zw);o=bpy.data.objects.new('haak',c);C().link(o)
    q=[];n=60
    for i in range(n+1):t=i/n;w=t*tau*5.5;p=a.lerp(b,.72+.27*t);q.append(p+R@V((cos(w)*.026,sin(w)*.026,0)))
    q+=[b+V((.03,.02,.05)),b+V((.10,.015,.10)),b+V((.145,.01,.15))];touw(q,.0085,.04)
    g=bpy.data.materials.new('gloed');N,L_,bb=knopen(g);bb.inputs['Base Color'].default_value=(.3,.03,.0,1);bb.inputs['Emission Color'].default_value=(1,.16,.02,1);bb.inputs['Emission Strength'].default_value=7.;bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10,radius=.013,location=q[-1]);bpy.context.active_object.data.materials.append(g);return q[-1]
def mat_(naam,tint,hel=1.,ruw=(.42,.95),nor=1.2,verz=1.,rand=1.,sch=(.9,.9)):return bpy.data.materials.get(naam) or foto(naam,RW4,sch,tint,ruw,nor,rand=rand,hel=hel,verz=verz)
def rol(plek,r=.30,n=7,d=.022):
    q=[];s=60
    for i in range(n*s+1):a=i/s*tau;k=i/(n*s);q.append((plek[0]+cos(a)*(r-.012*sin(i*.11)),plek[1]+sin(a)*r,plek[2]+d+k*n*d*1.75))
    touw(q,d,.12)
def scheepsdek(poorten=(-3.3,0,3.3),lengte=7.5):
    """bovendek: dekplanken, verschanzing met geschutspoorten, balken, reling, takels, want"""
    random.seed(11);dk=mat_('dekhout',(1.10,.86,.60),1.35,(.55,1.),1.0,.75);eik=mat_('eikhout',(.66,.43,.27),1.3,(.40,.92),1.25,1.1);don=mat_('donkerhout',(.40,.26,.17),1.1,(.38,.9),1.2,1.);rood=mat_('roodhout',(.50,.085,.05),1.45,(.35,.85),.9,.6);pek=eff('pek',(.012,.010,.009),.5);yz=eff('dekijzer',(.040,.036,.034),.55,.5)
    h=Hout();y=-3.2
    while y<1.42:
        x=-lengte-random.random()*2
        while x<lengte:l=random.uniform(3.0,5.2);h.doos((x+l/2,y+.075,-.03),(l/2-.0015,.0725,.03),None,None,0,.004);x+=l
        y+=.15
    h.maak('dek',dk);p=Hout();p.doos((0,-.9,-.045),(lengte+2,2.4,.02),(1,1,1));p.maak('naden',pek)
    Y=1.50;w=Hout();HB,Z0,Z1=.46,.34,1.06
    for (z0,z1) in((.02,.34),(.345,.70),(.705,1.06),(1.065,1.30)):
        st=[(-lengte,lengte)]
        if z0>=.34 and z1<=1.07:
            for q in poorten:st=[t for (a,b) in st for t in((a,min(b,q-HB)),(max(a,q+HB),b)) if t[1]-t[0]>.02]
        for a,b in st:w.doos(((a+b)/2,Y+.04,(z0+z1)/2),((b-a)/2-.002,.04,(z1-z0)/2-.002),None,None,0,.007)
    w.maak('schot',eik);b=Hout()
    for x in np.arange(-lengte,lengte,1.1):
        if min(abs(x-q) for q in poorten)<HB+.16:continue
        b.doos((x,Y-.07,.66),(.075,.075,.66),None,None,2,.012)
    for q in poorten:
        for s in(-1,1):b.doos((q+s*(HB+.075),Y-.07,.66),(.075,.08,.66),None,None,2,.012)
        b.doos((q,Y-.05,Z0-.045),(HB,.10,.045),None);b.doos((q,Y-.05,Z1+.045),(HB,.10,.045),None)
    b.doos((0,Y-.02,1.335),(lengte,.16,.045),None,None,0,.02);b.doos((0,Y-.10,1.19),(lengte,.035,.05),None,None,0,.012);b.doos((0,Y-.12,.05),(lengte,.07,.07),None,None,0,.02);b.maak('balken',don)
    l=Hout()
    for q in poorten:# luik buiten opengeklapt, rode binnenkant
        for s in(-1,1):l.doos((q+s*(HB-.012),Y+.05,(Z0+Z1)/2),(.012,.07,(Z1-Z0)/2),(1,1,1),None,2)
        l.doos((q,Y+.33,Z1+.10),(HB,.30,.03),(1,1,1),Matrix.Rotation(radians(10),3,'X'),0)
    l.maak('luiken',rood)
    for q in poorten:
        kanon((q,.62,0));e=Hout()
        for s in(-1,1):# broeking en takels aan ringbouten
            bpy.ops.mesh.primitive_torus_add(major_radius=.055,minor_radius=.011,location=(q+s*.70,Y-.17,.60),rotation=(pi/2,0,0));bpy.context.active_object.data.materials.append(yz);touw(zak((q+s*.70,Y-.19,.56),(q+s*.17,-.50,.52),.16),.019,.11);touw(zak((q+s*.62,Y-.18,.40),(q+s*.34,.05,.30),.03),.010,.06);touw(zak((q+s*.58,Y-.18,.37),(q+s*.36,.05,.27),.05),.010,.06)
            for t,yy in((.12,Y-.30),(.86,.18)):e.doos((q+s*(.62-.28*t),yy,.385-.09*t),(.035,.06,.05),(.9,.7,.5),None,1,.02)
        touw([V((q+s*.17,-.50,.52)) for s in(-1,1)][:1]+[V((q+.10*cos(a),-.56-.05*sin(a),.56)) for a in np.linspace(pi,0,9)]+[V((q+.17,-.50,.52))],.019,.11);e.maak('blokken',don)
    # kogelbak langs het boord
    for q in((poorten[0]+poorten[1])/2,(poorten[1]+poorten[2])/2):
        e=Hout();e.doos((q,Y-.30,.05),(.62,.11,.05),(.8,.7,.6));e.doos((q,Y-.41,.11),(.62,.018,.06),(.8,.7,.6));e.maak('bak',don);[kogel((q-.52+i*.149,Y-.30,.165)) for i in range(8)]
    # want: hoofdtouwen met weeflijnen
    for x0 in(-4.6,4.4):
        top=V((x0*.92,1.0,11.5));on=[V((x0+(i-2.5)*.42,Y+.10,1.40)) for i in range(6)]
        for q in on:touw([q,q.lerp(top,.72)],.017,.10);e=Hout();e.doos(q+V((0,0,-.03)),(.055,.03,.055),(.35,.28,.22),None,0,.02);e.maak('juffer',don)
        for j in range(16):k=.045+.043*j;touw([q.lerp(top,k) for q in on],.0065,.05)
    rol((-1.75,-.55,0));k=laad(P+'wooden_bucket_02/wooden_bucket_02_2k.blend')
    for o in k:
        if o.type=='MESH':q=bpy.data.objects.new('emmer',o.data);q.matrix_world=Matrix.Translation((1.62,.35,0))@Matrix.Rotation(.7,4,'Z')@Matrix.LocRotScale((0,0,o.location.z),o.rotation_euler,o.scale);C().link(q)
def pol(n=46,h=.16,zaad=1):
    """pluk gras"""
    r=random.Random(zaad);v,f,t=[],[],[]
    for i in range(n):
        a=r.random()*tau;d=r.random()**.5*.09;x,y=cos(a)*d,sin(a)*d;b=r.random()*tau;l=h*r.uniform(.5,1.25);w=.0035*r.uniform(.8,1.4);kr=r.uniform(.25,.95)*l;k=V((-sin(b),cos(b),0))*w;p=V((x,y,0));n0=len(v);q1=p+V((cos(b)*kr*.25,sin(b)*kr*.25,l*.6));q2=p+V((cos(b)*kr,sin(b)*kr,l*.95));v+=[tuple(p-k),tuple(p+k),tuple(q1+k*.8),tuple(q1-k*.8),tuple(q2)];f+=[(n0,n0+1,n0+2,n0+3),(n0+3,n0+2,n0+4)];t+=[.2+.5*r.random()]*2
    me=bpy.data.meshes.new('pol%d'%zaad);me.from_pydata(v,[],f);me.attributes.new('tint','FLOAT','FACE').data.foreach_set('value',t);return me
def walstuk(poorten=(-3.9,0,3.9),lengte=8.):
    """wal van zoden met schietgaten, planken vloer op zand, schanskorven"""
    import bomen
    random.seed(12);zode=foto('walzode',('leafy_grass_diff_2k.jpg','leafy_grass_nor_gl_2k.jpg','leafy_grass_rough_2k.jpg'),(.55,.55),(.62,.78,.36),(.85,1),1.5,gen=1,hel=.85,verz=1.1);aarde=foto('walaarde',('grass_path_2_diff_2k.jpg','grass_path_2_nor_gl_2k.jpg','grass_path_2_rough_2k.jpg'),(.9,.9),(.90,.72,.52),(.8,1),1.4,gen=1,hel=.95);don=mat_('walhout',(.62,.50,.38),1.35,(.55,1.),1.2,.7)
    vl=Hout()
    for q in poorten:
        y=-1.75
        while y<1.05:vl.doos((q+random.uniform(-.06,.06),y+.11,.02),(1.25+.08*random.random(),.105,.035),None,Matrix.Rotation(random.uniform(-.01,.01),3,'Z'),0,.01);y+=.225
    vl.maak('bedding',don)
    def h_(x,y):# hoogte van de wal
        q=min(poorten,key=lambda p:abs(p-x));open_=.40+max(0,(y-1.2))*.26;t=min(1,max(0,(abs(x-q)-open_)/.22));t=t*t*(3-2*t);top=1.14-.10*max(0,y-1.4)*.55+.07*noise.noise(V((x*.8,y*.8,0)))+.03*noise.noise(V((x*3,y*3,5)));zool=.40-.05*max(0,y-1.2);return zool+(top-zool)*t
    v,f=[],[];nx,ny=420,90;ys=[1.16+(y/ny)**1.15*3.6 for y in range(ny+1)]
    for i in range(nx+1):
        x=-lengte+2*lengte*i/nx
        for j,y in enumerate(ys):z=h_(x,y);v.append((x+.03*noise.noise(V((x*2,y*2,9))),y+.03*noise.noise(V((x*2,z*4,3))),z))
        for k in range(1,14):z=h_(x,4.76);v.append((x,4.76+k*.42,z-k*.40+.05*noise.noise(V((x,k*.7,1)))))
    m=ny+1+13
    for i in range(nx):
        for j in range(m-1):a=i*m+j;f.append((a,a+m,a+m+1,a+1))
    maas('wal',v,f,zode,1)
    # binnenkant: vlechtwerk van takken tussen palen
    tw=Hout();n=0
    for z in np.arange(.11,1.06,.2035):
        for q0,q1 in [(-lengte,poorten[0]-.44)]+[(a+.44,b-.44) for a,b in zip(poorten,poorten[1:])]+[(poorten[-1]+.44,lengte)]:
            st=[(q0,q1)]
            for a,b in st:tw.doos(((a+b)/2,1.13+random.uniform(-.006,.006),z),((b-a)/2,.028,.1005),(lambda k:(k,k*.95,k*.88))(random.uniform(.60,1.1)),Matrix.Rotation(random.uniform(-.002,.002),3,'Y'),0,.012)
        n+=1
    for x in np.arange(-lengte,lengte,1.02):
        if min(abs(x-q) for q in poorten)>.50:tw.doos((x,1.06,.58),(.055,.045,.62),(.8,.72,.62),Matrix.Rotation(random.uniform(-.03,.03),3,'Y'),2,.014)
    for q in poorten:
        for z in(.10,.30):tw.doos((q,1.13,z),(.46,.028,.095),(lambda k:(k,k*.93,k*.85))(random.uniform(.55,1.1)),None,0,.012)
    tw.maak('vlechtwerk',mat_('takken',(.78,.58,.40),1.2,(.6,1.),1.2,.8))
    v,f=[],[]
    for i in range(61):
        for j in range(41):x,y=-9+18*i/60,-5.5+7*j/40;v.append((x,y,-.045+.03*noise.noise(V((x*1.3,y*1.3,2)))))
    for i in range(60):
        for j in range(40):a=i*41+j;f.append((a,a+41,a+42,a+1))
    maas('walvloer',v,f,aarde,1);g=[pol(46,.17,1),pol(34,.11,2),pol(60,.24,3)];gm=bomen.bladmat('grasblad',(.040,.060,.012),(.150,.165,.045));[x.materials.append(gm) for x in g];r=random.Random(5)
    for i in range(5200):
        x,y=r.uniform(-lengte,lengte),1.2+r.random()**1.3*3.6;z=h_(x,y);q=min(abs(x-p) for p in poorten)
        if q<.40+max(0,y-1.2)*.26+.10:continue
        o=bpy.data.objects.new('gras',g[i%3]);o.matrix_world=Matrix.Translation((x,y,z-.01))@Matrix.Rotation(r.random()*tau,4,'Z')@Matrix.Scale(r.uniform(.7,1.4),4);C().link(o)
    for q in poorten:kanon((q,.42,.055))
    for q in((poorten[0]+poorten[1])/2,(poorten[1]+poorten[2])/2):
        e=Hout();e.doos((q,.72,.03),(.55,.30,.03),(.8,.7,.6));e.maak('bak',don);N_=0
        for l,(nx_,ny_) in enumerate(((6,3),(5,2),(4,1))):
            for a in range(nx_):
                for b in range(ny_):kogel((q-.075*(nx_-1)+a*.15,.72-.075*(ny_-1)+b*.15,.135+l*.112))
    rol((1.75,-.55,0));k=laad(P+'wooden_bucket_02/wooden_bucket_02_2k.blend')
    for o in k:
        if o.type=='MESH':q=bpy.data.objects.new('emmer',o.data);q.matrix_world=Matrix.Translation((-1.55,-.15,0))@Matrix.Rotation(.7,4,'Z')@Matrix.LocRotScale((0,0,o.location.z),o.rotation_euler,o.scale);C().link(q)
def verplaats(voor,M):
    """alles wat na 'voor' is gemaakt naar zijn plek in de wereld brengen"""
    bpy.context.view_layer.update()
    for o in list(C()):
        if o in voor:continue
        if o.parent is None:o.matrix_world=M@o.matrix_world
if __name__=='__main__':
    U_,s_,W,SP=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);sc=leeg();(scheepsdek if s_=='dek' else walstuk)();lontstok((.98,-.35,0),(1.10,-.05,1.46));lucht('table_mountain_2_puresky_4k.hdr',60,(0,1),1.1);zon((.50,.62,-.52),4.6,(1,.80,.58),1.);bpy.ops.mesh.primitive_plane_add(size=4000,location=(0,2000,-6));bpy.context.active_object.data.materials.append(zeemat());camera((-.55,-2.55,1.72),(.18,1.6,1.02),30,4.,2.4);instel(U_,W,W*9//16,SP,.3);reken()
