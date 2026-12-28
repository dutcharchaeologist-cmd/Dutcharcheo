// kamer.js : een kamer aan de waterkant van Nieuw-Amsterdam, met een raam op de haven. gebouwd (reconstructie); wat op de tafel en aan de muur komt is echt
// maten in kamermaat (KM): tafelblad y=0, muur z=-40, raam x -36..36, y 18..92. Q zet dat om naar de wereld
import * as T from 'three';import {S,tx,cl,ss,s5,mix,rnd,doek} from './kern.js';import {V,ZEE,MAQ,TD} from './stad64.js';import {RUIS} from './stadnu.js';
export const Q=.00222,RICHT=new T.Vector3(.65,0,.757).normalize();
export async function kamer({plek=[172,-146,14.4]}={}){
 const K=new T.Group(),W=V(plek[0],plek[1],plek[2]);K.scale.setScalar(Q);K.rotation.y=Math.atan2(-RICHT.x,-RICHT.z);S.add(K);
 // het raam (0,55,-45) komt op de plek in de stad
 const m0=new T.Vector3(0,55,-45).multiplyScalar(Q).applyAxisAngle(new T.Vector3(0,1,0),K.rotation.y);K.position.copy(W).sub(m0);
 const MU=new T.Group(),TA=new T.Group();MU.position.set(0,-6,-40);TA.position.y=0;K.add(MU,TA);
 const hout=await tx('hout.jpg',1,8);hout.wrapS=hout.wrapT=T.RepeatWrapping;const hm=(k,r=.6,rx=1,ry=1)=>{const t=hout.clone();t.repeat.set(rx,ry);t.needsUpdate=true;return new T.MeshStandardMaterial({map:t,color:k,roughness:r})};
 const add=(g,m,x=0,y=0,z=0,p=MU)=>{const o=new T.Mesh(g,m);p===MU?o.position.set(x,y+6,z+40):o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;p.add(o);return o};
 // muur met raamopening, gepleisterd; ver van het raam wordt hij donker
 {const s=new T.Shape([[-190,-6],[190,-6],[190,186],[-190,186]].map(q=>new T.Vector2(...q)));s.holes.push(new T.Path([[-39,15],[-39,95],[39,95],[39,15]].map(q=>new T.Vector2(...q))));const g=new T.ExtrudeGeometry(s,{depth:11,bevelEnabled:true,bevelSize:.8,bevelThickness:.8,bevelSegments:2}),m=new T.MeshStandardMaterial({color:0x9c8d74,roughness:.95});
  m.onBeforeCompile=z=>{z.vertexShader='varying vec3 vK;\n'+z.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvK=position;');z.fragmentShader=RUIS+'varying vec3 vK;\n'+z.fragmentShader.replace('#include <map_fragment>',`#include <map_fragment>
   {float n=ns(vK.xy*.035)*.5+ns(vK.xy*.13)*.3+ns(vK.xy*.9)*.2,d=length(max(abs(vK.xy-vec2(0.,55.))-vec2(39.,40.),0.));diffuseColor.rgb*=(.70+.42*n)*mix(1.06,.24,smoothstep(6.,130.,d));float kr=abs(ns(vK.xy*vec2(.045,.021)+7.)-.5);diffuseColor.rgb*=1.-.05*smoothstep(.006,.0,kr)*step(.60,ns(vK.xy*.02));diffuseColor.rgb*=1.-.10*smoothstep(.55,.8,ns(vK.xy*.028+3.));}`)};m.customProgramCacheKey=()=>'pleister';const o=add(g,m,0,0,-51)}
 // eiken kozijn: stijlen, middenstijl, kalf, vensterbank
 const eik=hm(0x6a4a30,.62,.2,1.2),donk=hm(0x4a3322,.6,.2,1);
 for(const x of [-37,37])add(new T.BoxGeometry(4.6,82,8),eik,x,55,-46);add(new T.BoxGeometry(78,4.6,8),eik,0,94,-46);add(new T.BoxGeometry(4.2,78,6.4),eik,0,55,-46);add(new T.BoxGeometry(74,4.2,6.4),eik,0,64,-46);add(new T.BoxGeometry(92,3.4,20),eik,0,14.6,-39);
 // glas in lood: boven vast, onder twee ramen die naar binnen openstaan
 const lood=(w,h,nx,ny)=>doek(512,Math.round(512*h/w),(g,W_,H_)=>{g.clearRect(0,0,W_,H_);for(let i=0;i<nx;i++)for(let j=0;j<ny;j++){const q=rnd(i*7.3+j*3.1);g.fillStyle=`rgba(${150+q*50|0},${175+q*40|0},${165+q*40|0},${.13+.16*rnd(i*2.7+j*9.1)})`;g.fillRect(i*W_/nx,j*H_/ny,W_/nx,H_/ny);g.fillStyle=`rgba(255,255,250,${.05+.12*rnd(i*5.7+j*1.9)})`;g.beginPath();g.ellipse((i+.3+.4*q)*W_/nx,(j+.35)*H_/ny,W_/nx*.30,H_/ny*.12,q*2,0,7);g.fill()}g.strokeStyle='rgba(38,36,34,.96)';g.lineWidth=5.5;for(let i=0;i<=nx;i++){g.beginPath();g.moveTo(i*W_/nx,0);g.lineTo(i*W_/nx,H_);g.stroke()}for(let j=0;j<=ny;j++){g.beginPath();g.moveTo(0,j*H_/ny);g.lineTo(W_,j*H_/ny);g.stroke()}});
 const ruit=(w,h,nx,ny)=>{const t=lood(w,h,nx,ny),m=new T.MeshStandardMaterial({map:t,transparent:true,depthWrite:false,roughness:.12,metalness:.1,side:T.DoubleSide}),o=new T.Mesh(new T.PlaneGeometry(w,h),m);o.renderOrder=6;return o};
 for(const s of [-1,1]){const r=ruit(32.6,25.5,5,4);r.position.set(s*18.6,85,-6);MU.add(r);
  const v=new T.Group();v.position.set(s*34.6,47,-3);MU.add(v);v.rotation.y=-s*1.92;const b=32.4,h=43;const q=ruit(b-4,h-4,5,6);q.position.set(-s*b/2,0,0);v.add(q);for(const [x,y,w,hh] of [[-s*1.1,0,2.4,h],[-s*(b-1.1),0,2.4,h],[-s*b/2,h/2-1.1,b,2.4],[-s*b/2,-h/2+1.1,b,2.4]]){const o=new T.Mesh(new T.BoxGeometry(w,hh,1.8),donk);o.position.set(x,y,0);o.castShadow=o.receiveShadow=true;v.add(o)}}
 // tafel en wat balken
 add(new T.BoxGeometry(330,5,150),hm(0x7a5638,.5,2.6,1.5),0,-2.5,39,TA);add(new T.BoxGeometry(338,2.4,156),hm(0x5f4129,.5,2.6,1.5),0,-6.2,39,TA);
 // lucht van het echte schilderij van Vingboons (rond 1664), achter de haven
 const lt=await tx('r_vingboons_s.jpg',1,4);const R=150,dm=new T.ShaderMaterial({side:T.BackSide,transparent:true,depthWrite:false,fog:false,uniforms:{t:{value:lt},a:{value:0},h:{value:0},k:{value:new T.Vector3(1,1,1)}},vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'uniform sampler2D t;uniform float a,h;uniform vec3 k;varying vec2 v;void main(){vec3 c=texture2D(t,vec2(mix(.02,.98,abs(fract(v.x*.5+.25)*2.-1.)),mix(.36,.985,pow(clamp(v.y,0.,1.),.82)))).rgb;vec3 z=vec3(.44,.52,.56);c=mix(z,c*vec3(.98,1.,1.04),smoothstep(-.02,.20,v.y));c=mix(c,c*vec3(.62,.60,.62),h);gl_FragColor=vec4(c*k,a);}'}),koepel=new T.Mesh(new T.CylinderGeometry(R,R,62,72,1,true,0,Math.PI*2),dm);koepel.position.set(W.x,29.5,W.z);koepel.rotation.y=2.2;koepel.renderOrder=-5;koepel.frustumCulled=false;S.add(koepel);
 const p=(x,y,z)=>{K.updateWorldMatrix(true,true);return K.localToWorld(new T.Vector3(x,y,z))};
 // zicht: 0 gewone kaarttafel, 1 echte zee en lucht tot de horizon
 return {K,MU,TA,p,Q,koepel,AZK:-76.5,zet(t,{zee=0,donker=0,op=1}){K.visible=op>.002;MU.rotation.x=mix(-Math.PI/2-.12,0,s5(op,0,1));TA.position.y=mix(-120,0,s5(op,0,.8));ZEE.value=zee<=0?0:Math.exp(mix(Math.log(1.5),Math.log(400),zee))-1.4;dm.uniforms.a.value=ss(zee,.35,.85);dm.uniforms.h.value=donker;koepel.visible=zee>.3;}}}
