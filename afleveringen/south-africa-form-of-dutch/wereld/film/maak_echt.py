# maak_echt.py : dezelfde scenes, maar met de realistische mensen (hut2.js, fortland2.js, kamer2.js, plein2.js, keuken2.js)
import re
def bouw(m,L=()):
    h=open(m+'.js').read()
    def v(a,b,n=1):
        nonlocal h
        assert h.count(a)==n,(m,h.count(a),a[:110]);h=h.replace(a,b)
    i=re.search(r"import \{([^}]*)\} from './figlaad.js';",h);assert i,m
    h=h.replace(i.group(0),"import {%s,leven,loop,geefstaf} from './figlaad_echt.js';"%i.group(1))
    v("function zetT(t,c){","function zetT(t,c){leven(t);")
    for a,b,*n in L:v(a,b,*(n or [1]))
    open(m+'2.js','w').write(h);print(m+'2.js',len(h))
bouw('hut',[("const hp=kl.armR.localToWorld(new T.Vector3(.215,-.176,.026));","const gr=new T.Vector3(...kl.info.greep.R).sub(new T.Vector3(...kl.info.piv.armR)),hp=kl.armR.localToWorld(gr.add(new T.Vector3(.014,-.010,.004)));")])
import re as _re
def tussen(m,a,b):h=open(m+'.js').read();i=h.index(a);j=h.index(b,i)+len(b);return h[i:j]
VEE=tussen('fortland',"const VEE=[];{","s.rotation.z=-.05}}}")
LOOP=tussen('fortland'," for(const z of VEE){","z.f[a].rotation.z=k*.22*Math.sin(st)}")
bouw('fortland',[(VEE,"""// de kudde op ware grootte: twaalf runderen, tien schapen, vijf herders. alles loopt in wandeltempo
const VEE=[],SCH=.168,TEMPO=.085;{const R=[['rund1',.130,-.055],['rund2',.045,.085],['rund5',-.075,-.085],['rund3',-.155,.060],['kalf',-.235,.165],['rund4',-.290,-.075],['rund1',-.385,.080],['rund5',-.500,-.100],['rund2',-.590,.070],['kalf',-.665,-.035],['rund3',-.760,.090],['rund4',-.850,-.070]],
 Q=[['schaap1',-.455,.215],['schaap3',-.520,.300],['schaap2',-.565,.205],['schaap4',-.625,.285],['schaap1',-.680,.210],['schaap2',-.745,.300],['schaap1',-.790,.215],['schaap3',-.850,.290],['schaap4',-.905,.205],['schaap1',-.965,.285]],
 H=[['Lherder1',.010,.225],['Lherder2',-.330,-.225],['Lherderin',-.275,.300],['Lherderkind',-.165,.290],['Lherder2',-1.080,.060]];let i=0;
 for(const [n,d,z] of [...R,...Q,...H]){const f=await MF(n,0,0,0,SCH*(.97+.06*rnd(i*7+3)));VEE.push({f,n,d,z,i:i++,dier:n[0]!='L'});if(n=='Lherder1')geefstaf(f,hout2('#6b4a2a'))}}"""),
("const WP=[planten('gras',WG,'#6a6a2c',.030,S,'#9a8a48'),planten('kool',WS,'#4c5a2a',.026,S,'#77713a')];","""// over het pad van de kudde groeit niets hoogs; keitjes liggen overal
const PADV=[[-7.4,-.55],[-6.2,.10],[-5.2,.62],[-4.35,.98],[-3.55,1.16],[-2.7,1.10],[-1.9,.88],[-1.1,.62]],bijpad=(x,z)=>{let m=9;for(let i=0;i<PADV.length-1;i++){const [a,b]=PADV[i],[c,d]=PADV[i+1],u=cl(((x-a)*(c-a)+(z-b)*(d-b))/((c-a)**2+(d-b)**2));m=Math.min(m,Math.hypot(x-a-u*(c-a),z-b-u*(d-b)))}return m};
for(let i=0;i<900;i++){const x=-4.9+rnd(i*1.7)*3.4,z=.05+rnd(i*2.9+.3)*2.1;(rnd(i*4.3)<.80?WG:WS).push([x,0,z,3])}
const vrij=L=>L.filter(([x,y,z])=>{const m=bijpad(x,z);return m>.40||(m>.30&&rnd(x*91+z*37)<.25)}),KEI=[];for(let i=0;i<1500;i++){const x=-5.2+rnd(i*1.13+.7)*4.2,z=-.2+rnd(i*2.31+.1)*2.6;KEI.push([x,0,z,3])}
const WP=[planten('pol',vrij(WG),'#77743a',.026,S,'#ad9a5c'),planten('struik',vrij(WS),'#5b6a38',.036,S,'#8a8450')],KP_=planten('kei',KEI,'#8d8069',.0042,S,'#b5a588');"""),
(" WP[0].zet(("," KP_.zet((x,z,i)=>ss(GU.lev.value-Math.hypot(x-GU.mid.value.x,z-GU.mid.value.y),.0,.6)*(.45+1.5*Math.pow(rnd(i*3.7),4)));WP[0].zet(("),
("new T.Vector3(mix(mix(-.62,-.30,oc),-.55,av),mix(mix(.62,.30,oc),.62,av),mix(mix(.40,-.62,oc),.25,av)).normalize()","new T.Vector3(mix(mix(-.62,.66,oc),-.55,av),mix(mix(.62,.34,oc),.62,av),mix(mix(.40,-.16,oc),.25,av)).normalize()"),
("rb.visible=t>88.05&&t<98.4;","rb.visible=t>88.05&&t<94.7;"),
("hem.intensity=mix(.62,.46,oc*(1-av));","hem.intensity=mix(.62,.66,oc*(1-av));"),
("[97.8,-3.45,.12,1.0,1.5,25,8,0,37,12],[99.5,-3.50,.095,1.10,.66,20,4.5,0,37,16],[101.5,-3.30,.095,1.12,.60,6,5,0,37,16],","[97.7,-3.36,.105,1.24,1.42,24,8,0,37,11],[99.5,-3.20,.088,1.375,.66,24,5,0,37,11],[101.5,-3.02,.090,1.365,.68,11,6,0,37,11],"),
(LOOP,""" for(const z of VEE){const s0=S.userData.vs??(S.userData.vs=(()=>{let b=0;for(let i=0;i<=2000;i++)if(PAD.getPointAt(i/2000).x<-3.24)b=i/2000;return b*PLEN})()),w=(t-99.5)*TEMPO,s=s0+w+z.d,u=cl(s/PLEN,.001,.999),p=PAD.getPointAt(u),d=PAD.getTangentAt(u);z.f.visible=t>95.8&&t<112;z.f.position.set(p.x-d.z*z.z,0,p.z+d.x*z.z);z.f.rotation.set(0,Math.atan2(-d.z,d.x)+.045*Math.sin(t*.35+z.i*2.3),0);if(z.f.visible)loop(z.f,s,rnd(z.i*5+1));const h=z.f.hoofd;h.rotation.set(0,(z.dier?.16:.10)*Math.sin(t*.45+z.i*2.1),z.dier?.05*Math.sin(t*.37+z.i*1.3):0)}""")]);bouw('kamer');bouw('plein');bouw('keuken')
