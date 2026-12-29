// Drie voorwerpen die de drie proeven dragen: kanon, gevelsteen met jaartal, brug met poort. Eerste proef, nog aan te passen aan het brononderzoek.
import * as T from 'three';
const M=o=>new T.MeshStandardMaterial({roughness:.8,metalness:0,...o});
function ruis(w,h,f){const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d');f(g,w,h);const t=new T.CanvasTexture(c);t.anisotropy=8;return t}
const korrel=(g,w,h,n,a,kl)=>{for(let i=0;i<n;i++){g.fillStyle=`rgba(${kl},${Math.random()*a})`;const s=1+Math.random()*3;g.fillRect(Math.random()*w,Math.random()*h,s,s)}};
const add=(p,g,m)=>{const o=new T.Mesh(g,m);o.castShadow=o.receiveShadow=true;p.add(o);return o};
export function kanon(){const G=new T.Group(),bump=ruis(256,256,(g,w,h)=>{g.fillStyle='#777';g.fillRect(0,0,w,h);korrel(g,w,h,5000,.5,'255,255,255');korrel(g,w,h,5000,.5,'0,0,0')});bump.wrapS=bump.wrapT=T.RepeatWrapping;bump.repeat.set(3,6);
 const ijzer=M({color:0x24211e,metalness:.75,roughness:.48,bumpMap:bump,bumpScale:.6}),hout=M({color:0x5b3519,roughness:.72,bumpMap:bump,bumpScale:1.2}),band=M({color:0x15130f,metalness:.6,roughness:.5});
 const P=[[0,0],[.03,.004],[.04,.022],[.034,.04],[.02,.052],[.05,.06],[.079,.066],[.081,.082],[.073,.088],[.071,.20],[.076,.205],[.076,.222],[.068,.228],[.064,.40],[.07,.405],[.07,.42],[.061,.426],[.056,.62],[.061,.625],[.061,.64],[.053,.646],[.044,.93],[.05,.945],[.056,.965],[.052,.99],[.046,1.0],[.024,1.0],[.024,.9]].map(q=>new T.Vector2(q[0],q[1]));
 const loop=new T.Group();const b=add(loop,new T.LatheGeometry(P,40),ijzer);b.rotation.z=-Math.PI/2;b.position.x=-.44;add(loop,new T.CylinderGeometry(.024,.024,.25,16),ijzer).rotation.x=Math.PI/2;loop.position.set(.44,.2,0);loop.rotation.z=.05;G.add(loop);
 const s=new T.Shape();[[0,0],[.62,0],[.62,.2],[.40,.2],[.40,.165],[.27,.165],[.27,.125],[.14,.125],[.14,.085],[0,.085]].forEach((q,i)=>i?s.lineTo(q[0],q[1]):s.moveTo(q[0],q[1]));
 for(const z of [-.105,.07]){const c=add(G,new T.ExtrudeGeometry(s,{depth:.035,bevelEnabled:true,bevelSize:.004,bevelThickness:.004,bevelSegments:1}),hout);c.position.set(0,.045,z)}
 add(G,new T.BoxGeometry(.56,.03,.2),hout).position.set(.31,.06,0);for(const x of [.12,.5]){add(G,new T.BoxGeometry(.07,.05,.34),hout).position.set(x,.055,0);for(const z of [-.17,.17]){const w=add(G,new T.CylinderGeometry(.058,.058,.04,24),hout);w.rotation.x=Math.PI/2;w.position.set(x,.058,z);const n=add(G,new T.CylinderGeometry(.018,.018,.05,10),band);n.rotation.x=Math.PI/2;n.position.set(x,.058,z)}}
 for(const z of [-.088,.088])add(G,new T.BoxGeometry(.06,.012,.04),band).position.set(.44,.252,z);
 G.position.x=-.3;const R=new T.Group();R.add(G);return R}
export function steen(d){const W=1024,H=660,plaat=(g,vul,cijfer)=>{g.fillStyle=vul;g.fillRect(W*.2,H*.36,W*.6,H*.3);g.fillStyle=cijfer;g.font='bold 168px Georgia, "Times New Roman", serif';g.textAlign='center';g.textBaseline='middle';g.fillText('1 6 3 9',W/2,H*.515)};
 const kleur=ruis(W,H,(g,w,h)=>{g.fillStyle='#d9d2c1';g.fillRect(0,0,w,h);for(let i=0;i<70;i++){g.fillStyle=`rgba(${100+Math.random()*60},${90+Math.random()*50},${70+Math.random()*40},${.03+Math.random()*.06})`;g.beginPath();g.ellipse(Math.random()*w,Math.random()*h,40+Math.random()*160,20+Math.random()*90,Math.random()*3,0,7);g.fill()}korrel(g,w,h,22000,.2,'60,50,40');plaat(g,'#b7a37c','#3a2c1c');g.strokeStyle='rgba(60,45,30,.6)';g.lineWidth=5;g.strokeRect(W*.2,H*.36,W*.6,H*.3);korrel(g,w,h,14000,.2,'255,250,240');g.strokeStyle='rgba(70,60,50,.3)';g.lineWidth=2;for(let i=0;i<6;i++){g.beginPath();let x=Math.random()*w,y=Math.random()*h;g.moveTo(x,y);for(let k=0;k<6;k++){x+=(Math.random()-.5)*160;y+=(Math.random()-.3)*110;g.lineTo(x,y)}g.stroke()}});kleur.colorSpace=T.SRGBColorSpace;
 const bump=ruis(W,H,(g,w,h)=>{g.fillStyle='#707070';g.fillRect(0,0,w,h);korrel(g,w,h,30000,.5,'255,255,255');korrel(g,w,h,30000,.5,'0,0,0');plaat(g,'#a0a0a0','#101010')});
 const s=new T.Shape(),pt=[[-.80,-.50],[.74,-.52],[.83,-.18],[.70,.10],[.78,.34],[.42,.52],[.10,.44],[-.22,.55],[-.62,.40],[-.84,.12],[-.74,-.16]];pt.forEach((q,i)=>i?s.lineTo(q[0],q[1]):s.moveTo(q[0],q[1]));
 const g=new T.ExtrudeGeometry(s,{depth:.13,bevelEnabled:true,bevelSize:.012,bevelThickness:.012,bevelSegments:2});const uv=g.attributes.uv,p=g.attributes.position;for(let i=0;i<uv.count;i++)uv.setXY(i,(p.getX(i)+.84)/1.68,(p.getY(i)+.52)/1.08);
 const rand=M({color:0x8d8676,roughness:.95,bumpMap:bump,bumpScale:2}),voor=M({map:kleur,bumpMap:bump,bumpScale:5,roughness:.92});const G=new T.Group(),m=add(G,g,[voor,rand]);m.rotation.x=-Math.PI/2+.16;m.position.set(0,.12,.05);const PU=[];
 const puin=M({color:0x9a917f,roughness:.95});for(let i=0;i<9;i++){const k=add(G,new T.DodecahedronGeometry(.03+Math.random()*.05,0),puin);k.position.set((Math.random()-.5)*1.9,.03,.55+Math.random()*.25);k.rotation.set(Math.random()*3,Math.random()*3,0);PU.push(k)}
 if(d&&d.op)G.userData.zet=t=>{const k=ss(t,d.op[0],d.op[1])*(1-ss(t,d.neer[0],d.neer[1])),boog=Math.sin(Math.PI*k)*.35;m.rotation.x=(-Math.PI/2+.16)*(1-k);m.position.set(0,.12+(d.doel[0]-.12)*k+boog,.05+(d.doel[1]-.05)*k);for(const p of PU)p.visible=k<.05};return G}
export function brug(){const G=new T.Group(),bump=ruis(256,256,(g,w,h)=>{g.fillStyle='#777';g.fillRect(0,0,w,h);korrel(g,w,h,6000,.5,'255,255,255');korrel(g,w,h,6000,.5,'0,0,0')});bump.wrapS=bump.wrapT=T.RepeatWrapping;bump.repeat.set(4,2);
 const st=M({color:0x9c9484,roughness:.95,bumpMap:bump,bumpScale:1.5}),hout=M({color:0x3a2414,roughness:.7,bumpMap:bump,bumpScale:1}),pleister=M({color:0xd8d2c2,roughness:.9,bumpMap:bump,bumpScale:.6}),pan=M({color:0x2b2b2e,roughness:.6,bumpMap:bump,bumpScale:1}),water=M({color:0x1e3540,roughness:.15,metalness:.2});
 add(G,new T.BoxGeometry(1.5,.01,.9),water).position.set(0,.006,0);
 // brug: licht gebogen dek op twee pijlers
 const s=new T.Shape();s.moveTo(-.55,0);s.lineTo(-.55,.13);s.quadraticCurveTo(0,.2,.55,.13);s.lineTo(.55,0);s.lineTo(.36,0);s.quadraticCurveTo(0,.17,-.36,0);s.lineTo(-.55,0);const dek=add(G,new T.ExtrudeGeometry(s,{depth:.3,bevelEnabled:false}),st);dek.position.set(0,.01,-.15);
 for(const z of [-.16,.16]){const l=new T.Shape();l.moveTo(-.55,.13);l.quadraticCurveTo(0,.2,.55,.13);l.lineTo(.55,.19);l.quadraticCurveTo(0,.26,-.55,.19);l.lineTo(-.55,.13);add(G,new T.ExtrudeGeometry(l,{depth:.025,bevelEnabled:false}),st).position.set(0,.01,z-.0125)}
 // oevers
 add(G,new T.BoxGeometry(.3,.14,.9),st).position.set(-.7,.07,0);add(G,new T.BoxGeometry(.3,.14,.9),st).position.set(.7,.07,0);
 // poort aan de eilandkant: twee stijlen, dichte deuren, pannendak, muur
 const p=new T.Group();for(const z of [-.17,.17]){add(p,new T.BoxGeometry(.05,.46,.05),hout).position.set(0,.23,z)}add(p,new T.BoxGeometry(.06,.05,.46),hout).position.set(0,.46,0);add(p,new T.BoxGeometry(.05,.04,.4),hout).position.set(0,.37,0);
 for(const z of [-.082,.082]){add(p,new T.BoxGeometry(.022,.33,.158),hout).position.set(0,.19,z);for(const y of [.08,.19,.30])add(p,new T.BoxGeometry(.028,.018,.15),M({color:0x17120e,metalness:.5,roughness:.5})).position.set(0,y,z)}
 for(const k of [-1,1]){const d=add(p,new T.BoxGeometry(.2,.02,.56),pan);d.position.set(k*.085,.53,0);d.rotation.z=-k*.5}add(p,new T.BoxGeometry(.03,.03,.58),pan).position.set(0,.58,0);
 for(const z of [-.36,.36]){add(p,new T.BoxGeometry(.06,.3,.34),pleister).position.set(0,.15,z);const c=add(p,new T.BoxGeometry(.11,.03,.36),pan);c.position.set(0,.31,z)}
 p.position.set(-.62,.14,0);G.add(p);return G}

const ss=(x,a,b)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)},rnd=n=>{const x=Math.sin(n*127.1+311.7)*43758.5453;return x-Math.floor(x)};
// 74 pionnen: ze komen neer, 61 vallen om, 13 schuiven weg. d = {in, val:[a,b], weg:[a,b], naar:[dx,dz]}
export function pionnen(d){const N=74,K=15,sp=.118,G=new T.Group(),P=[[0,0],[.036,0],[.038,.012],[.023,.03],[.016,.092],[.027,.106],[.031,.128],[.022,.152],[0,.16]].map(q=>new T.Vector2(q[0],q[1]));
 const m=new T.InstancedMesh(new T.LatheGeometry(P,18),M({color:0xffffff,roughness:.55}),N);m.castShadow=m.receiveShadow=true;G.add(m);const o=new T.Object3D(),kl=new T.Color();
 const I=[...Array(N).keys()].map(i=>{const k=i%K,r=Math.floor(i/K);return {x:(k-(K-1)/2)*sp+(rnd(i)-.5)*.012,z:(r-2)*sp+(rnd(i+9)-.5)*.012,blijft:i%K<2||(i%K==2&&r<3),r1:rnd(i+40),r2:rnd(i+80),r3:rnd(i+120)}});
 I.forEach((p,i)=>{kl.setHSL(.085,.42,.42+.12*p.r3);m.setColorAt(i,kl)});
 G.userData.zet=t=>{I.forEach((p,i)=>{const a=ss(t,d.in+p.r1*.9,d.in+p.r1*.9+.28);let x=p.x,y=(1-a)*.5,z=p.z,rx=0,rz=0,s=a>0?1:0;
   if(!p.blijft){const t0=d.val[0]+p.r2*(d.val[1]-d.val[0]-.5),f=ss(t,t0,t0+.5),h=f*1.52,az=p.r3*6.283;rx=Math.cos(az)*h;rz=Math.sin(az)*h;y+=f*.03}
   else{const g=ss(t,d.weg[0]+p.r2*.8,d.weg[1]-.6+p.r2*.6);x+=d.naar[0]*g;z+=d.naar[1]*g}
   o.position.set(x,y,z);o.rotation.set(rx,0,rz);o.scale.setScalar(s);o.updateMatrix();m.setMatrixAt(i,o.matrix)});m.instanceMatrix.needsUpdate=true};
 G.userData.zet(-9);return G}
