import bpy,sys,time,os,json,random
import numpy as np
from math import *
from mathutils import Vector
A=sys.argv;OUT,W,SPP=A[1],int(A[2]),int(A[3]);FR=eval(A[4]);os.makedirs(OUT,exist_ok=True);FPS=24
D='/tmp/claude-0/s/482401277063/scratchpad/';T=D+'tafel/'
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;random.seed(3)
S.render.engine='CYCLES';C=S.cycles;C.samples=SPP;C.use_denoising=True;C.max_bounces=3;C.diffuse_bounces=2;C.glossy_bounces=2;C.adaptive_threshold=.05;C.sample_clamp_indirect=3
S.render.use_persistent_data=True;S.render.resolution_x=W;S.render.resolution_y=W*9//16;S.render.fps=FPS;S.render.use_motion_blur=True;S.render.motion_blur_shutter=.5;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - High Contrast';S.view_settings.exposure=.3
def ob(n,me,loc=(0,0,0),rot=(0,0,0)):
    o=bpy.data.objects.new(n,me);S.collection.objects.link(o);o.location=loc;o.rotation_euler=rot;return o
def mat(n,col=(.5,.5,.5),r=.6,m=0,em=None,es=0,img=None,bump=None,bs=.3,hue=None):
    a=bpy.data.materials.new(n);a.use_nodes=True;N=a.node_tree;p=next(x for x in N.nodes if x.type=='BSDF_PRINCIPLED');p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=m
    if em:p.inputs['Emission Color'].default_value=(*em,1);p.inputs['Emission Strength'].default_value=es
    if img:
        t=N.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(img);t.interpolation='Cubic';out=t.outputs[0]
        if hue:
            h=N.nodes.new('ShaderNodeMix');h.data_type='RGBA';h.blend_type='MULTIPLY';h.inputs['Factor'].default_value=1;h.inputs[7].default_value=(*hue,1);N.links.new(out,h.inputs[6]);out=h.outputs[2]
        N.links.new(out,p.inputs['Base Color'])
    if bump:
        if bump=='papier':
            t=N.nodes.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=9;t.inputs['Detail'].default_value=9;c=N.nodes.new('ShaderNodeTexCoord');N.links.new(c.outputs['Object'],t.inputs['Vector']);o=t.outputs[0]
        else:t=N.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(bump);t.image.colorspace_settings.name='Non-Color';o=t.outputs[0]
        b=N.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=bs;b.inputs['Distance'].default_value=.03;N.links.new(o,b.inputs['Height']);N.links.new(b.outputs[0],p.inputs['Normal'])
    return a
def vel(n,w,h,m,loc,rot,krul=.05,nx=24,dik=0):
    rr=np.random.default_rng(len(n)*7+int(w*100));a1,a2,a3,a4=rr.uniform(.4,1,4);v=[];uv=[]
    for j in range(nx+1):
        for i in range(nx+1):
            x,y=i/nx-.5,j/nx-.5;z=krul*(a1*max(0,x+y-.55)**1.6*5+a2*max(0,-x+y-.6)**1.6*5+a3*max(0,x-y-.62)**1.6*5+a4*max(0,-x-y-.66)**1.6*5+.10*(1+sin(5*x+a1*6)*cos(4*y+a2*5)));v.append((x*w,y*h,z+.004));uv.append((i/nx,j/nx))
    me=bpy.data.meshes.new(n);f=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(nx) for i in range(nx)];me.from_pydata(v,[],f);u=me.uv_layers.new();u.data.foreach_set('uv',[c for l in me.loops for c in uv[l.vertex_index]]);me.polygons.foreach_set('use_smooth',[True]*len(f));me.materials.append(m);return ob(n,me,loc,(0,0,radians(rot)))
def draai(n,pr,m,loc,k=48):
    v=[(r*cos(2*pi*i/k),r*sin(2*pi*i/k),z) for r,z in pr for i in range(k)];f=[(j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i) for j in range(len(pr)-1) for i in range(k)];me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);me.polygons.foreach_set('use_smooth',[True]*len(f));me.materials.append(m);return ob(n,me,loc)
