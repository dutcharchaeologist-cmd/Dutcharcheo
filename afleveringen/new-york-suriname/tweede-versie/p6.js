// p6.js : 4:13 tot 5:43. Zeeland kijkt naar Suriname: de plantages, het suikerhuis, zeven schepen uit Veere, Fort Willoughby wordt Fort Zeelandia
import * as T from 'three';import {wereld,pl} from './wereld.js';import {ss,s5,S,cl,mix,rnd} from './kern.js';import {basis,inkt,kring} from './basis.js';import {onder,vloot,schoten,woord,krt,zeeuwseVloot} from './extra.js';import {jaarteller} from './jaarteller.js';import {haard} from './fornuis.js';import {bord,ring,z,e,FC,regel} from './hulp.js';
let JT;const JL=[[252.9,253.7,1665,1666],[316.9,317.7,1666,1667]],ZL=[34.3,109];
const X=await wereld({stukken:[
 {id:'RV',s:'schilderij',n:'ld1',b:42,glad:1.14,leef:.7,rand:1.9,r:33,f:16,in:['C']},
 {id:'CK',s:'schilderij',n:'caribkamp',b:34,glad:1.14,helder:1.18,r:33,f:15,in:['C2']},
 {id:'KN',s:'papier',n:'p_n_kalina',b:12.5,krul:.12,ruw:.4,r:23.5,f:6.6,y:.5,draai:3,op:266.75,in:['C2']},
 {id:'LK',s:'papier',n:'p_n_lokono',b:12.5,krul:.12,ruw:.4,r:42.5,f:6.3,y:.5,draai:-3,op:267.45,in:['C2']},
 {id:'PG',s:'schilderij',n:'ld2',b:40,glad:1.14,helder:1.25,rand:1.9,r:33,f:16,in:['D']},
 {id:'RG',s:'papier',n:'p_register',b:24,krul:.4,r:33,f:7,draai:1.5,in:['D2']},
 {id:'SM',s:'schilderij',n:'ld3',b:42,glad:1.13,rand:1.9,r:33,f:16,in:['E','I']},
 {id:'KH',s:'schilderij',n:'ld4',b:42,glad:1.14,helder:1.08,rand:1.9,r:33,f:16,in:['F','F2']},
 {id:'K1',s:'stuk',n:'kappa',b:15,diep:.35,licht:.35,r:21,f:9,y:1.4,in:['G']},{id:'K2',s:'stuk',n:'kappa',b:12.6,diep:.35,licht:.35,r:34.5,f:9.6,y:1.19,in:['G']},{id:'K3',s:'stuk',n:'kappa',b:10.4,diep:.35,licht:.35,r:46,f:10.2,y:1.01,in:['G']},{id:'K4',s:'stuk',n:'kappa',b:8.4,diep:.35,licht:.35,r:55.6,f:10.8,y:0.84,in:['G']},
 {id:'AM',s:'schilderij',n:'la7',b:44,glad:1.15,leef:.8,helder:1.1,rand:1.9,r:33,f:16,in:['H']},
 {id:'WO',s:'stuk',n:'witteolifant',b:25,diep:3.2,licht:.5,r:33,f:12,in:['I2']},
 {id:'VE',s:'schilderij',n:'la13',b:40,glad:1.14,leef:.7,rand:1.9,r:33,f:16,in:['J']},
 {id:'VP',s:'papier',n:'le1',b:48,krul:.25,r:33,f:6,draai:-1,in:['K']},
 {id:'CR',s:'schilderij',n:'la8',b:42,glad:1.15,leef:.8,helder:1.1,rand:1.9,r:33,f:16,in:['L']},
 {id:'FW',s:'papier',n:'ld5',b:46,krul:.25,r:33,f:6,draai:1,in:['N']},
 {id:'PA',s:'papier',n:'ld6',b:50,krul:.25,r:33,f:6,draai:-1,op:321.0,in:['P']},
 {id:'FZ',s:'schilderij',n:'ld7',b:40,glad:1.13,leef:.6,rand:1.9,r:33,f:16,in:['Q']}],
 sleutels:X=>[
 {van:0,id:'A',K:[[252.6,JT.punt(-.02,.05),23,-8,17,30],[253.9,JT.punt(.0,.2),25,-6,20,30],[255.2,[36,92],62,-2,44,30],[258.4,[58,8],58,3,42,30]],lmin:15},
 {van:258.29,id:'B',K:[[258.2,[50,-6],40,-7,40,30],[260.8,[56,-2],36,-2,38,30],[263.8,[60,-1],30,3,36,30]]},
 {van:263.65,id:'C',K:[[263.6,['RV',-.03,-.03],40,-4,28,30],[266.2,['RV',.02,-.02],30,0,28,30]]},
 {van:265.98,id:'C2',K:[[265.9,[33,14,5],48,-4,24,30],[268.8,[33,12.5,4.5],39,2,25,30]]},
 {van:268.65,id:'D',K:[[268.6,['PG',.02,-.08],38,5,28,30],[271.0,['PG',.15,-.33],21,0,28,30]]},
 {van:270.90,id:'D2',K:[[270.8,regel('RG','p_register',0,.10,.06),26,-3,58],[273.6,regel('RG','p_register',1,.08,.02),17,1,58]]},
 {van:273.35,id:'E',K:[[273.3,['SM',-.06,-.22],27,-4,28,30],[277.9,['SM',.04,-.235],21.5,1,28,30]]},
 {van:277.77,id:'F',K:[[277.7,['KH',.0,-.03],44,4,28,30],[280.4,['KH',-.04,-.12],30,0,28,30],[283.0,['KH',-.08,-.14],24,-1,28,30]],donker:1},
 {van:282.81,id:'G',K:[[282.7,[25,7,3.4],36,-10,22,30],[285.4,[35,8,3.0],38,-3,21,30],[287.6,[44,9,2.8],34,3,21,30]],ap:1.2,donker:1,lmin:12},
 {van:287.48,id:'H',K:[[287.4,['AM',-.14,-.04],36,-4,28,30],[291.2,['AM',-.05,-.06],26,1,28,30]]},
 {van:290.98,id:'I2',K:[[290.9,['WO',.5,.46],36,-8,14,30],[294.4,['WO',.5,.50],29,3,14,30]],ap:1.2},
 {van:294.27,id:'J',K:[[294.2,['VE',.05,-.02],40,4,28,30],[296.4,['VE',.0,-.02],30,0,28,30],[298.6,['VE',-.03,-.02],26,-2,28,30]]},
 {van:298.44,id:'K',K:[[298.4,['VP',.02,.0],46,-4,60],[301.4,['VP',.06,.03],27,1,58]]},
 {van:301.19,id:'K3',K:[[301.1,[36.8,103.5,.6],18,18,23,30],[303.4,[38,101,.6],22,6,25,30]],ap:1.2,lmin:12},
 {van:303.23,id:'L',K:[[303.2,['CR',-.10,-.02],36,-4,28,30],[307.4,['CR',.0,-.06],25,1,28,30]]},
 {van:307.10,id:'M',K:[[307.0,[46,56],64,-4,38,30],[310.8,[62,12],44,3,34,30]]},
 {van:310.65,id:'N',K:[[310.6,['FW',.02,.0],44,-4,60],[313.2,['FW',.04,.05],25,1,58]]},
 {van:313.02,id:'N2',K:[[313.0,[65,3,1],34,-14,27,30],[316.2,[64.4,2,1.4],25,-4,24,30]],lmin:14},
 {van:316.02,id:'O',K:[[316.0,[63.6,8,1],40,-9,27,30],[318.6,[64,6,1.4],33,0,25,30],[321.4,[64,3.5,2],27,6,23,30]],lmin:14},
 {van:320.98,id:'P',K:[[320.9,['PA',.0,-.02],46,-3,60],[323.9,['PA',.10,.03],25,1,58]]},
 {van:323.81,id:'Q',K:[[323.8,['FZ',.03,-.02],39,4,28,30],[326.7,['FZ',.10,-.04],26,-1,28,30]]},
 {van:326.56,id:'R',K:[[326.5,[3.8,1,4.3],37,-14,19,30],[330.3,[3.2,1,4.2],31,-6,18,30]],lmin:14},
 {van:330.18,id:'R2',K:[[330.1,[65.3,2,3.8],38,10,19,30],[333.4,[64.9,2,4.0],32,3,18,30]],lmin:14},
 {van:333.31,id:'R3',K:[[333.3,[33,4],92,-2,43,30],[336.6,[32.6,4],103,0,44,30],[338.4,[34,18],104,1,44,30],[340.4,[37.6,103],47,2,47,30],[342.8,[38.6,105],34,3,50,30]]}],
 extra:async X=>{X.st=await basis(X,{vlaggen:{ny:[[-9,'EN']],su:[[-9,'EN'],[319.6,null],[322.0,'NL']]},bord:()=>[0,0],metZee:0});JT=await jaarteller({b:13});JT.position.copy(pl(30,104,.1));
  // de lijn van Zeeland naar Suriname, en die van Barbados
  const WG=inkt([[34.3,108],[33,96],[35,74],[41,48],[52,24],[61,9]],{b:.5}),bar=krt(716,804),L1=inkt([[bar[0],bar[1]],[54,-4.6],[58.5,-4.2],[61.8,-1.6]],{b:.34,kl:'#8a1c10'}),wb=woord(X.A,'Barbados',[bar[0]-6.8,bar[1]-3.0],{b:16,h:3.6,fs:170,kl:'#5a1410',rand:30}),wr=woord(X.A,'Suriname River',[66,-9],{b:17,h:3,fs:170,kl:'#5a1410',rand:26}),br=krt(1540*2048/1800,96*2048/1800),RB=kring(38.4,105.2,2.6,{b:.26}),wB=woord(X.A,'Breda',[43.6,104.2],{b:8.5,h:2.6,fs:260,kl:'#5a1410',rand:30});
  const zf=i=>({76:301.2,77:307.3,85:9e3}[i]??9e3),ZV=zeeuwseVloot(zf),v=await vloot(ZV),bk=await vloot([{vlag:'EN',baan:[[258,bar[0]+1,bar[1]+.5,3.4],[261.5,55,-4.4,3.4],[264.5,60.5,-2.6,3.2]]}]);
  const F0=pl(63.6,1.2,1.6),sp=[[56.5,12.6],[70.5,14.6],[51.8,15.4],[75.6,19.6]],L=[];for(let i=0;i<15;i++){const t=316.2+i*.24+rnd(i*3.1)*.12,s=sp[i%4],p=pl(s[0]+(rnd(i)-.5)*1.6,s[1]-1.0,1.0),d=F0.clone().sub(p).normalize();L.push({t,p,d,s:1.3})}for(let i=0;i<8;i++){const s=sp[i%2],p=pl(61+rnd(i*7)*4,3.6,1.7),d=pl(s[0],s[1],1.2).sub(p).normalize();L.push({t:316.5+i*.38,p,d,s:1.25})}const sc=schoten(L,{wind:[-1.5,.5]});
  const R=[0,1,2,3].map(i=>onder(X.RG,FC.p_register[i],{b:.10})),B=bord(X),N=[B(['ABRAHAM CRIJNSSEN','seven ships'],14,[33,7.4],{t0:303.9,shots:['L'],hoek:-.35}),B(['FORT WILLOUGHBY'],15,[64.4,-7.2],{t0:313.5,shots:['N2'],hoek:-.5}),B(['FORT ZEELANDIA'],14,[33,7.6],{t0:324.5,shots:['Q'],hoek:-.35}),B(['NEW YORK'],13,[3,-7.4],{t0:326.9,shots:['R'],hoek:-.55}),B(['SURINAME'],13,[64.4,-7.4],{t0:330.4,shots:['R2'],hoek:-.55}),B(['NEW YORK'],20,[3,-12.5],{t0:0,shots:['R3'],hoek:-.95}),B(['SURINAME'],20,[61,-12.5],{t0:0,shots:['R3'],hoek:-.95})];
  X.minN=t=>JT.rol(t,JL)>.8?4:1;X.donker=t=>X.shot(t).donker?.42+.05*Math.sin(t*11.3)+.04*Math.sin(t*17.9+1):0;
  const HA=[X.K1,X.K2,X.K3,X.K4].map((o,i)=>{const sc=[15,12.6,10.4,8.4][i]/19,kp=o.position.clone();kp.y-=1.62*sc;return haard(kp,sc,o.rotation.y,i*37)}),VU=HA.map(()=>{const l=new T.PointLight(0xff7a2c,0,46,1.6);S.add(l);return l});
  X.per=t=>{X.st(t);const s=X.shot(t).id,k=['A','B','M','N2','O','R','R2','R3','K3'].includes(s);X.F.NY.visible=X.F.SU.visible=k;for(const o of Object.values(X.A.lab))o.visible=false;JT.visible=s=='A';JT.zet(t,JL);
   WG(s=='A'?ss(t,255.1,257.9):0);L1(s=='B'?ss(t,259.0,261.8):0);wb(s=='B'?ss(t,258.6,259.4):0);wr(s=='B'||s=='N2'?ss(t,261.2,262.0):0);bk(t,s=='B'?1:0);v(t,['K3','M','N2','O'].includes(s)?1:0);sc(t);R.forEach((f,i)=>f(ss(t,271.1+i*.55,271.8+i*.55)));N.forEach(f=>f(t));RB(s=='R3'?ss(t,340.0,341.4):0);wB(s=='R3'?ss(t,340.4,341.2):0);
   const g=s=='G';HA.forEach((h,i)=>{h.zet(t,g?1:0);VU[i].intensity=g?(120-18*i)*(.80+.14*Math.sin((t+i)*11.3)+.10*Math.sin((t+i)*17.9+1)):0;VU[i].position.copy(h.mond())})}}});
window.klaar=true;
