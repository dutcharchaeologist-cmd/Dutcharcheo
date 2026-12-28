// p4.js : 1:51 tot 3:32. de koning en zijn broer, veertig bevervellen, vier Engelse schepen, Stuyvesant, de verscheurde brief, het verzoekschrift, New York
import * as T from 'three';import {wereld,pl} from './wereld.js';import {ss,s5,S,cl,mix,G} from './kern.js';import {basis} from './basis.js';import {stadje,naambord} from './stadje.js';import {vloot,onder,vellen,bouwplaats} from './extra.js';import {hemel} from './hemel.js';import {geschut,Q} from './geschut.js';import {scheurbrief} from './brief.js';import {bord,ring,EN,baan,z,e,FC,regel} from './hulp.js';import {HOEK} from './kaart.js';
let HE,FK,BD,BR;const fk=(x,y,q)=>FK.p(x,y,q),N0=62.8,KO=196;
const X=await wereld({stukken:[
 {id:'KA',s:'schilderij',n:'lb3',b:27,glad:1.14,helder:1.1,rand:1.9,r:18,f:16,in:['A','A2']},
 {id:'JA',s:'schilderij',n:'lb4',b:27,glad:1.14,helder:1.12,rand:1.9,r:50,f:16,in:['A','A2']},
 {id:'NB',s:'papier',n:'novibelgii',b:62,krul:.22,r:20,f:6,draai:1,in:['C']},
 {id:'CH',s:'papier',n:'p_charter',b:42,krul:.55,r:19,f:7,y:1.5,draai:-3,op:121.05,in:['C']},
 {id:'E3',s:'schilderij',n:'la3',b:30,glad:1.15,leef:.8,rand:1.9,r:33,f:16,in:['D']},
 {id:'NI',s:'schilderij',n:'la4',b:44,glad:1.15,leef:.8,helder:1.2,rand:1.9,r:33,f:16,in:['F']},
 {id:'ST',s:'schilderij',n:'stuyvesant',b:26,glad:1.14,helder:1.22,rand:1.9,r:33,f:16,in:['G']},
 {id:'PL',s:'papier',n:'lc1',b:60,krul:.2,r:33,f:4,in:['H']},
 {id:'BS',s:'schilderij',n:'lc14',b:26,glad:1.13,rand:1.8,r:33,f:16,in:['I','L']},
 {id:'GA',s:'schilderij',n:'lc15',b:42,glad:1.13,rand:1.8,r:33,f:16,in:['K','Q2']},
 {id:'FE',s:'schilderij',n:'lc16',b:44,glad:1.14,helder:1.06,rand:1.9,r:33,f:16,in:['O','Q']},
 {id:'PE',s:'papier',n:'p_petitie',b:34,krul:.4,r:33,f:6,draai:1.5,in:['P']}],
 sleutels:X=>[
 {van:0,id:'A',K:[[111.6,['KA',.0,-.05],52,6,28,30],[113.5,['KA',.0,.03],35,2,28,30],[116.4,['KA',.0,.10],22,-3,28,30]]},
 {van:116.22,id:'A2',K:[[116.2,['JA',-.05,-.02],47,8,28,30],[118.1,['JA',-.01,.14],30,2,28,30],[120.4,['JA',.0,.21],20,-2,28,30]]},
 {van:120.08,id:'C',K:[[120.0,['NB',.06,.02],44,-5,58],[121.2,['NB',.0,.0],39,-3,59],[123.0,['CH',-.30,-.06],16,0,60],[125.9,['CH',-.295,-.058],10.2,1,61]]},
 {van:125.75,id:'C2',K:[[125.7,[24,3],52,-2,52,30],[128.0,[24,3],46,1,50,30]]},
 {van:127.81,id:'D',K:[[127.8,['E3',.04,-.13],47,-4,28,30],[131.6,['E3',.12,-.11],33,1,28,30]]},
 {van:131.48,id:'E',K:[[131.4,EN(-6,-300,16),2.35,N0+176,5.2,26],[134.4,EN(-2,-330,15),2.0,N0+181,4.6,25],[137.6,EN(4,-350,14),1.75,N0+186,4.2,24.5]],rol:0,lmin:1.7,hand:1.6},
 {van:137.48,id:'F',K:[[137.4,['NI',.10,-.14],50,4,27,30],[140.2,['NI',.13,-.145],45.5,1,28,30],[142.8,['NI',.14,-.15],43,-1,28,30]]},
 {van:142.67,id:'G',K:[[142.6,['ST',.0,.10],47,-6,27,30],[145.0,['ST',.0,.20],36,-1,28,30],[147.9,['ST',.02,.23],30,2,28,30]]},
 {van:147.81,id:'H',K:[[147.8,['PL',.05,.02],36,-4,58],[149.6,['PL',-.02,.06],17,-1,57],[151.9,['PL',.02,.10],12,3,56]]},
 {van:151.81,id:'H2',K:[[151.8,EN(60,60,12),1.9,N0-60,17,34],[156.3,EN(110,120,9),1.35,N0-38,15,34]],rol:0,lmin:1.4,ap:1.6,hand:1.5},
 {van:156.14,id:'I',K:[[156.1,['BS',.0,.06],46,-4,28,30],[159.4,['BS',.05,.14],29,0,28,30],[163.2,['BS',.14,.21],17.5,3,28,30]]},
 {van:163.02,id:'J',K:[[163.0,BR.punt(.02,0),26,-6,58],[165.4,BR.punt(-.02,.02),20,4,54]]},
 {van:165.31,id:'K',K:[[165.3,['GA',.385,.07],14,4,28,30],[168.0,['GA',.39,.09],12.2,1,28,30]]},
 {van:167.31,id:'K2',K:[[167.3,[2,-1.2,.6],20,-20,30,30],[170.5,[1.2,-.4,.6],15.5,-8,27,30]],ap:1.6,lmin:9},
 {van:170.36,id:'L',K:[[170.3,['BS',-.08,.06],30,5,28,30],[175.6,['BS',-.16,.11],19,-2,28,30]]},
 {van:175.40,id:'M',K:[[175.4,EN(-80,-165,10),3.4,N0-56,8,28],[178.4,EN(-46,-157,10),3.15,N0-44,7.5,27],[180.9,EN(-26,-150,10),3.0,N0-34,7,26]],rol:0,lmin:1.7,hand:1.5},
 {van:180.66,id:'N',K:[[180.6,fk(6,30,-60),205*Q,N0-KO+7,9,27],[183.4,fk(12,34,-20),170*Q,N0-KO+3,8,26],[185.5,fk(18,37,10),112*Q,N0-KO-2,7,26]],rol:0,lmin:.6,ap:2.2,mx:8,scherp:[[180.6,EN(-60,-300,10)],[183.2,fk(30,44,30),1.0]],hand:1.4},
 {van:185.37,id:'O',K:[[185.3,['FE',-.08,.05],35,5,28,30],[190.7,['FE',-.13,.13],21,-1,28,30]]},
 {van:190.61,id:'P',K:[[190.6,['PE',-.02,.12],36,-4,60],[192.4,['PE',-.08,.30],18,-1,59],[194.4,regel('PE','p_petitie',0,.0,.01),9.5,1,60],[196.8,regel('PE','p_petitie',0,.0,.005),7.6,2,60]]},
 {van:196.64,id:'Q',K:[[196.6,['FE',.03,.02],47,-5,27,30],[200.3,['FE',.05,.03],37,1,28,30]]},
 {van:200.02,id:'Q2',K:[[200.0,['GA',-.06,.03],27,-5,28,30],[205.8,['GA',-.02,.0],42,2,27,30]]},
 {van:205.56,id:'R',K:[[205.5,[1.6,-2.6,.6],15,-10,30,32],[208.8,[1.6,-3.7,.6],10.4,-2,31,32],[212.4,[1.6,-3.9,.6],9.0,3,30,32]],lmin:8}],
 extra:async X=>{X.st=await basis(X,{vlaggen:{ny:[[-9,'WIC']],su:[[-9,'EN']]},bord:()=>[0,0],metZee:0});X.dorp=await stadje(X,{zonder:[0,1,2],molen:0});X.naam=await naambord('NEW AMSTERDAM','NEW YORK');HE=await hemel({draai:.072,top:9.5});BD=bord(X);FK=await geschut({plek:[-40,-58,9],koers:KO,fort:1});
  BR=scheurbrief({b:15,h:11});S.add(BR);BR.position.copy(pl(33,8,.5));BR.rotation.y=HOEK;BR.punt=(u=0,v=0)=>{BR.updateWorldMatrix(true,true);return BR.localToWorld(new T.Vector3(u*15,.4,v*11))};
  const L1=onder(X.CH,FC.p_charter[0],{b:.10}),L1b=onder(X.CH,FC.p_charter[1],{b:.07,alfa:.6}),U3=onder(X.PE,FC.p_petitie[0],{b:.10}),vel=vellen(40,10,[24,3]),BP=await bouwplaats();BP.position.copy(pl(-69,0));
  const N=[bord(X)(['KING CHARLES II'],10.5,[18,9.5],{t0:112.2,shots:['A'],hoek:-.35}),bord(X)(['JAMES','Duke of York'],10,[50,9.2],{t0:116.9,shots:['A2'],hoek:-.35}),bord(X)(['RICHARD NICOLLS','English expedition'],11,[44,12.6],{t0:137.9,shots:['F'],hoek:-.35,y:1.2}),bord(X)(['PETER STUYVESANT','Director-general'],13,[33,8.8],{t0:143.1,shots:['G'],hoek:-.35})];
  // precies vier Engelse schepen; later varen er twee langs het fort
  const v=await vloot([{vlag:'EN',y:0,weg:138,baan:baan([[128,-6,-640],[138,-2,-420]])},{vlag:'EN',y:0,weg:138,baan:baan([[128,-120,-720],[138,-92,-500]])},{vlag:'EN',y:0,weg:138,baan:baan([[128,110,-760],[138,86,-540]])},{vlag:'EN',y:0,weg:138,baan:baan([[128,30,-860],[138,26,-640]])},
   {vlag:'EN',y:0,voor:0,baan:baan([[172,-150,-236],[178,-60,-214],[186,60,-196]])},{vlag:'EN',y:0,voor:0,baan:baan([[172,-270,-262],[178,-170,-240],[186,-58,-216]])}]);
  X.nabij=(t,d)=>Math.max(.0016,cl(d*.02,.0016,1.2));X.zeeaan=()=>0;const ZEE=['E','H2','M','N'];
  // op de wal: geen struiken, bomen of mensen dwars door het geschut heen
  const P0=EN(-40,-58,0),RR=EN(-6,-58,0).distanceTo(P0),WEG=[];for(const g of [X.dorp.W.G,X.dorp.W.FG])g.traverse(o=>{if(!o.isInstancedMesh)return;const m=new T.Matrix4(),p=new T.Vector3(),L=[];for(let i=0;i<o.count;i++){o.getMatrixAt(i,m);p.setFromMatrixPosition(m);p.y=P0.y;if(p.distanceTo(P0)<RR)L.push([i,m.clone()])}if(L.length&&L.length<o.count)WEG.push([o,L])});let wegaan=false;const n0=new T.Vector3(1e-4,1e-4,1e-4),ruim=v=>{if(v==wegaan)return;wegaan=v;for(const [o,L] of WEG){for(const [i,m] of L)o.setMatrixAt(i,v?m.clone().scale(n0):m);o.instanceMatrix.needsUpdate=true}};
  X.per=(t,c)=>{const s=X.shot(t).id,zee=ZEE.includes(s),st=zee||s=='R';X.st(t);X.A.G.visible=!zee;HE.zet(zee);X.F.NY.visible=X.F.SU.visible=false;if(s=='K2')X.F.SU.visible=false;for(const o of Object.values(X.A.lab))o.visible=false;X.dorp(t,{aan:[-9,-8],groei:[-7,-6],vlaggen:[[-9,'WIC'],[205.9,'EN']]});if(!st)X.dorp.W.G.visible=X.dorp.W.FG.visible=false;for(const k of ['WIC','EN'])X.dorp.L.vl[k].scale.multiplyScalar(s=='N'?.0001:zee?1.9:1.3);if(X.dorp.L.bos)for(const b of X.dorp.L.bos)b.visible=zee;X.naam(s=='R'?1:0,ss(t,208.3,209.5));
   ruim(s=='N');for(const o of X.dorp.L.schepen||[])o.visible=!['E','M','N'].includes(s);v(t,zee?1:0);BP.visible=s=='K2';FK.zet(s=='N',t,[1,1,1]);N.forEach(f=>f(t));L1b(ss(t,122.9,123.7));L1(ss(t,124.4,125.4));vel(s=='C2'?t:-99,125.38,.026);U3(ss(t,193.4,194.8));BR.visible=s=='J';BR.zet(s5(t,163.35,164.6),0)}}});
window.klaar=true;
