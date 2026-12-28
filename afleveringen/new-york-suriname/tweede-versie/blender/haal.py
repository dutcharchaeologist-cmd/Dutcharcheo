# haal.py NAAM RES [soort] : haalt een vrij (CC0) Poly Haven-model of -materiaal op, met controle van de md5
import json,sys,os,urllib.request,hashlib
D=((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'../blender/ph/');n,res=sys.argv[1],sys.argv[2];soort=sys.argv[3] if len(sys.argv)>3 else 'blend'
q=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'HistoryDocumentaryResearch/1.0'}),timeout=120).read()
p=D+'f_%s.json'%n
if not os.path.exists(p):open(p,'wb').write(q('https://api.polyhaven.com/files/'+n))
J=json.load(open(p));tot=0
def haal(u,md,uit):
    global tot
    if os.path.exists(uit) and hashlib.md5(open(uit,'rb').read()).hexdigest()==md:return
    b=q(u);assert hashlib.md5(b).hexdigest()==md,u;os.makedirs(os.path.dirname(uit),exist_ok=True);open(uit,'wb').write(b);tot+=len(b)
if soort=='blend':
    e=J['blend'][res]['blend'];haal(e['url'],e['md5'],D+n+'/'+os.path.basename(e['url']))
    for k,v in e.get('include',{}).items():haal(v['url'],v['md5'],D+n+'/'+k)
elif soort=='hdri':e=J['hdri'][res]['exr' if len(sys.argv)<5 else sys.argv[4]];haal(e['url'],e['md5'],D+'hdri/'+os.path.basename(e['url']))
else:
    for m in soort.split(','):
        k=next(x for x in J if x.lower()==m.lower());e=J[k][res]['jpg'];haal(e['url'],e['md5'],D+'tex/'+os.path.basename(e['url']))
print(n,res,'%.1f MB'%(tot/1e6))
