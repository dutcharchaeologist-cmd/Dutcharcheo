# Extra beelden voor de hele film: randen van de museumfoto eraf, verkleinen, in tex/ zetten.  python prep2.py
import json,os,sys,numpy as np
from PIL import Image
from scipy import ndimage as ndi
Image.MAX_IMAGE_PIXELS=None
B='/tmp/claude-0/s/482401277063/scratchpad/japan/beeld/';T='tex/'
def trim(im,tol=26,pad=.004):
    a=np.asarray(im.convert('RGB').resize((im.width//4,im.height//4))).astype(np.int16);bg=np.median(np.concatenate([a[:6].reshape(-1,3),a[-6:].reshape(-1,3),a[:,:6].reshape(-1,3),a[:,-6:].reshape(-1,3)]),0)
    m=(np.abs(a-bg).max(-1)>tol);m=ndi.binary_opening(m,iterations=2);lab,n=ndi.label(m)
    if not n:return im
    sz=ndi.sum(m,lab,range(1,n+1));s=ndi.find_objects(lab)[int(np.argmax(sz))];p=int(pad*im.width)
    return im.crop((max(0,s[1].start*4+p),max(0,s[0].start*4+p),min(im.width,s[1].stop*4-p),min(im.height,s[0].stop*4-p)))
L={}
def zet(src,naam,box=None,mx=2600,auto=True,q=91):
    im=Image.open(src if '/' in src else B+src+'.jpg').convert('RGB')
    if box:W,H=im.size;im=im.crop((int(box[0]*W),int(box[1]*H),int(box[2]*W),int(box[3]*H)))
    elif auto:im=trim(im)
    if im.width>mx:im=im.resize((mx,round(mx*im.height/im.width)),Image.LANCZOS)
    im.save(T+naam+'.jpg',quality=q);L[naam]=round(im.height/im.width,4);print(naam,im.size,L[naam])
if __name__=='__main__':
    for src,naam in [('RP-P-1926-631','martelaren'),('RP-P-1911-315','kruisbeeld'),('RP-T-1937-23','boeren'),('RP-P-1925-15','martelaren2'),('RP-P-1888-A-13902','spinola'),('RP-P-BI-2563','jezuieten'),('RP-P-OB-75.407','kleding'),
        ('RP-P-1939-920','hirado2'),('NG-1974-23','hollander'),('NG-1980-24','factorij'),('AK-MAK-1734-1','tekening'),('NG-1007-A','stoet1'),('NG-1007-C','stoet2'),('NG-1007-H','stoet3'),
        ('RP-P-1956-461','schepen'),('RP-P-OB-48.685','kulmus'),('NG-2008-64','familie'),('NG-2020-4','olifant'),('RP-P-1971-166','kamelen'),('RP-P-2017-6160','stoomboot'),('RP-F-00-7817','stoomschip'),
        ('RP-F-2013-22-18','foto1'),('RP-F-2016-76-37','foto2'),('RP-F-2016-76-34','foto3'),('BK-16465','lak'),('NG-696','scherm'),('RP-P-OB-47.390','vogelvlucht'),('NG-663-2','koning'),('RP-P-2012-103-27','stel'),('NG-313','doos'),('RP-P-1956-50','opperhoofd'),('NG-NM-9346','lakeiland'),('RP-F-2016-76-97','foto4'),('NG-1978-111','siebold')]:
        zet(src,naam)
    json.dump(L,open('tex/maten2.json','w'))
