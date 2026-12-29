// h12.js : 660 tot 768 s. Suriname werd wel verkocht. wie er niets gevraagd werd, de slavernij, de Marrons, 1863, 1975, en dan: Amsterdam
import * as T from 'three';import {wereld,pl,plaatje} from './wereld.js';import {basis,inkt} from './basis.js';import {ss,s5,cl,mix,S,rnd,tx,G} from './kern.js';import {onder,munten,woord,turf,vloot} from './extra.js';import {stadje} from './stadje.js';import {schilderij} from './relief.js';import {HOEK} from './kaart.js';
const Z=await fetch('zinnen.json').then(r=>r.json()),z=i=>Z[i].van,e=i=>Z[i].tot,FC=await fetch('focus.json').then(r=>r.json());
const EN=(e,n,h=0)=>new T.Vector3(e/100,h/100,-n/100);
const m=(id,n,i,dx=0,dy=0)=>{const q=FC[n][i];return [id,(q[0]+q[2])/2-.5+dx,(q[1]+q[3])/2-.5+dy]};let HG;
const X=await wereld({stukken:[
 {id:'F7',s:'papier',n:'p_foto1667',b:40,krul:.14,ruw:.42,r:86,f:61.5,draai:3,af:z(182)},
 {id:'B7',s:'papier',n:'p_1757',b:26,krul:.35,r:31,f:-38,draai:-2},
 {id:'K7',s:'papier',n:'p_k_1757',b:25,krul:.12,ruw:.4,r:59,f:-33,draai:3},
 {id:'K8',s:'papier',n:'p_k_1757b',b:23.5,krul:.12,ruw:.4,r:59,f:-47.5,draai:-1},
 {id:'F2',s:'papier',n:'p_foto1672',b:40,krul:.14,ruw:.42,r:41,f:63,draai:-3,af:z(182)+.2},
 {id:'VL',s:'schilderij',n:'vlissingen',b:36,glad:1.14,helder:.98,contrast:1.7,r:106,f:34,op:z(182)-.2,af:z(188)},
 {id:'C2',s:'papier',n:'p_charter1682',b:15,krul:.4,r:80,f:33,draai:2,op:z(183)+1.4,af:z(188)+1.6},
 {id:'P2',s:'papier',n:'p_260000',b:21,krul:.35,r:63,f:34,draai:-2,op:z(183)+2.4,af:z(188)+1.6},
 {id:'KP',s:'papier',n:'p_k_260',b:23,krul:.12,ruw:.4,r:65,f:22,y:1.4,draai:2,op:z(181)+.6,schuif:[z(183)+6.25,82],af:z(188)+1.6},
 {id:'WH',s:'schilderij',n:'westindie',b:16,glad:1.14,helder:1.1,r:8,f:33,op:z(184)+.3,af:z(190)},
 {id:'VA',s:'schilderij',n:'vanaerssen',b:13,verte:1.8,golf:0,wolk:0,helder:1.2,r:27,f:33,op:z(184)+1.6,af:z(190)},
 {id:'AK',s:'papier',n:'p_akte57',b:15,krul:.4,r:22.5,f:7,draai:4,op:z(187)+.05,af:z(199)},
 {id:'L1',s:'papier',n:'p_n_lenape',b:13,krul:.10,ruw:.4,r:-11.5,f:6.5,draai:2,op:z(187)+.6,af:z(199)},
 {id:'L2',s:'papier',n:'p_n_kalina',b:13.5,krul:.10,ruw:.4,r:78,f:-1.5,draai:-2,op:z(187)+2.35},
 {id:'L3',s:'papier',n:'p_n_lokono',b:13.5,krul:.10,ruw:.4,r:79.5,f:-9.6,draai:2,op:z(187)+3.2},
 {id:'PG',s:'papier',n:'p_goederen',b:23,krul:.35,r:33,f:-42,draai:-2,op:z(186)+.2},
 {id:'WO',s:'stuk',n:'witteolifant',b:25,diep:6,licht:.4,r:96,f:-18,op:z(189)+3},
 {id:'LG',s:'papier',n:'p_leeg',b:54,krul:.2,r:100,f:-55.5,draai:1,op:z(189)+2.6},
 {id:'K2',s:'papier',n:'p_k_200',b:27,krul:.12,ruw:.4,r:100,f:-31.0,y:1.2,draai:-1,op:z(190)+.5},
 {id:'GU',s:'film',n:'gunsi',b:40,leun:.5,r:52.5,f:-68,op:z(190)+5.7,af:z(194)+.3},
 {id:'DP',s:'papier',n:'p_dorpen',b:32,krul:.35,r:0,f:-76,draai:-2,op:z(191)+2.8},
 {id:'GM',s:'film',n:'granman',b:15,leun:.5,r:24,f:-64,op:z(191)+2.2,af:z(194)+.3},
 {id:'N1',s:'papier',n:'p_ndyuka1',b:22,krul:.35,r:-28,f:-66,draai:2,op:z(192)+1},
 {id:'KV',s:'papier',n:'p_k_vrij',b:18.5,krul:.10,ruw:.4,r:-28.6,f:-69.6,y:1.6,draai:2,op:z(192)+1.25},
 {id:'N4',s:'papier',n:'p_ndyuka4',b:22,krul:.35,r:-54,f:-66,draai:-1,op:z(193)},
 {id:'KO',s:'papier',n:'p_k_over',b:19.5,krul:.10,ruw:.4,r:-54,f:-62.6,y:1.6,draai:-1,op:z(193)+.25},
 {id:'KW',s:'film',n:'kwakoe',b:21,leun:.55,r:-80,f:-64,op:z(194)+1.6},
 {id:'P3',s:'papier',n:'p_1863',b:30,krul:.35,r:-84,f:-86,draai:2,op:z(195)-.35},
 {id:'K3',s:'papier',n:'p_k_300',b:21,krul:.10,ruw:.4,r:-80,f:-95.6,y:1.3,draai:1,op:z(195)-.3,schuif:[z(196)+.30,-42]},
 {id:'RV',s:'film',n:'rietveld',b:26,leun:.5,r:-52,f:-106,op:z(196),start:z(197)+.6},
 {id:'VG',s:'film',n:'vlag1975',b:26,leun:.5,r:-14,f:-104,op:z(197)+2.6},
 {id:'MN',s:'film',n:'menigte1975',b:26,leun:.5,r:18,f:-104,op:z(197)+3.0}],
 sleutels:X=>[[z(179)+.25,[59,-47.0],29,1,55,31],[e(179)+.65,[59,-47.4],25.5,0,55,31],[z(180)+1.9,[32,3.4],100,0,45,33],[e(180)+.3,[32.5,3.6],96,0,45,33],
  [z(181)+.6,[14,3],62,-3,43,33],[z(182)+.5,[62,-1.2],53,2,41,33],[z(183)-.3,[63,-1],48,0,40,33],
  [z(183)+.95,['VL',.0,-.12],31,-2,26,31],[z(183)+1.95,['VL',.02,-.14],27.5,-1,27,31],[z(183)+3.1,m('C2','p_charter1682',1,.01,.09),20,1,55,31],[z(183)+4.2,m('C2','p_charter1682',2,-.06,.06),17.2,0,56,31],
  [z(183)+5.35,m('P2','p_260000',0,-.20,.01),19.5,-1,56,31],[z(183)+6.3,m('P2','p_260000',0,-.22,.012),17.2,0,57,31],[z(183)+7.25,['KP',0,-.02],27.5,1,54,31],[e(183)+.4,['KP',0,0],25.5,0,55,31],
  [z(184)+1.8,[27,27.5,5],73,-2,33,32],[e(184)+.1,[27.2,27.5,5],67,1,33,32],[z(185)+.75,[27,35,7.7],42,-2,27,31],[e(185)+.05,[27,35,7.8],38,0,27,31],[z(186)+.9,[46,31.4,7.2],37,-3,22,31],[e(186)+.2,[46,31.4,7.2],32,2,22,31],
  [z(187)+.9,[3.5,8.2,1],52,-3,41,33],[z(187)+1.9,[3.2,7.8,1],48,-1,42,33],[z(187)+3.1,[62,-1],56,2,43,33],[e(187)+.3,[62.5,-2],50,0,43,33],
  [z(188)+1.8,['PG',0,-.06],42,-2,51,31],[e(188)-.2,m('PG','p_goederen',0,-.02,.02),19,0,56,31],[z(189)+2.2,m('PG','p_goederen',0,.02,.12),17,1,56,31],[z(189)+4.2,m('PG','p_goederen',1,.0,-.01),11.5,0,59,31],[e(189)+.2,m('PG','p_goederen',1,.01,-.01),10.5,0,59,31],
  [z(190)+1.2,[99.5,-29],54,-3,36,32],[z(190)+2.6,[100,-44.5],51,1,48,32],[e(190)+.1,[100,-45.5],47.5,0,50,32],
  [z(191)+1.35,['GU',.065,.0],34,2,26,32],[z(191)+2.95,['GU',-.065,.0],30,-1,27,32],[z(191)+4.3,['GM',0,.04],32,-2,27,31],[e(191)+.2,['GM',0,.10],25,0,28,31],
  [z(192)+1.9,['DP',.05,.0],38,-1,52,31],[z(192)+4.0,['DP',.0,.12],25,0,55,31],[e(192)-.1,m('N1','p_ndyuka1',1,.0,.02),23,-1,56,31],[z(193)+1.0,m('N1','p_ndyuka1',1,.0,-.10),19.5,0,57,31],[e(193)+.1,m('N1','p_ndyuka1',1,.0,-.115),17.5,1,57,31],
  [z(194)+1.2,m('N4','p_ndyuka4',0,-.05,-.03),21,0,56,31],[e(194)+.0,m('N4','p_ndyuka4',0,-.05,-.06),17,1,57,31],
  [z(195)+1.4,['KW',0,.02],34,-3,26,31],[e(195)-.8,['KW',.03,.05],27,1,27,31],[z(196)+.45,m('P3','p_1863',0,-.04,.05),23,0,55,31],[e(196)-.30,['P3',.03,.17],24.5,0,55,31],[z(197)+.55,['P3',.115,.33],27.2,0,55,31],[z(197)+1.35,['P3',.12,.335],26,0,55,31],
  [z(197)+2.9,['RV',0,-.0],31,-3,27,31],[e(197)-.2,['RV',.04,-.02],24,0,28,31],[z(198)+1.0,['VG',0,.0],32,-2,27,31],[z(198)+2.0,['VG',.06,.0],28,1,27,31],[z(198)+3.0,['MN',0,.0],30,0,27,31],[e(198)+.5,['MN',.02,-.02],26,1,27,31],
  [z(199)+1.3,[46,31.4,7.2],39,-4,22,31],[e(199)+.4,[46,31.8,7.2],32,1,21,31],[z(200)+.9,[46,33,7.6],27,1,19,31],[e(200)+1.0,[46,33,7.4],18.5,0,18,31],
  [z(201)+.3,[8,6],30,4,36,33],[z(201)+1.5,EN(186,-150,8),3.0,46,20,34],[e(201)-.1,EN(188,20,7),1.9,58,16,35],[z(202)+.2,EN(190,190,16),1.75,62,11,35],
  [z(202)+1.7,HG.punt(0,-.10),3.7,62.8,5,34],[e(202)-.2,HG.punt(0,-.08),2.95,62.8,4,34],[768.5,HG.punt(.015,-.07),2.05,62.8,3,34]],
 extra:async X=>{X.st=await basis(X,{vlaggen:{ny:[[-9,'EN']],su:[[-9,'NL']]},bord:t=>[1-ss(t,z(199),z(199)+1),1]});X.dorp=await stadje(X,{zonder:[0,1,2]});
  X.KP.position.y=X.P2.position.y+X.P2.hoogte((65-63)/X.P2.b,(34-22)/X.P2.h)+.30;
  // de gracht van het echte schilderij staat straks in het verlengde van de gracht in het stadje
  HG=await schilderij('herengracht',{b:3.9,verte:2.1,helder:1.14,leun:0,rand:.17,golf:1,wolk:1});HG.position.copy(EN(200,455,.6));HG.rotation.y=.02;
  // het schilderij dat eerst met de achterkant naar ons toe staat
  const PV=new T.Group(),DM=await schilderij('dam',{b:16,glad:1.14,helder:1.12,leun:0,rand:1.1});S.add(PV);PV.position.copy(pl(46,33,1.5));PV.add(DM);{const h=await tx('hout.jpg',1,8),w=DM.h+.6,b=16.6,doek_=new T.Mesh(new T.PlaneGeometry(b-1.2,w-1.2),new T.MeshStandardMaterial({color:0x8d7a5c,roughness:1})),lat=new T.MeshStandardMaterial({map:h,color:0x9a7a52,roughness:.8});doek_.rotation.y=Math.PI;doek_.position.set(0,DM.h/2+1.1,-.50);doek_.receiveShadow=true;DM.add(doek_);for(const [x,y,a,c] of [[0,w/2-.7,b-.6,1.3],[0,-w/2+.7,b-.6,1.3],[-b/2+.7,0,1.3,w-.6],[b/2-.7,0,1.3,w-.6],[0,0,b-.8,1.0],[0,0,1.0,w-.8]]){const o=new T.Mesh(new T.BoxGeometry(a,c,.36),lat);o.position.set(x,DM.h/2+1.1+y,-.66);o.castShadow=o.receiveShadow=true;DM.add(o)}const ez=new T.MeshStandardMaterial({map:h,color:0x5a3c24,roughness:.7});for(const s of [-1,1]){const o=new T.Mesh(new T.BoxGeometry(.7,1.7,4.6),ez);o.position.set(s*4.6,-.6,0);o.castShadow=true;DM.add(o)}}
  // drie gelijke delen: precies dertig munten, drie keer tien, met een naambordje
  const g3=[[8,'WEST INDIA COMPANY'],[27,'A NOBLEMAN'],[46,'A CITY']],MU=[];for(const [r] of g3)MU.push(await munten(10,5,[r,23.6],{d:2.3,dx:2.7,dy:2.7}));const PL=g3.map(([r,s])=>{const p=plaatje([s],11.5),Q=new T.Group();Q.add(p);p.position.y=p.userData.h*.56;Q.rotation.y=HOEK;Q.position.copy(pl(r,28.6,.1));S.add(Q);return k=>{Q.visible=k>.01;p.rotation.x=mix(-1.6,-.62,k)}});
  X.KV.position.y=X.N1.position.y+X.N1.hoogte(-.03,.12)+.32;X.KO.position.y=X.N4.position.y+X.N4.hoogte(0,-.11)+.32;
  X.K2.position.y=X.LG.position.y+.55;X.K3.position.y=X.P3.position.y+X.P3.hoogte((-80+84)/X.P3.b,(-86+95.6)/X.P3.h)+.30;
  const T213=turf(213,30,[100,-39.5],{dx:1.18,dy:2.75,h:2.0,b:.27,kl:0x3a100a,y:X.LG.position.y+.42});
  const U=[onder(X.C2,FC.p_charter1682[1],{b:.10}),onder(X.C2,FC.p_charter1682[2],{b:.10}),onder(X.P2,FC.p_260000[0],{b:.10}),onder(X.P2,FC.p_260000[1],{b:.10}),onder(X.PG,FC.p_goederen[0],{b:.11}),onder(X.PG,FC.p_goederen[1],{b:.10}),onder(X.N1,FC.p_ndyuka1[1],{b:.10}),onder(X.N4,FC.p_ndyuka4[0],{b:.10}),onder(X.P3,FC.p_1863[1],{b:.12}),onder(X.P3,FC.p_1863[0],{b:.12})];
  X.zeeaan=t=>t<z(183)+2?1:0;const IN=z(199)-.6;X.lmin=t=>t<z(200)+3?mix(16,9,ss(t,z(199)+.6,z(199)+2)*(1-ss(t,z(201)-.4,z(201)+.4))):mix(16,2.4,ss(t,z(201)+.4,z(201)+1.7));X.rol=t=>1-ss(t,z(201)+.4,z(201)+1.6);X.nabij=(t,d)=>t>z(201)?Math.max(.01,cl(d*.02,.01,1.2)):cl(d*.02,.03,1.2);X.ap=(t,d)=>t>z(201)&&d<16?1.4*(1-ss(d,5,16)):0;
  X.per=(t,c)=>{X.st(t);for(const q of ['B7','K7','K8'])X[q].visible=t<z(183)+1.35;const k=s5(t,IN,IN+.9);X.F.NY.scale.setScalar(mix(9.5,1,k));X.F.NY.visible=k<.98;X.dorp(t,{aan:[IN,IN+1.0],groei:[IN+.8,IN+2.0],vlaggen:[[-9,'NL']]});HG.visible=t>z(200)+1;if(HG.visible)HG.zet(c.p,1-ss(c.d,3.2,4.6)*.9);
   const op=s5(t,z(184)+2.6,z(184)+3.8);PV.visible=op>.001;DM.rotation.x=mix(1.45,0,op);const om=s5(t,z(200)-.35,z(200)+.95);PV.rotation.y=HOEK+Math.PI*(1-om);DM.zet(c.p,ss(t,z(200)+.7,z(200)+1.7));
   MU.forEach((f,i)=>f(t,z(184)+.7+i*.32,.03,z(190)));PL.forEach((f,i)=>{const a=[z(184)+1.9,z(185)-.1,z(186)-.1][i];f(s5(t,a,a+.6)*(i==2?1-ss(t,z(200)-1.05,z(200)-.45):1-ss(t,z(190),z(190)+.5)))});
   T213(t,z(190)+1.0,3.6);
   U[0](ss(t,z(183)+2.95,z(183)+3.7));U[1](ss(t,z(183)+3.7,z(183)+4.2));U[2](ss(t,z(183)+5.2,z(183)+5.8));U[3](ss(t,z(183)+5.7,z(183)+6.2));U[4](ss(t,z(189)+.4,z(189)+1.4));U[5](ss(t,z(189)+3.5,z(189)+4.5));U[6](ss(t,z(193)+.1,z(193)+1.0));U[7](ss(t,z(194)+.7,z(194)+1.6));U[8](ss(t,z(196)-.4,z(196)+.2));U[9](ss(t,z(196)+.2,z(196)+.9))}}});
window.klaar=true;
