# proefschip.py UIT : schip van dichtbij, met gezette zeilen en voor anker, om de tuigage te controleren
import sys;sys.path.insert(0,((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'../blender'))
from bl import *
U_=sys.argv[1];sc=leeg();c1,u1,_=pinas_vast('vol',1.,1.);c2,u2,_=pinas_vast('anker',0.,1.,anker=1);zeildoek();print('boeg',u1['boeg'],'stok',u1['stok'])
M=zet(c1,(-24,0,-2.5),200,1.,0,1.);vlaggen(M,u1,'EN',(-.94,-.34),.4,0.);M=zet(c2,(26,4,-2.5),160,0,0,1.);vlaggen(M,u2,'NL',(.6,.8),.4,1.,vlagschip=1)
co=camera((0,-86,15),(0,0,9),34);bpy.context.view_layer.update();lucht('table_mountain_2_puresky_4k.hdr',60,(0,1),1.15);zon((.74,.36,-.40),5.2,(1,.76,.52),1.);Z=golven.Zee(.4,7.,radians(40),1.05,2);w=zee(co,Z,3.,1280,720,zeemat());instel(U_,1280,720,16,.35,dr=4);heiig(5200,(.40,.47,.56));reken()
from kleuring import kleur
import cv2;cv2.imwrite(U_.replace('.png','_k.jpg'),kleur(cv2.imread(U_,-1)[...,:3],korrel=0),[1,95])
