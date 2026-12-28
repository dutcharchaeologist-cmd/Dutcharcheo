// p12.js : 11:43 tot 13:10. voorbij de plantages: de Marrons, het verdrag met de Ndyuka, 1863, 1975, en het fort dat er nog staat
import * as T from 'three';import {wereld,pl,plaatje} from './wereld.js';import {ss,s5,S,cl,mix,rnd} from './kern.js';import {basis,inkt} from './basis.js';import {onder,vloot,zeeuwseVloot} from './extra.js';import {jaarteller} from './jaarteller.js';import {weegschaal} from './weegschaal.js';import {bord,ring,z,e,FC,regel} from './hulp.js';
let JT,J2,J3,J4;const JA=[[718.95,720.3,1683,1760]],JB=[[738.6,743.4,1760,1863]],JC=[[757.7,759.6,1873,1975]];
const X=await wereld({stukken:[
 {id:'RV',s:'schilderij',n:'ld1',b:42,glad:1.14,leef:.7,rand:1.9,r:33,f:16,in:['A','L']},
 {id:'HU',s:'schilderij',n:'ld12',b:40,glad:1.14,rand:1.9,r:33,f:16,in:['B']},
 {id:'GU',s:'film',n:'gunsi',b:42,leun:.5,r:33,f:14,start:710.2,in:['B2']},
 {id:'MA',s:'schilderij',n:'ld13',b:26,glad:1.13,rand:1.8,r:33,f:16,in:['C']},
 {id:'KM',s:'schilderij',n:'ld14',b:40,glad:1.13,rand:1.9,r:33,f:16,in:['D']},
 {id:'LV',s:'papier',n:'p_lavaux',b:84,krul:.16,r:33,f:5,draai:1,in:['E','G']},{id:'N1',s:'papier',n:'p_ndyuka1',b:30,krul:.35,r:33,f:7,y:1.1,draai:1.5,in:['E','G']},{id:'KV',s:'papier',n:'p_k_vrij',b:23,krul:.10,ruw:.4,r:42,f:-3,y:1.6,draai:-2,op:730.0,in:['G']},
 {id:'GM',s:'schilderij',n:'ld15',b:44,glad:1.13,rand:1.9,r:33,f:16,in:['F']},
 {id:'PG',s:'schilderij',n:'ld2',b:40,glad:1.14,helder:1.25,rand:1.9,r:33,f:16,in:['H']},
 {id:'N4',s:'papier',n:'p_ndyuka4',b:30,krul:.35,r:33,f:7,draai:-1.5,in:['H2']},{id:'KO',s:'papier',n:'p_k_over',b:24,krul:.10,ruw:.4,r:42,f:-3,y:1.6,draai:2,op:736.0,in:['H2']},
 {id:'RK',s:'papier',n:'ld16',b:56,krul:.2,r:33,f:6,draai:-1,in:['I']},
 {id:'PB',s:'schilderij',n:'la15',b:44,glad:1.14,leef:.7,rand:1.9,r:33,f:16,in:['J']},
 {id:'P3',s:'papier',n:'p_1863',b:34,krul:.35,r:33,f:7,draai:1,in:['K']},
 {id:'RI',s:'film',n:'rietveld',b:40,leun:.5,r:33,f:14,start:753.2,in:['L2']},
 {id:'VG',s:'film',n:'vlag1975',b:36,leun:.5,r:18,f:17,in:['M']},{id:'MN',s:'film',n:'menigte1975',b:36,leun:.5,r:56,f:17,in:['M']},
 {id:'ND',s:'papier',n:'lc2',b:42,krul:.3,r:33,f:7,draai:-1,in:['N']},
 {id:'NU',s:'film',n:'haven2012',b:40,leun:.5,r:33,f:14,start:768.0,in:['N2']},
 {id:'FZ',s:'schilderij',n:'ld7',b:42,glad:1.13,leef:.6,rand:1.9,r:33,f:16,in:['O']},
 {id:'F8',s:'schilderij',n:'ld8',b:42,glad:1.14,leef:.8,rand:1.9,r:33,f:16,in:['P']}],
 sleutels:X=>[
 {van:0,id:'A',K:[[703.1,['RV',.10,-.02],37,5,28,30],[707.2,['RV',-.04,-.02],28,-1,28,30]]},
 {van:706.98,id:'B',K:[[706.9,['HU',.0,-.02],40,-4,28,30],[710.4,['HU',.02,.04],27,0,28,30]]},
 {van:710.10,id:'B2',K:[[710.0,['GU',.05,.0],37,4,27,30],[713.5,['GU',-.05,.0],30,-1,27,30]]},
 {van:713.35,id:'C',K:[[713.3,['MA',-.02,.0],34,-4,28,30],[716.0,['MA',.02,-.06],23,1,28,30]]},
 {van:715.81,id:'D',K:[[715.7,['KM',.05,.0],38,4,28,30],[718.6,['KM',.0,-.02],28,0,28,30]]},
 {van:718.40,id:'E',K:[[718.3,JT.punt(.0,.08),21,-6,15,30],[720.4,JT.punt(.0,.36),20,-3,18,30],[722.0,regel('N1','p_ndyuka1',1,.0,-.06),32,-1,54,30],[724.5,regel('N1','p_ndyuka1',1,.0,-.03),24,2,56,30]],ap:(t,d)=>2.4*(1-ss(t,720.6,721.8)),mx:8,scherp:[[718.3,JT.punt(0,0)],[720.9,['N1',0,0],.8]],lmin:15},
 {van:724.33,id:'F',K:[[724.2,['GM',-.06,.02],40,-5,28,30],[726.4,['GM',.06,.03],29,0,28,30],[728.8,['GM',.15,.02],22,3,28,30]]},
 {van:728.65,id:'G',K:[[728.5,regel('N1','p_ndyuka1',1,.0,-.02),21,-3,58],[730.6,['KV',.0,-.06],27,0,56],[732.9,['KV',.0,-.01],23,2,56]]},
 {van:732.81,id:'H',K:[[732.7,['PG',.05,-.02],38,5,28,30],[735.3,['PG',.0,-.02],29,0,28,30]]},
 {van:735.10,id:'H2',K:[[735.0,regel('N4','p_ndyuka4',0,.0,.0),23,-3,58],[736.6,['KO',.0,-.06],27,0,56],[738.2,['KO',.0,-.01],24,2,56]]},
 {van:737.98,id:'I',K:[[737.9,['RK',.05,-.05],44,-5,54],[743.2,['RK',.02,.12],32,2,50]]},
 {van:743.02,id:'J',K:[[742.9,['PB',.08,.0],40,4,28,30],[747.8,['PB',.0,.02],28,-1,28,30]]},
 {van:747.60,id:'K',K:[[747.5,regel('P3','p_1863',0,-.08,.05),27,-3,57],[750.2,regel('P3','p_1863',0,-.02,.01),17,1,58]]},
 {van:749.98,id:'L',K:[[749.9,['RV',-.04,-.02],38,-4,28,30],[753.4,['RV',.04,-.03],28,1,28,30]]},
 {van:753.15,id:'L2',K:[[753.0,['RI',.0,.0],38,4,27,30],[757.8,['RI',.0,-.02],30,-1,27,30]]},
 {van:757.60,id:'M',K:[[757.5,J3.punt(.0,.10),21,-6,15,30],[759.9,J3.punt(.0,.30),20,-3,17,30],[761.4,['VG',.0,-.02],37,-2,26,30],[762.8,['VG',.06,-.02],32,0,27,30],[764.0,['MN',-.04,-.02],36,1,27,30],[765.8,['MN',.0,-.02],31,2,27,30]],ap:(t,d)=>2.4*(1-ss(t,760.0,761.0)),mx:8,scherp:[[757.5,J3.punt(0,0)],[760.3,['VG',0,-.05],.8],[763.6,['MN',0,-.05],.6]],lmin:15},
 {van:765.48,id:'N',K:[[765.4,['ND',-.02,.02],38,-4,60],[767.9,['ND',-.25,.12],20,1,57]]},
 {van:767.60,id:'N2',K:[[767.5,['NU',.0,.0],38,4,27,30],[770.9,['NU',.0,-.02],31,0,27,30]]},
 {van:770.65,id:'O',K:[[770.5,['FZ',-.10,-.02],38,-5,28,30],[775.4,['FZ',.08,-.03],27,1,28,30]]},
 {van:775.23,id:'P',K:[[775.1,['F8',.05,-.02],40,4,28,30],[777.8,['F8',.0,-.03],29,-1,28,30]]},
 {van:777.60,id:'Q',K:[[777.4,[37,101,1],34,16,18,30],[779.2,[42,84],50,4,34,30],[781.6,[60,14],46,0,32,30],[783.6,[64.6,2.4,1.6],27,-4,24,30],[786.2,[64.5,.6,1.6],21.5,1,22,30],[790.2,[64.4,-.4,1.4],18.5,4,21,30]],lmin:12}],
 extra:async X=>{X.st=await basis(X,{vlaggen:{ny:[[-9,null]],su:[[-9,null]]},bord:()=>[0,0],metZee:0});JT=await jaarteller({b:13});JT.position.copy(pl(33,-9.5,.1));J2=await jaarteller({b:13});J2.position.copy(pl(33,-12,.1));J3=await jaarteller({b:13});J3.position.copy(pl(18,1,.1));
  const U=[onder(X.N1,FC.p_ndyuka1[1],{b:.12}),onder(X.N4,FC.p_ndyuka4[0],{b:.12}),onder(X.P3,FC.p_1863[1],{b:.13}),onder(X.P3,FC.p_1863[0],{b:.13})],B=bord(X),N=[B(['FORT ZEELANDIA','Paramaribo'],15,[64.4,-6.4],{t0:783.3,shots:['Q'],hoek:-.5})],R2=ring(X.ND,-.382,.165,.075,.12,{b:.15});
  // de zeven schepen van 1666, voor de laatste keer
  const zf=i=>({76:777.0,77:781.3}[i]??9e3),v=await vloot(zeeuwseVloot(zf));
  X.minN=t=>JT.rol(t,JA)>.8||J3.rol(t,JC)>.8?5:J2.rol(t,JB)>.8?4:1;
  X.per=t=>{X.st(t);const s=X.shot(t).id;X.F.NY.visible=false;X.F.SU.visible=s=='Q';for(const o of Object.values(X.A.lab))o.visible=false;JT.visible=s=='E';JT.zet(t,JA);J2.visible=s=='I';J2.zet(t,JB);J3.visible=s=='M';J3.zet(t,JC);U[0](ss(t,722.4,723.8));U[1](ss(t,735.2,736.2));U[2](ss(t,747.9,748.5));U[3](ss(t,748.5,749.4));R2(ss(t,766.6,767.5));N.forEach(f=>f(t));v(t,s=='Q'?1:0)}}});
window.klaar=true;
