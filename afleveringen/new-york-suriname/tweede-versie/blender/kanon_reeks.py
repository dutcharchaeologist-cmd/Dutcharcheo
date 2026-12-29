# kanon_reeks.py MAP beginbeeld eindbeeld stap samples : sleutelbeelden met diepte voor een vloeiend shot (zie tussen.py). gebouwd uit kanon.py
# kanon.py : scheepswand met uitgestoken kanon en het opgerolde papier in de mond (8:15), in Blender Cycles met vrije (CC0) modellen en materialen
import bpy,sys,random,time
from math import *
from mathutils import Vector as V,Matrix,noise
import json,os
U,F0,F1,ST,SP=sys.argv[1].rstrip('/')+'/',*map(int,sys.argv[2:6]);W=1920;K=.5;A=['','','','','150','4'];os.makedirs(U,exist_ok=True)
D=((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'../blender/');P=D+'ph/';bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;random.seed(5)
C=sc.collection.objects
def img(p,nc=0):
    i=bpy.data.images.load(p,check_existing=True)
    if nc:i.colorspace_settings.name='Non-Color'
    return i
def mat(naam,tex=None,schaal=(1,1),tint=(1,1,1),ruw=(.0,1.),nor=1.,metaal=0.,obj_rand=0.,verz=1.,hel=1.):
    """materiaal uit fotomaterialen, met een kleine eigen kleur en plek per voorwerp"""
    m=bpy.data.materials.new(naam);n=m.node_tree if m.node_tree else (setattr(m,'use_nodes',True) or m.node_tree);N,L=n.nodes,n.links;b=next(x for x in N if x.type=='BSDF_PRINCIPLED')
    b.inputs['Metallic'].default_value=metaal
    if tex:
        uv=N.new('ShaderNodeUVMap');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(*schaal,1);L.new(uv.outputs[0],mp.inputs[0])
        t=N.new('ShaderNodeTexImage');t.image=img(P+'tex/'+tex[0]);L.new(mp.outputs[0],t.inputs[0]);h=N.new('ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=verz;h.inputs['Value'].default_value=hel;L.new(t.outputs[0],h.inputs['Color'])
        at=N.new('ShaderNodeAttribute');at.attribute_name='kleur';mx=N.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1.;L.new(h.outputs[0],mx.inputs[6]);mx.inputs[7].default_value=(*tint,1)
        m2=N.new('ShaderNodeMix');m2.data_type='RGBA';m2.blend_type='MULTIPLY';m2.inputs[0].default_value=obj_rand;L.new(mx.outputs[2],m2.inputs[6]);L.new(at.outputs['Color'],m2.inputs[7]);L.new(m2.outputs[2],b.inputs['Base Color'])
        r=N.new('ShaderNodeTexImage');r.image=img(P+'tex/'+tex[2],1);L.new(mp.outputs[0],r.inputs[0]);mr=N.new('ShaderNodeMapRange');mr.inputs[3].default_value,mr.inputs[4].default_value=ruw;L.new(r.outputs[0],mr.inputs[0]);L.new(mr.outputs[0],b.inputs['Roughness'])
        q=N.new('ShaderNodeTexImage');q.image=img(P+'tex/'+tex[1],1);L.new(mp.outputs[0],q.inputs[0]);nm=N.new('ShaderNodeNormalMap');nm.inputs[0].default_value=nor;L.new(q.outputs[0],nm.inputs[1]);L.new(nm.outputs[0],b.inputs['Normal'])
    else:b.inputs['Base Color'].default_value=(*tint,1);b.inputs['Roughness'].default_value=ruw[0]
    return m,n,b
RW=('rough_wood_diff_4k.jpg','rough_wood_nor_gl_4k.jpg','rough_wood_rough_4k.jpg');RM=('rusty_metal_02_diff_2k.jpg','rusty_metal_02_nor_gl_2k.jpg','rusty_metal_02_rough_2k.jpg')
EIK,_,_=mat('eik',RW,tint=(.62,.40,.25),ruw=(.42,.95),nor=1.25,obj_rand=.85,hel=1.25,verz=1.15);BERG,_,_=mat('berghout',RW,tint=(.17,.115,.075),ruw=(.55,.98),nor=1.3,obj_rand=.6,hel=1.1);ROOD,_,_=mat('rood',RW,tint=(.52,.075,.045),ruw=(.35,.85),nor=.8,obj_rand=.3,hel=1.5,verz=.6);IJZ,_,_=mat('ijzer',RM,schaal=(.5,.5),tint=(.13,.105,.09),ruw=(.5,.9),metaal=.45,hel=.7,verz=.6)
# ---- vorm van de wand: buikig onder, naar binnen boven, en krom naar de boeg toe
def wand(x,z):return .030*max(0,z-.2)**2+.012*min(0,z-.2)**2+.0085*max(0,x+1)**2
class G:
    def __init__(s):s.v=[];s.f=[];s.uv=[];s.k=[]
    def plank(s,x0,x1,z0,z1,dik=.09,uit=.0,af=.012,stap=.30,kl=None):
        """een losse gebogen plank met afgeronde randen en eigen stuk nerf"""
        n=max(2,int(ceil((x1-x0)/stap)));k0=len(s.v);kl=kl or (lambda q:(q*random.uniform(.94,1.06),q*random.uniform(.94,1.04),q*random.uniform(.90,1.02)))(random.uniform(.62,1.12));ox,oz=random.random(),random.random();sw=random.uniform(.0,.006)
        P_=[(z0,0.),(z0,dik-af),(z0+af*.35,dik-af*.35),(z0+af,dik),((z0*2+z1)/3,dik+sw),((z0+2*z1)/3,dik+sw),(z1-af,dik),(z1-af*.35,dik-af*.35),(z1,dik-af),(z1,0.)];m=len(P_);acc=[0]
        for i in range(1,m):acc.append(acc[-1]+hypot(P_[i][0]-P_[i-1][0],P_[i][1]-P_[i-1][1]))
        for i in range(n+1):
            x=x0+(x1-x0)*i/n
            for j,(z,d) in enumerate(P_):
                w=.004*noise.noise(V((x*.9,z*5,oz*50)));s.v.append((x,wand(x,z)-d-uit-w,z));s.uv.append((ox+acc[j]/1.05,oz+x/1.05));s.k.append(kl)
        for i in range(n):
            for j in range(m-1):a=k0+i*m+j;s.f.append((a,a+m,a+m+1,a+1))
        s.f.append(tuple(range(k0,k0+m)));s.f.append(tuple(range(k0+n*m,k0+n*m+m))[::-1])
    def doos(s,c,h,kl=(1,1,1),rot=None,lang=0):
        k0=len(s.v);M=rot or Matrix.Identity(3);o=(random.random(),random.random())
        F=[((-1,-1,-1),(1,-1,-1),(1,-1,1),(-1,-1,1)),((1,1,-1),(-1,1,-1),(-1,1,1),(1,1,1)),((-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)),((-1,1,-1),(1,1,-1),(1,-1,-1),(-1,-1,-1)),((1,-1,-1),(1,1,-1),(1,1,1),(1,-1,1)),((-1,1,-1),(-1,-1,-1),(-1,-1,1),(-1,1,1))]
        for q in F:
            b=len(s.v)
            for p in q:
                l=V((p[0]*h[0],p[1]*h[1],p[2]*h[2]));s.v.append(tuple(V(c)+M@l));u=[l.x,l.y,l.z];a=u.pop(lang);r=u[0]+u[1];s.uv.append((o[0]+r,o[1]+a));s.k.append(kl)
            s.f.append((b,b+1,b+2,b+3))
    def maak(s,naam,m,glad=30,bev=0):
        me=bpy.data.meshes.new(naam);me.from_pydata(s.v,[],s.f);me.validate();uv=me.uv_layers.new(name='UVMap')
        for l in me.loops:uv.data[l.index].uv=s.uv[l.vertex_index]
        ca=me.color_attributes.new('kleur','FLOAT_COLOR','POINT')
        for i,k in enumerate(s.k):ca.data[i].color=(*k,1)
        me.materials.append(m);o=bpy.data.objects.new(naam,me);C.link(o)
        for p in me.polygons:p.use_smooth=True
        me.set_sharp_from_angle(angle=radians(glad))
        if bev:b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=2;b.limit_method='ANGLE';b.angle_limit=radians(40)
        return o
# geschutpoorten: midden x, elk .92 breed en .80 hoog, dorpel op .36
PO=[-9.4,-6.2,-3.0,0.,3.0,6.2];HB,Z0,Z1=.47,.36,1.16
huid,berg=G(),G();z=-3.6;j=0
while z<3.6:
    h=.25+.02*random.random();wale=(-.62<z+h/2<-.10) or (1.62<z+h/2<2.02);doel=berg if wale else huid;x=-15.;rijen=[]
    while x<24:l=random.uniform(4.2,7.2);rijen.append((x,min(24,x+l)));x+=l
    for a,b in rijen:
        st=[(a,b)]
        if z+h>Z0+.01 and z<Z1-.01:
            for p in PO:
                n=[]
                for (c,d) in st:
                    if d<=p-HB or c>=p+HB:n.append((c,d));continue
                    if c<p-HB:n.append((c,p-HB))
                    if d>p+HB:n.append((p+HB,d))
                st=n
        for c,d in st:
            if d-c>.05:doel.plank(c+.0015,d-.0015,z+.0022,z+h-.0022,dik=.09,uit=.055 if wale else 0.,af=.018 if wale else .009)
    z+=h;j+=1
huid.maak('huid',EIK,35);berg.maak('berghout',BERG,35)
# naden: donker pek achter de planken
ach=G();ach.plank(-15,24,-3.6,3.6,dik=.05,uit=0,af=.001,stap=.3,kl=(.03,.027,.024));PEK,_,_=mat('pek',None,tint=(.012,.010,.009),ruw=(.55,0));o=ach.maak('pek',PEK)
import bmesh
def gat(o):
    for p in PO:
        bpy.ops.mesh.primitive_cube_add(size=1,location=(p,.2,(Z0+Z1)/2),scale=(HB*2+.002,2.4,Z1-Z0+.002));c=bpy.context.active_object;m=o.modifiers.new('g','BOOLEAN');m.object=c;m.operation='DIFFERENCE';m.solver='EXACT';c.hide_render=True;c.hide_viewport=False;c.display_type='WIRE'
gat(o)
# omlijsting van de poorten, luiken, scharnieren
lijst_,luik,rood,yz=G(),G(),G(),G()
for p in PO:
    y=wand(p,.75)
    for s in (-1,1):lijst_.doos((p+s*(HB+.045),y-.053,(Z0+Z1)/2),(.045,.083,(Z1-Z0)/2-.001),(.8,.8,.8),lang=2)
    lijst_.doos((p,y-.055,Z0-.045),(HB+.09,.085,.045),(.8,.8,.8));lijst_.doos((p,y-.055,Z1+.045),(HB+.09,.085,.045),(.8,.8,.8))
    for s in (-1,1):rood.doos((p+s*(HB-.012),y+.13,(Z0+Z1)/2),(.012,.20,(Z1-Z0)/2),(1,1,1),lang=2)
    rood.doos((p,y+.13,Z0+.012),(HB,.20,.012));rood.doos((p,y+.13,Z1-.012),(HB,.20,.012))
    a=radians(103+random.uniform(-4,4));R=Matrix.Rotation(a,3,'X');sch=V((p,y-.10,Z1+.095))
    for q in range(3):
        cz=-(.14+.27*q);luik.doos(sch+R@V((0,-.035,cz)),(HB+.02,.030,.131),(lambda k:(k,k,k))(random.uniform(.7,1.05)),rot=R);rood.doos(sch+R@V((0,.004,cz)),(HB-.01,.010,.129),(1,1,1),rot=R)
    for s in (-1,1):
        yz.doos(sch+R@V((s*.26,-.071,-.36)),(.028,.007,.40),rot=R,lang=2)
        for q in range(4):yz.doos(sch+R@V((s*.26,-.081,-.08-.2*q)),(.011,.006,.011),rot=R)
        yz.doos(sch+V((s*.26,-.02,.01)),(.045,.035,.028))
lijst_.maak('lijst',EIK,30,.008);luik.maak('luik',EIK,30,.007);rood.maak('rood',ROOD,30,.004);yz.maak('ijzer',IJZ,30,.003)
# bouten in de huid
bt=G()
for i in range(640):
    x=random.uniform(-12,20);z=random.choice([-2.9,-2.35,-1.8,-1.25,-.72,-.47,.1,1.45,1.72,1.92,2.4,2.9])+random.uniform(-.03,.03)
    if any(abs(x-p)<HB+.14 for p in PO) and Z0-.1<z<Z1+.1:continue
    u=.055 if (-.62<z<-.10 or 1.62<z<2.02) else 0;bt.doos((x,wand(x,z)-.092-u,z),(.013,.007,.013),rot=Matrix.Rotation(random.random()*1.5,3,'Y'))
bt.maak('bouten',IJZ,30,.005)
# touw: drie gedraaide strengen
TW,_,_=mat('touw',None,tint=(.30,.215,.125),ruw=(.9,0))
def touw(pt,r=.014,spoed=.085):
    cu=bpy.data.curves.new('t','CURVE');cu.dimensions='3D';sp=cu.splines.new('POLY');sp.points.add(len(pt)-1)
    P3=[V(p) for p in pt];Q=[]
    for i in range(len(P3)-1):
        n=max(1,int((P3[i+1]-P3[i]).length/.012));Q+=[P3[i].lerp(P3[i+1],k/n) for k in range(n)]
    Q.append(P3[-1])
    for s_ in range(3):
        c=bpy.data.curves.new('streng','CURVE');c.dimensions='3D';c.bevel_depth=r*.56;c.bevel_resolution=2;s=c.splines.new('POLY');s.points.add(len(Q)-1);l=0
        for i,q in enumerate(Q):
            t=(Q[min(i+1,len(Q)-1)]-Q[max(i-1,0)]).normalized();e=t.orthogonal().normalized() if abs(t.x)<.9 else t.cross(V((0,0,1))).normalized();g=t.cross(e);l+=(q-Q[i-1]).length if i else 0;a=l/spoed*tau+s_*tau/3;w=q+(e*cos(a)+g*sin(a))*r*.52;s.points[i].co=(*w,1)
        o=bpy.data.objects.new('touw',c);c.materials.append(TW);C.link(o)
    bpy.data.curves.remove(cu)
def boog(a,b,zak,n=14):a,b=V(a),V(b);return [a.lerp(b,i/n)-V((0,0,zak*4*(i/n)*(1-i/n))) for i in range(n+1)]
for p in PO:
    y=wand(p,1.6)
    for s in (-1,1):touw(boog((p+s*.30,wand(p,1.2)-.86,Z1+.33),(p+s*.22,wand(p,2.2)-.10,2.22),.07),r=.010)
# ---- het kanon (Poly Haven Cannon 01, CC0)
def laad(pad,namen=None):
    with bpy.data.libraries.load(pad,link=False) as (a,b):b.objects=[n for n in a.objects if namen is None or namen(n)]
    return [o for o in b.objects if o]
kan=laad(P+'cannon_01/cannon_01_4k.blend',lambda n:n.startswith('cannon_01') and 'ball' not in n)
def zetkan(p,uit,origineel):
    H=bpy.data.objects.new('kanon',None);C.link(H);H.location=(p,wand(p,.7)+uit,Z0-.33)
    for o in kan:
        q=o if origineel else o.copy()
        if origineel:
            for m in [m for m in q.modifiers if m.type=='ARMATURE']:q.modifiers.remove(m)
            q.animation_data_clear();q.parent=None
        C.link(q);q.parent=H
    return H
# het onderstel hoort binnen op het dek te staan: alles .62 naar binnen, en de loop evenveel langer zodat de mond op zijn plek blijft (samen een loop van 2,8 meter)
IN=.62
for o in kan:
    if 'barrel' in o.name:
        for v in o.data.vertices:
            if o.location.y+v.co.y<-.9:v.co.y-=IN
        o.data.update()
for i,p in enumerate(PO):zetkan(p,.42+IN,i==0)
# binnenkant: donker, met een zwakke lantaarn
bn=G();bn.doos((-1,3.2,.9),(14,.05,2.2),(.3,.3,.3));bn.doos((-1,1.8,-.02),(14,1.6,.03),(.6,.6,.6));bn.doos((-1,1.8,2.1),(14,1.6,.03),(.35,.35,.35));bn.maak('binnen',EIK)
for p,w in ((-1.2,14),(4.6,9),(-7.6,9)):
    l=bpy.data.lights.new('lantaarn','POINT');l.energy=w;l.color=(1,.56,.22);l.shadow_soft_size=.06;o=bpy.data.objects.new('l',l);C.link(o);o.location=(p,1.9,1.5)
# ---- het papier: opgerolde akte met rood lint en zegel
bpy.context.view_layer.update();loop=next(o for o in C if o.name.startswith('cannon_01_barrel') and abs(o.matrix_world.translation.x)<.2);bb=[loop.matrix_world@V(c) for c in loop.bound_box];mond=V((0,min(v.y for v in bb),loop.matrix_world.translation.z));print('mond',mond)
def papier(c):
    v,f,uv=[],[],[];nu,nv=260,26;L=.36;WD=3.6
    for i in range(nu+1):
        u=i/nu;a=tau*WD*u;r=.030+.026*u+.0012*sin(a*2.7)
        for j in range(nv+1):
            w=j/nv;rand=(.007*noise.noise(V((u*9,3.1,0)))+.004*noise.noise(V((u*31,7.7,0))))*(1 if j==nv else 0);y=-w*L-rand-(1-u)*.030*w;krul=1+.035*w*w*(.6+.4*sin(a*1.5+1));v.append((c.x+r*krul*cos(a),c.y+.16+y,c.z+r*krul*sin(a)-.008*w));uv.append((u*2.2,w))
    for i in range(nu):
        for j in range(nv):a=i*(nv+1)+j;f.append((a,a+1,a+nv+2,a+nv+1))
    me=bpy.data.meshes.new('papier');me.from_pydata(v,[],f);u_=me.uv_layers.new(name='UVMap')
    for l in me.loops:u_.data[l.index].uv=uv[l.vertex_index]
    for p in me.polygons:p.use_smooth=True
    o=bpy.data.objects.new('papier',me);C.link(o);s=o.modifiers.new('d','SOLIDIFY');s.thickness=.0011;m,n,b=mat('perkament',None,tint=(.70,.56,.36),ruw=(.72,0));N,Lk=n.nodes,n.links
    tc=N.new('ShaderNodeTexCoord');a1=N.new('ShaderNodeTexNoise');a1.inputs['Scale'].default_value=9;a1.inputs['Detail'].default_value=9;Lk.new(tc.outputs['UV'],a1.inputs['Vector']);cr=N.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.30;cr.color_ramp.elements[0].color=(.44,.31,.17,1);cr.color_ramp.elements[1].position=.62;cr.color_ramp.elements[1].color=(.78,.65,.44,1);Lk.new(a1.outputs[0],cr.inputs[0]);Lk.new(cr.outputs[0],b.inputs['Base Color']);a2=N.new('ShaderNodeTexNoise');a2.inputs['Scale'].default_value=60;a2.inputs['Detail'].default_value=8;Lk.new(tc.outputs['UV'],a2.inputs['Vector']);bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.28;bp.inputs['Distance'].default_value=.002;Lk.new(a2.outputs[0],bp.inputs['Height']);Lk.new(bp.outputs[0],b.inputs['Normal']);b.inputs['Subsurface Weight'].default_value=.12;b.inputs['Subsurface Radius'].default_value=(.01,.006,.003);me.materials.append(m);return o
papier(mond)
LT,n,b=mat('lint',None,tint=(.20,.006,.006),ruw=(.42,0));b.inputs['Sheen Weight'].default_value=.5
def band(pts,br,naam='lint',m=LT):
    v,f=[],[];n=len(pts)
    for i,p in enumerate(pts):
        t=(V(pts[min(i+1,n-1)][0])-V(pts[max(i-1,0)][0])).normalized();q=V(p[1]).normalized();v+=[tuple(V(p[0])-q*br/2),tuple(V(p[0])+q*br/2)]
    f=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n-1)];me=bpy.data.meshes.new(naam);me.from_pydata(v,[],f);me.materials.append(m)
    for p in me.polygons:p.use_smooth=True
    o=bpy.data.objects.new(naam,me);C.link(o);s=o.modifiers.new('d','SOLIDIFY');s.thickness=.0016;return o
