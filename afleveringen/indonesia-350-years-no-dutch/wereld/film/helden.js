// Voorwerpen voor de Indonesie-film. Alles hier is nagebouwd en staat in beeld als "illustrative".
import * as T from 'three';
const M=o=>new T.MeshStandardMaterial({roughness:.8,metalness:0,...o});
const ss=(x,a,b)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)},cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const rnd=i=>{const x=Math.sin(i*127.1+311.7)*43758.5453;return x-Math.floor(x)};
function doek(w,h,f,srgb=0){const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d');f(g,w,h);const t=new T.CanvasTexture(c);t.anisotropy=8;if(srgb)t.colorSpace=T.SRGBColorSpace;return t}
const korrel=(g,w,h,n,a,kl)=>{for(let i=0;i<n;i++){g.fillStyle=`rgba(${kl},${Math.random()*a})`;const s=1+Math.random()*3;g.fillRect(Math.random()*w,Math.random()*h,s,s)}};
const add=(p,g,m)=>{const o=new T.Mesh(g,m);o.castShadow=o.receiveShadow=true;p.add(o);return o};
const ruw=()=>{const t=doek(256,256,(g,w,h)=>{g.fillStyle='#777';g.fillRect(0,0,w,h);korrel(g,w,h,6000,.5,'255,255,255');korrel(g,w,h,6000,.5,'0,0,0')});t.wrapS=t.wrapT=T.RepeatWrapping;return t};
const nerf=(kl='#6b4423',n=260)=>{const t=doek(512,128,(g,w,h)=>{g.fillStyle=kl;g.fillRect(0,0,w,h);for(let i=0;i<n;i++){g.strokeStyle=`rgba(${Math.random()<.5?'20,10,4':'220,170,110'},${.05+Math.random()*.16})`;g.lineWidth=.6+Math.random()*1.6;const y=Math.random()*h;g.beginPath();g.moveTo(0,y);g.bezierCurveTo(w*.3,y+(Math.random()-.5)*9,w*.6,y+(Math.random()-.5)*9,w,y+(Math.random()-.5)*6);g.stroke()}},1);t.wrapS=t.wrapT=T.RepeatWrapping;return t};
const papier=(kl='#e9dcbd')=>doek(256,256,(g,w,h)=>{g.fillStyle=kl;g.fillRect(0,0,w,h);korrel(g,w,h,2600,.10,'90,60,20');korrel(g,w,h,1600,.12,'255,250,235')},1);
export const vuur=()=>{};

// ---------- duizend pionnen die precies Java vullen. d = {op:[[a,b],..], neer:[[a,b],..], bij:[X,Z], stap:t}
const PP=[[0,0],[.036,0],[.038,.012],[.023,.03],[.016,.092],[.027,.106],[.031,.128],[.022,.152],[0,.16]].map(q=>new T.Vector2(q[0]*.72,q[1]*.72));
export async function pionnen(d){const J=await (await fetch('tex/pionnen.json')).json(),P=J.p,N=P.length,G=new T.Group(),geo=new T.LatheGeometry(PP,14),H=.118;
 // de drie die blijven staan: het dichtst bij d.bij
 const na=(x,z,n)=>P.map((p,i)=>[Math.hypot(p[0]-x,p[1]-z),i]).sort((a,b)=>a[0]-b[0]).slice(0,n).map(q=>q[1]),c0=na(d.bij[0],d.bij[1],1)[0],vol=na(P[c0][0],P[c0][1],3).sort((a,b)=>P[a][0]-P[b][0]),D3=new Set(vol);
 const m=new T.InstancedMesh(geo,M({color:0xffffff,roughness:.55}),N-3);m.castShadow=m.receiveShadow=true;G.add(m);const o=new T.Object3D(),kl=new T.Color(),I=[];
 P.forEach((p,i)=>{if(!D3.has(i))I.push({x:p[0],z:p[1],y:p[2]*.30+.042,f:(p[0]-P[0][0])/(P[N-1][0]-P[0][0]),r1:rnd(i),r2:rnd(i+50)})});
 I.forEach((p,i)=>{kl.setHSL(.085,.40,.40+.12*p.r2);m.setColorAt(i,kl)});
 const lm=M({color:0xd9b27c,roughness:.5,emissive:0xff8a30,emissiveIntensity:0}),L3=vol.map(i=>{const q=add(G,geo,lm);q.userData.p=P[i];return q}),licht=new T.PointLight(new T.Color(1,.72,.42),0,2.2,2);G.add(licht);
 const cyc=(t,f,r)=>{let v=0;for(let k=0;k<d.op.length;k++){const a=d.op[k],b=d.neer[k],u=ss(t,a[0]+(a[1]-a[0]-.5)*f,a[0]+(a[1]-a[0]-.5)*f+.5),w=b?ss(t,b[0]+(b[1]-b[0]-.6)*r,b[0]+(b[1]-b[0]-.6)*r+.6):0;v=Math.max(v,u*(1-w))}return v};
 G.userData.zet=t=>{I.forEach((p,i)=>{const v=cyc(t,p.f*.85+p.r1*.15,p.r1);o.position.set(p.x,p.y-(1-v)*H,p.z);o.scale.setScalar(v>.002?1:0);o.rotation.set(0,p.r2*6.28,0);o.updateMatrix();m.setMatrixAt(i,o.matrix)});m.instanceMatrix.needsUpdate=true;
  const a=d.op[0],v3=ss(t,a[0]+(a[1]-a[0]-.5)*.5,a[0]+(a[1]-a[0]-.5)*.5+.5),alleen=d.neer[0]?ss(t,d.neer[0][0],d.neer[0][1]):0,st=d.stap?ss(t,d.stap,d.stap+1.1):0;
  L3.forEach((q,k)=>{const p=q.userData.p;q.position.set(p[0],p[2]*.30+.042-(1-v3)*H,p[1]+(k==1?st*.16:0));q.scale.setScalar(v3>.002?1:0)});lm.emissiveIntensity=.10*alleen;const c=L3[1].position;licht.position.set(c.x-.1,c.y+.6,c.z+.35);licht.intensity=.55*alleen};
 G.userData.drie=L3;return G}

// ---------- de hoed van 1641, op een houten standaard, met het briefje. d = {brief:t, af:[a,b]}
export function hoed(d){const G=new T.Group(),bump=ruw();bump.repeat.set(6,3);
 const vilt=M({color:0x1a120c,roughness:.96,bumpMap:bump,bumpScale:1.4,side:T.DoubleSide}),band=M({color:0x4a2c12,roughness:.7}),koper=M({color:0xb8862f,roughness:.35,metalness:.7}),hout=M({map:nerf('#5c3a1e'),roughness:.6});
 // standaard
 const st=new T.Group();add(st,new T.LatheGeometry([[0,0],[.17,0],[.18,.02],[.12,.045],[.05,.06],[.035,.10],[.035,.26],[.06,.285],[.13,.30],[.165,.34],[.15,.40],[.08,.44],[0,.45]].map(q=>new T.Vector2(...q)),28),hout);G.add(st);
 // hoed: brede rand, hoge bol
 const h=new T.Group(),lg=new T.LatheGeometry([[.58,.012],[.56,.0],[.40,.012],[.25,.03],[.220,.045],[.214,.08],[.196,.25],[.178,.33],[.15,.368],[.09,.388],[0,.394]].map(q=>new T.Vector2(...q)),56),pa=lg.attributes.position;
 for(let i=0;i<pa.count;i++){const x=pa.getX(i),y=pa.getY(i),z=pa.getZ(i),r=Math.hypot(x,z),th=Math.atan2(z,x),k=cl((r-.22)/.36);pa.setY(i,y+k*k*(.075*Math.sin(th*2+.7)+.03*Math.sin(th*3+2.)))}lg.computeVertexNormals();add(h,lg,vilt);
 const bd=add(h,new T.CylinderGeometry(.216,.221,.05,48,1,true),band);bd.position.y=.075;const gs=add(h,new T.BoxGeometry(.012,.06,.07),koper);gs.position.set(.222,.075,0);
 h.position.y=.02;h.rotation.set(.05,.5,-.03);const hl=new T.PointLight(new T.Color(1,.78,.52),1.2,4.5,2);hl.position.set(.5,.95,1.5);G.add(hl);const hg=new T.Group();hg.add(h);hg.position.y=.36;G.add(hg);
 // het briefje: bewijs dat de drager Nederlands spreekt
 const bt=doek(512,300,(g,w,hh)=>{g.fillStyle='#e6d6b2';g.fillRect(0,0,w,hh);korrel(g,w,hh,1500,.10,'90,60,20');g.strokeStyle='rgba(40,22,8,.78)';g.lineWidth=2.2;for(let r=0;r<5;r++){g.beginPath();let x=40;const y=62+r*44;g.moveTo(x,y);while(x<w-(r==4?210:44)){x+=9+Math.random()*9;g.lineTo(x,y+(Math.random()-.5)*9)}g.stroke()}g.fillStyle='rgba(120,20,10,.75)';g.beginPath();g.arc(w-86,hh-70,34,0,6.3);g.fill()},1);
 const br=add(G,new T.PlaneGeometry(.46,.27).rotateX(-Math.PI/2),M({map:bt,roughness:.9,side:T.DoubleSide}));br.castShadow=false;
 G.userData.zet=t=>{const b=d.brief==null?1:ss(t,d.brief,d.brief+1.2);br.position.set(.62-.36*b,.012,.30-.16*b);br.rotation.y=.5-.3*b;br.visible=d.brief==null||t>d.brief-.02;
  const a=d.af?ss(t,d.af[0],d.af[1]):0;hg.position.set(a*1.6,.36+Math.sin(Math.PI*Math.min(1,a*1.4))*.5+a*.0,-a*.9);hg.rotation.z=-a*.5;hg.visible=a<.995};
 return G}

// ---------- de meetlat van 350 jaar. d = {van:1596, tot:1946, len}
export function lat(d){const G=new T.Group(),L=d.len,n=d.tot-d.van,D=.7,hout=nerf('#a8743a',420);hout.repeat.set(L/3,1);
 add(G,new T.BoxGeometry(L,.07,D),M({map:hout,roughness:.5})).position.y=.035;
 const koper=M({color:0xb8862f,roughness:.35,metalness:.7});for(const s of [-1,1])add(G,new T.BoxGeometry(.12,.085,D+.02),koper).position.set(s*(L/2+.03),.0425,0);
 for(let k=0;k<2;k++){const t=doek(8192,Math.round(8192*D/(L/2)),(g,w,h)=>{g.clearRect(0,0,w,h);g.fillStyle='rgba(24,11,3,.95)';g.font='250px EB';g.textBaseline='alphabetic';for(let j=0;j<=n;j++){const u=j/n*2-k;if(u<-.01||u>1.01)continue;const x=u*w,y=d.van+j,gr=y%50==0||j==0||j==n,mi=y%10==0;g.fillRect(x-(gr?7:mi?4:2),0,gr?14:mi?8:4,gr?190:mi?120:66);if(gr&&(j==0||j==n||(y-d.van>25&&d.tot-y>25))){g.textAlign=j==0?'left':j==n?'right':'center';g.fillText(String(y),x+(j==0?26:j==n?-26:0),h-70)}}},1);
  const p=new T.Mesh(new T.PlaneGeometry(L/2,D).rotateX(-Math.PI/2),new T.MeshStandardMaterial({map:t,transparent:true,roughness:.6,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-4,polygonOffsetUnits:-8}));p.position.set((k-.5)*L/2,.0705,0);p.receiveShadow=true;p.renderOrder=3;G.add(p)}
 return G}

// ---------- naamkaartje dat omklapt: eerst de Nederlandse naam, dan de Indonesische. d = {nl, id, om:t}
export function kaartje(d){const G=new T.Group(),w=d.b||1.5,h=.36,pt=papier();
 const tk=s=>doek(1024,246,(g,W,H)=>{g.fillStyle='#eadcb9';g.fillRect(0,0,W,H);korrel(g,W,H,2200,.10,'90,60,20');g.strokeStyle='rgba(60,34,12,.55)';g.lineWidth=5;g.strokeRect(14,14,W-28,H-28);g.fillStyle='#1c0d04';let f=150;g.font=f+'px EB';while(g.measureText(s).width>W-110){f-=6;g.font=f+'px EB'}g.textAlign='center';g.textBaseline='middle';g.fillText(s,W/2,H/2+8)},1);
 const k=new T.Group();add(k,new T.BoxGeometry(w,.016,h),M({map:pt,roughness:.9}));
 const v=add(k,new T.PlaneGeometry(w,h).rotateX(-Math.PI/2),M({map:tk(d.nl),roughness:.88}));v.position.y=.0085;v.castShadow=false;
 const a=add(k,new T.PlaneGeometry(w,h).rotateX(-Math.PI/2),M({map:tk(d.id),roughness:.88}));a.rotation.x=Math.PI;a.position.y=-.0085;a.castShadow=false;
 k.position.y=.02;G.add(k);G.userData.zet=t=>{const f=d.om==null?0:ss(t,d.om,d.om+.75);k.rotation.x=Math.PI*f;k.position.y=.02+.30*Math.sin(Math.PI*f)};return G}

// ---------- de schooldeur in een stuk muur. d = {hoek:[[t,graden],..]}
export function deur(d){const G=new T.Group(),bump=ruw();bump.repeat.set(4,3);
 const muur=M({color:0xd8cdb6,roughness:.95,bumpMap:bump,bumpScale:1.8}),steen=M({color:0x7b3f2a,roughness:.9,bumpMap:bump,bumpScale:1.2}),hout=M({map:nerf('#7a4c24',300),roughness:.62}),ijzer=M({color:0x1c1a18,roughness:.5,metalness:.7});
 const W=2.3,Hh=1.55,Dk=.24,dw=.72,dh=1.16;
 const s=new T.Shape();s.moveTo(-W/2,0);s.lineTo(W/2,0);s.lineTo(W/2,Hh);s.lineTo(-W/2,Hh);s.lineTo(-W/2,0);const g=new T.Path();g.moveTo(-dw/2,0);g.lineTo(-dw/2,dh-.18);g.absarc(0,dh-.18-.0,dw/2,Math.PI,0,true);g.lineTo(dw/2,0);g.lineTo(-dw/2,0);s.holes.push(g);
 const mg=new T.ExtrudeGeometry(s,{depth:Dk,bevelEnabled:false,curveSegments:24});mg.translate(0,0,-Dk/2);add(G,mg,muur);
 add(G,new T.BoxGeometry(W+.08,.07,Dk+.08),steen).position.y=Hh+.035;add(G,new T.BoxGeometry(W+.04,.05,Dk+.05),steen).position.y=.025;
 // deurblad draait om de linkerpost
 const sc=new T.Group();sc.position.set(-dw/2+.01,0,Dk/2-.05);const bl=new T.Shape();bl.moveTo(0,0);bl.lineTo(dw-.02,0);bl.lineTo(dw-.02,dh-.19);bl.absarc(dw/2-.01,dh-.19,dw/2-.01,0,Math.PI,false);bl.lineTo(0,0);
 const bg=new T.ExtrudeGeometry(bl,{depth:.045,bevelEnabled:false,curveSegments:24});const uv=bg.attributes.uv;for(let i=0;i<uv.count;i++)uv.setXY(i,uv.getY(i)*1.2,uv.getX(i)*5);const blad=add(sc,bg,hout);blad.position.z=-.045;
 for(const y of [.2,.86]){const b=add(sc,new T.BoxGeometry(dw*.62,.035,.012),ijzer);b.position.set(dw*.31,y,.006)}const ring=add(sc,new T.TorusGeometry(.045,.009,8,20),ijzer);ring.position.set(dw-.14,.56,.012);
 G.add(sc);const vl=new T.PointLight(new T.Color(1,.80,.55),2.6,7,2);vl.position.set(.5,1.25,1.5);G.add(vl);const gl=new T.PointLight(new T.Color(1,.82,.55),0,7,2);gl.position.set(0,.6,-1.1);G.add(gl);
 const K=d.hoek||[[0,0]];G.userData.zet=t=>{let i=0;while(i<K.length-2&&t>=K[i+1][0])i++;const a=K[i],b=K[Math.min(i+1,K.length-1)],q=K.length>1?ss(t,a[0],b[0]):0,hk=(a[1]+(b[1]-a[1])*q)*Math.PI/180;sc.rotation.y=-hk;gl.intensity=6*cl(hk/.5)};
 return G}
export const HELD={pionnen,hoed,lat,kaartje,deur};
