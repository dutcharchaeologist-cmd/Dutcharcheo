import re
p='/tmp/claude-0/s/482401277063/scratchpad/kaap/film/'
def R(s,x,y,n=1):
    assert s.count(x)==n,(s.count(x),x[:170]);return s.replace(x,y)
# banken op de goede zithoogte, ook in de school van 1658
s=open(p+'plein2.js').read()
s=R(s,"P(4.2,.05,.24,-.1,.265,-.15-r*1.0);for(const x of [-1.9,-.6,.8,1.8])P(.07,.25,.20,x,.125,-.15-r*1.0);","P(4.2,.045,.24,-.1,.182,-.19-r*1.0);for(const x of [-1.9,-.6,.8,1.8])P(.07,.16,.20,x,.080,-.19-r*1.0);")
open(p+'plein2.js','w').write(s)
a=open(p+'moskee_a.js').read()
a=R(a,"if(/Vlag|Zeil/.test(n))o.material.side=T.DoubleSide;","if(/Vlag|Zeil/.test(n))o.material.side=T.DoubleSide;if(/oranje/.test(n)){o.material=o.material.clone();o.material.color.setRGB(.36,.030,.022)}")
a=R(a,"gl.scale.setScalar(SCH);SG.add(gl)}","gl.scale.setScalar(SCH);SG.add(gl);S.userData.romp=gl}")
a=R(a,"SG.position.set(-10,ZY-.35,-46);SG.rotation.y=.16;","SG.position.set(-10,ZY-.80,-46);SG.rotation.y=.16;"+"""
// de romp ligt in het water: donkere schaduw, schuim langs de waterlijn en een kielzog
const SCHM=(()=>{const gl=S.userData.romp,P=[],v=new T.Vector3();SG.updateMatrixWorld(true);const inv=SG.matrixWorld.clone().invert();gl.traverse(o=>{if(!o.isMesh||!/Romp|Teer|Fries|Spiegel/.test(o.material.name))return;const q=o.geometry.attributes.position;for(let i=0;i<q.count;i++){v.fromBufferAttribute(q,i).applyMatrix4(o.matrixWorld).applyMatrix4(inv);if(Math.abs(v.y-.80)<.45)P.push([v.x,v.z])}});
 P.sort((a,b)=>a[0]-b[0]||a[1]-b[1]);const kr=(o,a,b)=>(a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0]),half=L=>{const H=[];for(const q of L){while(H.length>1&&kr(H[H.length-2],H[H.length-1],q)<=0)H.pop();H.push(q)}H.pop();return H},H=[...half(P),...half(P.slice().reverse())],n=160,L=[0];for(let i=1;i<=H.length;i++){const a=H[i-1],b=H[i%H.length];L.push(L[i-1]+Math.hypot(b[0]-a[0],b[1]-a[1]))}const T_=L[H.length],op=s=>{s=((s%T_)+T_)%T_;let i=0;while(L[i+1]<s)i++;const a=H[i],b=H[(i+1)%H.length],k=(s-L[i])/(L[i+1]-L[i]||1);return [mix(a[0],b[0],k),mix(a[1],b[1],k)]};
 const x0=Math.min(...H.map(q=>q[0])),x1=Math.max(...H.map(q=>q[0])),g=new T.Group();A.add(g);
 const ring=(b0,b1,m,o_)=>{const pos=[],uv=[],ix=[];for(let i=0;i<=n;i++){const s=i/n*T_,a=op(s-.35),b=op(s+.35),c=op(s),dx=b[0]-a[0],dz=b[1]-a[1],l=Math.hypot(dx,dz)||1,nx=dz/l,nz=-dx/l;for(const [k,r] of [[0,b0],[1,b1]]){pos.push(c[0]+nx*r,0,c[1]+nz*r);uv.push(s/2.6,k)}if(i<n){const k=i*2;ix.push(k,k+1,k+2,k+1,k+3,k+2)}}const q=new T.BufferGeometry();q.setAttribute('position',new T.Float32BufferAttribute(pos,3));q.setAttribute('uv',new T.Float32BufferAttribute(uv,2));q.setIndex(ix);const o=new T.Mesh(q,m);o.renderOrder=o_;g.add(o);return o};
 const US={t:{value:0},k:{value:new T.Color(1,1,1)}},ruis='float h(vec2 q){return fract(sin(dot(q,vec2(127.1,311.7)))*43758.5453);}float n(vec2 q){vec2 i=floor(q),f=fract(q);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}',vs='varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}';
 ring(-.3,2.6,new T.ShaderMaterial({transparent:true,depthWrite:false,side:T.DoubleSide,vertexShader:vs,fragmentShader:'varying vec2 u;void main(){gl_FragColor=vec4(.020,.018,.024,.62*pow(1.-u.y,1.7));}'}),2).position.y=.012;
 ring(-.12,.85,new T.ShaderMaterial({transparent:true,depthWrite:false,side:T.DoubleSide,uniforms:US,vertexShader:vs,fragmentShader:'varying vec2 u;uniform float t;uniform vec3 k;'+ruis+'void main(){float a=n(vec2(u.x*5.+t*.5,u.y*2.-t*.25))*.55+n(vec2(u.x*17.-t*.3,u.y*5.+t*.4))*.45;float r=smoothstep(.0,.16,u.y)*(1.-smoothstep(.10+.75*a,.32+.80*a,u.y));gl_FragColor=vec4(k*(.75+.4*a),r*smoothstep(.30,.62,a+.22*(1.-u.y))*.85);}'}),3).position.y=.022;
 const zg=new T.Mesh(new T.PlaneGeometry(16,4.6,1,1).rotateX(-Math.PI/2),new T.ShaderMaterial({transparent:true,depthWrite:false,side:T.DoubleSide,uniforms:US,vertexShader:vs,fragmentShader:'varying vec2 u;uniform float t;uniform vec3 k;'+ruis+'void main(){float x=1.-u.x,y=abs(u.y-.5)*2.,b=.30+.62*x;float a=n(vec2(u.x*22.+t*.7,u.y*9.))*.5+n(vec2(u.x*60.+t*1.1,u.y*24.))*.5;float s=smoothstep(b,b-.16,y)*(.45+.55*smoothstep(b-.42,b-.10,y));gl_FragColor=vec4(k*(.8+.3*a),s*smoothstep(.42,.74,a)*pow(1.-x,1.3)*.70);}'}));zg.position.set(x0-7.4,.018,0);zg.renderOrder=3;g.add(zg);return {g,US}})();""")
