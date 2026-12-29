import sys;sys.path.insert(0,((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'../blender'));from bl import *
sc=leeg();O=bron('pinas');[C().link(o) for o in O];bpy.context.view_layer.update();n=sorted((o.name,o.type,len(o.data.polygons) if o.type=='MESH' else 0,o.hide_render,[m.type for m in o.modifiers]) for o in O)
for x in n:print(x)
for o in O:
    if o.type!='MESH':o.hide_render=True;continue
    k=o.name.lower();o.hide_render=('_top' in k and ('sails' in k or 'spritsail' in k)) or k.startswith('wdg')
water(golf=.8,tijd=1.,her=(3,3),res=13,plek=(-240,-240,2.6));hemel('kloppenheim_06_puresky_4k.hdr',150,.9);zon((.75,.45,-.42),4.5);camera((-46,-34,9),(0,0,10.5),42);instel(D+'uit/schip1.png',960,540,24);reken()
