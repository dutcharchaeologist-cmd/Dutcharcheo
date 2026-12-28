// p5.js : 3:32 tot 4:13. oorlog, de jonge kaper uit Zeeland, de hertog, Samuel Pepys, het gat in de hoed
import * as T from 'three';import {wereld,pl} from './wereld.js';import {ss,s5,S,cl,mix} from './kern.js';import {basis} from './basis.js';import {onder} from './extra.js';import {jaarteller} from './jaarteller.js';import {bord,ring,z,e,FC,regel} from './hulp.js';
let JT;const JL=[[212.45,213.35,1664,1665]];
const X=await wereld({stukken:[
 {id:'OO',s:'schilderij',n:'la5',b:46,glad:1.14,leef:.7,helder:1.12,rand:2,r:28,f:29,in:['A']},
 {id:'SC',s:'schilderij',n:'la6',b:40,glad:1.15,leef:.8,helder:1.08,rand:1.9,r:33,f:16,in:['B']},
 {id:'VL',s:'schilderij',n:'vlissingen',b:42,glad:1.14,helder:.93,rand:1.9,r:33,f:16,in:['B2']},
 {id:'EV',s:'papier',n:'lb1',b:17,krul:.4,r:33,f:12,draai:2,op:223.55,in:['C']},
 {id:'JA',s:'schilderij',n:'lb6',b:27,glad:1.14,helder:1.22,rand:1.9,r:33,f:16,in:['D']},
 {id:'PY',s:'schilderij',n:'lb7',b:27,glad:1.14,helder:1.15,rand:1.9,r:33,f:16,in:['E']},
 {id:'HD',s:'stuk',n:'hoed',b:13,licht:.75,r:33,f:10,in:['F']},
 {id:'PP',s:'papier',n:'p_pepys',b:24,krul:.35,r:33,f:8,draai:-1.5,in:['G']},
 {id:'ZE',s:'schilderij',n:'la1',b:34,glad:1.15,leef:1,helder:1.04,rand:1.8,r:33,f:16,in:['H']},
 {id:'NJ',s:'papier',n:'lc9',b:46,krul:.3,r:33,f:8,draai:-1,in:['I']}],
 sleutels:X=>[
 {van:0,id:'A',K:[[212.1,JT.punt(.0,.10),21,-6,15,30],[213.5,JT.punt(.0,.38),19,-4,16,30],[214.9,['OO',.05,-.04],52,-1,24,30],[216.5,['OO',.08,-.03],38,1,26,30]],ap:(t,d)=>2.6*(1-ss(t,213.8,214.9)),mx:9,scherp:[[212.1,JT.punt(0,0)],[213.75,['OO',0,-.05],.8]],lmin:15},
 {van:216.35,id:'B',K:[[216.3,['SC',-.03,-.05],37,-4,28,30],[220.4,['SC',.0,-.08],25,1,28,30]]},
 {van:220.16,id:'B2',K:[[220.1,['VL',.06,-.04],38,4,28,30],[223.8,['VL',.0,-.05],27,-1,28,30]]},
 {van:223.52,id:'C',K:[[223.5,[28.9,10.6],34.5,-6,59],[224.9,[29.2,11.4],31,-3.5,57],[226.5,[29.6,12.2],27.5,-1,55]]},
 {van:226.35,id:'D',K:[[226.3,['JA',.0,-.02],47,6,28,30],[228.6,['JA',.04,.12],30,0,28,30],[231.6,['JA',.05,.18],19.5,-2,28,30]]},
 {van:231.45,id:'E',K:[[231.4,['PY',-.04,.17],46,-5,28,30],[235.2,['PY',-.02,.26],29,1,28,30]]},
 {van:234.98,id:'F',K:[[234.9,['HD',.55,.5],27,-9,19,30],[236.8,['HD',.86,.60],14,6,21,30],[238.7,['HD',.90,.62],9.5,11,22,30]],ap:1.2,lmin:9},
 {van:238.52,id:'G',K:[[238.4,regel('PP','p_pepys',0,.0,.06),27,-4,58],[240.4,regel('PP','p_pepys',1,.0,.03),23.5,0,58],[244.1,regel('PP','p_pepys',3,.0,.02),22,1,59]]},
 {van:243.90,id:'H',K:[[243.8,['ZE',.24,-.24],20,5,28,30],[247.4,['ZE',.18,-.18],27,0,28,30]]},
 {van:247.22,id:'I',K:[[247.2,['NJ',.0,.0],46,-4,62],[249.6,['NJ',-.16,.02],22,-2,59],[252.8,['NJ',.12,.05],18.5,2,57]]}],
 extra:async X=>{X.st=await basis(X,{vlaggen:{ny:[[-9,'EN']],su:[[-9,'EN']]},bord:()=>[0,0],metZee:0});JT=await jaarteller({b:13});JT.position.copy(pl(27.4,8,.1));
  const N=[bord(X)(['CORNELIS EVERTSEN','privateer from Zeeland'],11,[23.5,5.0],{t0:224.35,shots:['C'],plat:1,draai:4}),bord(X)(['JAMES','Duke of York'],10,[33,9.0],{t0:226.9,shots:['D'],hoek:-.35}),bord(X)(['SAMUEL PEPYS'],10.5,[33,9.2],{t0:231.9,shots:['E'],hoek:-.35})],P=[0,1,3,4].map(i=>onder(X.PP,FC.p_pepys[i],{b:.10}));X.HD.traverse(o=>{if(o.isMesh)o.receiveShadow=false});
  X.minN=t=>JT.rol(t,JL)>.8?4:1;
  X.per=t=>{X.st(t);const s=X.shot(t).id;X.F.NY.visible=X.F.SU.visible=false;for(const o of Object.values(X.A.lab))o.visible=false;JT.visible=s=='A';JT.zet(t,JL);N.forEach(f=>f(t));P.forEach((f,i)=>f(ss(t,[239.0,239.9,240.7,241.9][i],[239.9,240.7,241.7,242.8][i])))}}});
window.klaar=true;