# tafel: oude kaart op donker hout
hout=mat('hout',(.035,.018,.010),.45,bump='papier',bs=.2);vel('blad',60,60,hout,(0,0,-.02),0,0,2)
vel('kaart',16,13.17,mat('kaart',r=.75,img=D+'verf/foto/k1643.jpg',bump='papier',bs=.35,hue=(.80,.66,.47)),(0,0,0),0,.05,60)
# de echte schotel
PX=Vector((-4.4,-2.0,0));RP=.95;K=120;v=[(0,0,.05)];uv=[(.5,.5)]
for j in range(1,41):
    q=j/40;z=.05+.035*max(0,(q-.80)/.2)**1.5
    for i in range(K):a=2*pi*i/K;v.append((RP*q*cos(a),RP*q*sin(a),z));uv.append((.5+.5*q*cos(a),.5+.5*q*sin(a)))
n0=len(v)
for i in range(K):a=2*pi*i/K;v.append((RP*.93*cos(a),RP*.93*sin(a),.0));uv.append((.5+.49*cos(a),.5+.49*sin(a)))
f=[(0,1+i,1+(i+1)%K) for i in range(K)]+[(1+(j-1)*K+i,1+j*K+i,1+j*K+(i+1)%K,1+(j-1)*K+(i+1)%K) for j in range(1,40) for i in range(K)]+[(1+39*K+i,n0+i,n0+(i+1)%K,1+39*K+(i+1)%K) for i in range(K)]
me=bpy.data.meshes.new('schotel');me.from_pydata(v,[],f);u=me.uv_layers.new();u.data.foreach_set('uv',[c for l in me.loops for c in uv[l.vertex_index]]);me.polygons.foreach_set('use_smooth',[True]*len(f));me.materials.append(mat('tin',r=.42,m=.35,img=T+'plate.jpg',bump=T+'plate_h.png',bs=.24,hue=(1.12,1.08,1.02)));ob('schotel',me,PX,(0,0,radians(-4)))
# prenten
vel('huis',3.2,3.2*3664/5484,mat('huis',r=.8,img=D+'verf/foto/m/oostindisch_huis.jpg',bump='papier',bs=.2,hue=(1,.88,.68)),(.1,-3.3,.03),5,.16)
bx,by,bw=4.1,-3.4,2.7;bh=bw*5286/7404;vel('batavia',bw,bh,mat('batavia',r=.42,img=D+'verf/foto/m/batavia_kasteel.jpg',hue=(1.1,1.02,.9)),(bx,by,.10),0,0,4)
lijst=mat('lijst',(.42,.23,.06),.35,.7,bump='papier',bs=.3)
for sx,sy,lx,ly in((0,1,bw/2+.16,.08),(0,-1,bw/2+.16,.08),(1,0,.08,bh/2),(-1,0,.08,bh/2)):
    bpy.ops.mesh.primitive_cube_add(size=2,location=(bx+sx*(bw/2+.08),by+sy*(bh/2+.08),.075));o=bpy.context.object;o.scale=(lx,ly,.075);o.data.materials.append(lijst);m=o.modifiers.new('b','BEVEL');m.width=.03;m.segments=3
# papieren: vallen op tafel op het ritme van de stem
TV={}
def tv(n,loc,rot,t):TV[n]=(Vector(loc),rot,t)
for j,x,y,r,t in(('1622',-2.35,2.9,8,42.55),('1623',-.95,2.55,-6,42.85),('1645',.45,2.95,4,43.15),('1718',1.9,2.55,-8,43.45),('1756',3.2,2.95,7,43.75)):
    vel('v'+j,1.36,1.36*1.39,mat('v'+j,r=.8,img=T+f'v{j}.png',bump='papier',bs=.25,hue=(1,.93,.8)),(x,y,0),r,.12);tv('v'+j,(x,y,.012+.004*len(TV)),r,t)
