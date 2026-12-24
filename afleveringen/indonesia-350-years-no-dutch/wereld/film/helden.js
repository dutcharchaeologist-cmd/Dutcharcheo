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
  const w2=d.alleen?ss(t,d.alleen,d.alleen+1.3):0;L3.forEach((q,k)=>{const p=q.userData.p,v=k==1?v3:v3*(1-w2);q.position.set(p[0],p[2]*.30+.042-(1-v)*H,p[1]+(k==1?st*.16:0));q.scale.setScalar(v>.002?1:0)});lm.emissiveIntensity=.10*alleen;const c=L3[1].position;licht.position.set(c.x-.1,c.y+.6,c.z+.35);licht.intensity=.55*alleen};
 G.userData.drie=L3;return G}

// ---------- de hoed van 1641, op een houten standaard, met het briefje. d = {brief:t, af:[a,b]}
export function hoed(d){const G=new T.Group();
 // vilt: vezels, slijtplekken, een rij steken langs de rand
 const vt=(bump)=>doek(1024,1024,(g,w,h)=>{g.fillStyle=bump?'#808080':'#2b2019';g.fillRect(0,0,w,h);
   if(!bump){for(let i=0;i<60;i++){const x=Math.random()*w,y=Math.random()*h,r=40+Math.random()*130,q=g.createRadialGradient(x,y,0,x,y,r);q.addColorStop(0,`rgba(${Math.random()<.5?'86,62,40':'12,8,5'},${.10+Math.random()*.16})`);q.addColorStop(1,'rgba(0,0,0,0)');g.fillStyle=q;g.fillRect(x-r,y-r,2*r,2*r)}
    let q=g.createLinearGradient(0,h,0,h-150);q.addColorStop(0,'rgba(120,92,62,.55)');q.addColorStop(1,'rgba(120,92,62,0)');g.fillStyle=q;g.fillRect(0,h-150,w,150);q=g.createLinearGradient(0,0,0,110);q.addColorStop(0,'rgba(110,84,58,.42)');q.addColorStop(1,'rgba(110,84,58,0)');g.fillStyle=q;g.fillRect(0,0,w,110)}
   for(let i=0;i<26000;i++){const x=Math.random()*w,y=Math.random()*h,a=Math.random()*6.283,l=3+Math.random()*9,v=Math.random();g.strokeStyle=bump?`rgba(${v<.5?'255,255,255':'0,0,0'},${.10+Math.random()*.22})`:`rgba(${v<.5?'150,118,84':'8,5,3'},${.05+Math.random()*.13})`;g.lineWidth=.7+Math.random()*.9;g.beginPath();g.moveTo(x,y);g.lineTo(x+Math.cos(a)*l,y+Math.sin(a)*l);g.stroke()}
   g.strokeStyle=bump?'rgba(255,255,255,.8)':'rgba(190,160,110,.85)';g.lineWidth=3;g.setLineDash([11,9]);g.beginPath();g.moveTo(0,h-34);g.lineTo(w,h-34);g.stroke();g.setLineDash([]);
   for(let i=0;i<26;i++){const x=Math.random()*w,y=Math.random()*h;g.strokeStyle=bump?'rgba(0,0,0,.55)':'rgba(150,120,86,.45)';g.lineWidth=1+Math.random()*1.6;g.beginPath();g.moveTo(x,y);g.lineTo(x+(Math.random()-.5)*46,y+(Math.random()-.5)*46);g.stroke()}},bump?0:1);
 const vk=vt(0),vb=vt(1);for(const t of [vk,vb]){t.wrapS=T.RepeatWrapping;t.repeat.set(2,1)}
 const vilt=M({map:vk,color:0xf2e6d8,roughness:.97,bumpMap:vb,bumpScale:2.6,side:T.DoubleSide});
 const leer=doek(1024,96,(g,w,h)=>{g.fillStyle='#5a3416';g.fillRect(0,0,w,h);korrel(g,w,h,5000,.22,'20,10,4');korrel(g,w,h,2500,.16,'190,140,90');g.strokeStyle='rgba(214,184,130,.9)';g.lineWidth=3;g.setLineDash([12,9]);for(const y of [13,h-13]){g.beginPath();g.moveTo(0,y);g.lineTo(w,y);g.stroke()}g.setLineDash([]);for(let i=0;i<14;i++){g.strokeStyle='rgba(20,10,4,.5)';g.lineWidth=1;const x=Math.random()*w;g.beginPath();g.moveTo(x,20);g.lineTo(x+(Math.random()-.5)*30,h-20);g.stroke()}},1);
 const band=M({map:leer,roughness:.62,bumpMap:leer,bumpScale:.8}),koper=M({color:0xb8862f,roughness:.32,metalness:.8}),hout=M({map:nerf('#5c3a1e'),roughness:.6});
 const st=new T.Group();add(st,new T.LatheGeometry([[0,0],[.17,0],[.18,.02],[.12,.045],[.05,.06],[.035,.10],[.035,.26],[.06,.285],[.13,.30],[.165,.34],[.15,.40],[.08,.44],[0,.45]].map(q=>new T.Vector2(...q)),28),hout);G.add(st);
 const h=new T.Group(),lg=new T.LatheGeometry([[.585,.016],[.58,.004],[.56,.0],[.40,.012],[.25,.03],[.220,.045],[.214,.08],[.196,.25],[.178,.33],[.15,.368],[.09,.388],[0,.394]].map(q=>new T.Vector2(...q)),96),pa=lg.attributes.position;
 for(let i=0;i<pa.count;i++){let x=pa.getX(i),y=pa.getY(i),z=pa.getZ(i);const r=Math.hypot(x,z),th=Math.atan2(z,x),k=cl((r-.22)/.36);
   y+=k*k*(.06*Math.sin(th*2+.7)+.018*Math.sin(th*3+2.)+.005*Math.sin(th*9+1.));
   const hap=Math.exp(-Math.pow((th-2.25)/.07,2))*cl((r-.44)/.12),f=1-.05*hap-.004*k*Math.sin(th*23);x*=f;z*=f;
   const deuk=Math.exp(-Math.pow((th-.9)/.45,2))*Math.exp(-Math.pow((y-.24)/.09,2))*(r<.23?1:0),f2=1-.14*deuk;x*=f2;z*=f2;
   pa.setXYZ(i,x+(y>.1?(y-.1)*.05:0),y,z)}lg.computeVertexNormals();add(h,lg,vilt);
 const bd=add(h,new T.CylinderGeometry(.213,.223,.07,64,1,true),band);bd.position.y=.085;
 for(const [dy,dz] of [[.03,0],[-.03,0]]){const b=add(h,new T.BoxGeometry(.014,.012,.10),koper);b.position.set(.226,.085+dy,dz)}for(const dz of [-.05,.05]){const b=add(h,new T.BoxGeometry(.014,.072,.012),koper);b.position.set(.226,.085,dz)}const tong=add(h,new T.BoxGeometry(.012,.008,.06),koper);tong.position.set(.230,.085,.012);
 h.position.y=.02;h.rotation.set(.05,.5,-.03);const hl=new T.PointLight(new T.Color(1,.78,.52),1.7,4.5,2);hl.position.set(.5,.95,1.5);G.add(hl);const hg=new T.Group();hg.add(h);hg.position.y=.36;G.add(hg);
 const bt=doek(512,300,(g,w,hh)=>{g.fillStyle='#e6d6b2';g.fillRect(0,0,w,hh);korrel(g,w,hh,1500,.10,'90,60,20');g.strokeStyle='rgba(40,22,8,.78)';g.lineWidth=2.2;for(let r=0;r<5;r++){g.beginPath();let x=40;const y=62+r*44;g.moveTo(x,y);while(x<w-(r==4?210:44)){x+=9+Math.random()*9;g.lineTo(x,y+(Math.random()-.5)*9)}g.stroke()}g.fillStyle='rgba(120,20,10,.75)';g.beginPath();g.arc(w-86,hh-70,34,0,6.3);g.fill()},1);
 const br=add(G,new T.PlaneGeometry(.46,.27).rotateX(-Math.PI/2),M({map:bt,roughness:.9,side:T.DoubleSide}));br.castShadow=false;
 const NS=220,sp=new Float32Array(NS*3),sb=[];for(let i=0;i<NS;i++)sb.push([(rnd(i)-.5)*2.6,.05+rnd(i+300)*1.5,(rnd(i+600)-.5)*2.6,rnd(i+900)*6.28,.4+rnd(i+1200)]);
 const sg=new T.BufferGeometry();sg.setAttribute('position',new T.BufferAttribute(sp,3));const stof=new T.Points(sg,new T.PointsMaterial({color:new T.Color(1.6,1.25,.8),size:.006,transparent:true,opacity:.38,depthWrite:false,blending:T.AdditiveBlending}));stof.frustumCulled=false;G.add(stof);
 G.userData.zet=t=>{const b=d.brief==null?1:ss(t,d.brief,d.brief+1.2);br.position.set(.66-.36*b,.012,.34-.16*b);br.rotation.y=.5-.3*b;br.visible=d.brief==null||t>d.brief-.02;
  const a=d.af?ss(t,d.af[0],d.af[1]):0;hg.position.set(a*1.6,.36+Math.sin(Math.PI*Math.min(1,a*1.4))*.5,-a*.9);hg.rotation.z=-a*.5;hg.visible=a<.995;
  for(let i=0;i<NS;i++){const q=sb[i];sp[i*3]=q[0]+.06*Math.sin(t*.21*q[4]+q[3]);sp[i*3+1]=q[1]+.05*Math.sin(t*.17*q[4]+q[3]*2)-((t*.012*q[4])%.3);sp[i*3+2]=q[2]+.06*Math.cos(t*.19*q[4]+q[3])}sg.attributes.position.needsUpdate=true};
 return G}