// rook: zachte vlekken die uit de loop komen en wegdrijven
const rooktex=(()=>{let t;return ()=>t||(t=ruis(128,128,(g,w,h)=>{const r=g.createRadialGradient(64,64,2,64,64,62);r.addColorStop(0,'rgba(255,255,255,1)');r.addColorStop(.5,'rgba(255,255,255,.45)');r.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=r;g.fillRect(0,0,w,h)}))})();
export function vuur(R,d){const mond=new T.Vector3(.72,.235,0),S=[],sch=d.schot||[];sch.forEach((t0,k)=>{for(let i=0;i<46;i++){const sp=new T.Sprite(new T.SpriteMaterial({map:rooktex(),color:new T.Color(.46,.42,.37),transparent:true,depthWrite:false,opacity:0}));sp.renderOrder=6;R.add(sp);S.push({sp,t0:t0+rnd(i+k*50)*.12,a:rnd(i+k*50+1),b:rnd(i+k*50+2),c:rnd(i+k*50+3)})}});
 const fl=new T.Sprite(new T.SpriteMaterial({map:rooktex(),color:new T.Color(6,3.2,1.2),transparent:true,depthWrite:false,opacity:0,blending:T.AdditiveBlending}));fl.position.copy(mond).add(new T.Vector3(.08,0,0));fl.renderOrder=7;R.add(fl);const G=R.children[0];
 const x0=G.position.x;R.userData.zet=t=>{let rec=0,vl=0;for(const t0 of sch){const q=t-t0;if(q>=0&&q<2.4)rec+=.11*Math.exp(-q*2.0)*(1-Math.exp(-q*45));if(q>=0&&q<.12)vl=Math.max(vl,1-q/.12)}G.position.x=x0-rec;fl.material.opacity=vl;fl.scale.setScalar(.28+.3*vl);
  for(const p of S){const q=t-p.t0;if(q<0||q>9){p.sp.material.opacity=0;continue}const v=1.5+1.2*p.a,ds=v*(1-Math.exp(-q*1.5))/1.5;p.sp.position.set(mond.x+ds*(.55+.6*p.b),mond.y+(p.a-.4)*.3*ds+.07*q*(.5+p.c),(p.c-.5)*.75*ds+.04*q*(p.a-.3));const s=.07+.5*(1-Math.exp(-q*.7))*(.5+.9*p.c);p.sp.scale.set(s,s,1);p.sp.material.opacity=.3*Math.exp(-q*.42)*ss(q,0,.06)*(.5+.5*p.a)}};return R}
