# register.py : register van alle echte beelden in de film: titel, maker, jaar, instelling, link, licentie, credit en wanneer ze in beeld zijn
import json,csv,re,glob,os
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');E=((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'../echt/');R_=((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'../')
A=json.load(open(E+'alles.json'));L=[]
def z_(x):
    if isinstance(x,dict):
        if 'lokaal_pad' in x and 'titel' in x:L.append(x)
        else:[z_(v) for v in x.values()]
    elif isinstance(x,list):[z_(v) for v in x]
z_(A['gevonden']);[L.append(q) for q in json.load(open(E+'film/lijst.json')) if isinstance(q,dict) and q.get('lokaal_pad')];OD={os.path.basename(q['lokaal_pad']):q for q in A['controle']['oordelen']};PAD={q['lokaal_pad'].split('/echt/')[-1]:q for q in L if q.get('lokaal_pad')}
KP={}
for b in json.load(open(E+'klaar_plat.json')):n=b['naam'];KP[n]=b;KP.setdefault(re.sub(r'^[prvf]_','',n),b)
BC={r['nr']:r for r in csv.DictReader(open(R_+'beelden.csv'))}
BR={}
for p in ['voorwerp.json','papier.json','relief.json']+sorted(glob.glob(E+'conf/*.json')):
    try:J=json.load(open(p if p.startswith('/') else E+p))
    except Exception:continue
    for k,v in J.items():
        if isinstance(v,dict) and 'bron' in v:BR[re.sub(r'^[prvf]_','',k)]=v['bron']
NR={'novibelgii':'12','hoed':'29','vingboons':'5','waterlant':'38','breda':'35','castello':'7','tuin':'73','charles2':'11','charter':'10','beverprent':'28','kappa':'40','evertsen':'3','vrede1674':'20','herengracht':'48','raffinaderij':'54','vredeshandel':'39','willem3':'21','kanonschot':'13'}
FP={'bever':'film/17-beaver-colour-usgs.mp4','grachten':'film/15-amsterdam-canals-1920s.mp4','riet':'film/09-sugar-cane-cutting-marienburg-1948.mp4','rietveld':'film/09-sugar-cane-cutting-marienburg-1948.mp4'}
import bronregels as B
# wanneer in beeld: uit de camerasleutels
T={}
for m,a,b in json.load(open(D+'stukken.json')):
    p=D+'sleutels_%s.json'%m
    if not os.path.exists(p):continue
    J=json.load(open(p));ids={q['id']:re.sub(r'^[prvf]_','',q['n']) for q in J['s']}
    for k in J['k']:
        if k['doel'] in ids and a/24<=k['t']<b/24:T.setdefault(ids[k['doel']],[]).append(k['t'])
    for q in J['s']:T.setdefault(re.sub(r'^[prvf]_','',q['n']),[])
EXTRA={'stuyvesant':[169.6,172.0],'straatje':[177.3,178.9],'kruithoorn':[173.3,534.4],'musket':[174.5,532.0],'scheur':[180.8,182.6],'petitie':[201.8,211.0],'binkes':[470.4,471.8],'vlootevertsen':[473.4,478.5],'kanon':[487.0,490.8],'munt':[301.0,527.5,562.5,676.5],'dam':[749.6,751.0],'herengracht':[757.5,768.0],'louis':[441.3,443.2],'solebay':[439.6,441.0],'kaart (Doncker)':[],'castello':[5.5,62,163,480,597,753],'tuin':[5.5,62,163,480,597,753],'vingboons':[21.6,24.4],'breda':[27.0,31.0],'waterlant':[13.6,18.4]}
for k,v in EXTRA.items():T.setdefault(k,[]).extend(v)
tc=lambda t:'%d:%02d'%(t//60,t%60);rij=[];mist=[]
for n in sorted(T):
    if n.startswith(('k_','n_','foto16','leeg')):continue
    q=None;s=BR.get(n) or FP.get(n);w=PAD.get(s) if s else None;k=KP.get(n);b=BC.get(NR.get(n,''))
    if n=='kaart (Doncker)':w=None;b=next((r for r in BC.values() if 'Doncker' in r['maker']),None)
    ti=(w or {}).get('titel') or (b or {}).get('titel') or (k and k['bron_regels'][0]) or '';mk=(w or {}).get('maker') or (b or {}).get('maker') or (k and ' / '.join(k['bron_regels'][1:2])) or '';ja=(w or {}).get('jaar') or (b or {}).get('jaar') or '';ins=(w or {}).get('instelling') or (b or {}).get('instelling') or (k and k['bron_regels'][-1]) or '';ln=(w or {}).get('pagina_url') or (b or {}).get('link') or '';li=(w or {}).get('licentie') or (b or {}).get('rechten') or (k or {}).get('licentie') or '';cr=(w or {}).get('naamsvermelding') or '';od=OD.get(os.path.basename((w or {}).get('lokaal_pad') or ''),{}).get('rechten_ok','')
    if not ti or not li:mist.append((n,bool(w),bool(b),bool(k)))
    t=sorted(set(round(x) for x in T[n]));rij.append([n,ti,mk,ja,ins,ln,str(li)[:220],str(cr)[:200],od,', '.join(tc(x) for x in t[:6]) or 'in de omgeving'])
with open(D+'rechtenregister.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['asset','title','maker','date','institution','link','licence as stated','credit','independent rights check','on screen around']);w.writerows(rij)
print(len(rij),'beelden in het register; zonder volledige gegevens:',mist)
