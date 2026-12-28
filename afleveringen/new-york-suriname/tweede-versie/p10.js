// p10.js : 9:54 tot 10:54. houden of teruggeven, wie had wat toen de oorlog begon, New York voorgoed, en het ruilverhaal
import * as T from 'three';import {wereld,pl,plaatje} from './wereld.js';import {ss,s5,S,cl,mix,rnd} from './kern.js';import {basis,inkt} from './basis.js';import {onder,vloot} from './extra.js';import {stadje,naambord} from './stadje.js';import {hemel} from './hemel.js';import {forten} from './forten.js';import {jaarteller} from './jaarteller.js';import {weegschaal} from './weegschaal.js';import {bord,ring,EN,baan,z,e,FC,regel} from './hulp.js';
let JT,J2,J3,WG,HE;const N0=62.8,JA=[[613.4,614.6,1674,1672]],JB=[[636.1,637.9,1664,1674]],JC=[[649.4,652.2,1668,1674]];
const X=await wereld({stukken:[
 {id:'VH',s:'schilderij',n:'vredeshandel',b:50,glad:1.14,helder:1.08,rand:2,r:33,f:16,in:['A0']},
 {id:'BZ',s:'papier',n:'p_breda_zegels',b:36,krul:.35,r:13,f:8,draai:2,in:['A','B']},
 {id:'K3',s:'papier',n:'p_k_teneat',b:22,krul:.12,ruw:.4,r:21,f:-5,y:1.6,draai:-2,op:597.5,in:['A','B']},
 {id:'P6',s:'papier',n:'p_west56',b:36,krul:.35,r:56,f:8,draai:-1,in:['A','B','C']},
 {id:'K6',s:'papier',n:'p_k_art6',b:25,krul:.12,ruw:.4,r:62,f:-5,y:1.6,draai:2.5,op:608.2,in:['C']},
 {id:'GO',s:'papier',n:'le6',b:66,krul:.22,r:33,f:8,draai:1,in:['D']},
 {id:'HV',s:'schilderij',n:'lc7',b:40,glad:1.14,rand:1.8,r:33,f:16,in:['F']},
 {id:'FZ',s:'schilderij',n:'ld8',b:42,glad:1.14,leef:.8,rand:1.9,r:33,f:16,in:['G']},
 {id:'NB',s:'papier',n:'novibelgii',b:56,krul:.25,r:33,f:6,draai:1,in:['H']}],
 sleutels:X=>[
 {van:0,id:'A0',K:[[593.6,['VH',-.02,.05],42,-4,27,30],[596.2,['VH',.0,.11],28,0,28,30]]},
 {van:595.81,id:'A',K:[[595.7,['BZ',.05,.05],38,-4,55,30],[597.0,['BZ',.03,.02],31,-1,56,30],[599.0,['K3',0,-.03],27,1,55,30],[601.5,['K3',0,.0],23.5,2,55,30]]},
 {van:601.06,id:'B',K:[[601.0,[30,4],52,-6,52,30],[603.2,[55,3],47,2,52,30],[604.8,[56.5,2.4],43,3,52,30]]},
 {van:604.60,id:'C',K:[[604.5,regel('P6','p_west56',0,-.08,.05),28,-3,58],[607.4,regel('P6','p_west56',0,.0,.01),14.5,0,59],[609.1,['K6',0,-.03],29,1,55],[611.0,['K6',0,.0],24,2,55]]},
 {van:610.77,id:'D',K:[[610.7,[18,7,1],55,-7,57,30],[612.9,[21,4,1],65,-1,55,30],[616.4,[21.8,3.2,1],60,3,54,30]]},
 {van:616.23,id:'E',K:[[616.2,[4.4,1,5.2],40,-12,18,30],[618.0,[4.2,1,5.4],35,-7,18,30],[619.4,[62,2,4.4],42,4,20,30],[621.0,[64.8,2,4.6],33,7,19,30]],lmin:14},
 {van:620.52,id:'F',K:[[620.4,['HV',.08,-.05],36,5,28,30],[623.4,['HV',.0,-.06],25,-1,28,30]]},
 {van:623.10,id:'F2',K:[[623.0,EN(-20,-150,14),3.3,N0-30,7,28],[627.5,EN(-40,-190,14),2.7,N0-46,6,28]],rol:0,lmin:1.7,hand:1.5},
 {van:627.27,id:'F3',K:[[627.2,[1.6,-3.0,.6],13,-7,30,32],[630.7,[1.6,-3.8,.6],9.4,2,31,32]],lmin:8},
 {van:630.60,id:'G',K:[[630.5,['FZ',.05,-.02],38,4,28,30],[633.4,['FZ',.0,-.03],27,-1,28,30]]},
 {van:632.94,id:'H',K:[[632.9,['NB',.0,.05],52,-5,58],[636.2,['NB',.06,.10],31,1,56]]},
 {van:635.81,id:'H2',K:[[635.7,J2.punt(.0,.18),27,-7,17,30],[637.5,J2.punt(.0,.42),30,-4,17,30],[639.2,WG.punt(.0,.42),64,1,17,30],[640.6,WG.punt(.0,.46),58,3,16,30]],ap:(t,d)=>2.2*(1-ss(t,638.0,639.2)),mx:8,scherp:[[635.7,J2.punt(0,0)],[638.2,WG.punt(0,.3),.9]],lmin:15},
 {van:640.27,id:'I',K:[[640.2,[33,3],110,-3,44,30],[643.9,[33,3.4],98,0,44,30]]},
 {van:643.73,id:'I2',K:[[643.6,[4.8,1,4.4],43,-20,21,30],[648.7,[4.0,1,4.2],33,-7,19,30]],lmin:14},
 {van:648.56,id:'I3',K:[[648.4,[60,1,3.6],46,-6,20,30],[651.4,[61,.6,4.0],38,1,19,30],[654.6,[62,.6,4.0],34,5,18,30]],lmin:14}],
 extra:async X=>{X.st=await basis(X,{vlaggen:{ny:[[-9,'NL'],[614.6,'EN'],[640.0,'NL'],[645.0,'EN']],su:[[-9,'NL']]},bord:()=>[0,0],metZee:0});X.dorp=await stadje(X,{zonder:[0,1,2,4],molen:0});X.naam=await naambord('NEW ORANGE','NEW YORK');HE=await hemel({draai:.072,top:9.5});
  JT=await jaarteller({b:14});JT.position.copy(pl(38.5,-1.5,1.0));JT.rotation.y+=.10;J2=await jaarteller({b:13});J2.position.copy(pl(31,-8.5,.1));J3=await jaarteller({b:10});J3.position.copy(pl(52,-3,.1));WG=await weegschaal({b:36});WG.position.copy(pl(32,9,.1));
  const F2=await forten();F2.NY.parent.remove(F2.NY);WG.L.inh.add(F2.NY);F2.NY.scale.setScalar(8.8);F2.NY.position.y=.15;F2.SU.parent.remove(F2.SU);WG.R.inh.add(F2.SU);F2.SU.scale.set(16,11,16);F2.SU.position.y=.15;F2.maat('ny',.92);F2.maat('su',.92);WG.naam(WG.L,plaatje(['NEW YORK'],11.5),11.5);WG.naam(WG.R,plaatje(['SURINAME'],11.5),11.5);const lp=WG.loop([[635,.08],[637.2,0]],{van:.08,tot:20});
  const RG=[ring(X.GO,.117-.5,.254-.5,.034,.040,{b:.30}),ring(X.GO,.355-.5,.942-.5,.034,.040,{b:.30})],U=[onder(X.BZ,FC.p_breda_zegels[0],{b:.13}),onder(X.P6,FC.p_west56[0],{b:.11})],B=bord(X),N=[B(['NEW YORK'],10,[16.6,16.4],{t0:611.7,shots:['D'],hoek:-.9,y:.9}),B(['SURINAME'],10,[33.4,-11.2],{t0:612.4,shots:['D'],hoek:-.9,y:.9}),B(['BREDA','1667'],12,[6,-9.5],{t0:595.9,shots:['A','B'],hoek:-.8}),B(['WESTMINSTER','1674'],14,[56,-9.5],{t0:601.6,shots:['B'],hoek:-.8}),B(['NEW YORK'],13,[3,-7.4],{t0:616.4,shots:['E'],hoek:-.55}),B(['SURINAME'],13,[64.4,-7.4],{t0:616.4,shots:['E'],hoek:-.55}),B(['NEW YORK'],20,[3,-12.5],{t0:0,shots:['I'],hoek:-.95}),B(['SURINAME'],20,[61,-12.5],{t0:0,shots:['I'],hoek:-.95}),B(['NEW YORK'],13,[3,-7.4],{t0:0,shots:['I2'],hoek:-.55}),B(['SURINAME'],13,[64.4,-7.4],{t0:0,shots:['I3'],hoek:-.55})];
  const v=await vloot([{vlag:'NL',y:0,baan:baan([[618,-40,-190],[624,-66,-250],[632,-120,-370]])},{vlag:'NL',y:0,baan:baan([[618,30,-200],[624,8,-270],[632,-40,-400]])},{vlag:'NL',y:0,baan:baan([[618,-120,-120],[624,-140,-190],[632,-180,-320]])}]);
  X.nabij=(t,d)=>Math.max(.0016,cl(d*.02,.0016,1.2));X.zeeaan=()=>0;X.minN=t=>JT.rol(t,JA)>.8||JT.rol(t,JB)>.8||JT.rol(t,JC)>.8?4:1;
  X.per=t=>{X.st(t);const s=X.shot(t).id;if(s=='I')X.F.vlaggen(t,{ny:[[-9,'EN']],su:[[-9,'NL']]});if(s=='I2'||s=='I3')X.F.vlaggen(t,{ny:[[-9,'NL'],[645.0,'EN']],su:[[-9,'NL']]});const _s=s,zee=s=='F2',st=zee||s=='F3',k=['E','I','I2','I3'].includes(s);X.A.G.visible=!zee;HE.zet(zee);X.F.NY.visible=X.F.SU.visible=k;for(const o of Object.values(X.A.lab))o.visible=false;JT.visible=s=='D';JT.zet(t,JA);J2.visible=s=='H2';J2.zet(t,JB);J3.visible=s=='I3';J3.zet(t,JC);WG.visible=s=='H2';if(WG.visible){lp(t);F2.vlaggen(t,{ny:[[-9,'EN']],su:[[-9,'NL']]})}
   X.dorp(t,{aan:[-9,-8],groei:[-7,-6],vlaggen:[[-9,'NL'],[625.3,'EN']]});if(!st)X.dorp.W.G.visible=X.dorp.W.FG.visible=false;for(const q of ['NL','EN'])X.dorp.L.vl[q].scale.multiplyScalar(zee?1.9:1.3);if(X.dorp.L.bos)for(const b of X.dorp.L.bos)b.visible=zee;X.naam(s=='F3'?1:0,ss(t,628.6,629.7));v(t,zee?1:0);N.forEach(f=>f(t));RG[0](ss(t,611.2,612.1));RG[1](ss(t,611.9,612.8));U[0](ss(t,596.0,597.2));U[1](ss(t,605.6,607.0))}}});
window.klaar=true;
