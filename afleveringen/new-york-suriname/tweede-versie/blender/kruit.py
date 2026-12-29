# kruit.py : kruitdamp als echte rook (volume): uit elke geschutspoort een korte straal die tot een dikke witte wolk uitgroeit en met de wind wegdrijft, en het mondingsvuur
from bl import *
_km=None;_vm=None;LICHT=.034
def _rookmat(dicht=.55):
    global _km
    if _km:return _km
    m=bpy.data.materials.new('kruitdamp_vol');m.use_nodes=True;N,L=m.node_tree.nodes,m.node_tree.links;N.clear();o=N.new('ShaderNodeOutputMaterial');v=N.new('ShaderNodeVolumePrincipled');em=N.new('ShaderNodeEmission');em.inputs[0].default_value=(.80,.84,.90,1);av=N.new('ShaderNodeAddShader');L.new(v.outputs[0],av.inputs[0]);L.new(em.outputs[0],av.inputs[1]);L.new(av.outputs[0],o.inputs['Volume']);v.inputs['Color'].default_value=(.95,.94,.92,1);v.inputs['Anisotropy'].default_value=.20
    tc=N.new('ShaderNodeTexCoord');oi=N.new('ShaderNodeObjectInfo');le=N.new('ShaderNodeVectorMath');le.operation='LENGTH';L.new(tc.outputs['Object'],le.inputs[0]);sc_=N.new('ShaderNodeMath');sc_.operation='MULTIPLY';L.new(oi.outputs['Random'],sc_.inputs[0]);sc_.inputs[1].default_value=61.;ad=N.new('ShaderNodeVectorMath');ad.operation='ADD';L.new(tc.outputs['Object'],ad.inputs[0]);L.new(sc_.outputs[0],ad.inputs[1])
    n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=1.55;n.inputs['Detail'].default_value=5.;n.inputs['Roughness'].default_value=.60;n.inputs['Distortion'].default_value=.35;L.new(ad.outputs[0],n.inputs['Vector'])
    def M(op,a,b):
        q=N.new('ShaderNodeMath');q.operation=op
        for i,x in enumerate((a,b)):
            if isinstance(x,(int,float)):q.inputs[i].default_value=x
            else:L.new(x,q.inputs[i])
        return q.outputs[0]
    d=M('ADD',M('SUBTRACT',1.,M('MULTIPLY',le.outputs['Value'],1.18)),M('MULTIPLY',M('SUBTRACT',n.outputs[0],.5),2.1));mr=N.new('ShaderNodeMapRange');mr.interpolation_type='SMOOTHSTEP';L.new(d,mr.inputs[0]);mr.inputs[1].default_value=.10;mr.inputs[2].default_value=.62;at=N.new('ShaderNodeAttribute');at.attribute_type='OBJECT';at.attribute_name='dikte';dd=M('MULTIPLY',M('MULTIPLY',mr.outputs[0],at.outputs['Fac']),dicht);L.new(dd,v.inputs['Density']);L.new(M('MULTIPLY',dd,LICHT),em.inputs[1]);_km=m;return m      # het beetje eigen licht staat voor het licht dat binnenin de wolk rondkaatst
def _vuurmat():
    global _vm
    if _vm:return _vm
    m=bpy.data.materials.new('mondingsvuur');m.use_nodes=True;N,L=m.node_tree.nodes,m.node_tree.links;N.clear();o=N.new('ShaderNodeOutputMaterial');e=N.new('ShaderNodeEmission');e.inputs[0].default_value=(1.,.47,.12,1);e.inputs[1].default_value=26.;tr=N.new('ShaderNodeBsdfTransparent');ms=N.new('ShaderNodeMixShader');lw=N.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.35;L.new(lw.outputs['Facing'],ms.inputs[0]);L.new(e.outputs[0],ms.inputs[1]);L.new(tr.outputs[0],ms.inputs[2]);L.new(ms.outputs[0],o.inputs['Surface']);_vm=m;return m
_bol=None
def _wolk(p,r_,dikte,rot=None):
    global _bol
    if _bol is None:bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=1.45);q=bpy.context.active_object;_bol=q.data;_bol.name='kruitbol';_bol.materials.clear();_bol.materials.append(_rookmat());bpy.data.objects.remove(q)
    o=bpy.data.objects.new('kruit',_bol);o.matrix_world=Matrix.Translation(p)@(rot or Matrix.Identity(4))@Matrix.Diagonal((*r_,1));o['dikte']=float(dikte);C().link(o);return o
def schot(p,d,t,wind=(1,0),zaad=1,kracht=1.):
    """een schot: p = monding, d = richting, t = seconden na het afvuren (negatief: nog niet)"""
    if t<0:return
    r=random.Random(zaad);d=V(d).normalized();w=V((wind[0],wind[1],0)).normalized();L_=kracht*(4.5+10.5*(1-exp(-t/.45)));q=d.to_track_quat('X','Z').to_matrix().to_4x4()
    if t<.13:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10);o=bpy.context.active_object;o.data.materials.append(_vuurmat());o.matrix_world=Matrix.Translation(p+d*(1.5*kracht))@q@Matrix.Diagonal((2.2*kracht,.62*kracht,.62*kracht,1))
    gr=1.+1.35*sqrt(max(t,.02));drift=w*(2.6*t)+V((0,0,.55*t));n=3
    for i in range(n):
        u=(i+.6)/n;c=p+d*(L_*u*r.uniform(.85,1.1))+drift*(.35+.65*u)+V((r.uniform(-.6,.6),r.uniform(-.6,.6),r.uniform(-.2,.7)))*gr*.5;s=(1.15+1.35*u)*gr*kracht*r.uniform(.85,1.2);_wolk(c,(s*(1.55 if t<.5 else 1.25),s,s*.86),(1.5 if t<.5 else 1.15)/(1+.16*t),q)
def breedzij(M,DO,kant,tijden,wind,zaad=1,kracht=1.):
    """alle open poorten aan een kant; kant = wereldrichting waarheen geschoten wordt; tijden = functie poortnummer -> seconden na het schot"""
    k=V((*kant,0)).normalized();P_=[]
    for n_,p in DO.items():
        s=1. if p.x>0 else -1.;d=(M.to_3x3()@V((s,0,0))).normalized()
        if d.dot(k)>.3:P_.append((M@V((p.x+s*1.0,p.y,p.z-.35)),d))
    P_.sort(key=lambda q:q[0].y+q[0].x*.3)
    for i,(p,d) in enumerate(P_):schot(p,d,tijden(i),wind,zaad*50+i,kracht)
    return len(P_)

def snel(stap=2.5,kaats=1):
    """rekeninstellingen voor de rook: grovere stappen, een keer kaatsen"""
    cy=bpy.context.scene.cycles
    for k,v in(('volume_biased',True),('volume_step_rate',stap),('volume_max_steps',160),('volume_bounces',kaats)):
        try:setattr(cy,k,v)
        except Exception as e:print('instelling',k,e)
    print([(k,getattr(cy,k)) for k in dir(cy) if 'volume' in k],flush=True)
