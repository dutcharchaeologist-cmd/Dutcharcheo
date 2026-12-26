# zeekaart 4.VEL 312 (Nationaal Archief): vier tegels, donkere rand doorzichtig
from PIL import Image
import numpy as np
from scipy import ndimage as nd
T='/tmp/claude-0/s/482401277063/scratchpad/kaap/film/kaarten/tegels/';O='/tmp/claude-0/s/482401277063/scratchpad/kaap/film/tex/'
v=Image.new('RGB',(8813,6289));[v.paste(Image.open(T+n+'.jpg'),p) for n,p in (('a',(0,0)),('b',(4406,0)),('c',(0,3144)),('d',(4406,3144)))]
k=v.resize((2204,1572),Image.LANCZOS);k.save(O+'zk_klein.jpg',quality=88);g=np.asarray(k.convert('L')).astype(np.float32);sat=np.ptp(np.asarray(k).astype(np.float32),axis=2);don=(g<88)&(sat<16);lab,n=nd.label(don);rand=set(lab[0])|set(lab[-1])|set(lab[:,0])|set(lab[:,-1]);rand.discard(0);bui=np.isin(lab,list(rand));bui=nd.binary_dilation(bui,iterations=2);m=nd.gaussian_filter((~bui).astype(np.float32),.8);Image.fromarray((m*255).astype(np.uint8)).save(O+'zk_masker.png')
for i,(x,y) in enumerate(((0,0),(4406,0),(0,3144),(4406,3144))):v.crop((x,y,min(8813,x+4407),min(6289,y+3145))).resize((4096,2923),Image.LANCZOS).save(O+'zk%d.jpg'%i,quality=88)
ys,xs=np.where(~bui);print('papier in stukken van 8813x6289:',xs.min()*4,xs.max()*4,ys.min()*4,ys.max()*4)
