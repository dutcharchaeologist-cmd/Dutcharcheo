import sys;sys.path.insert(0,((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'../blender'));from bl import *
sc=leeg();O=bron('pinas');[C().link(o) for o in O]
for o in O:
    ad=o.animation_data
    if ad and o.type!='ARMATURE':
        for d in ad.drivers:print('DR',o.name,d.data_path,d.driver.expression,[(v.name,v.targets[0].data_path,v.targets[0].bone_target) for v in d.driver.variables])
R=next(o for o in O if o.type=='ARMATURE')
for b in R.pose.bones:
    ks=[k for k in b.keys() if not k.startswith('_')]
    if ks:print('BOT',b.name,[(k,b[k] if not hasattr(b[k],'to_list') else list(b[k])) for k in ks],tuple(round(x,2) for x in b.location))
print('RIG',[(k,R[k]) for k in R.keys() if not hasattr(R[k],'to_dict')][:20])
n=0
for d in (R.animation_data.drivers if R.animation_data else []):
    n+=1
    if n<60:print('RD',d.data_path[:90],d.driver.expression[:60],[(v.name,v.type,v.targets[0].data_path[:70],v.targets[0].bone_target) for v in d.driver.variables][:3])
print(n,'drivers')
