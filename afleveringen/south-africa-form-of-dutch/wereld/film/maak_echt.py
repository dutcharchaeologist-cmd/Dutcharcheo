# maak_echt.py : dezelfde scenes, maar met de realistische mensen (hut2.js, fortland2.js, kamer2.js, plein2.js, keuken2.js)
import re
def bouw(m,L=()):
    h=open(m+'.js').read()
    def v(a,b,n=1):
        nonlocal h
        assert h.count(a)==n,(m,h.count(a),a[:110]);h=h.replace(a,b)
    i=re.search(r"import \{([^}]*)\} from './figlaad.js';",h);assert i,m
    h=h.replace(i.group(0),"import {%s,leven,loop,geefstaf,inhand} from './figlaad_echt.js';"%i.group(1))
    v("function zetT(t,c){","function zetT(t,c){leven(t);")
    for a,b,*n in L:v(a,b,*(n or [1]))
    open(m+'2.js','w').write(h);print(m+'2.js',len(h))
bouw('hut',[("const hp=kl.armR.localToWorld(new T.Vector3(.215,-.176,.026));","const gr=new T.Vector3(...kl.info.greep.R).sub(new T.Vector3(...kl.info.piv.armR)),hp=kl.armR.localToWorld(gr.add(new T.Vector3(.014,-.010,.004)));")])
import re as _re
def tussen(m,a,b):h=open(m+'.js').read();i=h.index(a);j=h.index(b,i)+len(b);return h[i:j]
VEE=tussen('fortland',"const VEE=[];{","s.rotation.z=-.05}}}")
LOOP=tussen('fortland'," for(const z of VEE){","z.f[a].rotation.z=k*.22*Math.sin(st)}")
bouw('fortland',[(VEE,"""// de kudde op ware grootte: twaalf runderen, tien schapen, vijf herders. alles loopt in wandeltempo
const VEE=[],SCH=.168,TEMPO=.085;{const R=[['rund1',.130,-.055],['rund2',.045,.085],['rund5',-.075,-.085],['rund3',-.185,.052],['kalf',-.235,.165],['rund4',-.290,-.075],['rund1',-.385,.080],['rund5',-.500,-.100],['rund2',-.590,.070],['kalf',-.665,-.035],['rund3',-.760,.090],['rund4',-.850,-.070]],
 Q=[['schaap1',-.455,.215],['schaap3',-.520,.300],['schaap2',-.565,.205],['schaap4',-.625,.285],['schaap1',-.680,.210],['schaap2',-.745,.300],['schaap1',-.790,.215],['schaap3',-.850,.290],['schaap4',-.905,.205],['schaap1',-.965,.285]],
 H=[['Lherder1',.010,.225],['Lherder2',-.330,-.225],['Lherderin',-.275,.300],['Lherderkind',-.165,.290],['Lherder2',-1.080,.060]];let i=0;
 for(const [n,d,z] of [...R,...Q,...H]){const f=await MF(n,0,0,0,SCH*(.97+.06*rnd(i*7+3)));VEE.push({f,n,d,z,i:i++,dier:n[0]!='L'});if(n=='Lherder1')geefstaf(f,hout2('#6b4a2a'));if(n[0]=='L')f.licht(1.28)}}"""),
("const WP=[planten('gras',WG,'#6a6a2c',.030,S,'#9a8a48'),planten('kool',WS,'#4c5a2a',.026,S,'#77713a')];","""// over het pad van de kudde groeit niets hoogs; keitjes liggen overal
const PADV=[[-7.4,-.55],[-6.2,.10],[-5.2,.62],[-4.35,.98],[-3.55,1.16],[-2.7,1.10],[-1.9,.88],[-1.1,.62]],bijpad=(x,z)=>{let m=9;for(let i=0;i<PADV.length-1;i++){const [a,b]=PADV[i],[c,d]=PADV[i+1],u=cl(((x-a)*(c-a)+(z-b)*(d-b))/((c-a)**2+(d-b)**2));m=Math.min(m,Math.hypot(x-a-u*(c-a),z-b-u*(d-b)))}return m};
for(let i=0;i<900;i++){const x=-4.9+rnd(i*1.7)*3.4,z=.05+rnd(i*2.9+.3)*2.1;(rnd(i*4.3)<.80?WG:WS).push([x,0,z,3])}
const vrij=L=>L.filter(([x,y,z])=>{const m=bijpad(x,z);return m>.40||(m>.30&&rnd(x*91+z*37)<.25)}),KEI=[];for(let i=0;i<1500;i++){const x=-5.2+rnd(i*1.13+.7)*4.2,z=-.2+rnd(i*2.31+.1)*2.6;KEI.push([x,0,z,3])}
const WP=[planten('pol',vrij(WG),'#77743a',.026,S,'#ad9a5c'),planten('struik',vrij(WS),'#5b6a38',.036,S,'#8a8450')],KP_=planten('kei',KEI,'#8d8069',.0042,S,'#b5a588');"""),
(" WP[0].zet(("," KP_.zet((x,z,i)=>ss(GU.lev.value-Math.hypot(x-GU.mid.value.x,z-GU.mid.value.y),.0,.6)*(.45+1.5*Math.pow(rnd(i*3.7),4)));WP[0].zet(("),
("new T.Vector3(mix(mix(-.62,-.30,oc),-.55,av),mix(mix(.62,.30,oc),.62,av),mix(mix(.40,-.62,oc),.25,av)).normalize()","new T.Vector3(mix(mix(-.62,.66,oc),-.55,av),mix(mix(.62,.34,oc),.62,av),mix(mix(.40,-.16,oc),.25,av)).normalize()"),
("s5(t,95.2,99.0)","s5(t,94.9,97.9)"),
("rb.visible=t>88.05&&t<98.4;","rb.visible=t>88.05&&t<94.7;"),
("[95.2,-.434,.066,4.525,.330,-6,57,0,32,16],[95.9,-.52,.10,4.32,.80,0,42,0,34,14],[96.7,-1.75,.14,2.95,2.3,14,22,0,36,12],","[95.0,-.434,.066,4.525,.330,-6,57,0,32,16],[95.65,-.50,.10,4.34,.74,0,43,0,34,14],[96.6,-1.62,.15,3.05,2.05,13,24,0,36,12],"),
("film({cam:cb,zet:zetT,","film({cam:cb,sluiter:t=>.55-.26*ss(t,95.7,96.3)*(1-ss(t,97.6,98.3)),zet:zetT,"),
("[103.0,-3.1,.10,1.85,1.25,6,18,0,37,14],[104.6,w1[0]+.04,.07,w1[1]-.12,1.02,8,23,0,36,14],[106.3,",""),
("const cb=baan(K,.11);","const cb0=baan(K,.11),cb=t=>{const c=cb0(t);if(t>96.2&&t<103.2){const k=ss(t,96.2,96.9)*(1-ss(t,102.6,103.2)),h=new T.Vector3(-3.24+.085*(t-99.5),.09,1.385);c.fd=mix(c.d,c.p.distanceTo(h),k)}return c};const TB=await tafelberg();"),
("import {koepel}","import {koepel}") if False else ("import {LU,","import {tafelberg} from './berg.js';import {LU,"),
(" // vee loopt over de kaart"," // de kaart is levend geworden: echte berg in plaats van papier. in de scene met de kudde is er nog geen fort, tuin of vlag\n {const oud=t>95.0&&t<110.35;TB.visible=t>95.0;TB.U.nk.value.copy(LU.rand.value).multiplyScalar(.96);TB.U.nd.value=mix(.024,.040,oc*(1-av));for(const {q} of BERG)q.visible=t<95.0;FG.visible=!oud;if(oud){TH.visible=false;for(const f of TU)f.visible=false;for(const b of BED)b.q.visible=false}for(const p of PL)p.q.visible=!oud}\n // vee loopt over de kaart"),
("hem.intensity=mix(.62,.46,oc*(1-av));","hem.intensity=mix(.62,.80,oc*(1-av));"),
("[97.8,-3.45,.12,1.0,1.5,25,8,0,37,12],[99.5,-3.50,.095,1.10,.66,20,4.5,0,37,16],[101.5,-3.30,.095,1.12,.60,6,5,0,37,16],","[97.95,-3.36,.105,1.24,1.42,24,8,0,37,11],[99.5,-3.20,.088,1.375,.68,24,5,0,37,11],[101.1,-3.07,.094,1.370,.68,6,5.2,0,37,11],[102.6,-2.95,.106,1.360,.82,-13,5.6,0,37,6.5],[104.0,-3.00,.10,1.95,1.30,1,19,0,37,14],[105.0,w1[0]+.04,.07,w1[1]-.12,1.02,8,23,0,36,14],[106.4,"),
(LOOP,""" for(const z of VEE){const s0=S.userData.vs??(S.userData.vs=(()=>{let b=0;for(let i=0;i<=2000;i++)if(PAD.getPointAt(i/2000).x<-3.24)b=i/2000;return b*PLEN})()),w=(t-99.5)*TEMPO,s=s0+w+z.d,u=cl(s/PLEN,.001,.999),p=PAD.getPointAt(u),d=PAD.getTangentAt(u);z.f.visible=t>95.8&&t<112;z.f.position.set(p.x-d.z*z.z,0,p.z+d.x*z.z);z.f.rotation.set(0,Math.atan2(-d.z,d.x)+.045*Math.sin(t*.35+z.i*2.3),0);if(z.f.visible)loop(z.f,s,rnd(z.i*5+1));const h=z.f.hoofd;h.rotation.set(0,(z.i==3?-.42:0)+(z.dier?.16:.10)*Math.sin(t*.45+z.i*2.1),z.dier?.05*Math.sin(t*.37+z.i*1.3):0)}""")]);
JV=tussen('kamer'," const jong=t<wissel;","kan.position.y-=.0*q}}")
STAF=tussen('kamer',"{const s=hout2('#6b4a2a'),q=add(new T.CylinderGeometry(.0065","k.position.set(.180,.872,.152);")
bouw('kamer',[("const cb=baan(K,.11);","const cb0=baan(K,.11),cb=t=>{const c=cb0(t);if(t>121.4&&t<134){const k=ss(t,121.4,122.4)*(1-ss(t,132.6,134));c.fd=mix(c.d,c.p.distanceTo(new T.Vector3(.31,.80,-.33)),k)}return c};"),
("K1=await MF('krotoa1',","K1=await MF('Lkrotoa1',"),("H1=await MF('herder1',","H1=await MF('herder1s',"),
(STAF,"""{geefstaf(H1,hout2('#6b4a2a'));const sg=geefstaf(RIE,mat({color:0x2a1710,roughness:.35,envMapIntensity:2.4}),.76,.0100),k=add(new T.SphereGeometry(.0170,20,14),mat({color:0xc8c4ba,metalness:.9,roughness:.25,envMapIntensity:4}),sg);k.position.y=.386;"""),
(JV,""" // zij loopt binnen met de kan, vertraagt en blijft staan; later doet ze een paar stappen naar voren
 const jong=t<wissel;K1.visible=jong;K1o.visible=false;K2.visible=!jong;{const u=cl((t-112.30)/2.45),g=1-Math.pow(1-u,1.45),w=ss(t,118.5,120.2),s=1.025*g+.53*w,sta=Math.max(ss(t,114.30,114.80)*(1-ss(t,118.45,118.80)),ss(t,119.85,120.25));
  K1.position.set(1.10-.58*g+.10*w,0,-.135-.845*g+.52*w);K1.rotation.y=mix(-4.111,kijkZ,s5(t,114.05,115.10))+.19*ss(t,118.4,118.9);if(jong)loop(K1,s,.05,sta);K1.hoofd.rotation.set(.05*Math.sin(t*.5),.10*Math.sin(t*.7)-.10*ss(t,119,120),.16*ss(t,114.9,115.6)*(1-ss(t,118.2,118.8))+.02*Math.sin(t*.9));K1.updateMatrixWorld();
  const a=K1.nu.greepR,b=K1.nu.greepL,k=K1.localToWorld(new T.Vector3((a[0]+b[0])/2,(a[1]+b[1])/2-.050,(a[2]+b[2])/2));kan.position.copy(k);kan.rotation.y=K1.rotation.y;kan.visible=jong}""")])
