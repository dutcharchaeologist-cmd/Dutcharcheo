// wereld.js : de tafel met de echte zeekaart, en alles wat erop staat. een hoofdstuk is een lijst met echte stukken en camerasleutels
import * as T from 'three';import {film,S,cam,G,ss,s5,mix,cl,rnd,tx,doek} from './kern.js';import {ZONE,ZON,TD,LK} from './stad64.js';import {kaart,R_,F_,HOEK} from './kaart.js';import {schilderij,lijst} from './relief.js';import {papier} from './papier.js';import {stuk} from './stuk.js';import {filmpje} from './filmpje.js';
const rd=Math.PI/180;export const AZ=-62.8,pl=(r,f,y=0)=>new T.Vector3(0,y,0).addScaledVector(R_,r).addScaledVector(F_,f);
export const pchip=K=>{const t=K.map(k=>k[0]),n=K.length,m=K[0].length-1,D=[];for(let c=0;c<m;c++){const y=K.map(k=>k[c+1]),d=[],h=[];for(let k=0;k<n-1;k++){h.push(t[k+1]-t[k]);d.push((y[k+1]-y[k])/h[k])}const s=[d[0]];for(let k=1;k<n-1;k++)s.push(d[k-1]*d[k]>0?3*(h[k-1]+h[k])/((2*h[k]+h[k-1])/d[k-1]+(h[k]+2*h[k-1])/d[k]):0);s.push(d[n-2]);D.push([y,s])}
 return q=>{q=cl(q,t[0],t[n-1]);let k=0;while(k<n-2&&q>t[k+1])k++;const h=t[k+1]-t[k],s=(q-t[k])/h;return D.map(([y,z])=>y[k]*(1+2*s)*(1-s)**2+z[k]*h*s*(1-s)**2+y[k+1]*s*s*(3-2*s)+z[k+1]*h*s*s*(s-1))}};
const nz=(t,p,q,c)=>Math.sin(t*p+c)*.6+Math.sin(t*q+c*2.3)*.4;
// koperen naamplaatje onder op een lijst, of los op de kaart
export function plaatje(regels,b=8){const h=b*(regels.length>1?.30:.19),t=doek(1024,Math.round(1024*h/b),(g,w,H)=>{const q=g.createLinearGradient(0,0,w,H);q.addColorStop(0,'#caa457');q.addColorStop(.5,'#e6c884');q.addColorStop(1,'#b38a3e');g.fillStyle=q;g.fillRect(0,0,w,H);for(let i=0;i<260;i++){g.fillStyle=`rgba(80,50,10,${rnd(i)*.07})`;g.fillRect(rnd(i*3)*w,rnd(i*5)*H,rnd(i*7)*200,1.5)}g.strokeStyle='#5a3f12';g.lineWidth=5;g.strokeRect(14,14,w-28,H-28);g.fillStyle='#2a1a08';g.textAlign='center';g.textBaseline='middle';regels.forEach((r,i)=>{let f=i?H*.27:H*(regels.length>1?.40:.58);do{f-=2;g.font=`${f}px ${i?'FellI':'Fell'}`}while(g.measureText(r).width>w*.90);g.fillText(r,w/2,H*(regels.length>1?(i?.76:.37):.53))})});t.anisotropy=8;
 const o=new T.Mesh(new T.BoxGeometry(b,h,.14),[0,1,2,3,4,5].map(i=>new T.MeshStandardMaterial(i==4?{map:t,roughness:.5,metalness:.35}:{color:0x7a5a24,roughness:.5,metalness:.6})));o.castShadow=o.receiveShadow=true;o.userData.h=h;return o}
