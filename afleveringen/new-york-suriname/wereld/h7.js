// h7.js : 340,8 tot 434 s. twee vlaggen, Breda, de regel, de foto van mei 1667, de bevroren kaart, oktober, de rekening
import * as T from 'three';import {wereld,pl} from './wereld.js';import {basis,inkt,kring} from './basis.js';import {ss,s5,cl,mix,S,rnd,G} from './kern.js';import {vloot,onder,schoten,woord,turf,zeeuwseVloot} from './extra.js';import {HOEK,R_,F_} from './kaart.js';import {TD,LK} from './stad64.js';
const Z=await fetch('zinnen.json').then(r=>r.json()),z=i=>Z[i].van,e=i=>Z[i].tot,FC=await fetch('focus.json').then(r=>r.json());
const m=(id,n,i,dx=0,dy=0)=>{const q=FC[n][i];return [id,(q[0]+q[2])/2-.5+dx,(q[1]+q[3])/2-.5+dy]};
const X=await wereld({stukken:[
 {id:'FB',s:'film',n:'fortbaksteen',b:18,leun:.62,r:46,f:-2,af:z(84)+1.5},
 {id:'VH',s:'schilderij',n:'vredeshandel',b:52,glad:1.14,helder:1.06,r:34,f:122},
 {id:'BZ',s:'papier',n:'p_breda_zegels',b:36,krul:.4,r:20,f:92,draai:2,op:z(88)+1.6,af:z(103)},
 {id:'B3',s:'papier',n:'p_breda3',b:40,krul:.4,r:62,f:92,draai:-2,op:z(89)+.8,af:z(103)+.2},
 {id:'K3',s:'papier',n:'p_k_teneat',b:21,krul:.12,ruw:.4,r:59.5,f:89.5,y:1.6,draai:1,op:z(91)+.2,af:z(103)+.2},
 {id:'F2',s:'papier',n:'p_foto1672',b:40,krul:.14,ruw:.42,r:41,f:63,draai:-3,op:z(115)+.2},
 {id:'F7',s:'papier',n:'p_foto1667',b:40,krul:.14,ruw:.42,r:86,f:61.5,draai:3,op:z(94)-.5},
 {id:'CL',s:'papier',n:'p_claim168',b:27,krul:.4,r:84,f:-34,draai:2,op:z(110)-.5},
 {id:'LG',s:'papier',n:'p_leeg',b:41,krul:.2,r:46,f:-46,draai:-1,op:z(110)+.7}],
 sleutels:X=>[[z(82)+1.2,[60,3.5],50,0,39],[z(83)+.2,[57.5,2.5],45,-3,38],[z(84)+.2,[52,2],62,0,43],[z(85)+.0,[5,2],56,-4,41],[z(85)+1.0,[7,2],54,-3,41],[z(86)+.6,[59,2],54,4,41],[z(86)+1.2,[58,2],54,4,41],[z(87)+1.1,[32,4],104,0,44],[e(88)-.2,[32,3.5],98,0,44],
  [z(89)+1.0,[34,62],96,0,42],[z(89)+2.6,['VH',0,-.02],44,-4,25],[e(89)+.2,['VH',.03,-.06],33,2,27],[z(90)+1.6,m('BZ','p_breda_zegels',9,-.06,.02),42,0,55],[z(91)-.2,m('BZ','p_breda_zegels',9,.0,.0),25,1,57],
  [z(91)+1.3,m('B3','p_breda3',0,-.10,-.10),40,-1,55],[z(92)+.4,['B3',-.22,-.18],23,0,57],[e(92)+.3,['B3',.16,-.05],21,1,57],[z(93)+.35,m('B3','p_breda3',0,-.02,.03),16,0,58],
  [z(93)+1.45,['K3',0,-.02],24,0,56],[z(94)+.35,['K3',0,.0],21,1,56],[z(94)+1.9,['F7',0,.02],56,0,52],[z(95)-.1,['F7',0,.02],51,0,52],[e(95)+.1,['F7',0,-.03],43,1,54],
  [z(96)+1.2,['F7',-.26,.045],19.5,-2,55],[e(97)-.1,['F7',-.262,.05],16.3,0,56],[z(98)+1.4,['F7',.295,.045],18.5,2,55],[e(99)-.1,['F7',.295,.05],16,0,56],
  [z(100)+1.5,[52,30],98,0,46],[z(101)+.3,[32.5,3.6],110,0,46],[z(102)-.6,[33,4],104,0,45],[z(102)+2.2,[62.5,10],46,-9,35],[z(103)+2.4,[63.4,11.5],38,7,30],[z(104)+.6,[63,9.5],40,1,34],[z(105)+.9,[32.5,3],108,0,44],[e(105)+.2,[32.5,3.4],101,0,44.5],
  [z(107)-.1,[66,40],96,0,46],[z(107)+1.3,['F7',.02,-.03],38,0,54],[z(108)+.3,['F7',.295,.045],19,1,55],[z(109)-.2,['F7',.295,.05],17,1,55],
  [z(109)+2.0,[62,9],53,-3,40],[z(110)-.4,[63.6,8.5],43,2,37],[z(110)+1.6,m('CL','p_claim168',1,-.12,-.12),32,0,55],[z(111)+1.8,m('CL','p_claim168',1,-.06,-.02),14.5,0,58],[e(111)+.1,m('CL','p_claim168',1,-.03,.0),12.5,1,58],
  [z(112)+1.0,m('CL','p_claim168',3,.10,.0),13,0,58],[z(113)+1.4,m('CL','p_claim168',4,.0,.02),13.5,0,58],[z(114)+.4,[51,-50.5],92,0,58],[z(115)-.45,[50,-51.5],85,0,58],[z(115)+1.75,['F2',0,.07],56,0,52],[z(115)+3.35,['F2',0,.13],43,1,53],[z(116)+1.3,[25,109,9],37,-6,22]],
 extra:async X=>{X.st=await basis(X,{vlaggen:{ny:[[-9,'EN']],su:[[-9,'NL'],[z(104)+.2,'EN'],[e(109)-1.3,'NL']]},bord:t=>[1,1]});
  const U=[onder(X.BZ,FC.p_breda_zegels[0],{b:.13}),onder(X.B3,FC.p_breda3[0],{b:.11}),onder(X.B3,FC.p_breda3[3],{b:.12}),onder(X.B3,FC.p_breda3[1],{b:.10}),onder(X.B3,FC.p_breda3[2],{b:.10})],C=[onder(X.CL,FC.p_claim168[1],{b:.12}),onder(X.CL,FC.p_claim168[2],{b:.12}),onder(X.CL,FC.p_claim168[3],{b:.12}),onder(X.CL,FC.p_claim168[4],{b:.12})];
  // de ruil die geen ruil is: twee gebogen pijlen tussen de vlaggen
  const boog=(a,b,h)=>Array.from({length:22},(_,i)=>{const k=i/21;return [mix(a[0],b[0],k),mix(a[1],b[1],k)+h*Math.sin(k*Math.PI)]}),p1=inkt(boog([11,12],[53,12],13),{b:.8,kl:'#7a1a10'}),p2=inkt(boog([53,7],[11,7],-9),{b:.8,kl:'#7a1a10'}),punt=(a,p,b)=>{const o={b:.8,glad:0,kl:'#7a1a10'},q=[inkt([a,p],o),inkt([p,b],o)];return (k,w=0)=>{q[0](Math.min(1,k*2),w);q[1](Math.max(0,k*2-1),w)}},k1=punt([51.9,18.9],[53.5,11.5],[46.0,13.2]),k2=punt([13.4,.3],[10.5,7.4],[18.2,7.0]);
  // op de foto: vinger op Manhattan en op Suriname
  const F=X.F7,cir=(u,v,r,pl_=.8)=>inkt(Array.from({length:34},(_,i)=>{const a=-1.8+i/33*6.7;return [u+Math.cos(a)*r,v+Math.sin(a)*r*F.b/F.h*pl_]}),{op:F,b:.16}),c1=cir(-.290,-.050,.080),c2=cir(.331,-.047,.107,.66);
  const vl=await vloot([0,1,2,3,4,5].map(i=>({vlag:'EN',ease:1,weg:z(110),baan:[[z(101)+.2+i*.15,[38,43,33,48,28,54][i],[52,56,58,60,64,64][i],5],[z(102)+1.2,[50,56,46,62,42,68][i],[30,33,36,37,41,41][i],4.6],[z(103)+.2,[56.5,70.5,51.8,75.6,62.6,48.4][i],[12.6,14.6,15.4,19.6,22.6,22][i],3.8]]})));
  const vZ=await vloot(zeeuwseVloot(z));
  X.zeeaan=t=>t>z(111)?1:0;const vm=t=>mix(1,.70,ss(t,z(101)+.6,z(102)+1.6)*(1-ss(t,z(104)+.4,z(105)+.6)));X.K3.position.y=X.B3.position.y+X.B3.hoogte((59.5-62)/X.B3.b,(92-89.5)/X.B3.h)+.30;const K3b=X.K3.position.clone(); // het kaartje wordt van rechts op het verdrag geschoven
  const F0=pl(63.6,1.2,1.6),sp=[[56.5,12.6],[70.5,14.6],[51.8,15.4],[75.6,19.6]],L=[];for(let i=0;i<20;i++){const t=z(102)+2.6+i*.29+rnd(i*3.1)*.12,s=sp[i%4],p=pl(s[0]+(rnd(i)-.5)*1.6,s[1]-1.0,1.0),d=F0.clone().sub(p).normalize();L.push({t,p,d,s:1.5})}for(let i=0;i<9;i++){const s=sp[i%2],p=pl(61+rnd(i*7)*4,3.6,1.7),d=pl(s[0],s[1],1.2).sub(p).normalize();L.push({t:z(102)+3.0+i*.56,p,d,s:1.35})}const sc=schoten(L,{wind:[.3,-.5]});
  const ly=X.LG.position.y+.42,o1={dx:1.18,dy:2.28,h:1.70,b:.27,kl:0x3a100a,y:ly},t1=turf(168,24,[45.0,-30.6],o1),t2=turf(8,8,[36.2,-50.0],o1),t3=turf(126,24,[45.0,-55.9],o1),wo={b:23,h:2.9,fs:148,kl:'#5a140a',y:ly+.02,draai:-1},w1=woord(X.A,'168 enslaved people',[46,-27.2],wo),w2=woord(X.A,'8 copper kettles',[46,-47.1],wo),w3=woord(X.A,'126 cattle',[46,-52.9],wo);
  // de kaart bevriest: de wind valt stil, alles staat even doodstil en wordt koel van kleur
  const t0=z(101)+.25,t2_=z(102)-.55;X.klok=t=>{if(t<t0)return t;if(t<t2_)return t0+.25*(1-Math.exp(-(t-t0)*4));const k=t0+.25+(t-t2_)*Math.min(1,(t-t2_)/.8);return mix(k,t,s5(t,t2_+1,z(105)+2))};const ijs=t=>ss(t,t0,t0+.9)*(1-ss(t,t2_-.1,t2_+.8));X.graad=t=>{const k=ijs(t);if(k>0){G.tint.value.set(mix(1.03,.90,k),mix(1,.99,k),mix(.955,1.10,k));G.verz.value=mix(1.02,.72,k)}};
  X.per=(t,c)=>{TD.value=X.klok(t);X.st(X.klok(t));p1(ss(t,z(87)-.1,z(87)+.9),ss(t,z(88)+1.2,z(88)+2.2));k1(ss(t,z(87)+.8,z(87)+1.1),ss(t,z(88)+1.2,z(88)+2.2));p2(ss(t,z(87)+.3,z(87)+1.3),ss(t,z(88)+1.2,z(88)+2.2));k2(ss(t,z(87)+1.2,z(87)+1.5),ss(t,z(88)+1.2,z(88)+2.2));
   U[0](ss(t,z(90)+.9,z(90)+2.0));U[1](ss(t,z(93)+.2,z(93)+1.2));U[2](ss(t,z(94)+1.1,z(94)+1.9));U[3](ss(t,z(93)+.9,z(93)+1.4));U[4](ss(t,z(93)+1.3,z(93)+1.9));c1(ss(t,z(96)+.6,z(96)+1.7));c2(ss(t,z(98)+.9,z(98)+2.0));
   X.K3.position.copy(K3b).addScaledVector(R_,46*(1-s5(t,z(93)+.25,z(93)+1.15)));X.F.maat('su',vm(t));vl(t);vZ(t);sc(t);C[0](ss(t,z(111)+2.6,z(111)+3.6));C[1](ss(t,z(112)+.0,z(112)+.5));C[2](ss(t,z(112)+.5,z(112)+1.2));C[3](ss(t,z(113)+.3,z(113)+1.2));t1(t,z(111)+1.5,3.2);t2(t,z(112)+.2,.8);t3(t,z(113)+.2,1.6);w1(ss(t,z(111)+1.2,z(111)+2));w2(ss(t,z(112),z(112)+.6));w3(ss(t,z(113),z(113)+.6))}}});
window.klaar=true;