// pakhuis: muren van blokken, balken en pannen komen neer en worden later weer weggehaald. d = {bouw:[a,b], sloop:[a,b]}
export function pakhuis(d){const G=new T.Group(),B=1.3,L=4.2,Hm=.86,Hd=.46,bw=.15,bh=.078,dk=.06,blok=[],hout=[],pan=[];
 const rijen=Math.round(Hm/bh);for(let r=0;r<rijen;r++){const y=bh*(r+.5),off=(r%2)*bw/2;
  for(let x=-B/2+bw/2-off;x<B/2;x+=bw){const xx=Math.min(B/2-bw/2,Math.max(-B/2+bw/2,x));for(const z of [L/2,-L/2])blok.push({p:[xx,y,z-Math.sign(z)*dk/2],s:[bw*.98,bh*.96,dk],v:r,deur:z>0&&Math.abs(xx)<.14&&y<.32})}
  for(let z=-L/2+bw/2+off;z<L/2;z+=bw){const zz=Math.min(L/2-bw,Math.max(-L/2+bw,z));for(const x of [B/2,-B/2])blok.push({p:[x-Math.sign(x)*dk/2,y,zz],s:[dk,bh*.96,bw*.98],v:r})}}
 const gr=Math.round(Hd/bh);for(let r=0;r<gr;r++){const y=Hm+bh*(r+.5),half=B/2*(1-(r+.5)/gr);for(let x=-half+bw/2;x<half;x+=bw)for(const z of [L/2,-L/2])blok.push({p:[Math.min(half-bw/2,x),y,z-Math.sign(z)*dk/2],s:[bw*.98,bh*.96,dk],v:rijen+r})}
 const hel=Math.atan2(Hd,B/2),sl=Math.hypot(Hd,B/2);for(let z=-L/2+.12;z<=L/2-.1;z+=.3){hout.push({p:[0,Hm+.01,z],s:[B,.05,.05],r:[0,0,0],v:rijen+gr});for(const k of [-1,1])hout.push({p:[k*B/4,Hm+Hd/2,z],s:[sl,.045,.045],r:[0,0,-k*hel],v:rijen+gr+1})}hout.push({p:[0,Hm+Hd,0],s:[.05,.05,L],r:[0,0,0],v:rijen+gr+2});
 const tn=Math.round(sl/.1);for(let z=-L/2-.04;z<L/2+.05;z+=.13)for(let i=0;i<=tn;i++)for(const k of [-1,1]){const u=(i+.5)/(tn+1);pan.push({p:[k*(B/2+.06)*(1-u),Hm+.045+Hd*u*1.0+.0,z],s:[.115,.022,.128],r:[0,0,-k*hel],v:rijen+gr+3+(1-u)*2})}
 const Vmax=rijen+gr+6,maak=(A,geo,mm)=>{const m=new T.InstancedMesh(geo,mm,A.length);m.castShadow=m.receiveShadow=true;G.add(m);const kl=new T.Color();A.forEach((q,i)=>{q.k=rnd(i*3.1+A.length);if(mm.userData.h!==undefined){kl.setHSL(mm.userData.h,mm.userData.s,mm.userData.l+.09*(q.k-.5));m.setColorAt(i,kl)}});return m};
 const ms=M({color:0xffffff,roughness:.95});ms.userData={h:.105,s:.2,l:.66};const mh=M({color:0xffffff,roughness:.75});mh.userData={h:.07,s:.5,l:.2};const mp=M({color:0xffffff,roughness:.6});mp.userData={h:.03,s:.12,l:.2};
 const blokken=blok.filter(q=>!q.deur),sets=[[blokken,maak(blokken,new T.BoxGeometry(1,1,1),ms)],[hout,maak(hout,new T.BoxGeometry(1,1,1),mh)],[pan,maak(pan,new T.BoxGeometry(1,1,1),mp)]];
 const deur=new T.Mesh(new T.BoxGeometry(.27,.3,.03),M({color:0x2c1a0e,roughness:.7}));deur.position.set(0,.15,L/2-.045);G.add(deur);
 const lamp=new T.SpotLight(new T.Color(1,.86,.66),0,9,.7,.9,2);lamp.position.set(-1.2,1.7,L/2+2.3);lamp.target.position.set(0,.75,L/2);G.add(lamp,lamp.target);
 const o=new T.Object3D();G.userData.zet=t=>{const zichtbaar=t>d.bouw[0]-.2&&t<d.sloop[1]+.6;G.visible=zichtbaar;lamp.intensity=6*ss(t,d.bouw[0],d.bouw[0]+2)*(1-ss(t,d.sloop[1]-1,d.sloop[1]+.5));lamp.visible=lamp.intensity>.01;if(!zichtbaar)return;deur.visible=t>d.bouw[0]+1.2&&t<d.sloop[1]-.8;
  for(const [A,m] of sets){A.forEach((q,i)=>{const tb=d.bouw[0]+(q.v+q.k*.9)/Vmax*(d.bouw[1]-d.bouw[0]-.4),a=ss(t,tb,tb+.38),ts=d.sloop[0]+(Vmax-q.v+q.k*.9)/Vmax*(d.sloop[1]-d.sloop[0]-.5),w=ss(t,ts,ts+.5);
   o.position.set(q.p[0],q.p[1]+(1-a)*.7+w*.45,q.p[2]);o.rotation.set(q.r?q.r[0]:0,q.r?q.r[1]:0,q.r?q.r[2]:0);const s=(a>0?1:0)*(1-w);o.scale.set(q.s[0]*s,q.s[1]*s,q.s[2]*s);o.updateMatrix();m.setMatrixAt(i,o.matrix)});m.instanceMatrix.needsUpdate=true}};
 G.userData.gevel=[0,Hm*.86,L/2+.035];G.userData.zet(-9);return G}
