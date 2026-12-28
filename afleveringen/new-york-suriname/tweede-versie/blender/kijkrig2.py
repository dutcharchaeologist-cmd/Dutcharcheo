import sys;sys.path.insert(0,((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'../blender'));from bl import *
sc=leeg();O=bron('pinas');[C().link(o) for o in O];R=next(o for o in O if o.type=='ARMATURE')
o=next(o for o in O if o.name.endswith('sails_main_down'));v=o.animation_data.drivers[0].driver.variables[0];t=v.targets[0];print('VAR',v.type,t.transform_type,t.transform_space,t.bone_target)
for b in R.pose.bones:
    if b.name.startswith('ctrl') and ('name' in b.name or 'main' in b.name or 'door' in b.name):print('CT',b.name,[(c.type,c.name,{k:round(getattr(c,k),2) for k in('min_x','max_x','min_y','max_y','min_z','max_z') if hasattr(c,k)}) for c in b.constraints][:3],[round(x,2) for x in b.location],'ouder',b.parent.name if b.parent else None)
for b in R.pose.bones:
    if 'door_a1.L' in b.name or 'door_b1' in b.name:print('DEUR',b.name,[(c.type,getattr(c,'subtarget','')) for c in b.constraints],b.parent.name if b.parent else None,b.rotation_mode)
print(len(R.pose.bones),sorted({b.name.split('_')[0] for b in R.pose.bones}),[b.name for b in R.pose.bones if b.name.startswith('ctrl')][:120])
