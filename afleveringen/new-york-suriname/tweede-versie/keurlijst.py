# keurlijst.py : per scène een leesbare lijst: shot, tijd, gesproken tekst en bronregel, voor de controleurs
import json,csv,os
N=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');Z=json.load(open(N+'../langston/zinnen_video.json'));S=json.load(open(N+'shotlijst.json'))
sec=lambda s:sum(float(x)*60**i for i,x in enumerate(reversed(s.split(':'))));tt=lambda t:'%d:%05.2f'%(t//60,t%60)
L=[(sec(r[0]),sec(r[1]),' | '.join(x for x in r[2:] if x and x!='R')) for r in csv.reader(open(N+'bronregels_film.csv')) if r and r[0][0].isdigit()]
W=json.load(open(N+'../langston/woorden_video.json'));W=[w if isinstance(w,list) else [w['w'],w['a'],w['b']] for w in W]
NW=json.load(open(N+'stem/zetin.json')) if os.path.exists(N+'stem/zetin.json') else []
for m in range(1,13):
    q=[r for r in S if r['m']==m];o=['SCENE %d  %s - %s'%(m,tt(min(r['t0'] for r in q)),tt(max(r['t1'] for r in q))),'(shot id, begin - end | words spoken during the shot | source labels on screen)','']
    for r in sorted(q,key=lambda r:r['t0']):
        a,b=r['t0'],r['t1'];w=' '.join(x[0] for x in W if a<=(x[1]+x[2])/2<b);l=[t for x,y,t in L if x<b-.1 and y>a+.1]
        o.append('%-4s %s - %s\n     SAID : %s\n     LABEL: %s'%(r['id'],tt(a),tt(b),w or '(silence)',' // '.join(l) or '(none)'))
    open(N+'keur/scene_%02d.txt'%m,'w').write('\n'.join(o)+'\n')
print(open(N+'keur/scene_08.txt').read()[:1500])
