# maak_echt.py : dezelfde scenes, maar met de realistische mensen (hut2.js, fortland2.js, kamer2.js, plein2.js, keuken2.js)
import re
def bouw(m,L=()):
    h=open(m+'.js').read()
    def v(a,b,n=1):
        nonlocal h
        assert h.count(a)==n,(m,h.count(a),a[:110]);h=h.replace(a,b)
    i=re.search(r"import \{([^}]*)\} from './figlaad.js';",h);assert i,m
    h=h.replace(i.group(0),"import {%s,leven} from './figlaad_echt.js';"%i.group(1))
    v("function zetT(t,c){","function zetT(t,c){leven(t);")
    for a,b,*n in L:v(a,b,*(n or [1]))
    open(m+'2.js','w').write(h);print(m+'2.js',len(h))
bouw('hut',[("const hp=kl.armR.localToWorld(new T.Vector3(.215,-.176,.026));","const gr=new T.Vector3(...kl.info.greep.R).sub(new T.Vector3(...kl.info.piv.armR)),hp=kl.armR.localToWorld(gr.add(new T.Vector3(.014,-.010,.004)));")])
bouw('fortland');bouw('kamer');bouw('plein');bouw('keuken')