STOET=tussen('plein'," const mv=(t-138.6)*.62;","z.f[a].rotation.z=k*.14*Math.sin(st)}")
bouw('plein',[("const N=['ank1','ank2','ank3','ank4','ank2','ank1','ank5','ank4','ank3','ank2','ank6','ank1'];","const N=['Lank1','Lank4','Lank3','Lank2','Lank6','Lank1','Lank2','Lank3','Lank4','Lank5','Lank1','Lank2'];"),("N[(i*5+Math.floor(i/3))%N.length]","N[i%N.length]"),
(STOET,""" const mv=(t-138.6)*.42+2.5;for(const z of ST){const s=mv+6.2-z.d,u=cl(s/PL_,.0005,.9995),p=PST.getPointAt(u),d=PST.getTangentAt(u);const zb=t<164&&s>0&&s<PL_-.1;z.f.visible=zb;if(!zb)continue;const op=p.x>8.0?.33:.33*ss(p.x,7.2,8.0);z.f.position.set(p.x-d.z*z.z,op,p.z+d.x*z.z);z.f.rotation.set(0,Math.atan2(-d.z,d.x)+.05*Math.sin(t*.4+z.i),0);loop(z.f,s,z.i*.37);if(!z.f.lt){z.f.lt=1;z.f.licht(1.42)}z.f.hoofd.rotation.set(0,.16*Math.sin(t*.5+z.i*1.9),(z.i%5==1?.22*ss(p.x,10,8.6)*(1-ss(p.x,7.2,6.2)):0))}"""),
("await MM('reede',","await MM('Lreede',"),("await MM('secr',","await MM('Lsecr',"),
("lx=mix(-4.6,-1.2,ss(t,196.0,201.6)),lp=ss(t,196,196.5)*(1-ss(t,200.9,201.7));","lw=2.55*(1-Math.pow(1-cl((t-195.7)/6.0),1.25)),lx=-1.2-2.55+lw,lp=1-ss(t,200.9,201.5);"),
("const p=mw(x,z),s=t*6.2+i*1.4;f.position.set(p.x,.012*Math.abs(Math.sin(s))*lp,p.z);","const p=mw(x,z);f.position.set(p.x,0,p.z);if(f.visible)loop(f,lw,i*.43,1-lp);"),
("f.rotation.x=.02*Math.sin(s)*lp;",""),("RE.armR.rotation.z=-.25+.12*Math.sin(t*1.2);","RE.armR.rotation.z=(-.25+.12*Math.sin(t*1.2))*(1-lp);"),
("const KI=[['lo1',4.9,3.9,.4],['lo2',5.9,4.2,.2],['lo5',6.9,3.9,2.8],['lo1',7.7,4.3,3.3],['lo2',5.4,4.7,1.2]]","const KI=[['Llo1',4.9,3.9,.4],['Llo2',5.9,4.2,.2],['Llo5',6.9,3.9,2.8],['Llo1',7.7,4.3,3.3],['Llo2',5.4,4.7,1.2]]"),
("f.position.set(p.x,.10*Math.abs(Math.sin(st)),p.z);f.rotation.y=Math.PI/2-(t*.55+i*1.2566)-Math.PI/2;f.armR.rotation.z=.6*Math.sin(st);f.armL.rotation.z=-.6*Math.sin(st+.5)","f.position.set(p.x,.05*Math.abs(Math.sin(st)),p.z);f.rotation.y=Math.PI/2-(t*.55+i*1.2566)-Math.PI/2;if(f.visible)loop(f,t*.62,i*.37)"),
("const VAD=await MM('heer1',","const VAD=await MM('Lheer1',"),
("VAD.position.set(p.x,.012*Math.abs(Math.sin(t*6))*(k<1||w>0?1:0),p.z);","VAD.position.set(p.x,0,p.z);if(VAD.visible)loop(VAD,1.55*k+1.9*w,.1,Math.max(ss(t,226.1,226.5)*(1-ss(t,229.5,229.9)),0));")])
bouw('keuken',[("g.position.set(.135,.255,-.02);AF.armR.add(g);AF.ham=g","g.position.copy(inhand(AF,'R',.0,.055,.0));AF.armR.add(g);AF.ham=g"),
("const NBh=new T.Vector3(.232,.500,0)","const NBh=new T.Vector3(TS.info.greep.L[0]+.035,TS.info.greep.L[1]+.030,TS.info.greep.L[2]*.35)"),
("TS.armR.localToWorld(new T.Vector3(.232,-.182,-.050))","TS.armR.localToWorld(inhand(TS,'R',.012,-.008,0))"),
("await MF('rund1',2.15,-.34,0,1,0,WA),await MF('rund4',2.15,.34,0,1,0,WA)]","await MF('rund5',2.10,-.32,0,1,0,WA),await MF('rund1',2.10,.32,0,1,0,WA)]"),("j.position.set(2.42,.63,0);WA.add(j)","j.position.set(2.46,.735,0);WA.add(j)"),
("DR=await MF('dien1',3.0,-.62,0,1,0,WA),KP2=await MF('trek1',-.1,-.86,0,1,0,WA)","DR=await MF('Ldien1',3.25,-.66,0,1,0,WA),KP2=await MF('Ltrek1',-.1,-.86,0,1,0,WA)"),
("OX.forEach((f,i)=>{const st=t*4.6+i*1.7,k=q>0?1:0;f.position.y=.012*Math.abs(Math.sin(st))*k;f.hoofd.rotation.set(0,.08*Math.sin(t*.7+i*2),.06*Math.sin(st)*k)});","OX.forEach((f,i)=>{loop(f,s,i*.37,1-ss(q,.05,.9));f.hoofd.rotation.set(0,.08*Math.sin(t*.7+i*2),0)});"),
("DR.position.y=.012*Math.abs(Math.sin(t*5))*(q>0?1:0);KP2.position.y=.012*Math.abs(Math.sin(t*5+1))*(q>0?1:0)","loop(DR,s,.2,1-ss(q,.05,.7));loop(KP2,s,.6,1-ss(q,.05,.7))"),
("2.15+k*.98,s*.30,0,.98,0,w));const j=juk();j.position.set(2.42+k*.98,.62,0);w.add(j)}const tk=add(new T.CylinderGeometry(.010,.010,2.0,6).rotateZ(Math.PI/2),hout2('#5a4630'),w);tk.position.set(3.35,.52,0);WG.push({w,os,d:-i*1.02})}","2.10+k*1.46,s*.30,0,.98,0,w));const j=juk();j.position.set(2.45+k*1.46,.722,0);w.add(j)}const tk=add(new T.CylinderGeometry(.010,.010,4.1,6).rotateZ(Math.PI/2),hout2('#5a4630'),w);tk.position.set(3.35,.56,0);WG.push({w,os,d:-i*1.36})}"),
("const f=await MF(n,0,0,0,SCH*(.97+.06*rnd(i)),0,KM);if(/trek1|dien1/.test(n)){const s=add(new T.CylinderGeometry(.007,.009,1.1,8),hout2('#6b4a2a'),f);s.position.set(.178,.55,.152);s.rotation.z=-.05}","const f=await MF('L'+n,0,0,0,SCH*(.97+.06*rnd(i)),0,KM);if(/trek1|dien1/.test(n))geefstaf(f,hout2('#6b4a2a'));"),
("const y=hw(p.x,p.z),y2=hw(p.x+e.x*.3,p.z+e.z*.3);w.position.set(p.x,y-.002,p.z);w.rotation.order='YXZ';w.rotation.set(.02*Math.sin(t*4+d*7),Math.atan2(-e.z,e.x),Math.atan2(y2-y,.3)*.8);","const hh=(a,b)=>Math.max(hw(p.x+e.x*a-e.z*b,p.z+e.z*a+e.x*b),hw(p.x+e.x*(a+.03)-e.z*b,p.z+e.z*(a+.03)+e.x*b),hw(p.x+e.x*(a-.03)-e.z*b,p.z+e.z*(a-.03)+e.x*b)),A_=.17,B_=.075,v1=hh(A_,B_),v2=hh(A_,-B_),a1=hh(-A_,B_),a2=hh(-A_,-B_),yv=Math.max(v1,v2),ya=Math.max(a1,a2),st_=(yv-ya)/(2*A_);w.position.set(p.x,(yv+ya)/2+.0005,p.z);w.rotation.order='YXZ';w.rotation.set(.008*Math.sin(t*4+d*7),Math.atan2(-e.z,e.x),Math.atan(st_));"),
("os.forEach((f,i)=>{const st=t*6.2+i*1.9+d*5;f.position.y=.02*Math.abs(Math.sin(st))-Math.max(0,0);f.hoofd.rotation.set(0,.07*Math.sin(t*.8+i),.07*Math.sin(st))})","os.forEach((f,i)=>{if(w.visible)loop(f,s/SCH,i*.31-d);f.hoofd.rotation.set(0,.07*Math.sin(t*.8+i),0)})"),
("o.f.position.set(x,hw(x,z)+.004*Math.abs(Math.sin(st)),z);o.f.rotation.set(.03*Math.sin(st),Math.atan2(-e.z,e.x)+.06*Math.sin(t*.6+o.i),0);o.f.hoofd.rotation.set(0,.12*Math.sin(t*.5+o.i*1.7),.03*Math.sin(st));for(const [a,k] of [['armR',1],['armL',-1]])if(o.f[a]&&!(/trek1|dien1/.test(o.n)&&k>0))o.f[a].rotation.z=k*.16*Math.sin(st)","o.f.position.set(x,hw(x,z),z);o.f.rotation.set(0,Math.atan2(-e.z,e.x)+.06*Math.sin(t*.4+o.i),0);if(o.f.visible)loop(o.f,s,o.i*.37);o.f.hoofd.rotation.set(0,.12*Math.sin(t*.5+o.i*1.7),0)"),
])

