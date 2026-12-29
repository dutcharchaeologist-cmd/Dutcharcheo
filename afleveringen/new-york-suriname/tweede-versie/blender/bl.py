# bl.py : gedeeld gereedschap voor de Blender-shots: materialen uit fotomateriaal, vrije (CC0) modellen, vlaggen, zee, lucht en rekeninstellingen. 1 eenheid = 1 meter
import bpy,random,time,sys,os
import numpy as np
from math import *
from mathutils import Vector as V,Matrix,Euler,noise
D=((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'../blender/');P=D+'ph/'
def leeg():
    bpy.ops.wm.read_factory_settings(use_empty=True);return bpy.context.scene
def C():return bpy.context.scene.collection.objects
def img(p,nc=0):
    i=bpy.data.images.load(p,check_existing=True)
    if nc:i.colorspace_settings.name='Non-Color'
    return i
def knopen(m):
    if not m.node_tree:m.use_nodes=True
    n=m.node_tree;return n.nodes,n.links,next((x for x in n.nodes if x.type=='BSDF_PRINCIPLED'),None)
def eff(naam,k,ruw=.8,metaal=0.,**kw):
    m=bpy.data.materials.new(naam);N,L,b=knopen(m);b.inputs['Base Color'].default_value=(*k,1);b.inputs['Roughness'].default_value=ruw;b.inputs['Metallic'].default_value=metaal
    for a,w in kw.items():b.inputs[a.replace('_',' ')].default_value=w
    return m
def foto(naam,tex,schaal=(1,1),tint=(1,1,1),ruw=(0,1),nor=1.,metaal=0.,rand=0.,verz=1.,hel=1.,uvnaam=None,gen=0):
    """materiaal uit fotomateriaal (kleur, normaal, ruwheid); kleur per voorwerp via het attribuut 'kleur'"""
    m=bpy.data.materials.new(naam);N,L,b=knopen(m);b.inputs['Metallic'].default_value=metaal
    if gen:uv=N.new('ShaderNodeTexCoord');bron=uv.outputs['Object']
    else:
        uv=N.new('ShaderNodeUVMap');bron=uv.outputs[0]
        if uvnaam:uv.uv_map=uvnaam
    mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(*schaal,schaal[0]) if gen else (*schaal,1);L.new(bron,mp.inputs[0])
    def T(p,nc=0):
        t=N.new('ShaderNodeTexImage');t.image=img(p,nc);L.new(mp.outputs[0],t.inputs[0])
        if gen:t.projection='BOX';t.projection_blend=.25
        return t
    t=T(P+'tex/'+tex[0]);h=N.new('ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=verz;h.inputs['Value'].default_value=hel;L.new(t.outputs[0],h.inputs['Color'])
    mx=N.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1.;L.new(h.outputs[0],mx.inputs[6]);mx.inputs[7].default_value=(*tint,1);uit=mx.outputs[2]
    if rand:
        at=N.new('ShaderNodeAttribute');at.attribute_name='kleur';m2=N.new('ShaderNodeMix');m2.data_type='RGBA';m2.blend_type='MULTIPLY';m2.inputs[0].default_value=rand;L.new(uit,m2.inputs[6]);L.new(at.outputs['Color'],m2.inputs[7]);uit=m2.outputs[2]
    L.new(uit,b.inputs['Base Color']);r=T(P+'tex/'+tex[2],1);mr=N.new('ShaderNodeMapRange');mr.inputs[3].default_value,mr.inputs[4].default_value=ruw;L.new(r.outputs[0],mr.inputs[0]);L.new(mr.outputs[0],b.inputs['Roughness'])
    q=T(P+'tex/'+tex[1],1);nm=N.new('ShaderNodeNormalMap');nm.inputs[0].default_value=nor;L.new(q.outputs[0],nm.inputs[1]);L.new(nm.outputs[0],b.inputs['Normal'])
    return m
def laad(pad,keur=None):
    with bpy.data.libraries.load(pad,link=False) as (a,b):b.objects=[n for n in a.objects if keur is None or keur(n)]
    return [o for o in b.objects if o]
def maas(naam,v,f,mat=None,glad=1,uv=None):
    me=bpy.data.meshes.new(naam);me.from_pydata(v,[],f)
    if uv is not None:
        u=me.uv_layers.new(name='UVMap');me_l=me.loops
        for l in me_l:u.data[l.index].uv=uv[l.vertex_index]
    if mat:me.materials.append(mat)
    if glad:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=bpy.data.objects.new(naam,me);C().link(o);return o
# ---- vlaggen: Engels rood vaandel met het kruis van Sint-Joris (voor 1707 zonder schuine kruisen) of de Staten-vlag
def vlagbeeld(s):
    n='vlag_'+s
    if n in bpy.data.images:return bpy.data.images[n]
    if s in('WIC','UNIE','STATEN'):i=bpy.data.images.load(((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'tex/vlag_%s.jpg')%dict(WIC='wic',UNIE='en',STATEN='nl')[s]);i.name=n;return i
    W,H=768,512;a=np.zeros((H,W,3),np.float32);r=(.33,.018,.020);w=(.62,.58,.49);b=(.030,.060,.19)
    if s=='EN':
        a[:]=r;cw,ch=int(W*.36),int(H*.44);a[:ch,:cw]=w;a[int(ch*.40):int(ch*.60),:cw]=r;a[:ch,int(cw*.43):int(cw*.57)]=r
    elif s=='JACK':a[:]=w;a[int(H*.42):int(H*.58)]=r;a[:,int(W*.43):int(W*.57)]=r
    elif s=='WIMPEL_EN':a[:]=r;a[:,:int(W*.12)]=w;a[int(H*.4):int(H*.6),:int(W*.12)]=r
    else:a[:H//3]=r;a[H//3:2*H//3]=w;a[2*H//3:]=b
    rg=np.random.default_rng(3);a*=1+.05*rg.standard_normal((H,W,1)).astype(np.float32);a*=(1+.05*np.sin(np.arange(W)*2.1))[None,:,None];a[:, ::96]*=.80;i=bpy.data.images.new(n,W,H,alpha=False,float_buffer=True);i.colorspace_settings.name='Linear Rec.709' if 'Linear Rec.709' in [x.name for x in bpy.types.ColorManagedInputColorspaceSettings.bl_rna.properties['name'].enum_items] else 'Non-Color';px=np.ones((H,W,4),np.float32);px[...,:3]=np.clip(a[::-1],0,1);i.pixels.foreach_set(px.ravel());i.pack();return i
def vlagmat(s):
    n='vm_'+s
    if n in bpy.data.materials:return bpy.data.materials[n]
    m=bpy.data.materials.new(n);N,L,b=knopen(m);t=N.new('ShaderNodeTexImage');t.image=vlagbeeld(s);L.new(t.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.85;tr=N.new('ShaderNodeBsdfTranslucent');L.new(t.outputs[0],tr.inputs[0]);mx=N.new('ShaderNodeMixShader');mx.inputs[0].default_value=.35;o=next(x for x in N if x.type=='OUTPUT_MATERIAL');L.new(b.outputs[0],mx.inputs[1]);L.new(tr.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],o.inputs[0]);return m
def vlag(s,l,h,t=0.,fase=0.,wimpel=0,nx=70,ny=30,kracht=1.):
    """wapperend doek langs +x vanaf de stok (x=0), bovenkant op z=0; t in seconden"""
    v,f,uv=[],[],[]
    for i in range(nx+1):
        a=i/nx
        for j in range(ny+1):
            b=j/ny;hh=h*(1-(.86*a if wimpel else 0));zz=-b*hh-(h-hh)*.5*(1 if wimpel else 0);A=a**.75*l*.085*kracht;q=6.4*a-5.2*t+fase+.9*b;y=A*sin(q)+A*.45*sin(2.1*q+1.3-1.1*b)+.02*l*a*noise.noise(V((a*4-t*1.5,b*3,fase)));x=a*l*(.955-.02*cos(2*q));zz-=.10*h*a*a*(1.2-.5*kracht)+.03*h*sin(q*.8+2)*a;v.append((x,y,zz));uv.append((a,1-b))
    for i in range(nx):
        for j in range(ny):k=i*(ny+1)+j;f.append((k,k+1,k+ny+2,k+ny+1))
    return maas('vlag',v,f,vlagmat(s),1,uv)
# ---- schepen uit de vrije reeks van Poly Haven
_bron={}
def bron(naam):
    if naam not in _bron:
        r={'pinas':('ship_pinnace/ship_pinnace_2k.blend','geo_ship_pinnace'),'groot1':('dutch_ship_large_01/dutch_ship_large_01_2k.blend',''),'groot2':('dutch_ship_large_02/dutch_ship_large_02_2k.blend',''),'middel':('dutch_ship_medium/dutch_ship_medium_2k.blend','')}[naam]
        O=laad(P+r[0]);_bron[naam]=O
    return _bron[naam]
def lucht(hdr,stuk,kijk,sterk=1.,top=3.):
    """stuk = graden in het luchtpanorama (0..360 van links) dat midden achter de kijkrichting moet staan; kijk = richting (x,y)"""
    return hemel(hdr,180-(stuk+degrees(atan2(kijk[1],kijk[0]))),sterk,1,top)
def hemel(hdr,draai=0.,sterk=1.,zicht=1,top=60.):
    sc=bpy.context.scene;w=bpy.data.worlds.new('w');sc.world=w
    if not w.node_tree:w.use_nodes=True
    N,L=w.node_tree.nodes,w.node_tree.links;e=N.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(P+'hdri/'+hdr);mp=N.new('ShaderNodeMapping');tc=N.new('ShaderNodeTexCoord');L.new(tc.outputs['Generated'],mp.inputs[0]);L.new(mp.outputs[0],e.inputs[0]);mp.inputs['Rotation'].default_value=(0,0,radians(draai));bg=next(x for x in N if x.type=='BACKGROUND');bg.inputs[1].default_value=sterk;mn=N.new('ShaderNodeMix');mn.data_type='RGBA';mn.blend_type='DARKEN';mn.inputs[0].default_value=1.;L.new(e.outputs[0],mn.inputs[6]);mn.inputs[7].default_value=(top,top*.97,top*.90,1);L.new(mn.outputs[2],bg.inputs[0]);return w
def zon(richting,sterk=4.,kl=(1,.80,.56),hoek=1.2):
    z=bpy.data.lights.new('zon','SUN');z.energy=sterk;z.angle=radians(hoek);z.color=kl;o=bpy.data.objects.new('zon',z);C().link(o);o.rotation_euler=V(richting).to_track_quat('-Z','Y').to_euler();return o
def water(maat=160,res=16,golf=.7,wind=9,tijd=0.,her=(5,7),plek=(0,0,0),chop=1.0,zaad=1,kl=(.006,.030,.050),richting=0.,ruw=.045,schuim=.0,bump=.5):
    bpy.ops.mesh.primitive_plane_add(size=1,location=plek);w=bpy.context.active_object;o=w.modifiers.new('zee','OCEAN');o.geometry_mode='GENERATE';o.repeat_x,o.repeat_y=her;o.resolution=res;o.viewport_resolution=res;o.spatial_size=maat;o.size=1;o.wave_scale=golf;o.choppiness=chop;o.wind_velocity=wind;o.time=tijd;o.random_seed=zaad;o.wave_direction=richting;o.wave_alignment=.35;o.use_normals=False
    m=bpy.data.materials.new('zee');N,L,b=knopen(m);b.inputs['IOR'].default_value=1.333;b.inputs['Roughness'].default_value=ruw;tc=N.new('ShaderNodeTexCoord')
    a=N.new('ShaderNodeTexNoise');a.inputs['Scale'].default_value=.9;a.inputs['Detail'].default_value=8;a.inputs['Roughness'].default_value=.62;mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1,1.9,1);mp.inputs['Location'].default_value=(tijd*.35,tijd*.8,tijd*.25);L.new(tc.outputs['Object'],mp.inputs[0]);L.new(mp.outputs[0],a.inputs['Vector']);bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump;bp.inputs['Distance'].default_value=.12;L.new(a.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal']);b.inputs['Base Color'].default_value=(*kl,1)
    if schuim:
        o.use_foam=True;o.foam_layer_name='schuim';o.foam_coverage=schuim;at=N.new('ShaderNodeAttribute');at.attribute_name='schuim';n2=N.new('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=2.4;n2.inputs['Detail'].default_value=9;L.new(tc.outputs['Object'],n2.inputs['Vector']);mu=N.new('ShaderNodeMath');mu.operation='MULTIPLY';L.new(at.outputs['Fac'],mu.inputs[0]);L.new(n2.outputs[0],mu.inputs[1]);cr=N.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.16;cr.color_ramp.elements[1].position=.52;L.new(mu.outputs[0],cr.inputs[0]);mx=N.new('ShaderNodeMix');mx.data_type='RGBA';L.new(cr.outputs[0],mx.inputs[0]);mx.inputs[6].default_value=(*kl,1);mx.inputs[7].default_value=(.62,.68,.70,1);L.new(mx.outputs[2],b.inputs['Base Color']);mr=N.new('ShaderNodeMapRange');mr.inputs[3].default_value=ruw;mr.inputs[4].default_value=.75;L.new(cr.outputs[0],mr.inputs[0]);L.new(mr.outputs[0],b.inputs['Roughness'])
    w.data.materials.append(m);return w
def camera(plek,doel,lens=50,f=None,scherp=None,rol=0.):
    cd=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cd);C().link(co);bpy.context.scene.camera=co;co.location=plek;q=(V(doel)-V(plek)).to_track_quat('-Z','Y');co.rotation_euler=(q@Euler((0,0,rol)).to_quaternion()).to_euler();cd.lens=lens;cd.clip_end=20000;cd.clip_start=.05
    if f:cd.dof.use_dof=True;cd.dof.aperture_fstop=f;cd.dof.focus_distance=scherp
    return co
def instel(uit,b=1920,h=1080,sp=48,bel=.3,look='AgX - Medium High Contrast',dr=4,drempel=.03,stuit=5):
    sc=bpy.context.scene;r=sc.render;r.engine='CYCLES';r.resolution_x,r.resolution_y=b,h;r.filepath=uit;r.image_settings.file_format='PNG';c=sc.cycles;c.device='CPU';c.samples=sp;c.use_adaptive_sampling=True;c.adaptive_threshold=drempel;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=stuit;c.diffuse_bounces=2;c.glossy_bounces=3;c.transmission_bounces=2;c.sample_clamp_indirect=5;c.caustics_reflective=False;c.caustics_refractive=False;r.threads_mode='FIXED';r.threads=dr;sc.view_settings.view_transform='AgX';sc.view_settings.look=look;sc.view_settings.exposure=bel
def reken():
    import resource,gc
    # alles wat niet in beeld komt weg, en beelden na het laden niet dubbel bewaren
    for q in(bpy.data.meshes,bpy.data.materials,bpy.data.images,bpy.data.armatures,bpy.data.actions,bpy.data.node_groups):
        for d in list(q):
            if d.users==0:q.remove(d)
    lijst_=globals().get('_bron');lijst_ and lijst_.clear();gc.collect();print('geheugen voor het rekenen %.1f GB'%(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6),flush=True)
    t=time.time();bpy.ops.render.render(write_still=True);print('geheugen hoogste %.1f GB'%(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6),flush=True);print('BEELD %s %.0f s'%(bpy.context.scene.render.filepath,time.time()-t),flush=True)
# ---- het schip in een vaste stand zetten (zeilen gezet of opgedoekt, poorten open) en als een geheel bewaren, zodat er veel van in beeld kunnen
def bak(naam,O,mats=None):
    """gebouwde vormen samenvoegen per materiaal in een eigen verzameling"""
    dg=bpy.context.evaluated_depsgraph_get();col=bpy.data.collections.new(naam);G={}
    for o in O:
        if o.type!='MESH' and o.type!='CURVE':continue
        e=o.evaluated_get(dg);me=bpy.data.meshes.new_from_object(e,preserve_all_data_layers=True,depsgraph=dg)
        if not me or not len(me.polygons):continue
        me.transform(o.matrix_world);n=bpy.data.objects.new(naam+'_'+o.name,me);col.objects.link(n)
    return col
def stang(a,b,r0,r1,mat,naam='rondhout',S=10,K=6,bol=0.):
    """rond hout tussen twee punten, in het midden eventueel dikker (ra)"""
    a,b=V(a),V(b);d=(b-a).normalized();q=d.to_track_quat('Z','Y').to_matrix();v,f=[],[]
    for k in range(K+1):u=k/K;r=(r0+(r1-r0)*u)*(1+bol*sin(pi*u));c=a.lerp(b,u);v+=[tuple(c+q@V((cos(i/S*tau)*r,sin(i/S*tau)*r,0))) for i in range(S)]
    for k in range(K):f+=[(k*S+i,k*S+(i+1)%S,(k+1)*S+(i+1)%S,(k+1)*S+i) for i in range(S)]
    f+=[tuple(reversed(range(S))),tuple(range(K*S,(K+1)*S))];me=bpy.data.meshes.new(naam);me.from_pydata(v,[],f);me.polygons.foreach_set('use_smooth',[True]*len(f));me.materials.append(mat);return bpy.data.objects.new(naam,me)
def _doekmat():
    """ongebleekt linnen met banen"""
    m=bpy.data.materials.get('latijnzeil')
    if m:return m
    m=bpy.data.materials.new('latijnzeil');N,L,b=knopen(m);uv=N.new('ShaderNodeUVMap');w_=N.new('ShaderNodeTexWave');w_.inputs['Scale'].default_value=3.2;w_.inputs['Distortion'].default_value=.6;L.new(uv.outputs[0],w_.inputs['Vector']);n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=5.;n.inputs['Detail'].default_value=6;L.new(uv.outputs[0],n.inputs['Vector']);mx=N.new('ShaderNodeMix');mx.data_type='RGBA';L.new(n.outputs[0],mx.inputs[0]);mx.inputs[6].default_value=(.46,.40,.30,1);mx.inputs[7].default_value=(.68,.61,.48,1);m2=N.new('ShaderNodeMix');m2.data_type='RGBA';m2.blend_type='MULTIPLY';m2.inputs[0].default_value=.07;L.new(mx.outputs[2],m2.inputs[6]);L.new(w_.outputs[0],m2.inputs[7]);L.new(m2.outputs[2],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.9;t=N.new('ShaderNodeBsdfTranslucent');L.new(m2.outputs[2],t.inputs[0]);ms=N.new('ShaderNodeMixShader');ms.inputs[0].default_value=.42;o=next(x for x in N if x.type=='OUTPUT_MATERIAL');L.new(b.outputs[0],ms.inputs[1]);L.new(t.outputs[0],ms.inputs[2]);L.new(ms.outputs[0],o.inputs[0]);return m
def bezaan_latijn(gezet,lij=1.):
    """achterste mast zoals in de 17e eeuw: schuine latijnse ra met driehoekig zeil (of opgedoekt langs de ra) en daarboven een kale kruisra onder het topzeil"""
    h=bpy.data.materials.get('ra') or eff('ra',(.13,.085,.05),.7);x=.34;p0=V((x,5.4,8.7));p1=V((x,17.2,19.1));O=[stang(p0,p1,.07,.05,h,'latijnra',bol=.9),stang((-3.7,11.0,11.75),(3.7,11.0,11.75),.055,.055,h,'kruisra',bol=.7)]
    if gezet:
        c=V((x,16.4,9.9));n=16;v,f,uv=[],[],[];ix={}
        for i in range(n+1):
            for j in range(n+1-i):
                a,b=i/n,j/n;k=1-a-b;q=p0*k+p1*a+c*b;bol=27*a*b*k;ix[(i,j)]=len(v);v.append((q.x+lij*(.95*bol+.10*b),q.y,q.z-.10-.12*bol));uv.append((q.y*.16,q.z*.16))
        for i in range(n):
            for j in range(n-i):
                f.append((ix[(i,j)],ix[(i+1,j)],ix[(i,j+1)]))
                if j<n-i-1:f.append((ix[(i+1,j)],ix[(i+1,j+1)],ix[(i,j+1)]))
        me=bpy.data.meshes.new('latijn');me.from_pydata(v,[],f);u=me.uv_layers.new(name='UVMap')
        for l in me.loops:u.data[l.index].uv=uv[l.vertex_index]
        me.polygons.foreach_set('use_smooth',[True]*len(f));me.materials.append(_doekmat());O.append(bpy.data.objects.new('latijn',me));t=bpy.data.materials.get('tuig') or eff('tuig',(.10,.075,.05),.9);O.append(stang(c+V((lij*.10,0,-.1)),(0,17.6,8.6),.022,.022,t,'schoot'))
    else:
        v,f,uv=[],[],[];K=44;S=10;d=(p1-p0).normalized();q=d.to_track_quat('Z','Y').to_matrix()
        for k in range(K+1):
            u=k/K;r=(.27*sin(pi*min(1,max(.03,u*1.02)))**.55)*(1+.16*sin(k*1.43))+.02;cc=p0.lerp(p1,.03+.94*u)+V((0,.05,-.20))
            for i in range(S):e=q@V((cos(i/S*tau)*r*.9,sin(i/S*tau)*r*1.1,0));v.append(tuple(cc+e));uv.append((u*3,i/S*.4))
        for k in range(K):f+=[(k*S+i,k*S+(i+1)%S,(k+1)*S+(i+1)%S,(k+1)*S+i) for i in range(S)]
        me=bpy.data.meshes.new('latijnrol');me.from_pydata(v,[],f);u_=me.uv_layers.new(name='UVMap')
        for l in me.loops:u_.data[l.index].uv=uv[l.vertex_index]
        me.polygons.foreach_set('use_smooth',[True]*len(f));me.materials.append(_doekmat());O.append(bpy.data.objects.new('latijnrol',me))
    return O
def pinas_vast(naam='pinas',zeil=1.,poort=1.,ring=None,kanon=1,anker=0,latijn=None):
    """zeil: 0 opgedoekt .. 1 gezet (of dict per zeil); poort: 0 dicht .. 1 open"""
    O=bron('pinas');[C().link(o) for o in O if o.name not in C()];R=next(o for o in O if o.type=='ARMATURE');z=zeil if isinstance(zeil,dict) else {};al=zeil if not isinstance(zeil,dict) else zeil.get('*',1.)
    for b in R.pose.bones:
        if b.name.startswith('ctrl') and b.name.endswith('_name'):k=b.name[5:-5];b.location.y=-z.get(k,al)
        if b.name.startswith('ctrl_door') and 'back' not in b.name:b.location.y=poort
    bpy.context.view_layer.update();bpy.context.evaluated_depsgraph_get().update();bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get();zicht=[o for o in O if not o.name.startswith(('wdg','hlp')) and o.type in('MESH','CURVE') and not o.evaluated_get(dg).hide_render and not any(k in o.name for k in('mizzen_course','mizzen_topgallant'))];col=bak(naam,zicht)
    # vaste punten: vlaggenstok achter, mastappen, boegspriet
    def top(q):
        o=next(o for o in O if o.name==q).evaluated_get(dg);v=np.array([o.matrix_world@x.co for x in o.data.vertices]);i=v[:,2].argmax();return V(v[i])
    U={'stok':top('geo_ship_pinnace_pavillion_mast'),'groot':top('geo_ship_pinnace_main_mast'),'fok':top('geo_ship_pinnace_foremast'),'bezaan':top('geo_ship_pinnace_mizzen_mast'),'boeg':None}
    # geusstok op het uiteinde van de boegspriet
    o=next(o for o in O if o.name=='geo_ship_pinnace_bowsprit').evaluated_get(dg);vb=np.array([o.matrix_world@x.co for x in o.data.vertices]);e_=vb[vb[:,1]<vb[:,1].min()+.35];pb=V((0,float(e_[:,1].mean())+.55,float(np.median(e_[:,2]))));hm=bpy.data.materials.get('ra') or eff('ra',(.13,.085,.05),.7);U['boeg']=pb+V((0,0,3.5));col.objects.link(stang(pb-V((0,0,.25)),pb+V((0,0,3.7)),.075,.045,hm,'geusstok'));al_=al if not isinstance(zeil,dict) else zeil.get('*',1.);[col.objects.link(q) for q in bezaan_latijn(al_>.5 if latijn is None else latijn)]
    if anker:# ankerkabel van de boeg schuin het water in
        tg=bpy.data.materials.get('tuig') or eff('tuig',(.10,.075,.05),.9);P_=[V((1.0,-13.2-.2*k*1.6-.012*(k*1.6)**2,5.3-(k/12)**.85*4.2)) for k in range(13)];[col.objects.link(stang(a_,b_,.085,.085,tg,'kabel',K=1)) for a_,b_ in zip(P_,P_[1:])]
    DO={b.name[9:]:R.matrix_world@b.matrix.translation for b in R.pose.bones if b.name.startswith('def_door') and 'back' not in b.name}
    if kanon and poort>.3:
        L=[o for o in laad(P+'cannon_01/cannon_01_4k.blend',lambda n:n=='cannon_01_barrel')][0]
        for m in list(L.modifiers):L.modifiers.remove(m)
        L.parent=None;me=L.data
        for k,p in DO.items():
            s=1 if p.x>0 else -1;n=bpy.data.objects.new(naam+'_stuk_'+k,me);n.matrix_world=Matrix.Translation((p.x-s*.55,p.y,p.z-.42))@Matrix.Rotation(s*pi/2,4,'Z')@Matrix.Scale(1.05,4);col.objects.link(n)
    for o in O:
        if o.name in C():C().unlink(o)
    return col,U,DO
def zet(col,plek,koers=0.,hel=0.,stamp=0.,schaal=1.,naam='s'):
    """koers in graden: 0 = boeg naar +x"""
    e=bpy.data.objects.new(naam,None);e.instance_type='COLLECTION';e.instance_collection=col;C().link(e);M=Matrix.Translation(plek)@Matrix.Rotation(radians(koers),4,'Z')@Matrix.Rotation(radians(stamp),4,'Y')@Matrix.Rotation(radians(hel),4,'X')@Matrix.Rotation(pi/2,4,'Z')@Matrix.Scale(schaal,4);e.matrix_world=M;return M
def vlaggen(M,U,soort='EN',wind=(1,.3),t=0.,fase=0.,maat=1.,oorlog=1,vlagschip=0):
    """vaandel aan de stok achterop. Oorlogsschip: ook een geus op de boeg en een wimpel aan de grote mast; alleen het vlaggenschip voert een vlag in de grote top. wind = richting waarheen het waait (wereld)"""
    a=atan2(wind[1],wind[0]);R=Matrix.Rotation(a,4,'Z');s='WIMPEL_EN' if soort=='EN' else 'NL'
    def z(p,s_,l,h,w=0,dz=0,f=0):o=vlag(s_,l*maat,h*maat,t,fase+f,w);o.matrix_world=Matrix.Translation(M@p+V((0,0,dz)))@R;return o
    L=[z(U['stok'],soort,5.6,3.5,0,-.15)]
    if oorlog:L+=[z(U['boeg'],'UNIE' if soort=='EN' else soort,2.3,1.5,0,-.1,3.),z(U['groot'],soort,3.6,2.3,0,-.1,2.) if vlagschip else z(U['groot'],s,8.5,.62,1,-.1,2.)]
    return L
def zeildoek(licht=.46,warm=(1.42,1.27,.98),gam=.50):
    """zeildoek laat wat licht door"""
    for m in bpy.data.materials:
        if not m.name.startswith('ship_pinnace_sails') or m.get('klaar'):continue
        N,L,b=knopen(m);o=next(x for x in N if x.type=='OUTPUT_MATERIAL' and x.is_active_output);src=o.inputs[0].links[0].from_socket;tr=N.new('ShaderNodeBsdfTranslucent');k=b.inputs['Base Color'].links[0].from_socket if b.inputs['Base Color'].links else None
        if k:mx=N.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1.;gm=N.new('ShaderNodeGamma');gm.inputs[1].default_value=gam;L.new(k,gm.inputs[0]);L.new(gm.outputs[0],mx.inputs[6]);mx.inputs[7].default_value=(*warm,1);L.new(mx.outputs[2],tr.inputs[0]);L.new(mx.outputs[2],b.inputs['Base Color'])
        s=N.new('ShaderNodeMixShader');s.inputs[0].default_value=licht;L.new(src,s.inputs[1]);L.new(tr.outputs[0],s.inputs[2]);L.new(s.outputs[0],o.inputs[0]);m['klaar']=1
def boegwater(w,schepen,sterk=1.):
    """schuim langs de romp en in het zog; schepen = [(plek, koers, vaart 0..1)]"""
    m=w.data.materials[0];N,L,b=knopen(m);som=None
    def ma(op,a,b_=None,c=None):
        n=N.new('ShaderNodeMath');n.operation=op
        for i,x in enumerate((a,b_,c)):
            if x is None:continue
            if isinstance(x,(int,float)):n.inputs[i].default_value=x
            else:L.new(x,n.inputs[i])
        return n.outputs[0]
    tc=N.new('ShaderNodeTexCoord');nz=N.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=1.1;nz.inputs['Detail'].default_value=10;nz.inputs['Roughness'].default_value=.72;L.new(tc.outputs['Object'],nz.inputs['Vector'])
    for plek,koers,vaart in schepen:
        e=bpy.data.objects.new('spoor',None);C().link(e);e.location=plek;e.rotation_euler=(0,0,radians(koers));t=N.new('ShaderNodeTexCoord');t.object=e;s=N.new('ShaderNodeSeparateXYZ');L.new(t.outputs['Object'],s.inputs[0]);x,y=s.outputs[0],ma('ABSOLUTE',s.outputs[1])
        # rand langs de romp: elips
        d=ma('SQRT',ma('ADD',ma('POWER',ma('DIVIDE',ma('ADD',x,1.),17.2),2.),ma('POWER',ma('DIVIDE',y,4.7),2.)));romp=ma('MULTIPLY',ma('SMOOTH_MIN',ma('MAXIMUM',ma('SUBTRACT',1.34,d),0.),.5,.01),1.7)
        # boeggolf en zog
        bg=ma('MAXIMUM',ma('SUBTRACT',1.,ma('DIVIDE',ma('ABSOLUTE',ma('SUBTRACT',y,ma('ADD',ma('MULTIPLY',ma('SUBTRACT',15.5,x),.30),.4))),ma('ADD',.55,ma('MULTIPLY',ma('MAXIMUM',ma('SUBTRACT',15.5,x),0.),.045)))),0.);bg=ma('MULTIPLY',bg,ma('MULTIPLY',ma('LESS_THAN',x,15.9),ma('MAXIMUM',ma('SUBTRACT',1.,ma('DIVIDE',ma('SUBTRACT',15.5,x),46.)),0.)))
        zg=ma('MULTIPLY',ma('MAXIMUM',ma('SUBTRACT',1.,ma('DIVIDE',y,ma('ADD',3.2,ma('MULTIPLY',ma('MAXIMUM',ma('SUBTRACT',-13.,x),0.),.09)))),0.),ma('MULTIPLY',ma('LESS_THAN',x,-12.),ma('MAXIMUM',ma('ADD',1.,ma('DIVIDE',ma('ADD',x,12.),70.)),0.)))
        q=ma('MULTIPLY',ma('MAXIMUM',romp,ma('MAXIMUM',bg,ma('MULTIPLY',zg,.8))),vaart);som=q if som is None else ma('MAXIMUM',som,q)
    f=ma('MULTIPLY',som,sterk);f=ma('ADD',f,ma('MULTIPLY',ma('SUBTRACT',nz.outputs[0],.60),1.9));cr=N.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.16;cr.color_ramp.elements[1].position=.62;L.new(ma('MULTIPLY',f,ma('GREATER_THAN',som,.004)),cr.inputs[0])
    k=b.inputs['Base Color'];mx=N.new('ShaderNodeMix');mx.data_type='RGBA';L.new(cr.outputs[0],mx.inputs[0])
    if k.links:L.new(k.links[0].from_socket,mx.inputs[6])
    else:mx.inputs[6].default_value=k.default_value
    mx.inputs[7].default_value=(.70,.74,.74,1);L.new(mx.outputs[2],k);r=b.inputs['Roughness'];mr=N.new('ShaderNodeMix');mr.data_type='FLOAT';L.new(cr.outputs[0],mr.inputs[0]);mr.inputs[2].default_value=r.default_value;mr.inputs[3].default_value=.8;L.new(mr.outputs[0],r)
def oever(plek,lengte,diep,hoog,zaad=1,nx=420,ny=40,kl=(.035,.050,.018),boom=1.):
    """verre beboste oever: rug met boomtoppen"""
    v,f=[],[]
    for i in range(nx+1):
        for j in range(ny+1):
            a,b=i/nx,j/ny;x,y=(a-.5)*lengte,(b-.0)*diep;rug=sin(pi*min(1,b*1.15))**.7*(.45+.55*noise.noise(V((a*5+zaad,.3,b*1.2)))*.9+.35)*min(1,8*a)*min(1,8*(1-a));z=hoog*rug+boom*(2.6*noise.noise(V((x*.045,y*.045,zaad)))+1.9*abs(noise.noise(V((x*.16,y*.16,zaad+4)))))*min(1,b*9)-.8;v.append((plek[0]+x,plek[1]+y,plek[2]+z))
    for i in range(nx):
        for j in range(ny):k=i*(ny+1)+j;f.append((k,k+ny+1,k+ny+2,k+1))
    m=bpy.data.materials.new('oever');N,L,b=knopen(m);b.inputs['Roughness'].default_value=1.;b.inputs['Specular IOR Level'].default_value=0.;tc=N.new('ShaderNodeTexCoord');a=N.new('ShaderNodeTexNoise');a.inputs['Scale'].default_value=.05;a.inputs['Detail'].default_value=8;L.new(tc.outputs['Object'],a.inputs['Vector']);cr=N.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.35;cr.color_ramp.elements[0].color=(kl[0]*.45,kl[1]*.5,kl[2]*.5,1);cr.color_ramp.elements[1].position=.68;cr.color_ramp.elements[1].color=(kl[0]*2.1,kl[1]*1.8,kl[2]*1.5,1);L.new(a.outputs[0],cr.inputs[0]);L.new(cr.outputs[0],b.inputs['Base Color']);return maas('oever',v,f,m,0)
def mist_aan(uit):
    """kleur en diepte apart bewaren, zodat de heiigheid er later bij kan"""
    sc=bpy.context.scene;vl=sc.view_layers[0];vl.use_pass_z=True;im=sc.render.image_settings
    try:im.media_type='MULTI_LAYER_IMAGE'
    except Exception:pass
    im.file_format='OPEN_EXR_MULTILAYER';im.color_depth='16';sc.render.filepath=uit
def heiig(D,kl=(.52,.60,.70),mx=.92,niet=()):
    """luchtperspectief: elk materiaal kleurt met de afstand naar de lucht toe (alleen wat de camera direct ziet)"""
    for m in bpy.data.materials:
        if m.name in niet or m.get('heiig') or not m.node_tree or not m.users:continue
        N,L=m.node_tree.nodes,m.node_tree.links;o=next((x for x in N if x.type=='OUTPUT_MATERIAL' and x.is_active_output),None)
        if not o or not o.inputs[0].links:continue
        doel_=N[m['alfa']].inputs[2] if m.get('alfa') else o.inputs[0]
        src=doel_.links[0].from_socket;cd=N.new('ShaderNodeCameraData');a=N.new('ShaderNodeMath');a.operation='DIVIDE';L.new(cd.outputs['View Distance'],a.inputs[0]);a.inputs[1].default_value=-D;e=N.new('ShaderNodeMath');e.operation='EXPONENT';L.new(a.outputs[0],e.inputs[0]);s=N.new('ShaderNodeMath');s.operation='SUBTRACT';s.inputs[0].default_value=1.;L.new(e.outputs[0],s.inputs[1]);lp=N.new('ShaderNodeLightPath');q=N.new('ShaderNodeMath');q.operation='MULTIPLY';L.new(s.outputs[0],q.inputs[0]);L.new(lp.outputs['Is Camera Ray'],q.inputs[1]);z=N.new('ShaderNodeMath');z.operation='MINIMUM';L.new(q.outputs[0],z.inputs[0]);z.inputs[1].default_value=mx
        em=N.new('ShaderNodeEmission');em.inputs[0].default_value=(*kl,1);ms=N.new('ShaderNodeMixShader');L.new(z.outputs[0],ms.inputs[0]);L.new(src,ms.inputs[1]);L.new(em.outputs[0],ms.inputs[2]);L.new(ms.outputs[0],doel_);m['heiig']=1
import golven
def zeemat(kl=(.010,.040,.062),ruw=.05,bump=.4,ver=(120.,2600.,.22),schaal=1.,spiegel=.5,ondiep=None,troebel=0.):
    """water: donkerblauw, spiegelend, fijne rimpels dichtbij; verder weg iets ruwer omdat losse golfjes daar niet meer te zien zijn; schuim uit de golfberekening"""
    m=bpy.data.materials.new('zee');N,L,b=knopen(m);b.inputs['IOR'].default_value=1.333;b.inputs['Specular IOR Level'].default_value=spiegel;b.inputs['Base Color'].default_value=(*kl,1);tc=N.new('ShaderNodeTexCoord');cd=N.new('ShaderNodeCameraData');mr=N.new('ShaderNodeMapRange');L.new(cd.outputs['View Distance'],mr.inputs[0]);mr.inputs[1].default_value=ver[0];mr.inputs[2].default_value=ver[1];mr.inputs[3].default_value=ruw;mr.inputs[4].default_value=ver[2]
    def rn(naam,sc_,det,rek):
        q=N.new('ShaderNodeMapping');q.inputs['Scale'].default_value=(sc_*rek,sc_,sc_);q.inputs['Rotation'].default_value=(0,0,.6);L.new(tc.outputs['Object'],q.inputs[0]);a=N.new('ShaderNodeTexNoise');a.noise_dimensions='4D';a.inputs['W'].default_value=0;a.name=naam;a.inputs['Scale'].default_value=1.;a.inputs['Detail'].default_value=det;a.inputs['Roughness'].default_value=.58;L.new(q.outputs[0],a.inputs['Vector']);return a.outputs[0]
    def sterk(d0,d1,v0,v1):q=N.new('ShaderNodeMapRange');L.new(cd.outputs['View Distance'],q.inputs[0]);q.inputs[1].default_value=d0;q.inputs[2].default_value=d1;q.inputs[3].default_value=v0;q.inputs[4].default_value=v1;return q.outputs[0]
    b1=N.new('ShaderNodeBump');b1.inputs['Distance'].default_value=.55*schaal;L.new(rn('rimpel',.30/schaal,4,.55),b1.inputs['Height']);L.new(sterk(60,3200,bump*1.5,bump*.5),b1.inputs['Strength']);b2=N.new('ShaderNodeBump');b2.inputs['Distance'].default_value=.10*schaal;L.new(rn('rimpel2',1.9/schaal,6,.7),b2.inputs['Height']);L.new(sterk(20,600,bump*1.3,0.),b2.inputs['Strength']);L.new(b1.outputs[0],b2.inputs['Normal']);L.new(b2.outputs[0],b.inputs['Normal'])
    at=N.new('ShaderNodeAttribute');at.attribute_name='schuim';n2=N.new('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=2.2;n2.inputs['Detail'].default_value=9;n2.inputs['Roughness'].default_value=.7;L.new(tc.outputs['Object'],n2.inputs['Vector']);mu=N.new('ShaderNodeMath');mu.operation='MULTIPLY';L.new(at.outputs['Fac'],mu.inputs[0]);L.new(n2.outputs[0],mu.inputs[1]);cr=N.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.18;cr.color_ramp.elements[1].position=.50;L.new(mu.outputs[0],cr.inputs[0]);mx=N.new('ShaderNodeMix');mx.data_type='RGBA';L.new(cr.outputs[0],mx.inputs[0]);dp=N.new('ShaderNodeAttribute');dp.attribute_name='diep';dx=N.new('ShaderNodeMix');dx.data_type='RGBA';L.new(dp.outputs['Fac'],dx.inputs[0]);dx.inputs[6].default_value=(*ondiep,1) if ondiep else (kl[0]*3.2+.035,kl[1]*1.9+.035,kl[2]*1.0+.012,1);dx.inputs[7].default_value=(*kl,1);L.new(dx.outputs[2],mx.inputs[6]);mx.inputs[7].default_value=(.66,.71,.72,1);L.new(mx.outputs[2],b.inputs['Base Color']);m3=N.new('ShaderNodeMix');m3.data_type='FLOAT';L.new(cr.outputs[0],m3.inputs[0]);L.new(mr.outputs[0],m3.inputs[2]);m3.inputs[3].default_value=.85;L.new(m3.outputs[0],b.inputs['Roughness']);
    if troebel:# slibrijk rivierwater: een deel van het licht komt uit het water zelf terug
        o=next(x for x in N if x.type=='OUTPUT_MATERIAL');df=N.new('ShaderNodeBsdfDiffuse');L.new(mx.outputs[2],df.inputs[0]);ms=N.new('ShaderNodeMixShader');ms.inputs[0].default_value=troebel;L.new(b.outputs[0],ms.inputs[1]);L.new(df.outputs[0],ms.inputs[2]);L.new(ms.outputs[0],o.inputs[0])
    return m
def zee(co,Z,t,W=1920,H=1080,mat=None,nx=1100,ny=640,z0=0.,grens=.62,demp=None,rand=1.25,ver=26000.,kust=None,kustschuim=1.):
    """wateroppervlak voor deze camera op tijd t"""
    M=co.matrix_world if co.matrix_world.translation.length>1e-6 else co.matrix_basis;bpy.context.view_layer.update();M=co.matrix_world;R=M.to_3x3();cd=co.data;tx=cd.sensor_width/2/cd.lens;ty=tx*H/W;X,Y,mz=golven.netvlak(M.translation,-R.col[2],R.col[0],R.col[1],tx,ty,z0,nx,ny,rand,ver);kd=-kust(X,Y) if kust else None;dm=demp(X,Y).astype(np.float32) if demp else (np.clip(kd/70.,.12,1.).astype(np.float32) if kust else None);z,dx,dy,J=Z.op(X,Y,t,mz,dm);n0,n1=X.shape;P=np.empty((n0*n1,3),np.float32);P[:,0]=(X+dx).ravel();P[:,1]=(Y+dy).ravel();P[:,2]=(z0+z).ravel();me=bpy.data.meshes.new('zee');me.vertices.add(n0*n1);me.vertices.foreach_set('co',P.ravel());i,j=np.meshgrid(np.arange(n0-1),np.arange(n1-1),indexing='ij');a=(i*n1+j).ravel();F=np.stack([a,a+n1,a+n1+1,a+1],1).astype(np.int32);k=len(F);me.loops.add(4*k);me.loops.foreach_set('vertex_index',F.ravel());me.polygons.add(k);me.polygons.foreach_set('loop_start',np.arange(0,4*k,4,dtype=np.int32));me.polygons.foreach_set('use_smooth',np.ones(k,bool));me.update();me.validate()
    A=me.attributes.new('schuim','FLOAT','POINT');sf=np.clip((grens-J)/.35,0,1);sf=np.maximum(sf,np.clip(1.05-np.abs(kd-1.2-.9*np.sin(X*.05+1.3*np.sin(Y*.031)+t*.5)-.5*np.sin(X*.21+Y*.17))/(1.05+.55*np.sin(X*.093-Y*.061+1.)),0,1)*np.clip((kd+.9)/1.2,0,1)*np.clip(.42+.75*np.sin(X*.115+2.1*np.sin(Y*.071)+.6)*np.sin(Y*.137+1.7*np.sin(X*.053))+.30*np.sin(X*.41+Y*.33),0.,.92)*kustschuim) if kust else sf;A.data.foreach_set('value',sf.astype(np.float32).ravel());dp=me.attributes.new('diep','FLOAT','POINT');dp.data.foreach_set('value',(np.clip(kd/55.,0,1) if kust else np.ones_like(X)).astype(np.float32).ravel());mat=mat or zeemat();me.materials.append(mat);o=bpy.data.objects.new('zee',me);C().link(o)
    for q,v in(('rimpel',.35),('rimpel2',.9)):
        r=mat.node_tree.nodes.get(q)
        if r:r.inputs['W'].default_value=t*v
    return o

def pluimbeeld(n=3):
    """zachte rookpluimen als doorzichtig beeld (berekend, geen foto)"""
    k='pluim%d'%n
    if k in bpy.data.images:return bpy.data.images[k]
    import cv2
    H,W=512,256;r=np.random.default_rng(n);y,x=np.mgrid[0:H,0:W].astype(np.float32);v=1-y/H;R=sum(cv2.resize(r.standard_normal((4*2**o,2*2**o)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)*.62**o for o in range(6));R=(R-R.min())/(R.max()-R.min());mid=.30+.34*v**1.2+.05*np.sin(v*9+n);br=.045+.21*v**.85;d=np.abs(x/W-mid)/br;a=np.clip(1-d**2+1.15*(R-.55),0,1)*np.clip(v/.05,0,1)*(1-v)**1.05;a=cv2.GaussianBlur(a,(0,0),2.2);px=np.ones((H,W,4),np.float32);px[...,3]=np.clip(a,0,1)[::-1];i=bpy.data.images.new(k,W,H,alpha=True,float_buffer=True);i.colorspace_settings.name='Non-Color';i.pixels.foreach_set(px.ravel());i.pack();return i
def rook(plekken,hoog=9.,dicht=.32,kl=(.80,.80,.80),wind=(1,.3),zaad=1):
    """rookpluimen boven schoorstenen, naar de camera gekeerd"""
    co=bpy.context.scene.camera;P=co.matrix_world.translation;re=co.matrix_world.to_3x3().col[0];s=1 if V((wind[0],wind[1],0)).dot(re)>=0 else -1;r=random.Random(zaad)
    M=[]
    for n in range(3):
        m=bpy.data.materials.new('rook%d'%n);N,L,b=knopen(m);t=N.new('ShaderNodeTexImage');t.image=pluimbeeld(n+1);t.extension='CLIP';mu=N.new('ShaderNodeMath');mu.operation='MULTIPLY';L.new(t.outputs['Alpha'],mu.inputs[0]);mu.inputs[1].default_value=dicht;df=N.new('ShaderNodeBsdfDiffuse');df.inputs[0].default_value=(*kl,1);tl=N.new('ShaderNodeBsdfTranslucent');tl.inputs[0].default_value=(*kl,1);ms=N.new('ShaderNodeMixShader');ms.inputs[0].default_value=.5;L.new(df.outputs[0],ms.inputs[1]);L.new(tl.outputs[0],ms.inputs[2]);tr=N.new('ShaderNodeBsdfTransparent');m2=N.new('ShaderNodeMixShader');L.new(mu.outputs[0],m2.inputs[0]);L.new(tr.outputs[0],m2.inputs[1]);L.new(ms.outputs[0],m2.inputs[2]);o=next(x for x in N if x.type=='OUTPUT_MATERIAL');L.new(m2.outputs[0],o.inputs[0]);m['alfa']=m2.name;M.append(m)
    for i,(x,y,z) in enumerate(plekken):
        h=hoog*r.uniform(.7,1.3);w=h*.5;p=V((x,y,z));f=(P-p);f.z=0;f.normalize();u=V((-f.y,f.x,0));u=u if u.dot(re)>0 else -u;a=p-u*w*.30*s;v=[a,a+u*w*s,a+u*w*s+V((0,0,h)),a+V((0,0,h))];me=bpy.data.meshes.new('rook');me.from_pydata([tuple(q) for q in v],[],[(0,1,2,3)]);me.uv_layers.new(name='UVMap').data.foreach_set('uv',[0,0,1,0,1,1,0,1]);me.materials.append(M[i%3]);o=bpy.data.objects.new('rook',me);o.visible_shadow=False;C().link(o)
_sl=None
def sloep(plek,koers=0.,l=7.5,mens=0):
    """roeiboot uit onze eigen reeks"""
    global _sl
    if _sl is None:
        voor=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'glb/sloep.glb'));N_=[o for o in bpy.data.objects if o not in voor];bpy.context.view_layer.update();c=bpy.data.collections.new('sloep');lo=V((1e9,)*3);hi=V((-1e9,)*3)
        for o in N_:
            if o.type!='MESH':continue
            for q in o.bound_box:p=o.matrix_world@V(q);lo=V(map(min,lo,p));hi=V(map(max,hi,p))
        for o in N_:
            if o.type=='MESH':q=bpy.data.objects.new('sl',o.data);q.matrix_world=o.matrix_world.copy();c.objects.link(q)
        for o in N_:bpy.data.objects.remove(o)
        _sl=(c,max(hi.x-lo.x,hi.y-lo.y),(hi.x-lo.x)>(hi.y-lo.y),lo.z)
    c,L,lx,z0=_sl;s=l/L;e=bpy.data.objects.new('sloep',None);e.instance_type='COLLECTION';e.instance_collection=c;C().link(e);e.matrix_world=Matrix.Translation(plek)@Matrix.Rotation(radians(koers)+(0 if lx else pi/2),4,'Z')@Matrix.Scale(s,4)@Matrix.Translation((0,0,-z0*.55));return e

HFM=D+'hf/'
def alfamat(naam,plaat,hel=1.,verz=1.,licht=.35,rel=.4,tint=(1,1,1)):
    """plaatje met doorzichtige rand als materiaal (bomen, bosrand, riet)"""
    if naam in bpy.data.materials:return bpy.data.materials[naam]
    m=bpy.data.materials.new(naam);N,L,b=knopen(m);t=N.new('ShaderNodeTexImage');t.image=img(HFM+plaat);t.extension='REPEAT' if 'strook' in plaat else 'CLIP';h=N.new('ShaderNodeHueSaturation');h.inputs['Value'].default_value=hel;h.inputs['Saturation'].default_value=verz;L.new(t.outputs[0],h.inputs['Color']);mx=N.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1.;L.new(h.outputs[0],mx.inputs[6]);mx.inputs[7].default_value=(*tint,1);L.new(mx.outputs[2],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.7;b.inputs['Specular IOR Level'].default_value=.15;bw=N.new('ShaderNodeRGBToBW');L.new(t.outputs[0],bw.inputs[0]);bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=rel;bp.inputs['Distance'].default_value=.6;L.new(bw.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal'])
    tl=N.new('ShaderNodeBsdfTranslucent');L.new(mx.outputs[2],tl.inputs[0]);s1=N.new('ShaderNodeMixShader');s1.inputs[0].default_value=licht;L.new(b.outputs[0],s1.inputs[1]);L.new(tl.outputs[0],s1.inputs[2]);tr=N.new('ShaderNodeBsdfTransparent');s2=N.new('ShaderNodeMixShader');s2.name='alfamix';L.new(t.outputs['Alpha'],s2.inputs[0]);L.new(tr.outputs[0],s2.inputs[1]);L.new(s1.outputs[0],s2.inputs[2]);o=next(x for x in N if x.type=='OUTPUT_MATERIAL');L.new(s2.outputs[0],o.inputs[0]);m['alfa']='alfamix';return m
def kaartboom(naam,plaat,hoog,b,h,kruis=3,**kw):
    """boom uit gekruiste platen; b en h zijn de maten van de afbeelding"""
    w=hoog*b/h;v,f,uv=[],[],[]
    for i in range(kruis):
        a=i/kruis*pi;c,s=cos(a)*w/2,sin(a)*w/2;n=len(v);v+=[(-c,-s,-.02*hoog),(c,s,-.02*hoog),(c,s,.98*hoog),(-c,-s,.98*hoog)];f.append((n,n+1,n+2,n+3));uv+=[0,0,1,0,1,1,0,1] if i%2==0 else [1,0,0,0,0,1,1,1]
    me=bpy.data.meshes.new(naam);me.from_pydata(v,[],f);me.uv_layers.new(name='UVMap').data.foreach_set('uv',uv);me.materials.append(alfamat('km_'+plaat,plaat,**kw));me.update();return me
def strook(naam,pad,hoog,b,h,voet,uit=0.,start=0.,uitloop=34.,golf=.32,**kw):
    """doorlopende strook bos of riet langs een lijn van punten (x,y); voet(x,y) geeft de grondhoogte"""
    v,f,uv=[],[],[];l=0;per=hoog*b/h;pr=None;tl=sum(hypot(c[0]-a[0],c[1]-a[1]) for a,c in zip(pad,pad[1:]));dicht_=hypot(pad[0][0]-pad[-1][0],pad[0][1]-pad[-1][1])<20
    for i,(x,y) in enumerate(pad):
        if pr:l+=hypot(x-pr[0],y-pr[1])
        k=1. if dicht_ or uitloop<=0 else max(.10,min(1.,min(l,tl-l)/uitloop))**.75;k*=1+golf*noise.noise(V((x*.03,y*.03,hoog)));pr=(x,y);z=voet(x,y);v+=[(x,y,z-.4),(x,y,z-.4+hoog*k)];uv+=[(start+l/per,0),(start+l/per,1)]
    for i in range(len(pad)-1):f.append((2*i,2*i+2,2*i+3,2*i+1))
    me=bpy.data.meshes.new(naam);me.from_pydata(v,[],f);u=me.uv_layers.new(name='UVMap')
    for q in me.loops:u.data[q.index].uv=uv[q.vertex_index]
    me.materials.append(alfamat('km_'+naam,**kw));o=bpy.data.objects.new(naam,me);C().link(o);return o

def wolkbeeld(n):
    """bol wolkje kruitdamp met licht en schaduw (berekend, geen foto)"""
    k='wolk%d'%n
    if k in bpy.data.images:return bpy.data.images[k]
    import cv2
    H=W=512;r=np.random.default_rng(40+n);y,x=np.mgrid[0:H,0:W].astype(np.float32)/H-.5;fb=lambda g,o0,o1:sum(cv2.resize(r.standard_normal((g*2**o,g*2**o)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)*.56**(o-o0) for o in range(o0,o1));N1=fb(3,0,6);N1/=N1.std();h=np.full((H,W),-9.,np.float32)
    for i in range(26):# stapel bollen
        a=r.random()*tau;d=.24*r.random()**.6;cx,cy=np.cos(a)*d*1.15,np.sin(a)*d*.85;R_=r.uniform(.07,.17);q=R_**2-(x-cx)**2-(y-cy)**2;h=np.maximum(h,np.where(q>0,np.sqrt(np.maximum(q,0))+.02*r.random(),-9))
    m=h>-1;h=(np.where(m,h,0)+.012*N1*m).astype(np.float32);x=x.astype(np.float32);y=y.astype(np.float32);h=cv2.GaussianBlur(h,(0,0),3);gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=5)*3;gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=5)*3;nz=1/np.sqrt(1+gx**2+gy**2);L=np.clip((-gx*-.55-gy*.62)*nz+nz*.55,0,1.2);L=.50+.50*cv2.GaussianBlur(L,(0,0),1.5);a=cv2.GaussianBlur(m.astype(np.float32),(0,0),13);L=L.astype(np.float32);a=np.clip((a-.10)*1.35+.10*N1*np.clip(a*3,0,1)*np.clip((1-a)*2,0,1),0,1);a*=np.clip((.5-np.maximum(np.abs(x),np.abs(y)))/.06,0,1);px=np.ones((H,W,4),np.float32);px[...,:3]=np.clip(L,0,1)[::-1,:,None];px[...,3]=a[::-1];i=bpy.data.images.new(k,W,H,alpha=True,float_buffer=True);i.colorspace_settings.name='Non-Color';i.alpha_mode='CHANNEL_PACKED';i.pixels.foreach_set(px.ravel());i.pack();return i
def kruitdamp(schoten,dicht=.92,kl=(.90,.88,.84),wind=(1,.3),oud=.5,zaad=1):
    """schoten = [(plek, richting, maat)]; oud 0..1 = hoe ver de rook al is uitgewaaid. eerst dicht bij de mond, daarna groter en ijler"""
    co=bpy.context.scene.camera;P_=co.matrix_world.translation;r=random.Random(zaad);M=[];we=V((wind[0],wind[1],0)).normalized()
    for n in range(4):
        m=bpy.data.materials.new('damp%d'%n);N,L,b=knopen(m);t=N.new('ShaderNodeTexImage');t.image=wolkbeeld(n);t.extension='CLIP';oi=N.new('ShaderNodeObjectInfo');mu=N.new('ShaderNodeMath');mu.operation='MULTIPLY';L.new(t.outputs['Alpha'],mu.inputs[0]);L.new(oi.outputs['Alpha'],mu.inputs[1]);mx=N.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1.;L.new(t.outputs['Color'],mx.inputs[6]);mx.inputs[7].default_value=(*kl,1);df=N.new('ShaderNodeBsdfDiffuse');L.new(mx.outputs[2],df.inputs[0]);em=N.new('ShaderNodeEmission');L.new(mx.outputs[2],em.inputs[0]);em.inputs[1].default_value=.62;ms=N.new('ShaderNodeMixShader');ms.inputs[0].default_value=.66;L.new(df.outputs[0],ms.inputs[1]);L.new(em.outputs[0],ms.inputs[2]);tr=N.new('ShaderNodeBsdfTransparent');m2=N.new('ShaderNodeMixShader');L.new(mu.outputs[0],m2.inputs[0]);L.new(tr.outputs[0],m2.inputs[1]);L.new(ms.outputs[0],m2.inputs[2]);o=next(x for x in N if x.type=='OUTPUT_MATERIAL');L.new(m2.outputs[0],o.inputs[0]);m['alfa']=m2.name;M.append(m)
    n=0
    for p,d,g in schoten:
        p=V(p);d=V(d).normalized();e=min(1,max(.05,oud+r.uniform(-.22,.22)))
        for j in range(4):
            f=j/3;s=g*(.55+1.15*f)*(.55+.75*e);q=p+d*g*(.25+1.05*f)*(.6+.5*e)+we*g*e*(.35+.8*f)+V((r.uniform(-.15,.15),r.uniform(-.15,.15),.10+.40*f*e+r.uniform(-.05,.12)))*g;k=(P_-q).normalized();u=V((0,0,1)).cross(k).normalized();v=k.cross(u);a=r.random()*.9-.45;u,v=u*cos(a)+v*sin(a),v*cos(a)-u*sin(a);A=[q-u*s/2-v*s/2,q+u*s/2-v*s/2,q+u*s/2+v*s/2,q-u*s/2+v*s/2];me=bpy.data.meshes.new('damp');me.from_pydata([tuple(z) for z in A],[],[(0,1,2,3)]);me.uv_layers.new(name='UVMap').data.foreach_set('uv',[0,0,1,0,1,1,0,1]);me.materials.append(M[n%4]);n+=1;o=bpy.data.objects.new('damp',me);o.color=(1,1,1,dicht*(1-.45*f)*(1-.45*e));C().link(o)
    return n
