# haalt grote foto's van het Rijksmuseum op via de open gegevens (CC0/publiek domein), rustig achter elkaar
import os as _os;WERK=_os.environ.get('NY_WERK',_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'..','..','..','werkmap',''))
import sys,json,subprocess,time,os,re
D=WERK+'ny/echt/rm/';UA='HistoryDocumentaryResearch/1.0'
def j(u):
    for k in range(3):
        r=subprocess.run(['curl','-sL','-m','25','-H','Accept: application/ld+json','-A',UA,u],capture_output=True,text=True).stdout
        time.sleep(.8)
        try:return json.loads(r)
        except Exception:time.sleep(3)
    return {}
def zoek(o,s):
    if isinstance(o,dict):
        for k,v in o.items():
            if isinstance(v,str) and s in v:yield v
            else:yield from zoek(v,s)
    elif isinstance(o,list):
        for v in o:yield from zoek(v,s)
for q in sys.argv[1:]:
    nr,naam=q.split('=');uit=D+naam+'.jpg'
    if os.path.exists(uit) and os.path.getsize(uit)>50000:continue
    s=j('https://data.rijksmuseum.nl/search/collection?objectNumber='+nr);it=s.get('orderedItems',[])
    if not it:print(naam,nr,'niet gevonden');continue
    o=j(it[0]['id']);sh=o.get('shows') or [];sh=sh if isinstance(sh,list) else [sh];iiif=None
    for x in sh:
        v=j(x['id'])
        for d in (v.get('digitally_shown_by') or []):
            g=j(d['id']);iiif=next(iter(zoek(g,'iiif.micr.io')),None)
            if iiif:break
        if iiif:break
    if not iiif:print(naam,nr,'geen beeld');continue
    b=re.match(r'(https://iiif\.micr\.io/[^/]+)',iiif).group(1);inf=j(b+'/info.json');w,h=inf.get('width',0),inf.get('height',0);m=5000;sz='max' if max(w,h)<=m else ('%d,'%m if w>=h else ',%d'%m)
    r=subprocess.run(['curl','-sL','-m','60','-A',UA,'-o',uit,'-w','%{http_code}',b+'/full/'+sz+'/0/default.jpg'],capture_output=True,text=True).stdout;lic=[x for x in zoek(o,'creativecommons.org')][:1];print(naam,nr,w,'x',h,r,os.path.getsize(uit)//1024,'KB',lic,flush=True);time.sleep(1.2)
