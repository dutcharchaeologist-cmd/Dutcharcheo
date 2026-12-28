// p7.js : 5:43 tot 7:17. de vrede van Breda, 10 mei 1667, de Engelsen terug in Suriname, en wat er meegenomen werd
import * as T from 'three';import {wereld,pl} from './wereld.js';import {ss,s5,S,cl,mix,rnd} from './kern.js';import {basis,inkt} from './basis.js';import {onder,vloot,schoten,woord,turf} from './extra.js';import {jaarteller} from './jaarteller.js';import {bord,ring,datum,z,e,FC,regel} from './hulp.js';
let JT;const JL=[[431.2,432.0,1667,1668]];
const X=await wereld({stukken:[
 {id:'VH',s:'schilderij',n:'vredeshandel',b:52,glad:1.14,helder:1.08,rand:2,r:33,f:16,in:['A','A2']},
 {id:'LB',s:'papier',n:'le3b',b:60,krul:.26,r:33,f:6,draai:-1,in:['B','D2','F1']},
 {id:'VG',s:'schilderij',n:'le4',b:44,glad:1.13,helder:1.06,rand:1.9,r:33,f:16,in:['L2']},
 {id:'HO',s:'papier',n:'le5',b:56,krul:.22,r:33,f:6,draai:1,in:['D']},
 {id:'PP',s:'papier',n:'le3',b:36,krul:.35,r:33,f:7,draai:1.5,in:['E']},
 {id:'DS',s:'schilderij',n:'la9',b:42,glad:1.15,leef:.8,helder:1.1,rand:1.9,r:33,f:16,in:['I']},
 {id:'EA',s:'schilderij',n:'la4',b:44,glad:1.15,leef:.8,helder:1.2,rand:1.9,r:33,f:16,in:['J']},
 {id:'ZS',s:'schilderij',n:'ld9',b:42,helder:.80,glad:1.14,leef:.7,rand:1.9,r:33,f:16,in:['M']},
 {id:'LV',s:'papier',n:'p_lavaux',b:84,krul:.16,r:33,f:5,draai:-1.5,in:['N','O']},
 {id:'CL',s:'papier',n:'p_claim168',b:34,krul:.4,r:33,f:7,y:1.2,draai:1,op:415.5,in:['N','O']}],
 sleutels:X=>[
 {van:0,id:'A',K:[[342.6,['VH',.0,.0],50,-5,26,30],[346.8,['VH',.02,.06],37,0,27,30]]},
 {van:346.60,id:'A2',K:[[346.5,['VH',-.04,.14],24,4,28,30],[350.6,['VH',.05,.13],18,-2,28,30]]},
 {van:350.27,id:'B',K:[[350.2,['LB',-.10,.12],50,-5,58],[352.2,['LB',.19,-.16],31,-2,59],[354.0,['LB',.285,-.195],25.5,0,60],[356.4,['LB',.29,-.17],23.5,1,60],[358.1,['LB',.285,-.155],22.5,2,60]]},
 {van:357.95,id:'D',K:[[357.9,['HO',.10,.02],52,-5,60],[360.8,['HO',.18,.06],34,1,58]]},
 {van:360.62,id:'D2',K:[[360.5,['LB',.25,-.115],24,-3,59],[363.1,['LB',.225,-.108],18.5,1,60]]},
 {van:363.02,id:'E',K:[[363.0,['PP',.0,-.36],34,-4,57],[364.4,['PP',.0,-.10],33,-2,58],[366.4,['PP',.02,.21],22,1,58]]},
 {van:366.19,id:'F1',K:[[366.1,['LB',.40,-.075],22,-4,59],[369.4,['LB',.435,-.066],13.5,1,60]]},
 {van:369.27,id:'F',K:[[369.2,[33,7],50,-4,46,30],[371.2,[33,5.4],42,0,46,30],[374.7,[33,4],96,1,43,30]]},
 {van:374.52,id:'G',K:[[374.5,[4,1,4.4],38,-16,19,30],[379.7,[3.4,1,4.2],32,-4,18,30]],lmin:14},
 {van:379.60,id:'H',K:[[379.5,[65.2,2,3.8],38,12,19,30],[384.1,[64.8,2,4.0],32,2,18,30]],lmin:14},
 {van:383.98,id:'I',K:[[383.9,['DS',.10,-.03],38,5,28,30],[388.4,['DS',.0,-.05],25,-1,28,30]]},
 {van:387.94,id:'J',K:[[387.9,['EA',.06,-.03],44,-4,28,30],[392.2,['EA',.12,-.05],29,1,28,30]]},
 {van:391.94,id:'J2',K:[[391.9,[58,18],52,-10,30,30],[395.4,[63,8,1],36,0,27,30]],lmin:14},
 {van:395.15,id:'K',K:[[395.1,[33,3],104,2,44,30],[399.8,[33,4],94,-1,43,30]]},
 {van:399.65,id:'L',K:[[399.6,[33,4],55,-5,46,30],[403.4,[33,3.2],43,0,47,30]]},
 {van:403.48,id:'L2',K:[[403.4,['VG',.0,.02],43,-4,27,30],[405.8,['VG',.0,.08],30,0,28,30],[408.3,['VG',.0,.11],22,2,28,30]]},
 {van:408.19,id:'M',K:[[408.1,['ZS',.05,-.02],39,4,28,30],[411.6,['ZS',.0,-.03],28,0,28,30],[414.6,['ZS',-.02,-.03],25,-1,28,30]]},
 {van:414.48,id:'N',K:[[414.4,regel('CL','p_claim168',1,-.18,-.24),42,-4,58],[416.3,regel('CL','p_claim168',3,.0,-.06),30,-2,58],[418.4,regel('CL','p_claim168',3,.05,.0),13.5,0,60],[420.4,regel('CL','p_claim168',4,.0,.0),12.5,0,60],[422.6,regel('CL','p_claim168',4,.03,.0),12.5,0,60]]},
 {van:422.52,id:'O',K:[[422.5,regel('CL','p_claim168',1,-.06,.0),12.5,0,60],[425.4,regel('CL','p_claim168',1,-.03,.0),11,0,60],[429.8,regel('CL','p_claim168',1,-.02,.004),9.8,1,60]]},
 {van:429.56,id:'P',K:[[429.5,[64.8,2,4.4],37,10,20,30],[432.4,[62,-2,2],52,4,26,30],[434.2,[33,2],94,-1,42,30],[437.6,[33,3],102,1,43,30]],lmin:14}],
 extra:async X=>{X.st=await basis(X,{vlaggen:{ny:[[-9,'EN']],su:[[-9,'NL'],[394.0,'EN'],[430.0,'NL']]},bord:()=>[0,0],metZee:0});JT=await jaarteller({b:14});JT.position.copy(pl(32,-15,.1));
  const B=bord(X),N=[B(['BREDA','July 1667'],12,[33,6.6],{t0:343.1,shots:['A'],hoek:-.35}),B(['NEW YORK'],13,[3,-7.4],{t0:374.9,shots:['G'],hoek:-.55}),B(['SURINAME'],13,[64.4,-7.4],{t0:379.9,shots:['H'],hoek:-.55}),B(['FORT ZEELANDIA'],14,[64.4,-7.4],{t0:392.3,shots:['J2'],hoek:-.55}),B(['NEW YORK'],20,[3,-12.5],{t0:0,shots:['F','K','P'],hoek:-.95}),B(['SURINAME'],20,[61,-12.5],{t0:0,shots:['F','K','P'],hoek:-.95})],DT=datum(X)('10 MAY 1667',[33,6],369.55,{b:34,h:9.6});
  const st=(a,b,y)=>inkt([[a-.5,y-.5],[(a+b)/2-.5,y-.4992],[b-.5,y-.5]],{op:X.LB,b:.15,kl:'#a01c10'}),U=[[st(.614,.726,.2862),351.6,352.6],[st(.8244,.8774,.3308),355.2,355.8],[st(.8837,.9469,.3308),355.95,356.6],[st(.6198,.6627,.3540),356.7,357.1],[st(.6716,.7638,.3540),357.38,357.95],[st(.645,.7574,.4003),361.4,362.4],[ring(X.LB,.4595,-.0654,.034,.026,{b:.17}),367.7,368.7]],C=[onder(X.CL,FC.p_claim168[1],{b:.13}),onder(X.CL,FC.p_claim168[2],{b:.13}),onder(X.CL,FC.p_claim168[3],{b:.13}),onder(X.CL,FC.p_claim168[4],{b:.13})];
  // oktober 1667: zes Engelse schepen voor het fort
  const vl=await vloot([0,1,2,3,4,5].map(i=>({vlag:'EN',ease:1,weg:399,baan:[[388+i*.1,[50,56,46,62,42,68][i],[30,33,36,37,41,41][i],4.6],[393+i*.1,[56.5,70.5,51.8,75.6,62.6,48.4][i],[12.6,14.6,15.4,19.6,22.6,22][i],3.8]]}))),F0=pl(63.6,1.2,1.6),sp=[[56.5,12.6],[70.5,14.6],[51.8,15.4],[75.6,19.6]],L=[];for(let i=0;i<14;i++){const t=392.1+i*.2+rnd(i*3.1)*.12,s=sp[i%4],p=pl(s[0]+(rnd(i)-.5)*1.6,s[1]-1.0,1.0),d=F0.clone().sub(p).normalize();L.push({t,p,d,s:1.4})}const sc=schoten(L,{wind:[.3,-.5]});
  // vijf maanden te laat: vijf strepen achter de datum
  const T5=turf(5,5,[33,-3.2],{dx:3.0,dy:4,h:4.2,b:.6,kl:0x7a2016,y:.35}),w5=woord(X.A,'five months too late',[33,-7.8],{b:27,h:3.6,fs:170,kl:'#5a1410'});
  X.minN=t=>JT.rol(t,JL)>.8?4:1;
  X.per=t=>{X.st(t);const s=X.shot(t).id,k=['F','G','H','J2','K','L','P'].includes(s);X.F.NY.visible=X.F.SU.visible=k;for(const o of Object.values(X.A.lab))o.visible=false;JT.visible=['K','P'].includes(s);JT.zet(t,JL);N.forEach(f=>f(t));DT(t,['F','K','L'].includes(s)?1:0);
   U.forEach(([f,a,b])=>f(ss(t,a,b)));vl(t,s=='J2'?1:0);sc(t);T5(s=='L'?t:-99,400.6,1.4);w5(s=='L'?ss(t,401.4,402.6):0);C[2](ss(t,418.75,419.7));C[1](ss(t,418.75,419.7));C[3](ss(t,420.4,421.6));C[0](ss(t,424.2,425.4))}}});
window.klaar=true;
