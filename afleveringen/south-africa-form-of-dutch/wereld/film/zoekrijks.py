# zoekt stereofoto's in het Rijksmuseum en toont titel, datum, nummer
import urllib.request,urllib.parse,json,sys,concurrent.futures as C
UA={'User-Agent':'HistoryDocumentaryResearch/1.0','Accept':'application/ld+json'}
def g(u):return json.loads(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read())
ids=[]
for q in sys.argv[1:]:
    try:d=g('https://data.rijksmuseum.nl/search/collection?'+q);print('##',q,d.get('partOf',{}).get('totalItems'));ids+=[x['id'] for x in d.get('orderedItems',[]) if x['id'] not in ids]
    except Exception as e:print('##',q,e)
def een(i):
    try:
        d=g(i.replace('id.rijks','data.rijks'));T=[x.get('content') for x in d.get('identified_by',[]) if x.get('type')=='Name'];N=[x.get('content') for x in d.get('identified_by',[]) if x.get('type')=='Identifier'];pr=d.get('produced_by',{}).get('timespan',{});return i.split('/')[-1],N[:1],T[:2],(pr.get('identified_by') or [{}])[0].get('content')
    except Exception as e:return i,str(e)
with C.ThreadPoolExecutor(4) as ex:
    for r in ex.map(een,ids):print(r)
