// h3.js : 103,5 tot 164 s. de kust, het charter van de hertog van York, veertig bevervellen, vier schepen, de bisschoppen, het slavenschip
import * as T from 'three';import {wereld,pl} from './wereld.js';import {basis,inkt} from './basis.js';import {ss,s5,cl,mix,S} from './kern.js';import {stadje,naambord} from './stadje.js';import {was,woord,onder,vloot,vellen,krt,engelseVloot} from './extra.js';
const RF=(x,n)=>{const a=x/100,b=-n/100;return [a*.4566+b*.8897,a*.8897-b*.4566]};const EN=(e,n,h=0)=>new T.Vector3(e/100,h/100,-n/100);const Z=await fetch('zinnen.json').then(r=>r.json()),z=i=>Z[i].van,e=i=>Z[i].tot;const FC=await fetch('focus.json').then(r=>r.json());
const m2=(n,i,dx=0,dy=0)=>{const q=FC[n][i];return [n=='p_charter'?'CH':'BI',(q[0]+q[2])/2-.5+dx,(q[1]+q[3])/2-.5+dy]};
const X=await wereld({stukken:[
 {id:'PS',s:'schilderij',n:'waterlant',b:25,verte:3.4,helder:1.28,r:64.2,f:6.5},
 {id:'HD',s:'stuk',n:'hoed',b:11,diep:4.2,r:23,f:-8,licht:.75,voet:.60,af:z(27)+.5},
 {id:'C2',s:'stuk',n:'charles2',b:12,diep:2.2,r:17,f:109,op:z(30)+3.6,licht:.42},
 {id:'JA',s:'papier',n:'p_james',b:17,krul:.3,r:41,f:98,draai:3,op:z(31)+4.2},
 {id:'CH',s:'papier',n:'p_charter',b:42,krul:.55,r:2,f:84,draai:-2,op:z(31)+1.2},
 {id:'BP',s:'papier',n:'p_beverprent',b:17,krul:.3,r:66,f:99,draai:2,op:z(32)+1.6},
 {id:'AK',s:'papier',n:'p_akte57',b:15,krul:.4,r:1.5,f:-18.5,y:.3,draai:3,op:z(35)-.7,af:z(39)},
 {id:'RO',s:'schilderij',n:'rotterdam1660',b:32,glad:1.14,helder:1.12,r:46,f:124,op:z(33)},
 {id:'WI',s:'schilderij',n:'westindie',b:27,glad:1.14,helder:1.02,r:88,f:112},
 {id:'BI',s:'papier',n:'p_bisschop',b:17,krul:.4,r:87,f:89,draai:-3,op:z(38)+1.4},
 {id:'WO',s:'stuk',n:'witteolifant',b:21,diep:3.2,r:30.5,f:14,op:z(40)+1.5,licht:.5}],
 sleutels:X=>[[z(25)+.70,['HD',.5,.52],22,-3,21],[z(26)+.9,['HD',.48,.52],18.5,5,20],[e(26)+.3,['HD',.45,.52],16.2,9,22],[107.1,[4,1.5],70,0,49],
  [110.55,[6.5,-4.2],60,0,51],[113.4,[2.5,.6],19,0,45],[e(30)+.1,[1.8,1.1],7.6,-14,31],
  [z(31)+1.6,[14,50],88,0,43],[z(31)+3.2,['C2',.5,.52],27,-3,22],[z(31)+4.7,['C2',.5,.55],19,5,18],[z(31)+6.8,['JA',0,-.08],29,2,56],[e(31)-.1,['JA',0,-.10],22,-1,57],
  [z(32)+1.5,m2('p_charter',0,.10,-.03),24,0,58],[z(32)+2.5,m2('p_charter',0,.03),11.5,0,60],[z(33)+.45,m2('p_charter',0,.015),9.2,1,61],[z(33)+1.95,[66,81],47,0,55],[z(33)+2.8,[66,81],42,0,54],
  [z(34)+.5,[30,38],96,0,46],[z(34)+1.9,[1.5,.9],10,-6,37],[e(35)-.80,[1.1,.0],7.8,5,35],[z(36)+.25,['AK',-.01,-.15],15.5,0,55],[e(36)+.35,['AK',.01,-.13],13.0,1,56],
  [z(37)+.9,[22,50],96,0,43],[z(37)+2.05,['RO',0,-.05],34,-3,27],[z(38)+.65,['RO',-.02,-.09],28.5,-1,28],[z(38)+2.1,[27,68],82,0,46],
  [z(39)+1.7,['WI',0,-.03],29,4,27],[e(39)-.1,['WI',.08,-.05],20,-3,28],[z(40)+1.5,m2('p_bisschop',0),24,0,58],[e(40)-.1,m2('p_bisschop',0),11.5,1,60],
  [z(41)+1.0,[36,34],78,0,42],[z(41)+2.7,['WO',.5,.48],33,-6,16],[e(41)+.1,['WO',.5,.50],30,5,16],[z(42)+.9,[6,4],36,0,44],[e(42)+.1,[1.6,-.4],12,-18,36],[164.5,EN(148,-116,6),4.1,-62,24,33],[165.9,new T.Vector3(2.2724,.1862,2.0829),.333,-72.5,7,42]],
 extra:async X=>{X.st=await basis(X,{vlaggen:{ny:[[-9,'WIC']],su:[[-9,'EN']]},bord:t=>[0,1]});
  X.dorp=await stadje(X,{zonder:[0,1,2]});X.bord=await naambord('NEW AMSTERDAM','NEW YORK');const tn=z(30)+1.2;X.lmin=t=>16-13*ss(t,113.6,115)*(1-ss(t,e(30)+.4,z(31)+1.6))-13*ss(t,z(34)+1.2,z(34)+2)*(1-ss(t,z(36)+.4,z(36)+1.4))-13.4*ss(t,162,164);X.ap=(t,d)=>t>z(42)?(d>16?0:2.2*(1-ss(d,8,16))):d<13&&((t>112&&t<e(30)+1)||(t>z(34)+.8&&t<z(36)+.6))?2.4*(1-ss(d,8,13)):0;X.rol=t=>1-ss(t,z(42)+1,z(43)-.6);
  const N=was([[508,292],[530,287],[548,284],[566,292],[590,304],[596,295],[586,279],[572,270],[576,256],[592,241],[606,236],[642,226],[655,204],[612,186],[560,206],[520,238],[503,268]],{kl:'#b4402c',alfa:.55}),Su=was([[470,380],[461,372],[454,352],[450,334],[436,332],[402,344],[372,372],[362,420],[372,470],[402,470],[432,470],[456,456],[463,440],[464,412],[464,396]],{kl:'#b4402c',alfa:.55}),Mi=was([[456,332],[468,314],[476,300],[488,280],[502,268],[507,292],[495,298],[485,312],[486,336],[478,352],[471,376],[463,368]],{kl:'#d98a1c',alfa:.62});
  const wn=woord(X.A,'New England',[krt(560,196)[0]-3,krt(560,196)[1]+.4],{b:21,h:4,fs:200,kl:'#5a1410',rand:34}),wz=woord(X.A,'Virginia and Maryland',[krt(372,500)[0]+2,krt(372,500)[1]],{b:26,h:3.6,fs:158,kl:'#5a1410',rand:30}),wm=woord(X.A,'New Netherland',[8.9,-2.3],{b:8.8,h:1.66,fs:196,kl:'#5a2a04',rand:40});
  const L1=onder(X.CH,FC.p_charter[0],{b:.10}),L1b=onder(X.CH,FC.p_charter[1],{b:.07,alfa:.6}),L2=onder(X.BI,FC.p_bisschop[0],{b:.085}),L3=FC.p_bisschop[1]&&onder(X.BI,FC.p_bisschop[1],{b:.085});const vel=vellen(40,10,[66,79]);
  const sch=await vloot(engelseVloot(z));
  X.per=t=>{X.st(t);X.dorp.L.wieken.parent.visible=t<z(38);X.bord(ss(t,z(30)+3.4,z(30)+4.6)*(1-ss(t,z(43)-1.3,z(43)-.2)));X.F.NY.visible=t<z(30)+2.5;if(X.F.NY.visible)X.F.NY.scale.setScalar(mix(9.5,1,s5(t,z(30)+1.0,z(30)+2.5)));X.dorp(t,{aan:[z(30)+1.5,z(30)+2.6],groei:[z(30)+2.3,z(30)+4.0],vlaggen:[[-9,'WIC']]});
   const w1=ss(t,z(30)+1.8,z(30)+2.7);N(s5(t,z(28)-.1,z(28)+1.5),w1);wn(ss(t,z(28)+.4,z(28)+1.2)*(1-w1));Su(s5(t,z(29)-.1,z(29)+1.4),w1);wz(ss(t,z(29)+.3,z(29)+1.1)*(1-w1));Mi(s5(t,z(30)+.3,z(30)+1.7),ss(t,z(30)+1.8,z(30)+2.7));wm(ss(t,z(30)+.25,z(30)+.9)*(1-ss(t,z(30)+2.1,z(30)+2.7)));
   L1b(ss(t,z(32)+1.5,z(32)+2.5));L1(ss(t,z(33)-.95,z(33)-.40));L2(ss(t,z(40)+2.0,z(40)+3.0));L3&&L3(ss(t,z(40)+3.0,z(40)+4.0));vel(t,z(33)+.50);sch(t)}}});
window.klaar=true;
