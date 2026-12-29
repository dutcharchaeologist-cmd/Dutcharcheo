p='/tmp/claude-0/s/482401277063/scratchpad/kaap/film/'
def R(s,x,y,n=1):
    assert s.count(x)==n,(s.count(x),x[:170]);return s.replace(x,y)
d=open(p+'dingen.js').read()
# kaars: een kleinere kaars krijgt ook een kleinere kandelaar, en de was is van boven dicht
d=R(d,"[.036,.10],[.034,.07]].map(q=>new T.Vector2(q[0]*s,q[1]));","[.036,.10],[.034,.07]].map(q=>new T.Vector2(q[0]*s,q[1]>.10001||h>.13?q[1]:q[1]*Math.min(1,h/.13)*.75));was.side=T.DoubleSide;")
d=R(d,"[.08,.004],[0,.0]].map(q=>new T.Vector2(q[0]*s,q[1])),40),km,g);","[.08,.004],[0,.0]].map(q=>new T.Vector2(q[0]*s,q[1]*Math.min(1,Math.max(.42,s*.9)))),40),km,g);")
open(p+'dingen.js','w').write(d)
a=open(p+'paarl_a.js').read()
a=R(a,"const GEZ=[await MF('fam1',.86,-2.80,kz-.10,1,.24),await MF('fam2',.40,-2.76,kz+.12,1,.24),await MF('jong25',.62,-2.60,kz,1,.24)];","const GEZ=[await MF('fam1',.925,-2.82,kz-.10,1,.135),await MF('fam2',.40,-2.76,kz+.12,1,.24),await MF('jong25',.625,-2.60,kz,1,.310)];if(GEZ[2].licht){GEZ[2].licht(1.75);GEZ[0].licht(1.35);GEZ[1].licht(1.15)}")
a=R(a,"LGZ.position.set(.60,1.28,-2.36)","LGZ.position.set(.58,1.12,-2.30)")
open(p+'paarl_a.js','w').write(a)
b=open(p+'paarl_b.js').read()
# de pers: handel op borsthoogte
b=R(b,"PR.bar.position.set(-.30,.80,.03);","PR.bar.position.set(-.30,.690,.03);")
b=R(b,"const LD=[];{const lm=mat({color:0x8d9399,roughness:.40,metalness:.72,envMapIntensity:1.8})","const LD=[];{const lm=mat({color:0x62676c,roughness:.36,metalness:.86,envMapIntensity:2.1,bumpMap:bult(3),bumpScale:.7})")
b=R(b,"b=add(new T.BoxGeometry(w-.0012,.052,h*.98),lm,g);","b=add(new T.BoxGeometry(w-.0036,.050,h*.94),lm,g);{const k2=add(new T.BoxGeometry(w-.0070,.0030,h*.86),lm,g);k2.position.y=.0512;for(const y_ of [.010,.014]){const n_=add(new T.BoxGeometry(w-.0030,.0012,h*.95),lm,g);n_.position.y=y_}}")
b=R(b,"q.fillStyle='#7f858b';q.fillRect(0,0,W1,H1);","{const o_=q.createLinearGradient(0,0,W1,H1);o_.addColorStop(0,'#74797e');o_.addColorStop(.5,'#8b9095');o_.addColorStop(1,'#63686d');q.fillStyle=o_;q.fillRect(0,0,W1,H1);for(let i_=0;i_<70;i_++){q.fillStyle=`rgba(${rnd(i_+i)<.6?'12,12,14':'190,194,198'},${.05+.16*rnd(i_*3+i)})`;q.fillRect(rnd(i_*5+i)*W1,rnd(i_*7+i)*H1,2+rnd(i_)*16,1+rnd(i_*2)*3)}}")
b=R(b,"add(new T.PlaneGeometry(w-.0012,h*.98).rotateX(-Math.PI/2)","add(new T.PlaneGeometry(w-.0070,h*.86).rotateX(-Math.PI/2)");b=R(b,"k.position.y=.0524;KAM.add(g);","k.position.y=.0529;KAM.add(g);")
b=R(b,"[.07,zz+.0070],[.151,zz+.0062]]","[.045,zz+.0070],[.1015,zz+.0063]]")
b=R(b,"'to reduce the plat','Hollands of the street','and kitchen to a','written language\\u201D'","'to reduce the \\u2018plat','Hollands\\u2019 of the street','and kitchen to a','written language \\u2026\\u201D'")
open(p+'paarl_b.js','w').write(b)
c=open(p+'paarl_c.js').read()
# stereofoto: het beeld blijft binnen het venster van de kaart en ligt vlak zolang de kaart ligt
c=R(c,"d=dp.F[iy*dp.w+ix],z=-(1-d)*D_-.002;const rx=cx==0||cx==nx?1.5:1,ry=cy==0||cy==ny?1.5:1;a.setXYZ(i,a.getX(i)*(1-z*3.2)*rx,a.getY(i)*(1-z*3.2)*ry,z)}const m=add(mg,new T.MeshBasicMaterial({map:f}),g,0);",
 """d=dp.F[iy*dp.w+ix],ra=Math.min(cx/nx,1-cx/nx,cy/ny,1-cy/ny),z=-(1-d)*D_*ss(ra,.050,.105)-.0006;a.setXYZ(i,a.getX(i)*(1-z*3.2),a.getY(i)*(1-z*3.2),z)}const mm_=new T.MeshBasicMaterial({map:f}),VU_={uC:{value:new T.Vector3()},uB:{value:new T.Vector4()},uR:{value:0}};mm_.onBeforeCompile=q_=>{Object.assign(q_.uniforms,VU_);q_.vertexShader='uniform float uR;varying vec3 vL;\\n'+q_.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\\ntransformed.z=mix(-.0006,transformed.z,uR);transformed.xy=mix(transformed.xy/(1.-position.z*3.2),transformed.xy,uR);vL=transformed;');q_.fragmentShader='uniform vec3 uC;uniform vec4 uB;varying vec3 vL;\\n'+q_.fragmentShader.replace('#include <map_fragment>','{if(uC.z<=0.)discard;vec2 h=uC.xy+(vL.xy-uC.xy)*(uC.z/(uC.z-vL.z));if(h.x<uB.x||h.x>uB.y||h.y<uB.z||h.y>uB.w)discard;}\\n#include <map_fragment>')};const m=add(mg,mm_,g,0);m.frustumCulled=false;""")
