import * as T from 'three';import {wereld,pl} from './wereld.js';import {ss,s5,S,cl,mix,G} from './kern.js';import {stadje} from './stadje.js';import {vloot} from './extra.js';import {kamer} from './kamer.js';import {geschut,Q} from './geschut.js';import {basis} from './basis.js';import {V} from './stad64.js';
const EN=(e,n,h=0)=>new T.Vector3(e/100,h/100,-n/100),rf=(e,n)=>{const x=e/100,z=-n/100;return [x*.4566+z*.8897,x*.8897-z*.4566]};let DK,KM;const dk=(x,y,z)=>DK.p(x,y,z),q=Q,AD=62.8-3.5;
const X=await wereld({stukken:[],sleutels:X=>[
 {van:0,id:'dek',K:[[0,dk(4,30,-70),215*q,AD+5,8,27],[4,dk(1,33,-70),180*q,AD+2.5,6.5,26]],ap:2.2,mx:8,scherp:[[0,dk(0,20,0)],[2.6,EN(-20,-10,8),1.0]]},
 {van:4,id:'laag',K:[[4,EN(10,-150,14),5.0,62.8-14,5.5,24],[8,EN(-4,-120,14),4.0,62.8-9,4.4,24]]},
 {van:8,id:'laag2',K:[[8,EN(60,-230,14),2.9,62.8+34,7,28],[12,EN(20,-200,14),2.6,62.8+24,6,28]]}],
 extra:async X=>{X.st=await basis(X,{vlaggen:{ny:[[-9,'EN']],su:[[-9,'NL']]},bord:()=>[0,0],metZee:0});X.dorp=await stadje(X,{zonder:[0,1,2,4],molen:0});KM=await kamer();DK=await geschut();
  const B=(L)=>L.map(([t,a,b,l=.5])=>[t,...rf(a,b),l]),v=await vloot([{vlag:'NL',y:0,baan:B([[-5,92,-372],[25,40,-215]])},{vlag:'NL',y:0,baan:B([[-5,215,-330],[25,150,-190]])},{vlag:'NL',y:0,baan:B([[-5,-60,-420],[25,-90,-260]])},{vlag:'NL',y:0,baan:B([[-5,330,-440],[25,260,-300]])}]);
  X.lmin=t=>t<4?.6:1.7;X.nabij=(t,d)=>Math.max(.0016,cl(d*.02,.0016,1.2));X.rol=t=>0;
  X.per=(t,c)=>{X.st(t);X.A.G.visible=false;X.F.SU.visible=X.F.NY.visible=false;for(const o of Object.values(X.A.lab))o.visible=false;KM.zet(t,{zee:1,op:0,donker:.1});KM.koepel.visible=true;X.dorp(t,{aan:[-3,-2],groei:[-2,-1],vlaggen:[[-9,'EN']]});for(const z of ['EN','NL'])X.dorp.L.vl[z].scale.multiplyScalar(1.9);if(X.dorp.L.bos)for(const b of X.dorp.L.bos)b.visible=true;v(t,1);DK.zet(t<4,t,[1,s5(t,.4,1.5),1])}}});
window.klaar=true;