vel('v1697',2.0,2.0*.74,mat('v1697',r=.75,img=T+'v1697.png',bump='papier',bs=.25,hue=(1,.93,.8)),(.45,1.55,0),-4,.05);tv('v1697',(.45,1.45,.20),-4,45.25)
zg=mat('lak',(.30,.012,.010),.28);k=36;pr=[]
for q,z in((0,.075),(.10,.072),(.125,.085),(.165,.085),(.20,.05),(.215,.0)):pr.append((q,z))
sg=draai('zegel',pr,zg,(0,.045,.02));sg.parent=S.objects['v1697'];ZG=sg
# munten
goud=mat('zilver',(.55,.50,.42),.33,.95,bump='papier',bs=.6)
for x,y in((-2.4,-1.0),(-2.62,-1.22),(-2.2,-1.3),(2.0,-1.6),(2.2,-1.42),(-1.7,1.3),(5.6,1.9)):draai('munt',[(0,.035),(.12,.035),(.135,.03),(.14,.0)],goud,(x,y,.004),28)
# schip
with bpy.data.libraries.load('/home/user/Dutcharcheo/.claude/skills/tda-studio/templates/Schip.blend') as (a,b):b.objects=['VOC-schip','VOC-vlag']
for o in b.objects:S.collection.objects.link(o)
b.objects[1].parent=b.objects[0];s=b.objects[0];s.location=(4.0,.35,.02);s.scale=(.78,)*3;s.rotation_euler=(0,0,radians(196))
# kaarsen
was=mat('was',(.80,.62,.40),.5,em=(1,.42,.12),es=.12);kop=mat('koper',(.55,.30,.09),.28,.95);lont=mat('lont',(.01,.01,.01));vl=mat('vlam',em=(1,.52,.16),es=26);LP=[]
for x,y,h in((-5.9,-.35,1.15),(1.85,-1.15,.95),(-3.7,3.2,1.25),(6.2,-1.9,1.2),(4.9,3.9,1.0)):
    draai('was',[(.0,h),(.15,h),(.175,h-.02),(.18,h-.08),(.185,.12)],was,(x,y,0));draai('voet',[(.0,.13),(.2,.13),(.22,.09),(.30,.07),(.42,.05),(.44,.02),(.44,0)],kop,(x,y,0));draai('lont',[(.012,h),(.010,h+.07),(0,h+.075)],lont,(x,y,0),8)
    f=draai('vlam',[(0,0),(.022,.03),(.036,.075),(.030,.14),(.014,.215),(0,.27)],vl,(x,y,h+.045),16);f.visible_shadow=False;f.visible_diffuse=False;f.visible_glossy=False
    l=bpy.data.lights.new('K','POINT');l.color=(1,.66,.38);l.shadow_soft_size=.05;l.energy=62;o=ob('K',l,(x,y,h+.22));LP.append((l,f,random.uniform(0,9)))
st=bpy.data.lights.new('strijk','AREA');st.energy=0;st.color=(1,.76,.50);st.size=.5;so=ob('strijk',st)
vu=bpy.data.lights.new('vul','AREA');vu.energy=70;vu.color=(.50,.62,1);vu.size=9;ob('vul',vu,(0,0,9))
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;next(x for x in w.node_tree.nodes if x.type=='BACKGROUND').inputs[0].default_value=(.004,.005,.008,1)
ca=bpy.data.cameras.new('c');co=ob('c',ca);S.camera=co;ca.dof.use_dof=True
# ---------- camera: elke opname (begin, eind, functie van 0..1)
def eo(x,p=4):x=min(1,max(0,x));return 1-(1-x)**p
def eio(x,p=3):x=min(1,max(0,x));return .5*(2*x)**p if x<.5 else 1-.5*(2-2*x)**p
def mx(a,b,q):return Vector(a)*(1-q)+Vector(b)*q
def pp(u,v_):  # punt op de schotel (0..1 zoals in de foto)
    a=radians(-4);x,y=(u-.5)*2*RP,(.5-v_)*2*RP;return PX+Vector((x*cos(a)-y*sin(a),x*sin(a)+y*cos(a),.05))
