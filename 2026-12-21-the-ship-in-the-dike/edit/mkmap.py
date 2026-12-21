"""Kaart NL uit Natural Earth 10m (public domain) -> SVG paden, 1920x1080, moderne grenzen."""
import json,math,sys
S='/tmp/claude-0/s/503179471392/scratchpad/'
W,H=1920,1080
LON0,LON1,LAT0,LAT1=1.9,8.1,50.55,53.75
k=math.cos(math.radians(52.2))
sx=W/((LON1-LON0)*k); sy=H/(LAT1-LAT0); s=min(sx,sy)
ox=(W-(LON1-LON0)*k*s)/2; oy=(H-(LAT1-LAT0)*s)/2
def P(lon,lat): return (ox+(lon-LON0)*k*s, oy+(LAT1-lat)*s)
def ring(r):
    pts=[P(*c[:2]) for c in r]
    out=[];last=None
    for x,y in pts:
        q=(round(x,1),round(y,1))
        if q!=last: out.append(q);last=q
    return 'M'+'L'.join(f'{x},{y}' for x,y in out)+'Z'
g=json.load(open(S+'ne.geojson'))
paths={}
for f in g['features']:
    n=f['properties']['ADMIN']
    if n not in('Netherlands','Belgium','Germany','France','Luxembourg','United Kingdom'):continue
    geo=f['geometry'];polys=geo['coordinates'] if geo['type']=='MultiPolygon' else [geo['coordinates']]
    d=''
    for p in polys:
        r=p[0]
        if not any(LON0-2<c[0]<LON1+2 and LAT0-2<c[1]<LAT1+2 for c in r):continue
        if n=='Netherlands' and all(c[0]<-10 or c[1]<20 for c in r):continue
        d+=ring(r)
    paths[n]=d
rv=json.load(open(S+'nl.json'))
rivers=[]
for f in rv['features']:
    geo=f['geometry'];ls=geo['coordinates'] if geo['type']=='MultiLineString' else [geo['coordinates']]
    for l in ls:
        if any(LON0<c[0]<LON1 and LAT0<c[1]<LAT1 for c in l):
            pts=[P(*c[:2]) for c in l];rivers.append('M'+'L'.join(f'{x:.1f},{y:.1f}' for x,y in pts))
places={'Amsterdam':(4.90,52.37),'Rotterdam':(4.48,51.92),'Nieuwerkerk aan den IJssel':(4.615,51.966),'Ouderkerk aan den IJssel':(4.635,51.934),
'Krimpen aan den IJssel':(4.60,51.915),'Spaarndam':(4.68,52.41),'Haarlem':(4.64,52.38),'Zierikzee':(3.92,51.65),'Vlissingen':(3.57,51.44)}
json.dump({'paths':paths,'rivers':rivers,'places':{n:[round(v,1) for v in P(*c)] for n,c in places.items()}},open('build/map_nl.json','w'))
print({n:len(d) for n,d in paths.items()}, len(rivers)); print(json.load(open('build/map_nl.json'))['places'])
