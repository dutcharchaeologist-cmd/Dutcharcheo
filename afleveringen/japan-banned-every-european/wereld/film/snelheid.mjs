import {CAM,TIJD} from './plan.js';
const C=CAM,cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
function hermite(i){const n=C.length,t=C.map(c=>c[0]),y=C.map(c=>i==4?Math.log(c[4]):c[i]),d=[],m=[];for(let k=0;k<n-1;k++)d.push((y[k+1]-y[k])/(t[k+1]-t[k]));for(let k=0;k<n;k++){if(k==0)m.push(d[0]*.6);else if(k==n-1)m.push(d[n-2]*.5);else{const h0=t[k]-t[k-1],h1=t[k+1]-t[k];if(d[k-1]*d[k]>0){const w1=2*h1+h0,w2=h1+2*h0;m.push((w1+w2)/(w1/d[k-1]+w2/d[k]))}else m.push(0)}}
 return q=>{let k=0;while(k<n-2&&q>=t[k+1])k++;const h=t[k+1]-t[k],s=cl((q-t[k])/h);return y[k]*(1+2*s)*(1-s)**2+m[k]*h*s*(1-s)**2+y[k+1]*s*s*(3-2*s)+m[k+1]*h*s*s*(s-1)}}
const F=[1,2,3,4,5,6,7].map(hermite);
const smooth=(f,t)=>{let a=0,w=0;for(let k=-3;k<=3;k++){const g=Math.exp(-k*k/4);a+=g*f(cl(t+k*.07,0,TIJD));w+=g}return a/w};
export const pos=t=>F.map(f=>smooth(f,t));
if(process.argv[2]!='stil'){
// schermsnelheid: hoeveel schermbreedtes per seconde schuift het beeld (verplaatsing gedeeld door wat in beeld is)
let out=[],piek=[];for(let t=0;t<TIJD-.1;t+=.1){const a=pos(t),b=pos(t+.1),d=Math.exp(a[3]),v=Math.hypot(b[0]-a[0],b[1]-a[1])/150/.1,breed=d*.62,sv=v/breed,dz=Math.abs(b[3]-a[3])/.1,rot=Math.abs(b[4]-a[4])/.1;out.push([t,v,sv,dz,rot])}
// aaneengesloten stukken met schermsnelheid > 1.6 schermbreedtes per seconde
let cur=null;for(const o of out){if(o[2]>1.6){if(!cur)cur={a:o[0],m:0,v:0};cur.b=o[0];cur.m=Math.max(cur.m,o[2]);cur.v=Math.max(cur.v,o[1])}else if(cur){piek.push(cur);cur=null}}
for(const p of piek)console.log(`${p.a.toFixed(1)}-${p.b.toFixed(1)} s  scherm ${p.m.toFixed(1)}x/s  wereld ${p.v.toFixed(1)} u/s`);
console.log('aantal',piek.length,'max draai graden/s',Math.max(...out.map(o=>o[4])).toFixed(1));}
if(process.argv[2]=='draai'){let cur=null;for(let t=75;t<TIJD-.1;t+=.1){const a=pos(t),b=pos(t+.1),r=Math.abs(b[4]-a[4])/.1,e=Math.abs(b[5]-a[5])/.1;if(r>11||e>14){if(!cur)cur={a:t,m:0,e:0};cur.b=t;cur.m=Math.max(cur.m,r);cur.e=Math.max(cur.e,e)}else if(cur){console.log(`${cur.a.toFixed(1)}-${cur.b.toFixed(1)} draai ${cur.m.toFixed(0)} kantel ${cur.e.toFixed(0)} graden/s`);cur=null}}}