yl=mond.y-.085;cz=mond.z-.004
band([((mond.x+(.0605)*cos(a),yl+.002*sin(3*a),cz+(.0605)*sin(a)),(0,1,0)) for a in [i/60*tau for i in range(61)]],.017)
band([((mond.x+(.0625)*cos(a),yl+.011+.004*sin(a),cz+(.0625)*sin(a)),(0,1,.1)) for a in [i/60*tau for i in range(61)]],.015)
for s,l in ((-1,.17),(1,.13)):
    band([((mond.x+s*(.012+.020*(i/18)**1.3)+.004*sin(i*.7),yl-.004-.012*sin(i/18*2.4),cz-.0615-l*i/18),(1,.25*sin(i*.35),0)) for i in range(19)],.016)
ZG,n,b=mat('zegel',None,tint=(.16,.006,.006),ruw=(.30,0));bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=.030,location=(mond.x-.030,yl-.018,cz-.0615-.186));o=bpy.context.active_object;o.scale=(1,.30,1.06);o.data.materials.append(ZG)
for p in o.data.polygons:p.use_smooth=True
d=o.modifiers.new('n','DISPLACE');tx=bpy.data.textures.new('z','CLOUDS');tx.noise_scale=.02;d.texture=tx;d.strength=.004
# ---- zee
bpy.ops.mesh.primitive_plane_add(size=1,location=(0,-30,-2.55));w=bpy.context.active_object;oc=w.modifiers.new('zee','OCEAN');oc.geometry_mode='GENERATE';oc.repeat_x=3;oc.repeat_y=3;oc.resolution=13;oc.spatial_size=34;oc.size=1;oc.wave_scale=.42;oc.choppiness=.9;oc.wind_velocity=6;oc.time=3.;oc.random_seed=3
ZE,n,b=mat('zee',None,tint=(.012,.034,.036),ruw=(.055,0));b.inputs['IOR'].default_value=1.333;N,Lk=n.nodes,n.links;tc=N.new('ShaderNodeTexCoord');a1=N.new('ShaderNodeTexNoise');a1.inputs['Scale'].default_value=1.6;a1.inputs['Detail'].default_value=10;Lk.new(tc.outputs['Object'],a1.inputs['Vector']);bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.35;bp.inputs['Distance'].default_value=.08;Lk.new(a1.outputs[0],bp.inputs['Height']);Lk.new(bp.outputs[0],b.inputs['Normal']);w.data.materials.append(ZE)
for p in w.data.polygons:p.use_smooth=True
# ---- licht: echte lucht, en een lage warme zon die langs de planken strijkt
wd=bpy.data.worlds.new('w');sc.world=wd;wd.use_nodes=True;N,Lk=wd.node_tree.nodes,wd.node_tree.links;e=N.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(P+'hdri/kloppenheim_06_puresky_4k.hdr');mp=N.new('ShaderNodeMapping');tc=N.new('ShaderNodeTexCoord');Lk.new(tc.outputs['Generated'],mp.inputs[0]);Lk.new(mp.outputs[0],e.inputs[0]);mp.inputs['Rotation'].default_value=(0,0,radians(float(A[4]) if len(A)>4 else 150));bg=next(x for x in N if x.type=='BACKGROUND');bg.inputs[1].default_value=.85;Lk.new(e.outputs[0],bg.inputs[0])
z_=bpy.data.lights.new('zon','SUN');z_.energy=4.2;z_.angle=radians(1.6);z_.color=(1,.74,.46);o=bpy.data.objects.new('zon',z_);C.link(o);o.rotation_euler=V((.80,.52,-.34)).to_track_quat('-Z','Y').to_euler()
# ---- camera: begint langs de wand met drie kanonnen, schuift naar het papier in de mond
def s5(x):x=min(1,max(0,x));return x*x*x*(x*(x*6-15)+10)
SL=[(0.,V((-3.3,-3.45,1.18)),V((.35,-.55,.70)),32),(.52,V((-1.62,-2.45,.98)),V((.30,-.86,.70)),42),(1.,V((-.86,-1.98,.86)),V((.235,-1.00,.705)),52)]
DM=bpy.data.materials.new('diepte')
if not DM.node_tree:DM.use_nodes=True
_n,_l=DM.node_tree.nodes,DM.node_tree.links;_n.clear();_c=_n.new('ShaderNodeCameraData');_e=_n.new('ShaderNodeEmission');_o=_n.new('ShaderNodeOutputMaterial');_l.new(_c.outputs['View Z Depth'],_e.inputs[0]);_l.new(_e.outputs[0],_o.inputs[0])
def cam(k):
    for (a,p,q,f),(b,p2,q2,f2) in zip(SL,SL[1:]):
        if k<=b:u=(k-a)/(b-a);u=u*u*(3-2*u);return p.lerp(p2,u),q.lerp(q2,u),f+(f2-f)*u
    return SL[-1][1:]