c=R(c,"const rug=add(new T.PlaneGeometry(B*.90,H_*.88),mat({color:0x2a2018,roughness:1,side:T.DoubleSide}),g);rug.position.z=-.064;","VU_.uB.value.set(-bw/2-.0004,bw/2+.0004,-bh/2-.0004,bh/2+.0004);g.venster=(cp,r)=>{VU_.uR.value=r;g.updateMatrixWorld();VU_.uC.value.copy(m.worldToLocal(cp.clone()))};{const dicht=sh.clone();dicht.holes=[];const rg_=add(new T.ShapeGeometry(dicht),mat({color:0xb9a888,roughness:.95,side:T.BackSide,bumpMap:bult(9),bumpScale:.8}),g);rg_.position.z=-.0009}")
c=R(c,"const km=mat({map:k,roughness:.72,side:T.DoubleSide});add(sg,km,g);","const km=mat({map:k,roughness:.72,side:T.FrontSide});add(sg,km,g);")
c=R(c,"tx('st_'+naam+'.jpg',1,6)","tx('st_'+(naam=='mars'?'mars2':naam)+'.jpg',1,6)")
# hutten als koepels, niet als halve buizen
i=c.index("hg=(()=>{const a=new T.CylinderGeometry(.46,.46,1.05");j=c.index("return a})(),",i)+len("return a})(),")
c=c[:i]+"hg=(()=>{const g=new T.LatheGeometry([[0,.70],[.12,.685],[.27,.615],[.40,.48],[.485,.29],[.52,.10],[.525,.0]].map(q=>new T.Vector2(...q)),20),a=g.attributes.position;for(let i=0;i<a.count;i++){const x=a.getX(i),y=a.getY(i),z=a.getZ(i),k=1+.05*Math.sin(Math.atan2(z,x)*9+y*14);a.setXYZ(i,x*k*1.12,y*(1+.03*Math.sin(x*13)),z*k)}g.computeVertexNormals();return g})(),"+c[j:]
# schoolbanken op kindermaat, met ruimte tussen de rijen
c=R(c,"for(const [z,x] of [[-1.42,.55],[-.98,.42]]){P(1.75,.03,.22,x,.285,z+.0);P(1.75,.03,.26,x,.455,z-.40);for(const s of [-1,1]){P(.05,.27,.20,x+s*.80,.135,z);P(.05,.44,.22,x+s*.80,.22,z-.40)}}}","for(const [z,x] of [[-1.58,.55],[-.87,.42]]){P(1.75,.028,.20,x,.182,z+.045);P(1.75,.026,.22,x,.300,z-.235);for(const s of [-1,1]){P(.045,.17,.18,x+s*.80,.085,z+.045);P(.045,.29,.19,x+s*.80,.145,z-.235)}for(let i=0;i<3;i++){const b_=add(new T.BoxGeometry(.120,.007,.088),mat({color:[0x2f3436,0x353a3a,0x2b3032][i],roughness:.85}),KL5);b_.position.set(x-.60+i*.52,.317,z-.225);b_.rotation.y=.06*(i-1)}}}")
c=R(c,"[['sch05',-.10,-1.42,1],['kind25b',.42,-1.42,1.02],['sch05',.98,-1.42,1.03],['kind25b',.02,-.98,.98],['sch05',.68,-.98,1.05]]","[['sch05',-.10,-1.58,1],['kind25b',.42,-1.58,1.02],['sch05',.98,-1.58,1.03],['kind25b',.02,-.87,.98],['sch05',.68,-.87,1.05]]")
# het touw van het bord loopt over de schouders achter de nek langs
i=c.index("const tw=mat({color:0xa88a5a,roughness:1});for(const s of [-1,1]){const c=new T.QuadraticBezierCurve3(");j=c.index("return g})();",i)
c=c[:i]+"const tw=mat({color:0xa88a5a,roughness:1}),q_=new T.CatmullRomCurve3([[-.108,.076,.004],[-.090,.108,.004],[-.071,.138,-.012],[-.058,.156,-.052],[-.050,.166,-.098],[-.032,.176,-.128],[0,.180,-.137],[.032,.176,-.128],[.050,.166,-.098],[.058,.156,-.052],[.071,.138,-.012],[.090,.108,.004],[.108,.076,.004]].map(v=>new T.Vector3(...v)));add(new T.TubeGeometry(q_,70,.0023,7),tw,g);for(const s of [-1,1]){const k=add(new T.SphereGeometry(.0050,10,8),tw,g);k.position.set(s*.108,.074,.006)}"+c[j:]
# vuur: gloeiend hout en vlammen die in elkaar overlopen
c=R(c,"f.scale.set(.20+.08*rnd(i),.30+.16*rnd(i*3),1);f.position.set(x+.26+.04*(i%2),.20+f.scale.y/2,.15+(i-3)*.075);","f.scale.set(.27+.10*rnd(i),.27+.17*rnd(i*3),1);f.position.set(x+.26+.04*(i%2),.165+f.scale.y/2,.15+(i-3)*.058);")
c=R(c,"const vs='varying vec2 v;void main(){v=uv;","{const em=mat({color:0x1c120c,roughness:.95,emissive:0xff5a14,emissiveIntensity:.9,emissiveMap:doek(256,256,(g,w,h)=>{g.fillStyle='#050201';g.fillRect(0,0,w,h);for(let i=0;i<170;i++){const X=rnd(i*3)*w,Y=rnd(i*7)*h,r=3+rnd(i)*20,q=g.createRadialGradient(X,Y,1,X,Y,r);q.addColorStop(0,`rgba(255,${120+rnd(i+.3)*90|0},50,${.25+.6*rnd(i+.7)})`);q.addColorStop(1,'rgba(120,20,0,0)');g.fillStyle=q;g.fillRect(X-r,Y-r,2*r,2*r)}}),bumpMap:bult(6),bumpScale:3});for(let i=0;i<5;i++){const q=add(new T.CylinderGeometry(.034+.008*rnd(i),.040+.008*rnd(i*3),.44+.14*rnd(i*5),12,6).rotateX(Math.PI/2),em,KEU,0);q.position.set(x+.17+.075*(i%3),.125+.055*Math.floor(i/3),.15+.03*(i-2));q.rotation.set(.10*(rnd(i)-.5),.55*(rnd(i*7)-.5),0)}const as=add(new T.CylinderGeometry(.24,.30,.05,24),em,KEU,0);as.scale.set(.62,1,1.25);as.position.set(x+.25,.105,.15)}const vs='varying vec2 v;void main(){v=uv;")
c=R(c,"s.position.set(-1.62,1.10,-2.19);","s.position.set(-1.62,1.10,-2.19);s.visible=false;");c=R(c,"sp.position.set(-1.62,1.41,-2.15);","sp.position.set(-1.62,1.41,-2.15);sp.visible=false;")
c=c.replace("vec3(1.6,.42,.06),vec3(2.6,1.5,.45)","vec3(1.35,.34,.05),vec3(1.95,1.05,.30)")
open(p+'paarl_c.js','w').write(c)
z=open(p+'paarl_z.js').read()
z=R(z,"[469.4,1.86,.80,1.66,1.93,.45,1.262,.53,35,13],[471.9,1.935,.765,1.585,1.935,.45,1.268,.45,35,13],[473.0,1.56,1.00,1.52,2.02,.62,.08,1.5,37,11]","[469.4,1.86,.80,1.66,1.93,.45,1.262,.53,35,13],[471.2,1.930,.768,1.590,1.935,.45,1.268,.455,35,13],[472.05,1.937,.764,1.583,1.935,.45,1.268,.450,35,13],[473.15,1.56,1.00,1.52,2.02,.62,.08,1.5,37,11]")
z=R(z,"[504.3,.44,.82,.42,.54,TT+.12,-.18,.69,36,12],[505.5,2.25,2.80,1.40,3.90,.90,-.20,2.7,38,9],[506.7,4.44,1.18,1.22,4.60,.28,-.02,1.5,37,10],[508.2,4.57,.95,.98,4.60,.20,.08,1.15,36,11],[509.4,2.70,3.00,1.60,1.55,.60,-.10,3,38,9],[510.6,.25,1.66,.92,.02,TT,-.11,1.5,37,10]","[504.15,.45,.84,.45,.54,TT+.12,-.18,.70,36,12],[504.75,1.05,1.75,1.75,1.70,1.02,-1.2,3.0,38,9],[505.5,2.50,2.62,2.55,3.70,.98,-1.0,3.8,38,9],[506.6,4.30,1.55,1.85,4.56,.40,-.55,2.2,37,10],[507.6,4.56,1.23,1.44,4.60,.30,-.30,1.75,37,11],[509.05,4.575,1.19,1.38,4.60,.30,-.28,1.70,37,11],[510.0,2.75,2.62,2.55,1.70,.95,-1.0,3.8,38,9],[510.85,.42,1.78,1.25,.06,TT+.04,-.14,1.7,37,10]")
z=R(z,"[532.0,-.06,1.16,1.02,-.20,.93,-1.9,2.6,38,9],[533.6,-.14,1.12,.80,-.34,.95,-2.0,2.5,37,9]","[532.0,.10,1.20,1.02,.10,.90,-1.9,2.9,38,8],[533.55,.02,1.16,.84,-.02,.92,-2.0,2.8,37,8]")
z=R(z,"[563.4,.13,1.15,1.12,.08,1.17,-2.2,3.3,37,8],[564.6,.44,1.11,-.25,.58,1.10,-2.4,2.1,37,9],[565.5,.61,1.10,-1.58,.62,1.10,-2.4,.82,36,8]","[563.4,.13,1.16,1.24,.08,1.18,-2.2,3.4,37,8],[564.25,.135,1.155,1.18,.09,1.18,-2.2,3.35,37,8],[565.10,.46,1.11,-.42,.58,1.10,-2.4,2.0,37,9],[565.68,.61,1.10,-1.62,.62,1.10,-2.4,.78,36,8]")
z=R(z,"k=s5(t,469.5+l.d,470.9+l.d)","k=s5(t,469.30+l.d*.78,470.45+l.d*.78)")
# de drukker trekt zelf aan de handel: zijn handen blijven op de greep
z=R(z,"PR.bar.rotation.y=-1.05*tr;","PR.bar.rotation.y=-.42-.34*tr;")
z=R(z,"if(t>466.5){g5.position.set(1.47,0,.30);g5.rotation.y=.42+.10*tr}g5.armR.rotation.set(0,.55*tr,-.10*tr);g5.armL.rotation.set(0,.35*tr,-.05*tr);g5.hoofd.rotation.set(0,-.1+.2*tr,.10)}","if(t>466.5){const a_=PR.bar.rotation.y,gx=2.04-.30+.52*Math.sin(a_),gz=-.12+.03+.52*Math.cos(a_),r_=.62;g5.rotation.y=r_;g5.position.set(gx-.300*Math.cos(r_),0,gz+.300*Math.sin(r_))}g5.armR.rotation.set(0,0,-.012);g5.armL.rotation.set(0,0,-.012);g5.hoofd.rotation.set(0,-.35+.25*tr,-.06)}")
# kalender: vijf blaadjes, elke week een
z=R(z,"const a=503.15+i*.0685,q=cl((t-a)/1.55);o.visible=KAL.g.visible&&(i==28?t<508.7:q<1);","const wk=i%7==0,a=503.02+i/7*.27,q=cl((t-a)/1.0);o.visible=KAL.g.visible&&wk&&(i==28?t<508.7:q<1&&t<504.95);")
z=R(z,"v.lerp(new T.Vector3(3.2+1.6*h,1.35+.9*rnd(i*7),-.4+.9*rnd(i*5)),u);v.y+=1.35*Math.sin(Math.PI*Math.min(1,u*1.05));","v.lerp(new T.Vector3(1.35+.5*h,1.55+.3*rnd(i*7),-1.5+.4*rnd(i*5)),u);v.y+=.55*Math.sin(Math.PI*Math.min(1,u*1.05));")
# stoelen weg zolang de wet het beeld vult
z=R(z,"&&t<556.0});","&&t<547.0});")
z=R(z,"g.position.y=MY+.0012+h*Math.cos(A_);","g.position.y=MY+.0046+h*Math.cos(A_);")
z=R(z,"g.visible=t>511.6&&dw<.97;","g.visible=t>511.6&&dw<.97;g.venster(cam.position,ss(1.52-a,.15,1.1)*(1-ss(dw,.15,.7)));")
z=R(z,"[-.02,.02,-.12][i]+.02*Math.sin(t*.8+i)","[-.02,.02,.13][i]+.02*Math.sin(t*.8+i)");z=R(z,"LGZ.intensity=t<466?.30*flikker(t,.5):0;","LGZ.intensity=t<466?.52*flikker(t,.5):0;")
z=R(z,"w.zet(cl((t-[559.9,561.2,562.45][i])/[1.2,1.1,1.3][i]))","w.zet(cl((t-[559.9,561.1,562.05][i])/[1.2,.95,1.15][i]))")
open(p+'paarl_z.js','w').write(z)