# namen onder de jaartallen
a=R(a,"gb('1780',.36,1.30+.20,.12);gb('1964',.36,1.30+BR-.19,.12)}","gb('1780',.36,1.30+.20,.075);gb('1964',.36,1.30+BR-.19,.075);const nm_=(s,b,x,z)=>{const w=inktwoord(s,b,{f:'FellI',g:240,kl:'#120d09',ruw:1,p0:C,h:0});w.o.position.set(x,CH+.0575,z);w.zet(1)};nm_('Tuan Guru',.330,1.30+.205,.205);nm_('Nelson Mandela',.440,1.30+BR-.235,.205)}")
open(p+'moskee_a.js','w').write(a)
b=open(p+'moskee_b.js').read()
b=R(b,"krijt(q,'air',w*.50,h_*.76,'170px FellI');krijt(q,'Malay for water',w*.50,h_*.92,'74px FellI',.62)}","krijt(q,'air',w*.50,h_*.80,'190px FellI')}")
b=R(b,"P(.24,.045,1.75,0,.265,0);for(const z of [-.72,.72])P(.20,.25,.06,0,.125,z)}","P(.24,.040,1.75,.045,.184,0);for(const z of [-.72,.72])P(.20,.165,.06,.045,.082,z)}")
b=R(b,"P(.30,.045,.30,-2.05,.265,-2.05);for(const s of [-1,1])P(.04,.25,.24,-2.05+s*.11,.125,-2.05)}","P(.30,.040,.30,-2.05,.180,-2.05);for(const s of [-1,1])P(.04,.16,.24,-2.05+s*.11,.080,-2.05)}")
b=R(b,"tx('id1.png',0),tx('id2.png',0),tx('woord.png',0)]","tx('id1.png',0),tx('id2.png',0),tx('woord2.png',0)]")
open(p+'moskee_b.js','w').write(b)
c=open(p+'moskee_c.js').read()
c=R(c,"MT[0].position.set(PG2[0]+.005,HT+.0178,PG2[2]+.01);MT[1].position.set(1.350+.087,HT+.0185,-.515);MT[2].position.set(1.795+.087,HT+.0185,-.525);","MT[0].position.set(1.005,HT+.0010,-.690);MT[1].position.set(1.440,HT+.0010,-.715);MT[2].position.set(1.800,HT+.0010,-.700);")
c=R(c,"['\\u201C\\u2026 we forget our language',-1.892],['of origin \\u2026\\u201D',-1.845],['\\u201C\\u2026 we obviously need',-1.776],['a teacher\\u201D',-1.729]]","['\\u201C\\u2026 we forget our language \\u2026\\u201D',-1.880],['\\u201C\\u2026 we obviously need',-1.799],['a teacher\\u201D',-1.752]]")
c=R(c,"[3.63,y,-2.03],[3.665,y,-1.93],[3.76,y+.004,-1.925],[3.90,y+.004,-1.932],[4.03,y+.004,-1.918],[4.085,y,-1.82],[4.085,y,-1.72]","[3.60,y,-2.02],[3.625,y,-1.90],[3.72,y+.004,-1.856],[3.88,y+.004,-1.862],[4.02,y+.004,-1.850],[4.085,y,-1.79],[4.088,y,-1.71]")
open(p+'moskee_c.js','w').write(c)
d=open(p+'moskee_d.js').read()
d=R(d,"// de vaarweg in grote lijnen, om West-Afrika heen (het Suezkanaal bestond nog niet)","// de reis van Effendi in grote lijnen: Istanbul, Marseille, Parijs, Londen, Liverpool, en dan over zee om West-Afrika heen naar de Kaap")
i=d.index("const VAAR=[[");j=d.index("]],VC=",i)
d=d[:i]+"const VAAR=[[18.3,-34.1],[14.5,-30],[9,-18],[4,-6],[-6,2],[-14,7.5],[-19.5,14.5],[-20,24],[-17,34],[-12.5,43],[-9.5,49.5],[-6.0,52.6],[-3.2,53.4],[-1.4,52.6],[-.1,51.5],[2.35,48.85],[4.2,45.8],[5.2,43.2],[8.0,40.2],[11.6,37.7],[16,36.4],[21.5,35.9],[25.0,37.6],[26.0,39.9],[28.8,40.9"+d[j:]
d=R(d,"[['Cape Town',18.4,-33.9,.150,.118,-.010],['Istanbul',29,41,.128,.092,.002]]","[['Cape Town',18.4,-33.9,.150,.118,-.010],['Istanbul',29,41,.128,.092,.002],['London',-.1,51.5,.104,-.080,.018]]")
d=R(d,"m=new T.MeshBasicMaterial({map:mt,transparent:true,color:new T.Color(1.5,1.42,1.25)})","m=new T.MeshBasicMaterial({map:mt,transparent:true,color:new T.Color(.96,.92,.82)})")
d=R(d,"new T.PlaneGeometry(.36,.36),new T.MeshBasicMaterial({map:gl,","new T.PlaneGeometry(.235,.235),new T.MeshBasicMaterial({map:gl,opacity:.55,")
for x,y in (("[96,92,26,.16],[150,84,18,.14],[118,150,30,.14],[168,140,20,.12],[84,140,14,.12],[140,190,16,.10]","[96,92,30,.34],[152,82,22,.30],[116,150,36,.30],[170,142,24,.28],[80,142,17,.26],[142,192,20,.22],[128,112,16,.20]"),):d=R(d,x,y)
open(p+'moskee_d.js','w').write(d)
z=open(p+'moskee_za.js').read()
z=R(z,"SG.position.set(-10+s*.42,ZY-.35+.10*w*Math.sin(t*.8),-46-s*.85);SG.rotation.set(.022*w*Math.sin(t*.9),.16+.10*w,.012*w*Math.sin(t*.7+1));SG.visible=t<368.7;","SG.position.set(-10+s*.42,ZY-.80+.10*w*Math.sin(t*.8),-46-s*.85);SG.rotation.set(.022*w*Math.sin(t*.9),.16+.10*w,.012*w*Math.sin(t*.7+1));SG.visible=t<368.7;SCHM.g.visible=t<368.7&&t>359.4;SCHM.g.position.set(SG.position.x,ZY,SG.position.z);SCHM.g.rotation.y=SG.rotation.y;SCHM.US.t.value=t;SCHM.US.k.value.setRGB(.98,.76,.66);")
# het schrift: de hand blijft onder de beeldrand
z=R(z,"[391.8,...rw(-.548,.425,-1.470),...rw(PGP[0],PGP[1],PGP[2]-.014),.295,34,14],[393.4,...rw(-.550,.375,-1.482),...rw(PGP[0],PGP[1],PGP[2]-.012),.243,34,14]","[391.8,...rw(-.548,.425,-1.478),...rw(PGP[0],PGP[1],PGP[2]-.024),.295,34,14],[393.4,...rw(-.550,.375,-1.496),...rw(PGP[0],PGP[1],PGP[2]-.027),.243,34,14]")
# de kleine taferelen staan achter de schriften op tafel
z=R(z,"[406.6,...rd(1.045,.715,-.085),...rd(1.00,.535,-.515),.46,36,12],[408.3,...rd(1.08,.695,-.100),...rd(1.01,.535,-.515),.45,36,12],[409.0,...rd(1.47,.715,-.095),...rd(1.44,.530,-.515),.46,36,12],[409.85,...rd(1.53,.705,-.100),...rd(1.46,.530,-.515),.45,36,12],[410.6,...rd(1.93,.755,-.075),...rd(1.885,.575,-.530),.50,36,12],[411.6,...rd(1.985,.74,-.085),...rd(1.89,.580,-.530),.49,36,12]",
 "[406.6,...rd(1.045,.735,-.150),...rd(1.00,.535,-.640),.54,36,12],[408.3,...rd(1.08,.715,-.165),...rd(1.01,.535,-.645),.53,36,12],[409.0,...rd(1.47,.735,-.170),...rd(1.44,.515,-.655),.55,36,12],[409.85,...rd(1.53,.725,-.180),...rd(1.455,.515,-.660),.54,36,12],[410.6,...rd(1.90,.775,-.130),...rd(1.815,.580,-.645),.58,36,12],[411.6,...rd(1.955,.76,-.140),...rd(1.820,.585,-.645),.57,36,12]")
