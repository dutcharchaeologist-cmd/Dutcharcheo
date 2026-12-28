// h4.js : 162,5 tot 224 s. een kamer aan het water: Stuyvesant, het kruit, het aanbod, de verscheurde brief, twee schepen voor het raam, het verzoekschrift, New York
import * as T from 'three';import {wereld,pl} from './wereld.js';import {basis,inkt} from './basis.js';import {ss,s5,cl,mix,S} from './kern.js';import {stadje,naambord} from './stadje.js';import {vloot,onder,engelseVloot} from './extra.js';import {kamer} from './kamer.js';import {papier} from './papier.js';import {schilderij} from './relief.js';import {stuk} from './stuk.js';import {scheurbrief} from './brief.js';
const EN=(e,n,h=0)=>new T.Vector3(e/100,h/100,-n/100),rf=(e,n)=>{const x=e/100,z=-n/100;return [x*.4566+z*.8897,x*.8897-z*.4566]};
const Z=await fetch('zinnen.json').then(r=>r.json()),z=i=>Z[i].van,e=i=>Z[i].tot,FC=await fetch('focus.json').then(r=>r.json()),A=-76.5;let KM,PT,PE,ST;
const kp=(x,y,z_)=>KM.p(x,y,z_),Q=()=>KM.Q,op=(P,fx,fy)=>{P.updateWorldMatrix(true,true);return P.localToWorld(new T.Vector3((fx-.5)*P.b,.5,(fy-.5)*P.h))};
const X=await wereld({stukken:[{id:'PS',s:'schilderij',n:'waterlant',b:25,verte:3.4,helder:1.28,r:64.2,f:6.5}],
 sleutels:X=>{const q=Q();return [[z(41)+2.7,[25,17],30,-6,15],[e(41)+.1,[25,17],21,6,13],[z(42)+.9,[6,4],36,0,44],[e(42)+.1,[1.6,-.4],12,-18,36],[164.5,EN(148,-116,6),4.1,-62,24,33],[165.9,new T.Vector3(2.2724,.1862,2.0829),.333,A+4,7,42],[166.9,kp(1,58,-130),128*q,A+1,5,41],
  [168.0,kp(3,55,-45),142*q,A,4,40],[169.6,kp(80,60,-38),118*q,A-9,2,40],[172.0,kp(83,61,-38),92*q,A-5,2,40],[173.3,kp(46,3,10),98*q,A-3,33,40],[174.5,kp(43,3,9),82*q,A-1,35,40],
  [175.7,kp(-6,48,-45),134*q,A+3,7,40],[177.3,kp(-80,57,-38),112*q,A+8,3,40],[178.9,kp(-82,57,-38),92*q,A+6,2,40],
  [180.8,kp(-22,3,10),104*q,A+2,46,40],[182.6,kp(-17,2,10),92*q,A,50,40],[184.6,kp(16,3,12),104*q,A-1,48,40],[189.0,kp(12,3,11),84*q,A+1,52,40],
  [190.9,kp(0,55,-45),138*q,A,5,41],[196.6,kp(1,53,-45),104*q,A,3,42],[199.5,kp(0,50,-45),86*q,A,2,43],
  [201.8,op(PE,.42,.45),94*q,A-2,50,40],[204.4,op(PE,.36,.72),70*q,A-1,54,40],[206.8,op(PE,.36,.842),40*q,A,58,40],[211.0,op(PE,.415,.846),25*q,A,60,40],
  [212.75,kp(1,60,-120),128*q,A+1,7,42],[213.5,kp(-6,74,-420),150*q,A+6,6,42],[214.9,EN(70,-76,14),1.8,-46,21,37],[z(55)+4.6,EN(6,-10,12),2.35,-16,25,33],[219.4,EN(-40,-34,17),1.7,2,20,33],[220.6,[1.5,-3.6],10.5,0,36,34],[224.0,[2.6,-2.4],16,3,42,34],[226.6,[44,14],165,38,61,34]]},
 extra:async X=>{X.st=await basis(X,{vlaggen:{ny:[[-9,'WIC']],su:[[-9,'EN']]},bord:t=>[0,1]});X.F.NY.visible=false;X.dorp=await stadje(X,{zonder:[0,1,2],molen:0});X.bord=await naambord('NEW AMSTERDAM','NEW YORK');KM=await kamer();
  // echte stukken in de kamer: portret en schilderij aan de muur, kruithoorn en musket op tafel, papieren
  ST=await schilderij('stuyvesant',{b:37,glad:1.14,helder:1.22,leun:0,rand:2.6});const LS=await schilderij('straatje',{b:36,glad:1.14,helder:1.1,leun:0,rand:2.4});for(const [o,x,y] of [[ST,86,61],[LS,-84,57]]){KM.MU.add(o);o.position.set(x,y-o.h/2-2.6+6,1.2)}
  const KH=await stuk('kruithoorn',{b:19,diep:1.2,licht:.4,slag:[.035,-.045,.62,.022]}),MK=await stuk('musket',{b:86,diep:.9,licht:.35,slag:[.006,-.011,.62,.0055]});KM.TA.add(KH,MK);KH.position.set(40,.12,14);KH.rotation.set(-1.46,.0,.35);MK.position.set(66,.16,34);MK.rotation.set(-1.50,.06,0);
  PT=await papier('p_scheur',{b:46,krul:.35});PE=await papier('p_petitie',{b:64,krul:.35});const BR=scheurbrief({b:38,h:28});KM.TA.add(PT,PE,BR);X.vallend=[[PT,180.2],[PE,200.7]];PT.position.set(-30,.3,14);PT.rotation.y=.05;PE.position.set(2,1.5,20);PE.rotation.y=-.03;BR.position.set(24,.3,13);BR.rotation.y=-.07;
  const U1=onder(PT,[.68,.4625,.991,.463],{b:.16}),U2=onder(PT,[.572,.283,.913,.286],{b:.16}),U3=onder(PE,FC.p_petitie[0],{b:.16});
  const v=await vloot(engelseVloot(z));
  X.zeeaan=t=>t<164.6||t>216.4?1:0;X.lmin=t=>t<164.6?mix(16,2.6,ss(t,162,164)):t<166?mix(2.6,.52,ss(t,164.6,165.8)):t<213.2?.52:t<215?mix(.52,2.2,ss(t,213.2,214.4)):mix(2.2,16,ss(t,221,226));X.nabij=(t,d)=>Math.max(.0016,cl(d*.02,.0016,1.2));X.rol=t=>1-ss(t,z(42)+1,z(43)-.6);X.ap=(t,d)=>d>16?0:t<164.5||t>214.5?2.2*(1-ss(d,8,16)):1.6;
  X.per=(t,c)=>{X.st(t);X.F.NY.visible=t>224.8;const zee=ss(t,163.0,165.7)*(1-ss(t,214.3,217.6)),op_=t>213.55||t<165.95?0:1;X.A.G.visible=zee<.62;X.PS.visible=zee<.4;X.F.SU.visible=zee<.4;for(const o of Object.values(X.A.lab))o.visible=o.visible&&zee<.4;
   KM.zet(t,{zee,op:op_});MK.visible=KH.visible=t<177.2;X.dorp(t,{aan:[-9,-8],groei:[-7,-6],vlaggen:[[-9,'WIC'],[218.2,'EN']]});if(X.dorp.L.bos)for(const b of X.dorp.L.bos)b.visible=zee>.5;v(t);X.bord(t<200?1-ss(t,z(43)-1.3,z(43)-.2):ss(t,215.8,217),t<200?0:ss(t,220.45,221.35));
   if(op_>0){ST.zet(c.p,1);LS.zet(c.p,1)}PT.val(t-180.2,70);if(t>200.4)PT.visible=false;BR.visible=t>179.6&&t<200.6;BR.position.y=.3+70*Math.pow(1-cl((t-179.6)/.6),2);BR.zet(s5(t,z(48)+1.2,z(48)+2.3)*(1-s5(t,z(49)+1.6,z(49)+3.4)),ss(t,z(49)+1.6,z(49)+3.4));PE.val(t-200.7,80);
   U2(ss(t,z(47)+.9,z(47)+1.9));U1(ss(t,z(48)+.6,z(48)+1.6));U3(ss(t,z(53)+1.8,z(53)+3.1))}}});
window.klaar=true;