cd=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cd);C.link(co);sc.camera=co;cd.dof.use_dof=True;cd.dof.aperture_fstop=2.8
r=sc.render;r.engine='CYCLES';r.resolution_x=W;r.resolution_y=W*9//16;r.use_persistent_data=True;cy=sc.cycles;cy.device='CPU';cy.use_adaptive_sampling=True;cy.adaptive_threshold=.02;cy.denoiser='OPENIMAGEDENOISE';cy.max_bounces=6;cy.diffuse_bounces=3;cy.glossy_bounces=3;cy.sample_clamp_indirect=6;r.threads_mode='FIXED';r.threads=4;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.35;sc.view_layers[0].use_pass_z=True
def stel(fr):
    k=(fr-F0)/(F1-1-F0);k=.02+.98*(k**.92);p,q,f=cam(min(1,k));t=fr/24;h=V((.0045*sin(1.7*t)+.0030*sin(2.9*t+1),.0035*sin(1.3*t+2),.0040*sin(2.1*t+.5)+.0022*sin(3.7*t)));p=p+h*.6;q=q+h*1.4;co.location=p;co.rotation_euler=(q-p).to_track_quat('-Z','Y').to_euler();cd.lens=f;cd.dof.focus_distance=(V((mond.x,mond.y-.12,mond.z))-p).length;bpy.context.view_layer.update();return [x for rij in co.matrix_world for x in rij],f/36*W
