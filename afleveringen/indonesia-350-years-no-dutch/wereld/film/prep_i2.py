"""Aanvulling op prep_i.py: vier stukken opnieuw gesneden of contrastrijker gemaakt."""
from PIL import Image,ImageEnhance
import numpy as np,json
Image.MAX_IMAGE_PIXELS=None
T='werk/wereld/film/tex/';A=json.load(open(T+'maten.json'))
def zet(naam,src,box,gamma=1,mx=2600):
    im=Image.open(src).convert('RGB');W,H=im.size;im=im.crop((int(box[0]*W),int(box[1]*H),int(box[2]*W),int(box[3]*H)))
    if gamma!=1:
        a=np.asarray(im).astype(np.float32)/255;a=np.clip((a-.04)/.92,0,1)**gamma;im=Image.fromarray((a*255).astype(np.uint8))
    if im.width>mx:im=im.resize((mx,round(mx*im.height/im.width)),Image.LANCZOS)
    im.save(T+naam+'.jpg',quality=92);A[naam]=round(im.height/im.width,4);print(naam,im.size,A[naam])
zet('stovia','beeld/NG-1994-7-5.jpg',(.185,.205,.755,.762))
zet('regent','beeld/RP-T-1999-154.jpg',(.10,.08,.90,.80),gamma=2.3)
zet('brief','zoek3/kartini_brief.jpg',(0,0,.985,.988),gamma=1.9)
zet('param','beeld/NG-2022-1-2-2244.jpg',(.083,.068,.932,.925))
json.dump(A,open(T+'maten.json','w'))
