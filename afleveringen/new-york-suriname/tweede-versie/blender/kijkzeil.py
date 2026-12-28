import sys;sys.path.insert(0,((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'../blender'));from bl import *
sc=leeg();hemel('kloppenheim_06_puresky_4k.hdr',150,1.);zon((.75,.45,-.42),3.5);col,U,DO=pinas_vast('p',1.,1.);print(U);print({k:tuple(round(x,2) for x in v) for k,v in DO.items()});print(sum(len(o.data.polygons) for o in col.objects),len(col.objects))
M=zet(col,(0,0,0),0);vlaggen(M,U,'EN',(1,.5));instel('',640,400,10,.3,dr=4)
for n,(p,q,l) in {'a':((30,-52,9),(1,0,14),40),'b':((-46,-30,10),(0,0,14),40),'c':((60,-10,8),(0,0,14),42),'d':((12,-19,6),(8,0,5),40)}.items():camera(p,q,l);sc.render.filepath=D+'uit/z_%s.png'%n;reken()
