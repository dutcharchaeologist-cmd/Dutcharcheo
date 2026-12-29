// p2.js : 0:11,35 tot 1:05. de twee kapiteins, de jacht, het fort op de kaart, de twee vlaggen, de weegschaal van het ruilverhaal, en terug naar 1664
import * as T from 'three';import {wereld,pl,plaatje} from './wereld.js';import {ss,s5,S,cl,mix,G} from './kern.js';import {basis} from './basis.js';import {vloot,onder} from './extra.js';import {inkt} from './basis.js';import {forten} from './forten.js';import {jaarteller} from './jaarteller.js';import {weegschaal} from './weegschaal.js';import {HOEK} from './kaart.js';
let JT,WG,W2;const V_=window.VRAAG,C3=V_.get('c3')||'lc3',C13=V_.get('c13')||'lc13b';
const JL=[[-9,-8,1600,1673],[38.95,40.15,1673,1667],[46.2,46.3,1667,1673],[55.78,57.05,1673,1664]],rd=Math.PI/180;
const X=await wereld({stukken:[
 {id:'EV',s:'papier',n:'lb1',b:17,krul:.4,r:17,f:22,draai:-2.5,op:11.42,in:['C']},
 {id:'BK',s:'stuk',n:'binkes',b:15,diep:2.2,licht:.5,leun:.10,voet:.30,r:38,f:24,in:['D']},
 {id:'PL',s:'papier',n:'lc1',b:46,krul:.22,r:33,f:4,draai:1.5,in:['F']},
 {id:'ST',s:'papier',n:'lc2',b:36,krul:.35,r:33,f:6,draai:-2,op:23.52,in:['G']},
 {id:'KS',s:'schilderij',n:'kanonschot',b:30,glad:1.16,r:33,f:14,in:['H']},
 {id:'AL',s:'papier',n:C3,b:52,krul:.30,r:33,f:8,draai:1,in:['L']},
 {id:'HU',s:'schilderij',n:C13,b:36,glad:1.16,helder:1.16,rand:2,r:24,f:27,in:['M']},
 {id:'LN',s:'papier',n:'p_n_lenape',b:12,krul:.12,ruw:.4,r:33.5,f:21.9,y:.5,draai:-3,op:60.92,in:['M']},
 {id:'VI',s:'schilderij',n:'vingboons',b:30,glad:1.14,leef:.8,helder:1.06,golf:.8,contrast:1.28,r:33,f:14,in:['O']}],
 sleutels:X=>[
 {van:-1,id:'C',K:[[11.35,[12.9,20.6],34.5,-6,59],[12.5,[13.2,21.4],31,-3.5,57],[13.9,[13.6,22.2],27.5,-1,55]]},
 {van:13.80,id:'D',K:[[13.8,['BK',.47,.66],48,10,14,28],[15.0,['BK',.48,.61],42.5,6,13.5,28],[16.4,['BK',.49,.60],38.5,3,13,28]],ap:1.6,scherp:[[13.8,['BK',.5,.5]]]},
 {van:16.32,id:'E',K:[[16.3,[30,11,1.6],33,34,10,30],[19.1,[38,14,1.6],29,26,8.5,30]],ap:1.4,lmin:14},
 {van:19.05,id:'F',K:[[19.05,['PL',.03,.03],50,-3,63],[20.6,['PL',-.03,.02],41,-1,61],[23.0,['PL',-.235,-.075],13.5,4,57],[23.5,['PL',-.24,-.08],12.6,4,57]]},
 {van:23.47,id:'G',K:[[23.45,['ST',-.02,.02],36,-3,60],[25.0,['ST',-.20,.12],24,0,58],[27.6,['ST',-.31,.17],15,3,56]]},
 {van:27.62,id:'H',K:[[27.6,['KS',.02,-.10],27,-4,28,30],[31.4,['KS',.08,-.10],20.5,1.5,28,30]]},
 {van:31.37,id:'I',K:[[31.35,[4.4,1.0,5.4],40,-22,19,30],[34.7,[4.0,1.0,5.8],35,-13,18,30],[36.7,[31,3],94,-1,40,30],[38.5,[32,1.5],106,1.5,43,30]]},
 {van:38.42,id:'J',K:[[38.4,JT.punt(-.02,.05),21,-9,15,30],[40.1,JT.punt(0,.12),18.5,-5,15,30],[41.8,WG.punt(0,.50),62,-3,17,30],[46.1,WG.punt(0,.49),56,5,15.5,30]],ap:(t,d)=>2.6*(1-ss(t,40.6,42)),mx:9,scherp:[[38.4,JT.punt(0,0)],[40.75,WG.punt(0,.3),.9]],lmin:15},
 {van:46.05,id:'K',K:[[46.05,WG.punt(-.02,.47),62,20,21,30],[48.95,WG.punt(.0,.47),56,11,18,30]],lmin:15},
 {van:48.90,id:'L',K:[[48.9,['AL',.06,.12],56,-4,62],[50.9,['AL',.160,.400],19,0,58],[53.3,['AL',.168,.409],13.4,3,55]]},
 {van:53.27,id:'L2',K:[[53.27,WG.punt(-.33,.40),46,-17,20,30],[55.7,WG.punt(-.26,.47),42,-9,16,30]],lmin:15},
 {van:55.62,id:'M',K:[[55.6,W2.punt(.0,.10),22,-7,15,30],[57.2,W2.punt(.0,.35),19.5,-4,16,30],[59.1,[24.2,25.6,8.4],57,-1,24,30],[62.6,[24.8,24.6,7.6],47,1.5,26,30]],ap:(t,d)=>2.6*(1-ss(t,57.4,58.8)),mx:9,scherp:[[55.6,W2.punt(0,0)],[57.55,['HU',0,-.1],.9]],lmin:15},
 {van:62.50,id:'O',K:[[61.95,['VI',.0,-.06],33,-3,29,30],[65.1,['VI',-.05,-.13],21,2,28,30]]}],
 extra:async X=>{X.st=await basis(X,{vlaggen:{ny:[[-9,'EN'],[33.2,'NL']],su:[[-9,'NL']]},bord:()=>[0,0],metZee:0});
  JT=await jaarteller({b:15});JT.position.copy(pl(32,-14,.1));WG=await weegschaal({b:36});WG.position.copy(pl(32,7,.1));W2=await jaarteller({b:13});W2.position.copy(pl(24.6,-.6,.1));
  const F2=await forten();F2.NY.parent.remove(F2.NY);WG.L.inh.add(F2.NY);F2.NY.scale.setScalar(8.8);F2.SU.parent.remove(F2.SU);WG.R.inh.add(F2.SU);F2.SU.scale.set(16,11,16);F2.maat('ny',.92);F2.maat('su',.92);
  WG.naam(WG.L,plaatje(['NEW YORK'],11.5),11.5);WG.naam(WG.R,plaatje(['SURINAME'],11.5),11.5);
  // belasting: New York valt in de linkerschaal, Suriname in de rechter; later wordt New York er weer uit getild
  const lp=WG.loop([[30,0],[41.92,.205],[44.22,0],[53.72,-.205]],{tot:40}),val=(t,a)=>{const k=cl((t-a+.55)/.55);return k<=0?null:k<1?38*(1-k*k):.35*Math.exp(-(t-a)*7)*Math.abs(Math.sin((t-a)*15))};
  // koperen plaatjes
  const bord=(R,b,[r,f],{t0,t1=1e9,hoek=-.42,draai=0,shots,plat=0})=>{const p=plaatje(R,b),N=new T.Group(),K=new T.Group();N.add(K);K.add(p);N.position.copy(pl(r,f,.05));N.rotation.y=HOEK+draai*rd;S.add(N);const h=p.userData.h;return t=>{const k=ss(t,t0,t0+.55);N.visible=t>t0&&t<t1&&shots.includes(X.shot(t).id);p.position.y=h*.5;K.rotation.x=mix(-1.56,hoek,s5(k,0,1));if(plat){K.rotation.x=-1.50;N.position.y=1.5;K.position.y=t<t0+.42?30*(1-Math.pow(cl((t-t0)/.42),2)):.4*Math.exp(-(t-t0-.42)*8)*Math.abs(Math.sin((t-t0-.42)*16))}}};
  const BD=[bord(['CORNELIS EVERTSEN','Zeeland squadron'],11,[7.5,15.0],{t0:12.55,shots:['C'],plat:1,draai:4}),bord(['JACOB BENCKES','Amsterdam squadron'],12,[37.2,18.6],{t0:13.2,shots:['D'],hoek:-.35,draai:2}),bord(['NEW YORK'],20,[3,-12.5],{t0:35.3,shots:['I'],hoek:-.95}),bord(['SURINAME'],20,[61,-12.5],{t0:35.9,shots:['I'],hoek:-.95})];
  // de jacht: twee Nederlandse oorlogsschepen achter drie Engelse koopvaarders
  const v=await vloot([{vlag:'EN',baan:[[15,33,17,4.4],[21,45,20.5,4.4]]},{vlag:'EN',baan:[[15,38,9,4.1],[21,50,12,4.1]]},{vlag:'EN',baan:[[15,42.5,22.5,3.8],[21,54,26,3.8]]},{vlag:'NL',baan:[[15,17.5,9.5,5.8],[21,33,14.4,5.8]]},{vlag:'NL',baan:[[15,20.5,1,5.6],[21,36,5.4,5.6]]}]);
  const ring=(P,u,v_,ru,rv,o)=>inkt(Array.from({length:44},(_,i)=>{const a=-2.2+i/43*6.9,q=1+.03*Math.sin(a*2.1)+i/43*.05;return [u+Math.cos(a)*ru*q,v_+Math.sin(a)*rv*q]}),{op:P,b:.13,kl:'#a01c10',...o}),R1=ring(X.PL,-.238,-.082,.082,.105),R2=ring(X.ST,-.382,.165,.075,.12,{b:.15});
  const U1=onder(X.AL,[.594,.8335,.742,.8305],{b:.16});
  X.minN=t=>Math.max(JT.rol(t,JL)>4?4:1,(t>41.3&&t<41.95)||(t>43.6&&t<44.25)||(t>53.4&&t<54.4)?4:1);
  X.per=(t,c)=>{const s=X.shot(t).id;X.st(t);const kaart=s=='I';X.F.NY.visible=X.F.SU.visible=kaart;for(const o of Object.values(X.A.lab))o.visible=false;
   JT.visible=s=='I'||s=='J';JT.zet(t,JL);W2.visible=s=='M';W2.zet(t,JL);WG.visible=['J','K','L2'].includes(s);
   if(WG.visible){lp(t);const a=val(t,41.92),b=val(t,44.22),w=t>53.5?90*Math.pow(cl((t-53.5)/1.1),2):0;F2.NY.visible=a!=null&&w<60;F2.NY.position.set(0,.15+(a||0)+w,0);F2.SU.visible=b!=null;F2.SU.position.set(0,.15+(b||0),0);F2.vlaggen(t,{ny:[[-9,'NL'],[44.75,'EN'],[46.15,'NL']],su:[[-9,'EN'],[44.75,'NL']]})}
   BD.forEach(f=>f(t));v(t,s=='E'?1:0);R1(ss(t,21.9,23.1));R2(ss(t,24.3,25.5));U1(ss(t,51.0,52.2))}}});
window.klaar=true;
