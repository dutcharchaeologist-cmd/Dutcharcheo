import sys,time;sys.path.insert(0,((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'../blender'))
from bl import *
import kruit
U_=sys.argv[1];t_=float(sys.argv[2]);sc=leeg();c2,u2,DO=pinas_vast('anker',0.,1.,anker=1);zeildoek();M=zet(c2,(0,4,-2.5),200,0,0,1.);vlaggen(M,u2,'NL',(.6,.8),.4,1.,vlagschip=1);r=random.Random(2);tt=[t_-r.uniform(0,1.1) for _ in range(40)]
print('poorten',kruit.breedzij(M,DO,(0,-1),lambda i:tt[i],(.9,-.3),3),flush=True)
co=camera((-30,-88,15),(6,-6,8),36);bpy.context.view_layer.update();lucht('table_mountain_2_puresky_4k.hdr',60,(0,1),1.15);zon((.74,.36,-.40),5.2,(1,.76,.52),1.);Z=golven.Zee(.4,7.,radians(40),1.05,2);w=zee(co,Z,3.,640,360,zeemat());instel(U_,640,360,8,.35,dr=4);kruit.snel(float(sys.argv[3]),int(sys.argv[4]));heiig(5200,(.40,.47,.56));reken()
from kleuring import kleur
import cv2;cv2.imwrite(U_.replace('.png','_k.jpg'),kleur(cv2.imread(U_,-1)[...,:3],korrel=0),[1,95])
