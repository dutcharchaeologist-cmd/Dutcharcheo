// h6.js : 272,5 tot 341 s. oorlog, Cornelis Evertsen, het gat in de hoed, vijftig goudstukken, Zeeland, zeven schepen, het halve fort, Fort Zeelandia
import * as T from 'three';import {wereld,pl,plaatje} from './wereld.js';import {basis,inkt} from './basis.js';import {ss,s5,cl,mix,S,rnd,ren} from './kern.js';import {vloot,onder,munten,schoten,krt,zeeuwseVloot,bouwplaats} from './extra.js';import {HOEK} from './kaart.js';
const Z=await fetch('zinnen.json').then(r=>r.json()),z=i=>Z[i].van,e=i=>Z[i].tot,FC=await fetch('focus.json').then(r=>r.json());ren.localClippingEnabled=true;
const m=(id,n,i,dx=0,dy=0)=>{const q=FC[n][i];return [id,(q[0]+q[2])/2-.5+dx,(q[1]+q[3])/2-.5+dy]};
const X=await wereld({stukken:[
 {id:'PS',s:'schilderij',n:'waterlant',b:25,verte:3.4,helder:1.28,r:64.2,f:6.5,af:z(75)+1},
 {id:'VE',s:'papier',n:'p_vendu',b:30,krul:.4,r:52,f:82,draai:-2,af:z(69)+2.9},
 {id:'VD',s:'schilderij',n:'vierdaagse',b:36,glad:1.14,helder:1.12,r:16,f:120},
 {id:'EV',s:'schilderij',n:'evertsen',b:25,verte:1.8,golf:0,wolk:0,helder:1.12,r:58,f:121,op:z(69)+.6},
 {id:'JA',s:'papier',n:'p_james',b:15,krul:.3,r:82,f:101,draai:4,op:z(71)+.4},
 {id:'HD',s:'stuk',n:'hoed',b:13,diep:5,r:70,f:88,licht:.75,op:z(72)+.05},
 {id:'PP',s:'papier',n:'p_pepys',b:19,krul:.35,r:44,f:88,draai:-2,op:z(72)+3.6,af:z(75)+1.4},
 {id:'MB',s:'schilderij',n:'middelburg',b:38,glad:1.14,helder:1.1,r:100,f:122,op:z(73)},
 {id:'MG',s:'film',n:'mangrove',b:30,leun:.5,r:107,f:7,op:z(79)+3.6,af:z(82)+.8},
 {id:'FB',s:'film',n:'fortbaksteen',b:18,leun:.62,r:46,f:-2,op:z(81)+1.0,af:z(84)+1.5}],
 sleutels:X=>[[z(68)+1.6,m('VE','p_vendu',0,.10,.18),36,0,55],[z(68)+3.2,m('VE','p_vendu',2,.10,.02),19,1,58],[e(68)+.3,m('VE','p_vendu',3,.08,0),14.5,0,59],[z(69)+1.7,[36,96],66,0,42],[z(69)+3.3,['VD',.0,-.06],38,-3,26],[e(69)+.6,['VD',-.03,-.10],29,1,27],
  [z(70)+2.1,['EV',0,.02],46,3,26],[e(70)-.1,['EV',0,.08],33,-3,27],[e(71)+.1,['EV',.0,.13],22,0,28],
  [z(72)+1.3,['JA',0,-.05],32,2,50],[z(72)+2.2,['JA',0,-.08],28,0,51],[z(72)+3.4,['HD',.52,.5],28,-8,20],[z(72)+4.65,['HD',.88,.61],12,9,22],[e(72)+.4,['HD',.90,.62],10.4,12,22],
  [z(73)+1.6,m('PP','p_pepys',0,.0,.03),21,0,56],[z(73)+3.1,m('PP','p_pepys',1,0,.02),12.5,1,58],[e(73)+.4,m('PP','p_pepys',3,0,0),11,0,59],
  [z(74)+1.5,[20.3,87],45,2,52],[e(74)+.2,[20.0,86.5],36,-2,51],
  [z(75)+1.8,['MB',0,-.04],38,4,25],[e(75)+.0,['MB',.06,-.08],25,-3,26],[z(76)+1.75,[34.6,98.2],39,0,46],[z(76)+2.7,[31.5,92],44,1,45],[z(76)+4.7,[41,64],76,4,43],[z(76)+6.6,[57,27],70,0,43],
  [z(77)+1.0,[65.2,2],33,-9,38],[e(77)+.1,[66.2,1.1],23,-4,34],[z(78)+1.0,[67.4,.4],16.5,8,30],[e(78)+.1,[67.8,.2],14,14,28],[z(79)+1.6,[63.5,10.5],43,4,34],[e(79)-.6,[63.6,11],37,-4,31],
  [z(80)+1.3,['MG',0,-.02],34,4,27],[e(80)+.1,['MG',.03,-.06],25,0,28],[e(81)+.3,['MG',.05,-.10],17.5,-3,28],
  [z(82)+1.2,[60,3.5],50,0,39],[z(83)+.2,[57.5,2.5],45,-3,38],[z(84)+.2,[52,2],62,0,43],[z(85)+.0,[5,2],56,-4,41],[z(85)+1.0,[7,2],54,-3,41]],
 extra:async X=>{X.st=await basis(X,{vlaggen:{ny:[[-9,'EN']],su:[[-9,'EN'],[e(79)-1.4,null],[z(82)+.4,'NL']]},bord:t=>[ss(t,z(83)-1,z(83)),(1-ss(t,z(81)+.2,z(81)+1.2))+ss(t,z(84)-.9,z(84)-.1)]});
  // naamplaatje onder het portret
  {const p=plaatje(['CORNELIS EVERTSEN'],11);p.position.set(0,.9,.55);X.EV.children[0].add(p)}
  const mt=await munten(50,10,[19.3,87],{grond:X.A.hg,dx:2.78,d:2.3});const VU=[onder(X.VE,FC.p_vendu[0],{b:.12})];const P=[0,1,3].map(i=>onder(X.PP,FC.p_pepys[i],{b:.085}));
  X.zeeaan=t=>t<z(75)+1.8?1:0; // straks telt de kijker precies zeven schepen
  // zeven schepen uit Zeeland
  const v=await vloot(zeeuwseVloot(z));
  // het fort is pas half gebouwd: de rechterhelft ontbreekt, en komt er later bij
  const vl=new T.Plane(pl(-1,0).normalize(),0),FS=X.F.SU,c0=FS.position.clone();const H3=[];FS.traverse(o=>{if(!o.isMesh)return;if(o.userData.huis!=null){if(o.userData.huis==2)H3.push(o);return}let q=o.parent,pg=false;while(q&&q!==FS){if(q===FS.children.find(k=>k.type=='Group'))pg=true;q=q.parent}if(pg)return;for(const mm of [].concat(o.material)){mm.clippingPlanes=[vl];mm.clipShadows=true;mm.needsUpdate=true}});
  // beschieting: schepen en fort om en om
  const BP=await bouwplaats();const F0=pl(63.6,1.2,1.6),sp=[[56.5,12.6],[70.5,14.6],[51.8,15.4],[75.6,19.6]],L=[];for(let i=0;i<15;i++){const t=z(79)+.35+i*.27+rnd(i*3.1)*.12,s=sp[i%4],p=pl(s[0]+(rnd(i)-.5)*1.6,s[1]-1.0,1.0),d=F0.clone().sub(p).normalize();L.push({t,p,d,s:1.05})}for(let i=0;i<9;i++){const s=sp[i%2],p=pl(61+rnd(i*7)*4,3.6,1.7),d=pl(s[0],s[1],1.2).sub(p).normalize();L.push({t:z(79)+.7+i*.42,p,d,s:1.25})}const sc=schoten(L,{wind:[-1.5,.5]}),IN=[];for(let i=0;i<11;i++)IN.push({t:z(79)+.75+i*.36+rnd(i*4.1)*.1,p:pl(58.6+rnd(i*3.3)*7.5,1.2+rnd(i*5.7)*3.4,1.05),d:new T.Vector3((rnd(i)-.5)*.5,1,(rnd(i*2)-.5)*.5).normalize(),s:.62});const si=schoten(IN,{wind:[-.5,.2],kl:[.40,.31,.21]});
  const zb=plaatje(['FORT ZEELANDIA'],14),ZB=new T.Group();ZB.add(zb);zb.position.y=zb.userData.h*.55;ZB.rotation.y=HOEK;ZB.position.copy(pl(64.5,-7.4,.1));S.add(ZB);
  X.per=(t,c)=>{X.st(t);for(const o of H3)o.visible=t>z(81)-.6;VU[0](ss(t,z(68)+1.3,z(68)+2.2));mt(t,z(74)+.9,.030,z(75)+.9);P.forEach((f,i)=>f(ss(t,z(73)+[1.45,2.4,3.4][i],z(73)+[2.35,3.35,4.6][i])));v(t);const h=mix(1.2,30,s5(t,z(82)-1.2,z(82)+1.0));vl.setFromNormalAndCoplanarPoint(pl(-1,.25).normalize(),pl(64,0).add(pl(h-0,0)));sc(t);si(t);X.F.maat('su',mix(1,.70,ss(t,z(78)-.6,z(78)+.6))*mix(1,1/.70,ss(t,e(83)+.05,z(84)-.2)));BP.visible=t>z(74)&&t<z(81)+1;const k=s5(t,z(83)-.7,z(83)+.4);{const k2=k*(1-s5(t,z(84)-1.1,z(84)-.1));ZB.visible=k2>.01;zb.rotation.x=mix(-1.6,-.35,k2)}}}});
window.klaar=true;
