# vloot1664.py UIT breedte samples [k 0..1] : vier Engelse oorlogsschepen voor Manhattan, 1664 (nagebouwd; plaats van de schepen bij benadering)
import sys;sys.path.insert(0,((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'../blender'));from bl import *
U_=sys.argv[1];W=int(sys.argv[2]);SP=int(sys.argv[3]);K=float(sys.argv[4]) if len(sys.argv)>4 else 0.;T=K*6.
sc=leeg();hemel('kloppenheim_06_puresky_4k.hdr',float(sys.argv[5]) if len(sys.argv)>5 else 215,1.05);zon((.62,.62,-.40),4.2,(1,.76,.50),1.)
col,U,DO=pinas_vast('p',1.,1.);col2,U2,_=pinas_vast('q',{'*':1.,'spritsail':0,'forecourse':.0,'maincourse':0.,'mizzen_course':0.},1.);zeildoek()
WL=-2.55 # waterlijn van het model
S_=[(( 31,150),214,col,U,1.),((-46,192),210,col2,U2,.98),(( 82,262),216,col2,U2,1.02),((-104,318),208,col,U,.97)];SP_=[]
for i,((x,y),k,c,u,s) in enumerate(S_):
    r=radians(k);x+=cos(r)*2.1*T;y+=sin(r)*2.1*T;d=.35*sin(1.1*T+i*1.7);M=zet(c,(x,y,WL*s+d*.35),k,1.6*sin(.9*T+i*2.1)+2.2,.8*sin(1.2*T+i),s);vlaggen(M,u,'EN',(.55,-.35),T,i*1.9);SP_.append(((x,y,0),k,1.))
oever((-900,1900,0),2600,500,46,1);oever((1500,2300,0),2800,600,58,7);oever((200,3400,0),5200,700,60,3)
co=camera((-6+4*K,-6+7*K,6.2),(-2-2*K,150,15.5),42);Z=golven.Zee(.95,9.5,radians(35),1.1,2);w=zee(co,Z,3.+T,W,W*9//16,zeemat((.006,.034,.056),.05,.6));boegwater(w,SP_);instel(U_,W,W*9//16,SP,.25);heiig(2600,(.50,.57,.66));reken()