def shot(t):
    """plaats, doel, brandpunt mm, diafragma, rol, strijklicht(plaats,energie), kaarslicht"""
    for i,(h,u,v_,az,r) in enumerate(((.5,.47,.10,-60,1.0),(1.15,.34,.33,-118,.8),(1.8,.60,.40,-85,.62))):
        if h<=t<h+.65:
            q=t-h;g=pp(u,v_);a=radians(az);e=exp(-q*4.2);d=r*(1-.10*eo(q*2));return g+Vector((cos(a)*d*.8,sin(a)*d*.62,d*.72)),g,58,2.2,radians((-7,6,-4)[i]),(g+Vector((-1.0,.5,.22)),75*e),.10*e
    if t<3.2:return pp(.5,.5)+Vector((0,-1,.6)),pp(.5,.5),58,2.2,0,(pp(.5,.5)+Vector((-1,.5,.3)),0),0
    if t<9.75:                                # langs de letters, dan in één ruk achteruit
        q=(t-3.2)/6.4;q1=eio(min(1,(t-3.2)/4.9),1.6);g=mx(pp(.36,.09),pp(.62,.30),q1);p=g+Vector((-.10+.25*q1,-.56,.62+.05*q1));r=radians(-5+6*q1);k=eio((t-8.05)/1.25,3)
        g2=PX+Vector((.95,.25,.1));p2=PX+Vector((.35,-3.3,2.15));return p.lerp(p2,k),g.lerp(g2,k),55*(1-k)+36*k,2.4,r*(1-k),(g+Vector((-1.2,.55,.20)),55*(1-k)+8*k),.35+.65*k
    if t<13.45:                               # jaartallen lopen op; camera draait om de schotel
        q=(t-9.75)/3.7;a=radians(-84+24*q);d=3.35-.5*q;g=PX+Vector((.95-.35*q,.25,.1));return PX+Vector((.0+cos(a)*d+.35,sin(a)*d,2.6-.7*q)),g,36,2.4,0,(PX+Vector((-1.5,.9,.7)),26),1
    if t<26.95:                               # huis: vallen richting de deur
        q=(t-21.9)/5.05;k=eo(q*2.2,4);e=eio((t-26.35)/.6,3);H=Vector((.1,-3.3,.05));p=mx((-1.9,-6.3,2.9),(.05,-5.2,1.75),k)+Vector((.02,.42,-.42))*q;g=mx((-.5,-2.6,0),(.05,-3.42,0),k);b=shot_b(26.95);return p.lerp(b[0],e*.55),g.lerp(b[1],e*.8),38,3,radians(-8*(1-k)),(H+Vector((-1.6,1.4,1.0)),16),1
    if t<30.5:return shot_b(t)
    if t<35.2:                                # terug naar de deur, heel dichtbij
        q=(t-30.5)/4.7;k=eo(q*3,4);D_=Vector((-.13,-3.86,.05));p=mx((1.9,-5.4,1.25),(-.05,-4.72,.62),k)+Vector((-.02,.13,-.10))*q;return p,mx((.8,-3.5,.05),D_,k),46,2.8,radians(7*(1-k)),(D_+Vector((-1.3,.9,.7)),14),1
    if t<44.9:                                # vijf papieren
        q=(t-41.3)/3.6;k=eio(q,1.6);p=mx((.5,.2,4.6),(.45,-.75,4.1),k);return p,mx((.45,2.4,0),(.45,2.35,0),k),27,5,radians(-5+5*k),(Vector((-1.6,.6,2.4)),40),1
    if t<54.15:                               # de laatste brief, langzaam erheen
        q=(t-44.9)/9.25;k=eio(min(1,(t-44.9)/1.5),2.4);a=mx((.45,-.75,4.1),(.62,-.62,1.62),k);g=mx((.45,2.35,0),(.45,1.42,.05),k);s_=eio((t-47)/7.2,1.4);a=a+Vector((-.30,.55,-.62))*s_;return a,g+Vector((0,-.12,.1))*s_+Vector((0,0,.12))*k,27+15*k,2.6,radians(-3*s_),(Vector((-1.2,2.6,1.1)),40-14*k),1
    k=eo((t-54.15)/.55,4);q=(t-54.15)/3;g=pp(.47,.22);p=mx((-2.0,-1.6,1.9),(-4.55,-3.35,.95),k)+Vector((0,.35,-.28))*q;return p,mx((-2.6,-1.4,0),g,k),44,2.4,radians(5*(1-k)-2),(g+Vector((-1.2,.6,.30)),40),.8
