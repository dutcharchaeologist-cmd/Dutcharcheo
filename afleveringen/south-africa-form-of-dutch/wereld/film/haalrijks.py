# haalrijks.py MAP id id ... : haalt de afbeelding van een voorwerp uit het Rijksmuseum (IIIF) op
import urllib.request,json,sys,os
UA={'User-Agent':'HistoryDocumentaryResearch/1.0','Accept':'application/ld+json'}
def g(u,a='application/ld+json'):return urllib.request.urlopen(urllib.request.Request(u.replace('https://id.rijks','https://data.rijks'),headers={**UA,'Accept':a}),timeout=60).read()
M=sys.argv[1]
for i in sys.argv[2:]:
    d=json.loads(g('https://data.rijksmuseum.nl/'+i));v=json.loads(g(d['shows'][0]['id']));o=json.loads(g(v['digitally_shown_by'][0]['id']));u=o['access_point'][0]['id'];r=[(x.get('classified_as') or [{}])[0].get('id') for x in d.get('subject_to',[])]+[(x.get('classified_as') or [{}])[0].get('id') for x in v.get('subject_to',[])]
    b=g(u,'image/jpeg');open(f'{M}/{i}.jpg','wb').write(b);print(i,u,len(b),r)