// ---------- de meetlat van 350 jaar. d = {van:1596, tot:1946, len}
export function lat(d){const G=new T.Group(),L=d.len,n=d.tot-d.van,D=.7,hout=nerf('#a8743a',420);hout.repeat.set(L/3,1);
 add(G,new T.BoxGeometry(L,.07,D),M({map:hout,roughness:.5})).position.y=.035;
 const koper=M({color:0xb8862f,roughness:.35,metalness:.7});for(const s of [-1,1])add(G,new T.BoxGeometry(.12,.085,D+.02),koper).position.set(s*(L/2+.03),.0425,0);
 for(let k=0;k<2;k++){const t=doek(8192,Math.round(8192*D/(L/2)),(g,w,h)=>{g.clearRect(0,0,w,h);g.fillStyle='rgba(24,11,3,.95)';g.font='250px EB';g.textBaseline='alphabetic';for(let j=0;j<=n;j++){const u=j/n*2-k;if(u<-.01||u>1.01)continue;const x=u*w,y=d.van+j,gr=y%50==0||j==0||j==n,mi=y%10==0;g.fillRect(x-(gr?7:mi?4:2),0,gr?14:mi?8:4,gr?190:mi?120:66);if(gr&&(j==0||j==n||(y-d.van>25&&d.tot-y>25))){g.textAlign=j==0?'left':j==n?'right':'center';g.fillText(String(y),x+(j==0?26:j==n?-26:0),h-70)}}},1);
  const p=new T.Mesh(new T.PlaneGeometry(L/2,D).rotateX(-Math.PI/2),new T.MeshStandardMaterial({map:t,transparent:true,roughness:.6,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-4,polygonOffsetUnits:-8}));p.position.set((k-.5)*L/2,.0705,0);p.receiveShadow=true;p.renderOrder=3;G.add(p)}
 if(d.in)G.userData.zet=t=>{const q=1-ss(t,d.in[0],d.in[1]);G.position.x=-(d.ver||3)*q*q};return G}

