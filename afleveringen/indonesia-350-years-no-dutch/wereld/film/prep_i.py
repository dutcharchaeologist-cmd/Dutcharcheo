# Alle echte stukken klaarzetten als textuur voor de wereld: python scripts/prep_i.py  (vanuit de map indonesie)
import json,numpy as np
from PIL import Image,ImageFilter,ImageDraw
from scipy import ndimage as nd
Image.MAX_IMAGE_PIXELS=None
T='werk/wereld/film/tex/';A={}
def tint(im,pap=(232,220,192),ink=(38,24,12)):
    g=np.asarray(im.convert('L')).astype(np.float32)/255;g=np.clip((g-.12)/(.88-.12),0,1)[...,None];return Image.fromarray((np.array(ink)+(np.array(pap)-np.array(ink))*g).astype(np.uint8))
def auto(im,d=38,marge=.012):
    """de foto of het biljet uit de albumbladzijde of van de grijze ondergrond snijden"""
    k=im.resize((im.width//8,im.height//8)).convert('RGB');a=np.asarray(k).astype(np.float32);b=np.median(np.concatenate([a[:6].reshape(-1,3),a[-6:].reshape(-1,3),a[:,:6].reshape(-1,3),a[:,-6:].reshape(-1,3)]),0)
    m=nd.binary_opening(np.abs(nd.gaussian_filter(a,(2,2,0))-b).sum(2)>d,iterations=2);lab,n=nd.label(m);sz=nd.sum(m,lab,range(1,n+1));m=lab==1+np.argmax(sz);ys,xs=np.nonzero(m)
    x0,x1,y0,y1=xs.min()*8,xs.max()*8+8,ys.min()*8,ys.max()*8+8;e=int(marge*im.width);return im.crop((max(0,x0-e),max(0,y0-e),min(im.width,x1+e),min(im.height,y1+e)))
def zet(naam,src,box=None,knip=False,inkt=None,mx=2600,d=38):
    im=Image.open(src).convert('RGB');W,H=im.size
    if box:im=im.crop((int(box[0]*W),int(box[1]*H),int(box[2]*W),int(box[3]*H)))
    if knip:im=auto(im,d)
    if inkt:im=tint(im,pap=inkt)
    if im.width>mx:im=im.resize((mx,round(mx*im.height/im.width)),Image.LANCZOS)
    im.save(T+naam+'.jpg',quality=92);A[naam]=round(im.height/im.width,4)
b='beeld/';z='zoek3/'
for n,s,kw in [
 ('kasteel',b+'SK-A-19.jpg',{}),('plat1681',b+'RP-P-1906-2029.jpg',{}),('markt',b+'RP-T-1964-354R.jpg',{}),('kraam',b+'SK-A-4070.jpg',{}),('thee',b+'NG-1985-7-2-15.jpg',dict(box=(.02,.02,.98,.97))),
 ('port',b+'RP-P-OB-80.258.jpg',{}),('maets',b+'SK-A-3765.jpg',{}),('stadhuis',b+'NG-1985-7-3-138.jpg',{}),('gezicht',b+'SK-A-2513.jpg',{}),
 ('kaart1843',b+'RP-P-1911-311.jpg',{}),('regent',b+'RP-T-1999-154.jpg',{}),('hof',b+'NG-2010-37.jpg',{}),('kolff',b+'NG-1988-30-D-9-1.jpg',{}),('centrum',b+'NG-1994-35.jpg',dict(box=(0,0,1,.6))),
 ('rijswijk',b+'NG-2011-31-7.jpg',dict(box=(.06,.18,.94,.82))),('vorsten',b+'NG-2011-31-46.jpg',{}),('bestuur',b+'NG-2011-31-48.jpg',{}),('gebouw',b+'RP-F-F18581.jpg',dict(knip=True,d=60)),('hogehoed',b+'RP-T-1975-29.jpg',{}),('buitenzorg',b+'SK-A-4024.jpg',{}),
 ('kartini',z+'kartini_portret.jpg',{}),('brief',z+'kartini_brief.jpg',{}),('zussen',z+'kartini_kardinah_roekmini_1902_kitlv15467.jpg',{}),('school',b+'RP-F-F01095-CA.jpg',{}),('koran',b+'BI-F-1895-9.jpg',{}),
 ('klas',b+'NG-1989-2-6-1.jpg',dict(knip=True,d=60)),('leerl',b+'NG-1989-2-15-1.jpg',dict(knip=True,d=60)),('stovia',b+'NG-1994-7-5.jpg',dict(knip=True,d=70)),
 ('tel_titel',z+'volkstelling1930_titel_deel8.jpg',dict(mx=1800)),('tel_tabel',z+'volkstelling1930_tabel_p111.jpg',dict(mx=2400)),
 ('hatta',b+'NG-2004-9.jpg',{}),('jeugd28',z+'jeugdcongres1928_bataviaaschnieuwsblad_19281029_artikel.jpg',dict(inkt=(228,216,188),box=(.0,.0,.93,1))),('resol28',z+'jeugdcongres1928_resoluties_nrc_19281220_artikel.jpg',dict(inkt=(228,216,188))),('soek49',b+'NG-2004-40-96.jpg',{}),
 ('gulden',b+'NG-1989-15-2.jpg',dict(knip=True,d=45)),('roepiah',b+'NG-1999-18-B-3.jpg',dict(knip=True,d=45)),('teken49',b+'RP-F-F01333.jpg',{}),
 ('bw',z+'bw1846_titel.jpg',dict(mx=1400)),('suriname',b+'NG-478.jpg',dict(mx=4000)),
 ('banten',b+'RP-P-OB-80.241.jpg',{}),('bantenplat',b+'RP-P-OB-80.245.jpg',{}),('atjeh',b+'RP-P-1921-2168.jpg',{}),('heutsz',b+'RP-F-00-6690.jpg',dict(knip=True,d=50)),('deli',"krant/MMKB15_000126004.jpg",dict(box=(0,0,1,.56),inkt=(226,214,186))),
 ('plak_titel',"boek/plakaatboek_n8_titel.jpg",dict(inkt=(236,224,196),mx=1800)),('plak_blz',"boek/plakaatboek_n474.jpg",dict(inkt=(236,224,196),mx=2200))]:
    try:zet(n,s,**kw)
    except Exception as e:print('FOUT',n,e)
json.dump(A,open(T+'maten.json','w'));print(len(A))
ns=sorted(A);C=9;w=260;h=210;s=Image.new('RGB',(C*w,((len(ns)+C-1)//C)*h),(30,30,30));d=ImageDraw.Draw(s)
for i,n in enumerate(ns):
    im=Image.open(T+n+'.jpg');im.thumbnail((w-8,h-28));s.paste(im,((i%C)*w+4,(i//C)*h+4));d.text(((i%C)*w+4,(i//C)*h+h-20),'%s %.3f'%(n,A[n]),fill=(255,255,120))
s.save('scripts/tex_vel.jpg',quality=80)