z=R(z,"mini={k6:0,k5:1,k7:2}","mini={k6:0,k5:1}");z=R(z,"f.scale.setScalar(.150);f.position.set(...[[.018,.0005,.022],[-.012,.0015,0],[.004,.0005,.012]][mini[n]]);","f.scale.setScalar(mini[n]?.140:.122);f.position.set(...[[.020,.0005,.020],[-.012,.0015,0]][mini[n]]);")
z=R(z,"K8.k7.hoofd.rotation.set(0,.05*Math.sin(t),-.55*ss(t,410.2,411.0))}","}")
# de klas aan het slot: kinderen vooraan, wat kleiner, en ze kijken op
z=R(z,"else{RM.add(f);f.scale.setScalar(1);const q=w==2?f.p2:f.p1;","else{RM.add(f);f.scale.setScalar(w==2?.86:1);const q=w==2?f.p2:f.p1;")
z=R(z,"KI3.forEach(f=>f.visible=v4);","KI3.forEach((f,i)=>{f.visible=v4;const e_=t>445.7;if(f.e_!==e_){f.e_=e_;f.position.set(...(e_?[[3.17,0,-1.80],[4.93,0,-1.76]][i]:[[6.10,0,-2.52],[6.30,0,-3.05]][i]));f.rotation.y=kz+(e_?[.10,-.12][i]:[.55,.45][i])}});")
z=R(z,"(f.info.greep.R[1]>.35?-.10:-.30)+.02*A(.7,q),ss(t,448.0,448.7))","mix(f.info.greep.R[1]>.35?-.10:-.26,.03,ss(t,448.15+.55*((i*.37)%1),448.75+.55*((i*.37)%1)))+.02*A(.7,q),ss(t,447.2,447.9))")
z=R(z,"KI3.forEach((f,i)=>{f.hoofd.rotation.set(.06*Math.sin(t*.5+i),(i?.25:-.25)+.16*Math.sin(t*.6+i*3),.04*Math.sin(t*.8+i))});","KI3.forEach((f,i)=>{const e_=t>445.7;f.hoofd.rotation.set(.06*Math.sin(t*.5+i)*(e_?.4:1),e_?(i?-.10:.10)+.06*Math.sin(t*.6+i*3):(i?.25:-.25)+.16*Math.sin(t*.6+i*3),(e_?mix(-.18,.02,ss(t,448.2+.3*i,448.8+.3*i)):0)+.04*Math.sin(t*.8+i))});")
# de brief: korter citaat, en de laatste zin op tijd af
z=R(z,"const TQ=[417.6,418.75,421.35,423.2,424.35,425.95,426.45];BR_R.forEach((r,i)=>{r.schrijf(cl((t-TQ[i])/[1.1,1.5,1.4,1.1,1.1,.5,.45][i]))});const s=Math.max(0,t-421.55);KET.zet(.10*s+.20*s*s);","const TQ=[417.6,418.75,421.35,423.25,425.05,425.75];BR_R.forEach((r,i)=>{r.schrijf(cl((t-TQ[i])/[1.1,1.5,1.15,1.35,.75,.45][i]))});const s=Math.max(0,t-421.35);KET.zet(.16*s+.27*s*s);")
z=R(z,"[424.4,...rd(3.868,.840,-1.44),...rd(3.87,.385,-1.875),.63,35,13],[426.9,...rd(3.870,.815,-1.37),...rd(3.87,.385,-1.795),.605,35,13],[427.65,...rd(4.55,1.02,-.55),...rd(5.25,.92,-1.6),1.25,37,10],[428.4,...rd(5.40,1.12,-.02),...rd(5.60,1.08,-1.45),1.42,37,9],[429.3,","[424.4,...rd(3.868,.840,-1.44),...rd(3.87,.385,-1.880),.63,35,13],[427.05,...rd(3.870,.812,-1.39),...rd(3.87,.385,-1.815),.605,35,13],[427.95,...rd(4.62,1.03,-.50),...rd(5.28,.92,-1.6),1.25,37,10],[428.65,...rd(5.40,1.12,-.02),...rd(5.60,1.08,-1.45),1.42,37,9],[429.4,")
z=R(z,"s5(t,427.75,428.95):1-s5(t,431.35,432.65)","s5(t,428.00,429.10):1-s5(t,431.35,432.65)");z=R(z,"VL.zet(s5(t,427.75,428.95));","VL.zet(s5(t,428.00,429.10));if(STAD[2])STAD[2].zet(ss(t,428.5,429.0));")
z=R(z,"EF.visible=RA4.visible=BK7.visible=v4;","RA4.visible=BK7.visible=v4;EF.visible=t>432.05;")
# Effendi schrijft rustig: de onderkant van het vel blijft leeg en zijn hand blijft bij de pen
z=R(z,"const k=cl((t-434.2)/7.2);SCHR.k.value=k;","const k=cl((t-434.2)/7.2)*.56;SCHR.k.value=k;")
z=R(z,"map:'plm',van:10745,tot:10842,exp:1.02}","map:'plm2',van:10745,tot:10842,exp:1.02,ruim:1.32}")
open(p+'moskee_za.js','w').write(z)
k=open(p+'doorkijk.js').read()
k=R(k,"export function doorkijk({cam,ts,dist,map,van,tot,exp=1}){","export function doorkijk({cam,ts,dist,map,van,tot,exp=1,ruim=1}){");k=R(k,"hh=dist*Math.tan(c.fov*Math.PI/360),","hh=dist*Math.tan(c.fov*Math.PI/360)*ruim,");open(p+'doorkijk.js','w').write(k)
e=open(p+'kern.js').read()
e=R(e,"cam.fov=c.fov;cam.near=","cam.fov=RUIM_==1?c.fov:2*Math.atan(Math.tan(c.fov*Math.PI/360)*RUIM_)*180/Math.PI;cam.near=");e=R(e,"export let NU=null;","const RUIM_=+(window.VRAAG?.get('ruim')||1);export let NU=null;")
open(p+'kern.js','w').write(e)
