# zinnen.py : knipt het script in zinnen en geeft elke zin een geschatte tijd (opening vast, daarna 2,42 woorden per seconde met ademruimte)
import re,json
t=open((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'../script-en.txt').read().strip();P=[p.strip() for p in t.split('\n\n')];Z=[];k=0
VAST={'Imagine giving away New York.':.4,'The skyline.':2.9,'For Suriname.':8.4,'Here in the Netherlands':15.0,'But look at sixteen':21.0,'Six years after':23.4,'So was there ever':28.4,'Keep your eye':32.0}
nu=.4
for i,p in enumerate(P):
    for s in re.findall(r'[^.?!]+[.?!]+["”]?',p):
        s=s.strip();w=len(s.split());v=[x for a,x in VAST.items() if s.startswith(a)]
        if v:nu=v[0]
        d=max(.75,w/2.42);Z.append(dict(id='z%03d'%k,al=i,van=round(nu,2),tot=round(nu+d,2),tekst=s));nu+=d+.22;k+=1
    nu+=.55
json.dump(Z,open(((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'zinnen.json'),'w'),ensure_ascii=False,indent=0);print(len(Z),'zinnen, duur',round(nu/60,2),'min')
for z in Z:print(z['id'],'%6.1f'%z['van'],z['tekst'][:120])
