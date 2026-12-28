// h9.js : 435 tot 517 s. 1672: de oorlog met Engeland en Frankrijk, het land onder water, dan terug naar het raam in New York. augustus 1673: Nederlandse schepen, Evertsen, het kanon, de aanval, Nieuw-Oranje, de Suriname
import * as T from 'three';import {wereld,pl,plaatje} from './wereld.js';import {basis} from './basis.js';import {ss,s5,cl,mix,S,rnd,G} from './kern.js';import {stadje,naambord} from './stadje.js';import {vloot,onder,schoten} from './extra.js';import {kamer} from './kamer.js';import {papier} from './papier.js';import {schilderij} from './relief.js';import {stuk} from './stuk.js';import {dek,sloep,mannen,strand} from './dek.js';import {HOEK} from './kaart.js';import {V} from './stad64.js';
const EN=(e,n,h=0)=>new T.Vector3(e/100,h/100,-n/100),rf=(e,n)=>{const x=e/100,z=-n/100;return [x*.4566+z*.8897,x*.8897-z*.4566]};
const Z=await fetch('zinnen.json').then(r=>r.json()),z=i=>Z[i].van,e=i=>Z[i].tot,FC=await fetch('focus.json').then(r=>r.json()),A=-76.5,AD=62.8-9;let KM,DK,PV,EV,BK,HO;
const kp=(x,y,z_)=>KM.p(x,y,z_),dk=(x,y,z_)=>DK.p(x,y,z_),op=(P,fx,fy)=>{P.updateWorldMatrix(true,true);return P.localToWorld(new T.Vector3((fx-.5)*P.b,.5,(fy-.5)*P.h))},sr=[1.35,-2.55];
const X=await wereld({stukken:[
 {id:'F7',s:'papier',n:'p_foto1667',b:40,krul:.14,ruw:.42,r:86,f:61.5,draai:3},
 {id:'F2',s:'papier',n:'p_foto1672',b:40,krul:.14,ruw:.42,r:41,f:63,draai:-3,op:z(115)+.2},
 {id:'LG',s:'papier',n:'p_leeg',b:41,krul:.2,r:46,f:-46,draai:-1},
 {id:'SB',s:'schilderij',n:'solebay',b:40,glad:1.14,helder:1.22,r:27,f:122},
 {id:'KC',s:'stuk',n:'charles2',b:9.5,diep:1.2,licht:.14,leun:.16,voet:.42,r:20,f:100,op:z(116)+.5},
 {id:'KL',s:'stuk',n:'louis',b:10.5,diep:1.2,licht:.5,leun:.16,voet:.42,r:34.5,f:100,op:z(116)+1.6},
 {id:'LO',s:'schilderij',n:'lobith',b:38,glad:1.14,helder:1.14,r:72,f:122},
 {id:'IN',s:'film',n:'inundatie',b:24,leun:.55,helder:1.15,r:104,f:108,op:z(116)+3,start:z(117)+2.6,van:4.67}],
 sleutels:X=>{const q=KM.Q;return [[z(114)+.4,[51,-50.5],92,0,58],[z(115)-.45,[50,-51.5],85,0,58],[z(115)+1.75,['F2',0,.07],56,0,52],[z(115)+3.35,['F2',0,.13],43,1,53],
  [z(116)+1.15,['SB',.0,-.05],46,-5,26],[z(116)+2.0,['SB',.0,-.025],41,-3,26],[z(116)+3.0,[27.4,102.3,6.2],37,0,24],[e(116)+.15,[28,101.5,6.0],32.5,3,23],
  [z(117)+1.1,['LO',.03,-.06],40,0,26],[z(117)+2.5,['LO',.13,-.13],25,-2,27],[z(117)+3.8,['IN',0,.09],35,2,32],[e(117)+.2,['IN',0,.12],28.5,-1,33],
  [z(118)+.8,[60,60],98,0,46],[z(118)+2.0,[9,7],40,0,44],[z(119)-.1,[1.6,-.4],12,-18,36],[z(119)+1.1,EN(148,-116,6),4.1,-62,24,33],[z(119)+2.5,kp(-6,74,-420),150*q,A+4,7,42],[z(120)+.7,kp(1,58,-130),128*q,A+1,5,41],
  [z(120)+1.7,kp(3,55,-45),142*q,A,4.5,40],[z(121)+.2,kp(6,56,-45),112*q,A,3,41],[e(121)+.0,kp(9,64,-45),66*q,A+1,1,42],
  [z(122)+1.0,kp(50,56,-38),110*q,A-6,2,40],[z(122)+2.2,kp(58,56,-38),66*q,A-4,3,40],[e(122)+.1,HO.punt(.86,.60),30*q,A-2,5,40],
  [z(123)+.9,kp(86,64,-38),88*q,A-5,2,40],[z(123)+1.9,kp(87,66,-38),74*q,A-4,2,40],[z(123)+3.9,kp(-82,60,-38),104*q,A+6,2,40],[e(123)+.0,kp(-84,61,-38),84*q,A+5,2,40],
  [z(124)+1.2,kp(-8,3,14),112*q,A+2,48,40],[z(125)+.2,op(PV,.60,.74),92*q,A,55,40],[z(125)+1.9,op(PV,.67,.83),46*q,A,59,40],
  [z(125)+4.0,op(PV,.49,.62),54*q,A+1,56,40],[z(126)+.75,kp(1,60,-120),128*q,A+1,7,42],[z(126)+1.45,kp(-6,74,-420),150*q,A+6,6,42],[z(127)+.75,EN(40,-70,14),1.75,-40,20,36],[e(127)+.5,EN(-6,-14,11),1.95,-8,23,33],
  [z(128)+1.5,EN(-14,-205,2),1.15,14,18,35],[e(128)-.1,EN(-25,-300,3),.66,34,14,37],
  [z(129)+1.0,dk(-30,22,-8),104*q,AD+2,11,38],[z(129)+2.4,dk(-46,19,0),58*q,AD-3,10,38],[e(129)+.1,dk(-49,18,2),40*q,AD-6,9,38],
  [z(130)+.4,dk(28,41,-44),74*q,AD+4,6,38],[e(130)+.1,dk(29,42,-44),58*q,AD+2,5,38],[z(131)+.9,dk(6,52,-90),96*q,AD,5,40],[e(131)+.1,dk(2,56,-150),88*q,AD-3,6,40],
  [z(132)+1.4,EN(-20,-105,8),2.5,34,13,37],[z(133)+.7,EN(-72,-8,3),1.45,16,21,34],[e(133)+.15,EN(-66,0,3),.92,2,23,33],
  [z(134)+1.7,EN(-20,-2,11),1.9,-6,21,33],[e(134)+.1,EN(-38,-30,17),1.75,1,20,33],
  [z(135)+.1,[1.5,-3.6],10.4,0,35,34],[z(135)+1.7,[1.6,-3.9],9.2,1,34,34],[e(135)+.1,[1.6,-3.8],8.6,-3,31,34],
  [z(136)+1.6,[sr[0],sr[1]-.05,.20],4.2,-8,26,34],[z(137)-.3,[sr[0],sr[1]-.44,.17],3.1,-2,25,34],[e(137)+.1,[sr[0],sr[1]-.48,.16],2.7,3,25,34],
  [z(138)-1.0,[12,2],48,0,42,34],[z(139)+.2,[40,20],172,0,57,33],[z(140)+.5,[38,15],158,0,53,33],[e(140)+.7,[35,8],124,0,48,33],[z(141)+2.4,[32,4],97,0,45,33]]},
 extra:async X=>{X.st=await basis(X,{vlaggen:{ny:[[-9,'EN'],[z(134)+1,'NL']],su:[[-9,'NL']]},bord:t=>[ss(t,z(138)-1.2,z(138)-.2)+(1-ss(t,z(118)+.9,z(118)+1.6)),1]});X.dorp=await stadje(X,{zonder:[0,1,2,4],molen:0});X.bord=await naambord('NEW YORK','NEW ORANGE');KM=await kamer();DK=await dek();
  // aan de muur: rechts Evertsen en zijn hoed aan een houten pen, links Benckes. op tafel de echte kaart met zijn vloot
  EV=await schilderij('evertsen',{b:36,verte:1.6,helder:1.16,leun:0,rand:2.6,golf:0,wolk:0});KM.MU.add(EV);EV.position.set(88,64-EV.h/2-2.6+6,1.2);
  BK=await stuk('binkes',{b:44,diep:3,licht:.5,slag:[-.030,-.032,.62,.020]});BK.traverse(o=>{o.castShadow=false});KM.MU.add(BK);BK.position.set(-85,60-BK.h/2+6,2.0);HO=await stuk('hoed',{b:20,licht:.75});KM.MU.add(HO);HO.position.set(52.5,46.75+6,10.4);{const m=new T.MeshStandardMaterial({color:0x4f3623,roughness:.6}),o=new T.Mesh(new T.BoxGeometry(20.6,1.5,19),m),b1=new T.Mesh(new T.BoxGeometry(1.6,8,8),m),b2=b1.clone();o.position.set(52.4,46+6,9.4);b1.position.set(45.4,41.5+6,4);b2.position.set(59.4,41.5+6,4);for(const q of [o,b1,b2]){q.castShadow=q.receiveShadow=true;KM.MU.add(q)}}
  PV=await papier('p_vlootevertsen',{b:86,krul:.35});KM.TA.add(PV);PV.position.set(2,.4,19);PV.rotation.y=-.02;
  const U=[onder(PV,FC.p_vlootevertsen[0].map((v,i)=>i%2?v+.012:v),{b:.22}),onder(PV,[.445,.612,.655,.622],{b:.22})];
  // de vloot: twee schepen voor het raam, drie bij het fort, en een klein schip dat blijft liggen
  const B=(L)=>L.map(([t,a,b,l=.5])=>[t,...rf(a,b),l]),v=await vloot([
   {vlag:'NL',y:0,baan:B([[z(118)-1,-10,-420],[z(119)-.6,40,-364],[z(119)+1.3,122,-286],[z(120)+.8,182,-236],[z(121)-.2,222,-206],[z(121)+8,232,-200],[600,236,-199]])},
   {vlag:'NL',y:0,baan:B([[z(118)-1,110,-470],[z(119)-.4,160,-410],[z(119)+1.6,226,-322],[z(120)+1.2,280,-268],[z(121)+.6,322,-226],[z(121)+9,332,-210],[z(128),300,-168],[z(132),262,-150],[600,264,-148]])},
   {vlag:'NL',y:0,weg:z(129),baan:B([[z(118)-1,240,-520],[z(119)+1,316,-404],[z(121)+1,392,-330],[z(121)+12,420,-306],[600,424,-303]])},
   {vlag:'NL',y:0,baan:B([[z(118),60,-520],[z(120)+2,150,-330],[z(122)+3,156,-206],[600,157,-200]])},
   {vlag:'NL',y:0,baan:B([[z(118),-260,-430],[z(127),-222,-338],[z(128)+1.5,-190,-290],[z(129)+2.4,-62,-214],[z(134)+.6,-60,-214],[z(135)+3.2,-172,-128],[600,-180,-104]])},
   {vlag:'NL',y:0,baan:[[z(118),sr[0]-1.7,sr[1]-.12,.46],[z(121),sr[0]-.1,sr[1]-.01,.46],[600,sr[0]+.03,sr[1]+.01,.46]]}]);
  // het bootje van het fort naar de vloot
  const SL=sloep({len:.115}),bp=new T.CatmullRomCurve3([[-4,-148],[-10,-190],[-20,-262],[-26,-318],[-29,-352]].map(q=>EN(...q)),false,'centripetal');
  const hoogte=X.dorp.W.hoogte;
  // landing: twaalf boten op het strand en precies zeshonderd mannen in zes vakken
  const hk=Math.atan2(100,22),vk=[[-82,-17],[-78.2,.2],[-74.4,17.4],[-65.6,-20.6],[-61.8,-3.4],[-58,13.8]].map(q=>[...q,hk]),MN=mannen(600,vk,{per:100,rij:10,maat:.0165,dx:1.42,dy:1.42,van:[-22,5]}),LB=[],SR=strand(X.dorp.W);for(let i=0;i<12;i++){const o=sloep({len:.10});o.rotation.y=.15+(rnd(i)-.5)*.3;const n=-46+i*8.4,e=SR.rand(n,-8.4+1.8*(rnd(i*2.7)-.5));o.userData.p=EN(e,n,SR.h(e,n)+.15);o.userData.q=EN(e-62-6*rnd(i*1.9),n-10,.25);LB.push(o)}
  // schoten: eerst de schepen, dan het fort terug
  const L=[],doel=EN(-6,-8,8),sch=[[157,-201],[-58,-214],[233,-200],[-30,-372]];for(let i=0;i<24;i++){const s=sch[i%4],t=z(131)+.35+i*.155+rnd(i*3.1)*.10,p=EN(s[0]+(rnd(i)-.5)*30,s[1]+5,5+rnd(i*2)*2),d=doel.clone().sub(p).normalize();if(i%4==3){p.copy(EN(-62+rnd(i*5)*70,-368,5))}L.push({t,p,d,s:.17+.05*rnd(i*7)})}for(let i=0;i<16;i++){const b=[[-52,-30],[-34,-58],[8,-52],[30,-20]][i%4],p=EN(b[0],b[1],9),s=sch[(i+1)%3],d=EN(s[0],s[1],6).sub(p).normalize();L.push({t:z(132)+.15+i*.17+rnd(i*9)*.08,p,d,s:.13+.04*rnd(i*3)})}const sc=schoten(L,{wind:[.45,-.25]});
  // koperen naamplaatje bij het schip
  const np=plaatje(['SURINAME','ship, 1673'],1.02),NP=new T.Group();NP.add(np);np.position.y=np.userData.h*.55;NP.rotation.y=HOEK;NP.position.copy(pl(sr[0]+.05,sr[1]-1.42,.03));S.add(NP);
  X.zeeaan=t=>t<z(119)+.4||t>z(138)-1.2?1:0;
  X.lmin=t=>t<z(119)+1?mix(16,2.6,ss(t,z(118)+2,z(119)+.8)):t<z(119)+2.4?mix(2.6,.52,ss(t,z(119)+1.0,z(119)+2.2)):t<z(127)-.6?.52:t<z(128)+2?mix(.52,1.7,ss(t,z(127)-.6,z(127)+.6)):t<z(131)?mix(1.7,.62,ss(t,z(128)+2,z(129)+.6)):t<z(135)?mix(.62,1.9,ss(t,z(131),z(132)+.6)):t<z(138)-1.4?1.9:mix(1.9,16,ss(t,z(138)-1.6,z(138)-.1));
  X.nabij=(t,d)=>Math.max(.0016,cl(d*.02,.0016,1.2));X.rol=t=>(1-ss(t,z(118)+2.0,z(119)+.8))+ss(t,z(138)-1.2,z(138)-.1);X.ap=(t,d)=>d>16?0:t<z(119)+1||t>z(127)?(t>z(129)-.2&&t<z(131)+.3?2.6:2.0)*(1-ss(d,8,16)):1.6;
  const av=t=>ss(t,z(134)-.6,z(134)+2.6)*(1-ss(t,z(135)+.3,z(135)+2.2));X.donker=t=>.12*ss(t,z(119)+1,z(120))*(1-ss(t,z(135),z(135)+2))+.60*av(t);X.graad=t=>{const k=av(t);if(k>0){G.tint.value.set(mix(1.03,1.17,k),mix(1,.96,k),mix(.955,.72,k));G.exp.value=mix(1.10,1.0,k)}};
  const J3=X.A.jaar('1673');J3.visible=false;
  X.per=(t,c)=>{X.st(t);J3.visible=t>z(138)+.3;J3.material.opacity=ss(t,z(138)+.3,z(138)+1.2);const zee=ss(t,z(119)-.4,z(119)+1.9)*(1-ss(t,z(134)-.3,z(134)+2.6)),op_=t>z(126)+1.5||t<z(119)+2.55?0:1,groot=ss(t,z(138)-1.6,z(138)-.2);
   X.A.G.visible=zee<.62;X.F.SU.visible=zee<.4;for(const o of Object.values(X.A.lab))o.visible=o.visible&&zee<.4;for(const k of ['F7','F2'])X[k].visible=X[k].visible&&zee<.4;for(const k of ['LG','SB','KC','KL','LO','IN'])X[k].visible=X[k].visible&&t<z(119);
   X.F.NY.visible=t>z(138)-1.5||t<z(118)+1.5;if(t>z(138)-2)X.F.NY.scale.setScalar(mix(1,9.5,s5(t,z(138)-1.5,z(138)+.1)));else X.F.NY.scale.setScalar(mix(9.5,1,s5(t,z(118)+.6,z(118)+1.5)));
   KM.zet(t,{zee,op:op_,donker:.30+.65*av(t)});KM.K.visible=op_>.002;KM.koepel.visible=zee>.3;const opdek=t>z(128)-.6&&t<z(132)+1.6;DK.zet(opdek,zee);DK.ZL.zet(cl((t-z(130)+1)/40));
    X.dorp(t,{aan:[z(118)+1.0,z(118)+2.0],groei:[z(118)+1.5,z(118)+2.8],vlaggen:[[-9,'EN'],[z(134)+1.5,'NL']],uit:z(138)-1.9});{const k=1+.9*ss(t,z(128)+2,z(129)+.5)*(1-ss(t,z(131)+1.2,z(132)+1.2));for(const q of ['EN','NL'])X.dorp.L.vl[q].scale.multiplyScalar(k)}if(X.dorp.L.bos)for(const b of X.dorp.L.bos)b.visible=zee>.5;v(t,t>z(118)+1.2&&t<z(138)-.9?1:0);
   if(op_>0){EV.zet(c.p,1)}U[0](ss(t,z(125)+.5,z(125)+1.4));U[1](ss(t,z(125)+2.9,z(125)+3.7));
   SL.visible=t>z(128)-1&&t<z(130)+3;if(SL.visible){const k=mix(0,1,cl((t-z(128)+.2)/4.6)),u=k*k*(3-2*k)*.35+k*.65,p=bp.getPoint(u),d=bp.getTangent(cl(u,.01,.99));SL.position.copy(p);SL.position.y=.002+.0012*Math.sin(t*2.1);SL.rotation.set(.03*Math.sin(t*1.7),Math.atan2(-d.z,d.x),.02*Math.sin(t*2.3));SL.roei(u<.985?t:0)}
   for(const [i,o] of LB.entries()){o.visible=t>z(132)-.2&&t<z(135)+1;const k=s5(t,z(132)+i*.05,z(133)+.1+i*.05);o.position.copy(o.userData.q).lerp(o.userData.p,k);SR.zet(t,ss(t,z(126)+.8,z(126)+1.4)*(1-ss(t,z(138)-2.4,z(138)-1.9)));o.roei(k<1?t+i:0)}MN(t,z(133)-.15,1.5,hoogte);if(t>z(135)+1.2)MN(-99,0,1,hoogte);sc(t);
   X.bord(ss(t,z(134)+2.2,z(135)+.2)*(1-ss(t,z(136)+.0,z(136)+.9)),ss(t,z(135)+.55,z(135)+1.45));const k=s5(t,z(137)-.35,z(137)+.35)*(1-s5(t,z(138)-1.9,z(138)-1.2));NP.visible=k>.01;np.rotation.x=mix(-1.6,-.30,k)}}});
window.klaar=true;