export function poort(d){const G=new T.Group(),hout=M({color:0x231910,roughness:.75}),pan=M({color:0x22242b,roughness:.55}),wit=M({color:0xd9d4c6,roughness:.9}),licht=M({color:0xc9b48c,roughness:.7,emissive:0x3a2e1c}),ijz=M({color:0x15110d,metalness:.5,roughness:.5});
 for(const k of [-1,1]){add(G,new T.BoxGeometry(.115,.115,.09),hout).position.set(k*.1125,.0575,0)}add(G,new T.BoxGeometry(.11,.03,.09),hout).position.set(0,.1,0);
 for(let i=0;i<6;i++)add(G,new T.BoxGeometry(.006,.04,.004),wit).position.set(-.15+i*.015,.065,.047);add(G,new T.BoxGeometry(.09,.005,.004),wit).position.set(-.1125,.045,.047);
 const D=[];for(const k of [-1,1]){const sch=new T.Group();sch.position.set(k*.055,0,.03);const bl=add(sch,new T.BoxGeometry(.054,.084,.008),licht);bl.position.set(-k*.0275,.043,0);for(const y of [.018,.043,.068])for(const x of [.012,.027,.042])add(sch,new T.BoxGeometry(.006,.006,.004),ijz).position.set(-k*x,y,.005);G.add(sch);D.push([sch,k])}
 for(const k of [-1,1]){const dk=add(G,new T.BoxGeometry(.42,.012,.1),pan);dk.position.set(0,.142,k*.042);dk.rotation.x=k*.5}add(G,new T.BoxGeometry(.43,.012,.016),wit).position.set(0,.168,0);for(const x of [-.21,.21])add(G,new T.BoxGeometry(.012,.014,.17),wit).position.set(x,.147,0);
 const w=new T.Group();add(w,new T.CylinderGeometry(.008,.011,.034,10),M({color:0x2b3f66,roughness:.8})).position.y=.017;add(w,new T.SphereGeometry(.007,10,8),M({color:0xc9a27a,roughness:.8})).position.y=.041;w.position.set(-.085,0,.06);G.add(w);
 G.userData.zet=t=>{const k=ss(t,d.open[0],d.open[1]);for(const [sch,s] of D)sch.rotation.y=s*k*1.8};G.userData.zet(-9);return G}
export const HELD={kanon,steen,brug,pionnen,pakhuis,poort};