// ---------- naamkaartje dat omklapt: eerst de Nederlandse naam, dan de Indonesische. d = {nl, id, om:t}
export function kaartje(d){const G=new T.Group(),w=d.b||1.5,h=.36,pt=papier();
 const tk=s=>doek(1024,246,(g,W,H)=>{g.fillStyle='#eadcb9';g.fillRect(0,0,W,H);korrel(g,W,H,2200,.10,'90,60,20');g.strokeStyle='rgba(60,34,12,.55)';g.lineWidth=5;g.strokeRect(14,14,W-28,H-28);g.fillStyle='#1c0d04';let f=150;g.font=f+'px EB';while(g.measureText(s).width>W-110){f-=6;g.font=f+'px EB'}g.textAlign='center';g.textBaseline='middle';g.fillText(s,W/2,H/2+8)},1);
 const k=new T.Group();add(k,new T.BoxGeometry(w,.016,h),M({map:pt,roughness:.9}));
 const v=add(k,new T.PlaneGeometry(w,h).rotateX(-Math.PI/2),M({map:tk(d.nl),roughness:.88}));v.position.y=.0085;v.castShadow=false;
 const a=add(k,new T.PlaneGeometry(w,h).rotateX(-Math.PI/2),M({map:tk(d.id),roughness:.88}));a.rotation.x=Math.PI;a.position.y=-.0085;a.castShadow=false;
 k.position.y=.02;G.add(k);G.userData.zet=t=>{const f=d.om==null?0:ss(t,d.om,d.om+.75);k.rotation.x=Math.PI*f;k.position.y=.02+.30*Math.sin(Math.PI*f)};return G}

