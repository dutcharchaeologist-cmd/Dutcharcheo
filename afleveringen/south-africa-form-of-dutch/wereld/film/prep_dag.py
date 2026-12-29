# bladzijden uit het dagboek (Nationaal Archief) met de woorden die nat worden
from PIL import Image
import numpy as np,json
from scipy import ndimage as nd
W='/tmp/claude-0/s/482401277063/scratchpad/kaap/verbeter/werk/water/groot/'
def blad(uit,f,vak,woord,S=5,br=2400,schoon=None):
    im=Image.open(W+f).convert('RGB');p=im.crop(vak);p2=p.resize((br,int(br*p.height/p.width)),Image.LANCZOS);p2.save('tex/%s.jpg'%uit,quality=90)
    c=im.crop(woord).convert('L');g=np.asarray(c.resize((c.width*S,c.height*S),Image.BICUBIC)).astype(np.float32)/255
    bg=nd.gaussian_filter(nd.maximum_filter(g[::8,::8],13),6);bg=np.asarray(Image.fromarray(bg).resize((g.shape[1],g.shape[0]),Image.BILINEAR));d=np.clip((bg-g)/bg,0,1);d=nd.gaussian_filter(d,1.6);a=np.clip((d-.26)/.16,0,1);a=a*a*(3-2*a)
    lab,n=nd.label(a>.5);sz=nd.sum(np.ones_like(a),lab,range(1,n+1));klein=np.isin(lab,[i+1 for i in range(n) if sz[i]<S*S*7]);a[klein]=0
    if schoon:a=schoon(a,S)
    di=nd.distance_transform_edt(a>.5)/S;bol=nd.gaussian_filter((1-np.exp(-di/2.0)).astype(np.float32),S*.55);H,B=a.shape;m=6
    z=np.stack([a,np.clip(bol,0,1),nd.gaussian_filter(a,S*2.)],2);Image.fromarray((z*255).astype(np.uint8)).save('tex/%sw.png'%uit)
    x0,y0,x1,y1=vak;r=[(woord[0]-x0)/(x1-x0),(woord[1]-y0)/(y1-y0),(woord[2]-x0)/(x1-x0),(woord[3]-y0)/(y1-y0)];print(uit,p2.size,(B,H),r);return dict(rect=r,ar=(y1-y0)/(x1-x0))
def rand(a,S):   # stukjes van de regels erboven en eronder weg
    H,B=a.shape;lab,n=nd.label(a>.35);raak=set(lab[0])|set(lab[1])|set(lab[-1])|set(lab[-2]);raak.discard(0);yy=nd.center_of_mass(a>.35,lab,range(1,n+1));weg=[i for i in raak if not(.30*H<yy[i-1][0]<.72*H)];a=a.copy();a[np.isin(lab,weg)]=0;return a
J=dict(dag1=blad('dag1','1652-04-06_versse-revier_NA-VOC-3988-0089.jpg',(186,214,2556,3930),(1632,2262,2476,2384),schoon=rand),dag2=blad('dag2','1652-10-29_water-water_NA-VOC-3988-0211.jpg',(130,236,2590,3900),(770,1276,1466,1396),schoon=rand))
json.dump(J,open('dag.json','w'))
s=Image.new('RGB',(1700,900),(255,255,255));a=Image.open('tex/dag1w.png');b=Image.open('tex/dag2w.png');s.paste(a.resize((1700,int(1700*a.height/a.width))),(0,0));s.paste(b.resize((1700,int(1700*b.height/b.width))),(0,440));s.save('kijkw.jpg')