S=sorted(set(list(range(F0,F1,ST))+[F1-1]));json.dump(dict(W=W,H=W*9//16,sleutels=S,cam={fr:dict(zip('mf',stel(fr))) for fr in range(F0,F1)}),open(U+'cam.json','w'))
for fr in S:
    if os.path.exists(U+'k%05d.png'%fr) and os.path.exists(U+'d%05d.exr'%fr):continue
    stel(fr);t=time.time();cd.dof.use_dof=False;cy.samples=1;cy.use_denoising=False;im=r.image_settings;im.file_format='OPEN_EXR';im.color_mode='RGB';im.color_depth='32'
    # diepte: een doorschijnloos beeld waarin elk materiaal zijn afstand langs de kijkas toont
    sc.view_layers[0].material_override=DM;sc.view_settings.view_transform='Raw';sc.view_settings.look='None';sc.view_settings.exposure=0;r.filepath=U+'d%05d.exr'%fr;ow=bg.inputs[1].default_value;bg.inputs[1].default_value=0;lz=[(l,l.energy) for l in bpy.data.lights];[setattr(l,'energy',0) for l,_ in lz];bpy.ops.render.render(write_still=True)
    sc.view_layers[0].material_override=None;bg.inputs[1].default_value=ow;[setattr(l,'energy',e) for l,e in lz];sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.35;cd.dof.use_dof=True;cy.samples=SP;cy.use_denoising=True;im.file_format='PNG';im.color_depth='16';r.filepath=U+'k%05d.png'%fr;bpy.ops.render.render(write_still=True);print('BEELD',fr,'%.0f s'%(time.time()-t),flush=True)