// ---------- de schooldeur in een stuk verweerde muur. d = {hoek:[[t,graden],..]}  (0 = dicht)
export function deur(d){const G=new T.Group(),W=2.3,Hh=1.6,Dk=.26,dw=.72,dh=1.18;
 const vlek=[[.06,.10],[.95,.16],[.90,.90]];
 const pl=(bump)=>doek(1400,980,(g,w,h)=>{g.fillStyle=bump?'#9a9a9a':'#d6cab0';g.fillRect(0,0,w,h);
   if(!bump){for(let i=0;i<70;i++){const x=Math.random()*w,y=Math.random()*h,r=60+Math.random()*240,q=g.createRadialGradient(x,y,0,x,y,r);q.addColorStop(0,`rgba(${Math.random()<.6?'120,104,78':'236,228,208'},${.06+Math.random()*.12})`);q.addColorStop(1,'rgba(0,0,0,0)');g.fillStyle=q;g.fillRect(x-r,y-r,2*r,2*r)}
    let q=g.createLinearGradient(0,h,0,h-300);q.addColorStop(0,'rgba(70,74,50,.62)');q.addColorStop(.5,'rgba(96,88,60,.25)');q.addColorStop(1,'rgba(96,88,60,0)');g.fillStyle=q;g.fillRect(0,h-300,w,300);
    for(let i=0;i<46;i++){const x=Math.random()*w,l=80+Math.random()*420;q=g.createLinearGradient(0,0,0,l);q.addColorStop(0,'rgba(74,62,42,.20)');q.addColorStop(1,'rgba(74,62,42,0)');g.fillStyle=q;g.fillRect(x,0,3+Math.random()*10,l)}}
   korrel(g,w,h,22000,bump?.5:.10,bump?'255,255,255':'60,44,24');korrel(g,w,h,22000,bump?.5:.08,bump?'0,0,0':'255,250,236');
   let zaad=7;const R_=()=>{zaad=(zaad*16807)%2147483647;return zaad/2147483647};
   for(const [fx,fy] of vlek){const cx=fx*w,cy=(1-fy)*h,R=80+R_()*60;g.save();g.beginPath();for(let a=0;a<6.3;a+=.35){const r=R*(.6+R_()*.6);a==0?g.moveTo(cx+r*1.3,cy):g.lineTo(cx+Math.cos(a)*r*1.3,cy+Math.sin(a)*r)}g.closePath();g.clip();g.fillStyle=bump?'#5c5c5c':'#5e3626';g.fillRect(cx-2*R,cy-2*R,4*R,4*R);
     for(let r=0;r<16;r++)for(let c=0;c<14;c++){const x=cx-2*R+c*62+(r%2)*31,y=cy-2*R+r*28;g.fillStyle=bump?`rgba(255,255,255,${.25+R_()*.2})`:`rgba(${118+R_()*34|0},${66+R_()*22|0},${48+R_()*16|0},.55)`;g.fillRect(x+3,y+3,56,22)}
     if(!bump){g.strokeStyle='rgba(60,40,26,.5)';g.lineWidth=10;g.stroke()}g.restore()}
   for(let i=0;i<9;i++){let x=R_()*w,y=R_()*h*.7;g.strokeStyle=bump?'rgba(0,0,0,.9)':'rgba(52,40,26,.75)';g.lineWidth=1.2+R_()*1.8;g.beginPath();g.moveTo(x,y);for(let k=0;k<14;k++){x+=(R_()-.5)*46;y+=18+R_()*34;g.lineTo(x,y)}g.stroke()}},bump?0:1);
 const pk=pl(0),pb=pl(1),muur=M({map:pk,roughness:.96,bumpMap:pb,bumpScale:3.2});
 const s=new T.Shape();s.moveTo(-W/2,0);s.lineTo(W/2,0);s.lineTo(W/2,Hh);s.lineTo(-W/2,Hh);s.lineTo(-W/2,0);const gat=new T.Path();gat.moveTo(-dw/2,0);gat.lineTo(-dw/2,dh-dw/2);gat.absarc(0,dh-dw/2,dw/2,Math.PI,0,true);gat.lineTo(dw/2,0);gat.lineTo(-dw/2,0);s.holes.push(gat);
 const mg=new T.ExtrudeGeometry(s,{depth:Dk,bevelEnabled:false,curveSegments:32});mg.translate(0,0,-Dk/2);{const p=mg.attributes.position,u=mg.attributes.uv;for(let i=0;i<p.count;i++)u.setXY(i,(p.getX(i)+W/2)/W+p.getZ(i)*.2,p.getY(i)/Hh)}add(G,mg,muur);
 const st=ruw();st.repeat.set(8,1);add(G,new T.BoxGeometry(W+.1,.13,Dk+.1),M({color:0x4a4038,roughness:.9,bumpMap:st,bumpScale:2})).position.y=.065;
 const pan=M({color:0x6e3a26,roughness:.9,bumpMap:ruw(),bumpScale:1.5});add(G,new T.BoxGeometry(W+.16,.05,Dk+.22),M({color:0x5a3020,roughness:.9})).position.y=Hh+.025;
 for(let i=0;i<15;i++){const c=add(G,new T.CylinderGeometry(.085,.085,Dk+.30,10,1,false,0,Math.PI).rotateX(Math.PI/2).rotateZ(-Math.PI/2),pan);c.position.set(-W/2-.02+(i+.5)*(W+.04)/15,Hh+.05+.004*(i%3),0)}
 const kz=new T.Shape(),e=.07;kz.moveTo(-dw/2-e,0);kz.lineTo(-dw/2-e,dh-dw/2);kz.absarc(0,dh-dw/2,dw/2+e,Math.PI,0,true);kz.lineTo(dw/2+e,0);kz.lineTo(dw/2,0);kz.lineTo(dw/2,dh-dw/2);kz.absarc(0,dh-dw/2,dw/2,0,Math.PI,false);kz.lineTo(-dw/2,0);kz.lineTo(-dw/2-e,0);
 const hard=(kl='#2e1a0e')=>doek(512,1024,(g,w,h)=>{g.fillStyle=kl;g.fillRect(0,0,w,h);for(let i=0;i<900;i++){g.strokeStyle=`rgba(${Math.random()<.5?'10,5,2':'120,80,44'},${.05+Math.random()*.18})`;g.lineWidth=.6+Math.random()*1.8;const x=Math.random()*w;g.beginPath();g.moveTo(x,0);g.bezierCurveTo(x+(Math.random()-.5)*14,h*.3,x+(Math.random()-.5)*14,h*.6,x+(Math.random()-.5)*10,h);g.stroke()}
   for(let k=1;k<5;k++){g.fillStyle='rgba(4,2,1,.9)';g.fillRect(k*w/5-3,0,6,h);g.fillStyle='rgba(150,110,70,.18)';g.fillRect(k*w/5+3,0,2,h)}for(let k=0;k<5;k++)for(const y of [.1,.5,.9]){g.fillStyle='rgba(8,6,5,.95)';g.beginPath();g.arc((k+.5)*w/5,y*h,6,0,6.3);g.fill()}},1);
 const hk=hard(),hout=M({map:hk,roughness:.55,bumpMap:hk,bumpScale:1.6}),ijzer=M({color:0x1a1816,roughness:.55,metalness:.75,bumpMap:ruw(),bumpScale:.8});
 const kg=new T.ExtrudeGeometry(kz,{depth:.07,bevelEnabled:false,curveSegments:32});kg.translate(0,0,Dk/2-.02);{const p=kg.attributes.position,u=kg.attributes.uv;for(let i=0;i<p.count;i++)u.setXY(i,p.getX(i)*1.1+.5,p.getY(i)/dh)}add(G,kg,M({map:hard('#241409'),roughness:.6}));
 add(G,new T.BoxGeometry(dw+.2,.035,.16),M({color:0x5a5046,roughness:.85})).position.set(0,.132,Dk/2+.04);
 const binnen=new T.Mesh(new T.PlaneGeometry(dw+.3,dh+.2),new T.MeshBasicMaterial({color:new T.Color(2.6,1.7,.85)}));binnen.position.set(0,dh/2+.13,-Dk/2-.05);G.add(binnen);
 const vg=doek(256,256,(g,w,h)=>{const q=g.createRadialGradient(w/2,0,0,w/2,0,h);q.addColorStop(0,'rgba(255,196,110,1)');q.addColorStop(.5,'rgba(255,170,80,.35)');q.addColorStop(1,'rgba(255,160,70,0)');g.fillStyle=q;g.fillRect(0,0,w,h)},1);
 const vloer=new T.Mesh(new T.PlaneGeometry(1,1).rotateX(-Math.PI/2).translate(0,0,.5),new T.MeshBasicMaterial({map:vg,transparent:true,blending:T.AdditiveBlending,depthWrite:false,opacity:0}));vloer.position.set(0,.02,Dk/2);vloer.renderOrder=2;G.add(vloer);
 const sc=new T.Group();sc.position.set(-dw/2+.006,.158,Dk/2-.06);const bw=dw-.012,bh=dh-.17,bl=new T.Shape();bl.moveTo(0,0);bl.lineTo(bw,0);bl.lineTo(bw,bh-bw/2);bl.absarc(bw/2,bh-bw/2,bw/2,0,Math.PI,false);bl.lineTo(0,0);
 const bg=new T.ExtrudeGeometry(bl,{depth:.05,bevelEnabled:false,curveSegments:32});{const p=bg.attributes.position,u=bg.attributes.uv;for(let i=0;i<p.count;i++)u.setXY(i,p.getX(i)/bw,p.getY(i)/bh)}const blad=add(sc,bg,hout);blad.position.z=-.05;
 for(const y of [.12,.52,.90]){const hg=new T.Group();const b=add(hg,new T.BoxGeometry(bw*.74,.05,.014),ijzer);b.position.x=bw*.37;const pt=add(hg,new T.ConeGeometry(.034,.09,4),ijzer);pt.rotation.z=-Math.PI/2;pt.scale.set(1,1,.25);pt.position.x=bw*.74+.04;add(hg,new T.CylinderGeometry(.022,.022,.085,10),ijzer);for(const x of [.1,.3,.5])add(hg,new T.SphereGeometry(.011,8,6),ijzer).position.set(bw*x,0,.009);hg.position.set(0,y,.008);sc.add(hg)}
 const plaat=add(sc,new T.BoxGeometry(.10,.19,.014),ijzer);plaat.position.set(bw-.11,.50,.008);const zw=M({color:0x000000});const sg=add(sc,new T.CylinderGeometry(.013,.013,.02,10).rotateX(Math.PI/2),zw);sg.position.set(bw-.11,.455,.012);const sg2=add(sc,new T.BoxGeometry(.012,.034,.02),zw);sg2.position.set(bw-.11,.433,.012);
 const ring=add(sc,new T.TorusGeometry(.05,.011,8,22),ijzer);ring.position.set(bw-.11,.53,.022);add(sc,new T.SphereGeometry(.02,10,8),ijzer).position.set(bw-.11,.585,.016);
 G.add(sc);const vl=new T.PointLight(new T.Color(1,.80,.55),2.4,7,2);vl.position.set(.55,1.3,1.6);G.add(vl);const gl=new T.PointLight(new T.Color(1,.74,.42),0,5,2);gl.position.set(.1,.6,.7);G.add(gl);
 const K=d.hoek||[[0,0]];G.userData.zet=t=>{let i=0;while(i<K.length-2&&t>=K[i+1][0])i++;const a=K[i],b=K[Math.min(i+1,K.length-1)],q=K.length>1?ss(t,a[0],b[0]):0,hk_=(a[1]+(b[1]-a[1])*q)*Math.PI/180;sc.rotation.y=hk_;
  const o=cl(Math.sin(hk_)*1.25);vloer.material.opacity=.85*o+.10;vloer.scale.set(.25+dw*1.9*o,1,.5+2.6*o);gl.intensity=3.2*o};
 return G}

