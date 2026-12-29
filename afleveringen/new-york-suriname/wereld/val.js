// val.js : vallend of wegvliegend papier en voorwerpen krijgen de vervaging van een echte sluiter: een paar deelbeelden, en per deelbeeld een veeg langs de val
// sluiter(cm,zet,kies): cm(t) = camera, zet(t) = zet alles op zijn plek, kies(t) = de stukken die nu kunnen bewegen: {o, K, b, h, plat}. o = voorwerp, K = het deel dat valt, plat = ligt het of staat het
import * as T from 'three';
const SL=.55/24,ROOS=[];for(let i=0;i<5;i++)for(let j=0;j<5;j++)ROOS.push([i/4-.5,j/4-.5]);
export const stukken=(L,extra=[])=>t=>{const W=[];for(const o of L){const q=o.q;if((q.s=='papier'||q.s=='stuk')&&((q.op>-5&&t>q.op-.02&&t<q.op+.66)||(q.af!=null&&t>q.af-.02&&t<q.af+.95)))W.push({o,K:o.children[0],b:o.b,h:o.h||o.b,plat:q.s=='papier'})}for(const [o,t0,d] of extra)if(t>t0-.02&&t<t0+(d?.duur||.66))W.push({o,K:d?.K||o.children[0],b:d?.b||o.b,h:d?.h||o.h||o.b,plat:d?.plat??true});return W};
export function sluiter(cm,zet,kies){let VC=[];
 const plek=({K,b,h,plat},u,v)=>K.localToWorld(plat?new T.Vector3(u*b,0,v*h):new T.Vector3(u*b,(v+.5)*h,0)),punten=w=>{w.K.updateWorldMatrix(true,false);return ROOS.map(([u,v])=>plek(w,u,v))};
 const minN=t=>{VC=[];const W=kies(t);if(!W.length)return 1;
  const c=cm(t),fw=c.g.clone().sub(c.p).normalize(),re=new T.Vector3().crossVectors(fw,new T.Vector3(0,1,0)).normalize(),bo=new T.Vector3().crossVectors(re,fw),kf=540/Math.tan(c.fov*Math.PI/360),pj=w=>{const d=w.clone().sub(c.p),z=d.dot(fw);return z<.02?null:[d.dot(re)/z*kf,d.dot(bo)/z*kf]},ja=q=>q&&Math.abs(q[0])<1000&&Math.abs(q[1])<580;
  zet(t-SL/2);const A=W.map(w=>w.o.visible?punten(w):null);zet(t+SL/2);const B=W.map(w=>w.o.visible?punten(w):null);let n=1;
  W.forEach((w,i)=>{const a=A[i],b=B[i];if(!a||!b)return;let px=0;ROOS.forEach((_,k)=>{const p=pj(a[k]),q=pj(b[k]);if(p&&q&&(ja(p)||ja(q)))px=Math.max(px,Math.hypot(p[0]-q[0],p[1]-q[1]))});if(px<6)return;
   VC.push({w,d:b[12].clone().sub(a[12]),px,r:Math.max(...b.map(x=>x.distanceTo(b[12])))*1.2+.5});n=Math.max(n,px<20?2:px<50?3:px<110?4:px<220?5:6)});
  VC.sort((p,q)=>q.px-p.px);return n};
 const volg=(tt,dn)=>VC.map(q=>{const {w}=q;w.K.updateWorldMatrix(true,false);return {c:plek(w,0,0),r:q.r,d:q.d.clone().multiplyScalar(dn/SL),y0:w.o.getWorldPosition(new T.Vector3()).y+.06*w.o.getWorldScale(new T.Vector3()).x,px:q.px*dn/SL}});
 return {minN,volg}}