// onderstreping in inkt op een echt document: van (u0,v) naar (u1,v), in breuken van het blad, tekent zichzelf
export function streep(P,{u0,u1,v,dik=.006,kl='#8a1c10'}){const L=(u1-u0)*P.b,h=dik*P.b*2.4,m=new T.ShaderMaterial({transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-6,polygonOffsetUnits:-6,uniforms:{k:{value:0},c:{value:new T.Color(kl)},uLk:LK},vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:`varying vec2 v;uniform float k;uniform vec3 c,uLk;float h1(float x){return fract(sin(x*127.1)*43758.5);}float n(float x){float i=floor(x),f=fract(x);return mix(h1(i),h1(i+1.),f*f*(3.-2.*f));}void main(){float y=.5+(n(v.x*7.)-.5)*.34,w=.11+.09*n(v.x*23.+3.);float a=smoothstep(w,w*.45,abs(v.y-y))*smoothstep(k,k-.012,v.x)*(.72+.28*n(v.x*90.));if(a<.02)discard;gl_FragColor=vec4(c*uLk*1.1,a*.9);}`}),o=new T.Mesh(new T.PlaneGeometry(L,h,24,1).rotateX(-Math.PI/2),m);o.position.set(((u0+u1)/2-.5)*P.b,.42,(v-.5)*P.h);o.renderOrder=6;P.children[0].add(o);return k=>{m.uniforms.k.value=k*1.02;o.visible=k>0}}
export async function wereld({stukken=[],sleutels,extra,lichtstukken}){
 const A=await kaart(),X={A},L=await Promise.all(stukken.map(async q=>{let o;
  if(q.s=='schilderij'){o=await schilderij(q.n,{b:q.b||25,verte:q.verte||3.2,helder:q.helder||1,contrast:q.contrast||1,golf:q.golf??1,wolk:q.wolk??1,leun:q.leun??.49,rand:q.rand||1.5});if(q.naam){const p=plaatje(q.naam,Math.min(9,(q.b||25)*.42));p.position.set(0,(q.rand||1.5)*.5,.55);o.children[0].add(p)}}
  else if(q.s=='papier')o=await papier(q.n,{b:q.b||24,zegel:q.zegel||0,krul:q.krul??.5});
  else if(q.s=='film')o=await filmpje(q.n,{b:q.b||22,leun:q.leun??.42,helder:q.helder||1.05});
  else if(q.s=='stuk')o=await stuk(q.n,{b:q.b||12,diep:q.diep??5,licht:q.licht??.55,ruw:q.ruw??.6,leun:q.leun??0});
  o.position.copy(pl(q.r,q.f,q.y??.02));o.rotation.y=HOEK+(q.draai||0)*rd;X[q.id]=o;o.q=q;
  if(q.s=='papier'){o.punt=(u=0,v=0)=>{o.updateWorldMatrix(true,true);return o.localToWorld(new T.Vector3(u*o.b,.4,v*o.h))};o.strepen=(q.strepen||[]).map(z=>[z[0],z[1]||.9,streep(o,z[2])])}
  return o}));
 ZONE.forEach((z,i)=>{z.uK.value=i<2?0:1e5;z.uKb.value=.4});
 // licht: warme lamp van linksvoor, dezelfde richting als in de opening
 const zon=new T.DirectionalLight(new T.Color(1,.91,.78),2.9),lucht=new T.HemisphereLight(new T.Color(.95,.86,.72),new T.Color(.30,.24,.18),1.15);zon.castShadow=true;zon.shadow.mapSize.set(4096,4096);S.add(zon,zon.target,lucht);S.background=new T.Color(.045,.030,.020);S.fog=new T.Fog(new T.Color(.045,.030,.020),260,900);
 const licht=(p,h)=>{zon.target.position.set(p.x,0,p.z);zon.position.copy(ZON).multiplyScalar(h*4+12).add(zon.target.position);Object.assign(zon.shadow.camera,{left:-h,right:h,top:h*.9,bottom:-h*.9,near:1,far:h*8+30});zon.shadow.camera.updateProjectionMatrix();zon.shadow.bias=-.00025*Math.sqrt(h);zon.shadow.radius=2;zon.shadow.intensity=h>30?.62:.85;zon.target.updateMatrixWorld()};
 {const c=ZON.y*zon.intensity/Math.PI,h=lucht.intensity/Math.PI;LK.value.set(zon.color.r*c+lucht.color.r*h,zon.color.g*c+lucht.color.g*h,zon.color.b*c+lucht.color.b*h)}
 if(extra)await extra(X);
 // sleutels: [t, doel, afstand, draai t.o.v. vooraanzicht, hoogtehoek, beeldhoek]; doel = 'id' , ['id',u,v] of [r,f]
 const doel=d=>typeof d=='string'?X[d].punt(0,0):typeof d[0]=='string'?X[d[0]].punt(d[1],d[2]):pl(d[0],d[1],d[2]||0),K=sleutels(X).map(([t,d,a,az=0,el=44,fov=30])=>{const g=doel(d);return [t,g.x,g.y,g.z,Math.log(a),AZ+az,el,fov]}),P=pchip(K),SC=L.filter(o=>o.q.s=='schilderij');
 const ruw=t=>{const a=new Array(7).fill(0);let w=0;for(let k=-4;k<=4;k++){const g=Math.exp(-k*k/6),v=P(t+k*.10);for(let i=0;i<7;i++)a[i]+=g*v[i];w+=g}return a.map(v=>v/w)};
 const cm=t=>{const a=ruw(t),d=Math.exp(a[3]),e=a[5]*rd,z=a[4]*rd,g=new T.Vector3(a[0],a[1],a[2]),p=g.clone().add(new T.Vector3(Math.cos(e)*Math.sin(z),Math.sin(e),Math.cos(e)*Math.cos(z)).multiplyScalar(d)),h=.0013*d;p.x+=nz(t,.9,2.1,1)*h;p.y+=nz(t,1.2,2.5,2)*h;p.z+=nz(t,.8,1.9,3)*h;const dicht=1-ss(d,24,52),ro=-(X.rol?X.rol(t):1)*dicht*Math.atan(Math.tan((a[4]-AZ)*rd)*Math.sin(e))/rd;return {p,g,d,ro,fov:a[6],ap:X.ap?X.ap(t,d):0,ver:Math.max(420,d*9),dichtbij:cl(d*.02,.03,1.2)}};
 // hoogte net buiten beeld, zodat iets dat valt nooit plots verschijnt
 const boven=(o,t,maat)=>{if(t<-5)return 60;const c=cm(t),h=Math.hypot(c.p.x-o.position.x,c.p.z-o.position.z),el=Math.asin((c.p.y-c.g.y)/c.d);return cl(c.p.y-h*Math.tan(el-c.fov*rd/2-.02)+maat,24,150)};
 const zet=t=>{TD.value=t;const c=cm(t);
  for(const o of L){const q=o.q,t0=q.op??-9,t1=q.af??1e9;
   if(q.s=='schilderij'||q.s=='film'){const k=s5(t,t0,t0+1.3)*(1-s5(t,t1,t1+1.1));o.klap(t0<-5?1-s5(t,t1,t1+1.1):k);if(o.visible){const l=o.punt(0,0),z=c.p.distanceTo(l)/o.b;o.zet(c.p,mix(q.diep0??.05,1,1-ss(z,1.12,2.1)))}}
   else if(q.s=='papier'){o.val(t0<-5?9:t-t0,o.van??=boven(o,t0,o.b*.6));if(t>t1)o.visible=t<t1+.9,o.children[0].position.y=60*Math.pow(cl((t-t1)/.9),2);for(const [a,d,f] of o.strepen)f(ss(t,a,a+d))}
   else{const k=t0<-5?9:(t-t0)/.62;o.visible=k>0&&t<t1+.8;if(k>0){o.van??=boven(o,t0,o.h);const y=k<1?o.van*(1-Math.pow(k,2.1)):.5*Math.exp(-(k-1)*5)*Math.abs(Math.sin((k-1)*9));o.children[0].position.y=y+(t>t1?60*Math.pow(cl((t-t1)/.8),2):0)}}
  }
  licht(c.g.clone().lerp(c.p,.12),cl(c.d*.62,X.lmin?X.lmin(t):16,75));X.per&&X.per(t,c)};
 const graad=t=>{G.recht.value=.42;G.vig.value=.50;G.gloed.value=.34;G.verz.value=1.02;G.tint.value.set(1.03,1,.955);G.exp.value=1.10};
 const laad=async t=>{for(const o of L)if(o.laad&&t>=(o.q.op??-9)-.1&&t<(o.q.af??1e9)+1.3)await o.laad((t-(o.q.start??o.q.op??0))*(o.q.tempo||1)+(o.q.van||0))};
 film({cam:cm,zet,graad,laad});return X}
