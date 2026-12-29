# meet.py : waar gaat de rekentijd heen? zelfde stadsbeeld klein, met onderdelen uit
import sys;sys.argv=['x'];sys.path.insert(0,((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'../blender'));from nieuwams import *
sc=leeg();G,B=alles('WIC');hemel('kloppenheim_06_puresky_4k.hdr',100,1.);zon((.74,.36,-.40),5.2,(1,.76,.52),1.);co=camera((-215,-150,78),(-5,20,6),38);instel(D+'uit/meet.png',480,270,8,.15);sc.render.use_persistent_data=True
def t(n):
    a=time.time();bpy.ops.render.render(write_still=False);print('TIJD',n,'%.1f s'%(time.time()-a),flush=True)
t('warm');t('alles');t('nog eens');sys.exit()
c.diffuse_bounces=1;t('1 stuit');c.diffuse_bounces=2;c.use_fast_gi=True;c.ao_bounces_render=1;t('snelle GI');c.use_fast_gi=False
for m in bpy.data.materials:
    if m.name.startswith('blad'):
        for n in m.node_tree.nodes:
            if n.type=='MIX_SHADER':n.inputs[0].default_value=0
t('blad zonder doorschijnen')
for m in bpy.data.materials:
    if m.name.startswith('grond'):
        for n in list(m.node_tree.nodes):
            if n.type=='BUMP':m.node_tree.nodes.remove(n)
t('grond zonder reliëf')
