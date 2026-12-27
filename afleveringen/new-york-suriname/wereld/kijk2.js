// kijk2.js : proef van de kamer met uitzicht op de haven
import * as T from 'three';import {wereld} from './wereld.js';import {stadje} from './stadje.js';import {kamer} from './kamer.js';import {schip} from './schepen.js';import {V} from './stad64.js';import {ss,S as T_S} from './kern.js';import {papier} from './papier.js';
let KM;const A=-76.5;
const X=await wereld({stukken:[],sleutels:X=>[[0,V(170,-140,8),1.5,A+4,20,36],[3,V(170,-140,8),1.5,A+4,20,36],[6,KM.p(0,56,-45),70*KM.Q,A,4,40],[9,KM.p(0,56,-45),70*KM.Q,A,4,40],[12,KM.p(0,44,-45),150*KM.Q,A+4,9,38],[15,KM.p(0,44,-45),150*KM.Q,A+4,9,38],[18,KM.p(0,4,-8),120*KM.Q,A-3,34,38],[21,KM.p(0,4,-8),120*KM.Q,A-3,34,38],[24,KM.p(0,62,-45),92*KM.Q,A,-2,44],[27,KM.p(0,62,-45),92*KM.Q,A,-2,44]],
 extra:async X=>{const s=await stadje(X);KM=await kamer();const a=await schip('EN',.52),b=await schip('EN',.46);T_S.add(a,b);a.position.copy(V(205,-190,0));a.rotation.y=.5;b.position.copy(V(300,-170,0));b.rotation.y=.35;
  X.lmin=t=>t<4?1.4:t<22?.46:2;X.nabij=(t,d)=>Math.max(.0016,d*.02);X.rol=()=>0;X.ap=(t,d)=>1.2;
  const P=await papier('p_scheur',{b:44});KM.TA.add(P);P.position.set(-4,.4,-2);P.rotation.y=.08;
  X.per=t=>{s(t,{aan:[-9,-8],groei:[-7,-6]});X.A.G.visible=false;KM.zet(t,{zee:1,op:t<4?.55:1});P.val(9);const v=.0;a.position.y=Math.sin(t*.9)*.0012;b.position.y=Math.sin(t*.8+1)*.0012}}});
window.klaar=true;