def shot_b(t):
    q=(t-26.95)/3.55;k=eo(q*2.6,4);p=mx((2.4,-6.0,1.7),(3.85,-5.75,2.15),k)+Vector((.12,.50,-.45))*q;return p,mx((3.0,-3.6,.1),(4.12,-3.62,.1),k),42,2.8,radians(-6*(1-k)),(Vector((2.7,-1.9,1.3)),20),1
SHOTS=[0,.5,1.15,1.8,2.45,3.2,9.75,13.45,21.9,26.95,30.5,35.2,41.3,54.15,99]
def zet(t,f):
    p,g,mm,fs,rol,(lp,le),kl=shot(t);R=(g-p).to_track_quat('-Z','Y').to_matrix().to_4x4();from mathutils import Matrix;co.rotation_mode='QUATERNION';co.rotation_quaternion=(R@Matrix.Rotation(rol,4,'Z')).to_quaternion();co.location=p;ca.lens=mm;ca.dof.focus_distance=(g-p).length;ca.dof.aperture_fstop=fs*.75
    for x in('location','rotation_quaternion'):co.keyframe_insert(x,frame=f)
    ca.keyframe_insert('lens',frame=f)
    return lp,le,kl
for fr in FR:
    t0=time.time();t=fr/FPS;co.animation_data_clear();ca.animation_data_clear();i=max(j for j,x in enumerate(SHOTS) if x<=t+1e-6)
    a_,b_=max(SHOTS[i],t-.5/FPS),min(SHOTS[i+1]-1e-4,t+.5/FPS)
    zet(a_,fr-.5);lp,le,kl=zet(b_,fr+.5);so.location=lp;so.rotation_euler=(shot(t)[1]-lp).to_track_quat('-Z','Y').to_euler();st.energy=le*(1+.05*sin(t*13)+.04*sin(t*29+1))
    vu.energy=26*min(1,kl)
    for l,fl,s_ in LP:n=1+.07*sin(t*11+s_)+.05*sin(t*23+2*s_)+.04*sin(t*41+s_);l.energy=62*n*kl;fl.scale=(1,1,.92+.12*n);fl.hide_render=kl<.2
    for n,(l,r,tt) in TV.items():
        o=S.objects[n];o.animation_data_clear()
        for x,ff in((t-.5/FPS,fr-.5),(t+.5/FPS,fr+.5)):
            q=(x-(tt-.30))/.30;o.hide_render=t<tt-.30;ZG.hide_render=S.objects['v1697'].hide_render;h=max(0,1-min(1,max(0,q)))**1.5;b=0 if q<1 else .05*exp(-(q-1)*3)*abs(sin((q-1)*5));o.location=l+Vector((-.5*h,-1.6*h,2.6*h+b*.4));o.rotation_euler=(radians(-28*h),radians(14*h),radians(r-24*h))
            o.keyframe_insert('location',frame=ff);o.keyframe_insert('rotation_euler',frame=ff)
    S.frame_set(fr);S.render.filepath=os.path.abspath(f'{OUT}/{fr:04d}.png');bpy.ops.render.render(write_still=True);print('FRAME',fr,round(time.time()-t0,1),flush=True)