// ---------- een foto die rechtop achter een pion omhoog komt. d = {f, a, b, op:[a,b]}
export async function foto(d){const G=new T.Group(),w=d.b||.5,h=w*d.a,tx=await new T.TextureLoader().loadAsync('tex/'+d.f);tx.colorSpace=T.SRGBColorSpace;tx.anisotropy=8;
 const k=new T.Group();add(k,new T.BoxGeometry(w,h,.012),M({color:0xd8ccb0,roughness:.9})).position.y=h/2;const v=add(k,new T.PlaneGeometry(w,h),M({map:tx,roughness:.75,emissive:new T.Color(1,.96,.9),emissiveMap:tx,emissiveIntensity:.16}));v.position.set(0,h/2,.0065);v.castShadow=false;
 const st=add(k,new T.BoxGeometry(.03,h*.8,.03),M({map:nerf('#5c3a1e'),roughness:.6}));st.position.set(0,h*.38,-.1);st.rotation.x=.28;
 k.rotation.x=-.16;G.add(k);const li=new T.PointLight(new T.Color(1,.82,.6),0,3,2);li.position.set(.2,h*.8,.9);G.add(li);
 G.userData.zet=t=>{const q=ss(t,d.op[0],d.op[1]);k.position.y=-(1-q)*(h+.05);k.visible=q>.002;li.intensity=.9*q};return G}
export const HELD={pionnen,hoed,lat,kaartje,deur,foto};
