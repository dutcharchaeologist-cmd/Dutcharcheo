// messing.js : echt glanzend koper en gewreven hout. de glans komt van een nagebouwde kamer met een groot raam aan de lichtkant
import * as T from 'three';import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';import {ren,tx,rnd,ss,cl,mix,doek} from './kern.js';import {ZON} from './stad64.js';
let omg=null;export function omgeving(){if(omg)return omg;const w=512,h=256,d=new Float32Array(w*h*4),z=ZON.clone().normalize(),az=Math.atan2(z.z,z.x);
 for(let j=0;j<h;j++)for(let i=0;i<w;i++){const u=(i+.5)/w,v=(j+.5)/h,p=(u-.5)*2*Math.PI,t=(v-.5)*Math.PI,y=Math.sin(t);let a=p-az;a=Math.atan2(Math.sin(a),Math.cos(a));
  // kamer: donker plafond, warme muren, onderin het blauw en geel van de kaart en het hout van de tafel
  let r=mix(.16,.055,ss(y,.1,.95)),g=mix(.115,.040,ss(y,.1,.95)),b=mix(.075,.030,ss(y,.1,.95));if(y<0){const k=ss(-y,.02,.5),c=.5+.5*Math.sin(a*2.+1.);r=mix(r,mix(.20,.10,c),k);g=mix(g,mix(.145,.135,c),k);b=mix(b,mix(.07,.12,c),k)}
  // het grote raam met kruisroeden, en een tweede smal raam verderop
  const raam=(ac,hb,y0,y1,st,nx)=>{const q=Math.atan2(Math.sin(a-ac),Math.cos(a-ac));if(Math.abs(q)>hb||t<y0||t>y1)return 0;const fx=((q+hb)/(2*hb)*nx)%1,fy=((t-y0)/(y1-y0)*3)%1;return (fx<.07||fx>.93||fy<.05||fy>.95)?.12:st*(.75+.35*(t-y0)/(y1-y0))};
  const R=raam(0,.42,.30,1.05,15,2)+raam(1.55,.16,.12,.80,5.5,1)+raam(-2.1,.22,.05,.55,1.5,2);r+=R*1.0;g+=R*.90;b+=R*.74;const k=(j*w+i)*4;d[k]=r;d[k+1]=g;d[k+2]=b;d[k+3]=1}
 const t=new T.DataTexture(d,w,h,T.RGBAFormat,T.FloatType);t.mapping=T.EquirectangularReflectionMapping;t.minFilter=t.magFilter=T.LinearFilter;t.needsUpdate=true;const p=new T.PMREMGenerator(ren);omg=p.fromEquirectangular(t).texture;p.dispose();t.dispose();return omg}
// oud koper: warm geel, met vlekjes en fijne krassen in de glans
let vl=null;const vlekken=()=>vl??=(()=>{const t=doek(512,512,(g,w,h)=>{g.fillStyle='#808080';g.fillRect(0,0,w,h);for(let i=0;i<900;i++){g.fillStyle=`rgba(${rnd(i)<.5?'0,0,0':'255,255,255'},${.03+.07*rnd(i*1.3)})`;g.beginPath();g.ellipse(rnd(i*3.1)*w,rnd(i*5.3)*h,2+26*rnd(i*7.7)**3,2+18*rnd(i*9.1)**3,rnd(i)*3,0,7);g.fill()}g.lineWidth=.8;for(let i=0;i<420;i++){g.strokeStyle=`rgba(${rnd(i*2)<.5?'0,0,0':'255,255,255'},${.05+.10*rnd(i*1.9)})`;g.beginPath();const x=rnd(i*3.7)*w,y=rnd(i*4.9)*h,a=rnd(i*6.1)*6.3,l=20+90*rnd(i*8.3);g.moveTo(x,y);g.lineTo(x+Math.cos(a)*l,y+Math.sin(a)*l);g.stroke()}},0);t.wrapS=t.wrapT=T.RepeatWrapping;return t})();
export const koper=(o={})=>new T.MeshStandardMaterial({color:0xc9a050,metalness:.92,roughness:.42,roughnessMap:vlekken(),bumpMap:vlekken(),bumpScale:.35,envMap:omgeving(),envMapIntensity:1.0,side:T.DoubleSide,...o});
let ht=null;export const houtbron=async()=>{if(ht)return ht;ht=await tx('hout.jpg',1,8);ht.wrapS=ht.wrapT=T.RepeatWrapping;return ht};
export const hout=async(kl=0x8a5a38,rx=1,ry=1,o={})=>{const t=(await houtbron()).clone();t.repeat.set(rx,ry);t.needsUpdate=true;return new T.MeshStandardMaterial({map:t,color:kl,roughness:.38,envMap:omgeving(),envMapIntensity:.55,...o})};
export const blok=(b,h,d,r=.2,s=4)=>new RoundedBoxGeometry(b,h,d,s,r);
export const draai=(P,n=64)=>new T.LatheGeometry(P.map(q=>new T.Vector2(...q)),n);
export const net=(g,m,p,x=0,y=0,z=0)=>{const o=new T.Mesh(g,m);o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;p.add(o);return o};
