// h6.js : 272,5 tot 341 s. oorlog, Cornelis Evertsen, het gat in de hoed, vijftig goudstukken, Zeeland, zeven schepen, het halve fort, Fort Zeelandia
import * as T from 'three';import {wereld,pl,plaatje} from './wereld.js';import {basis,inkt} from './basis.js';import {ss,s5,cl,mix,S,rnd,ren} from './kern.js';import {vloot,onder,munten,schoten,krt} from './extra.js';import {HOEK} from './kaart.js';
const Z=await fetch('zinnen.json').then(r=>r.json()),z=i=>Z[i].van,e=i=>Z[i].tot,FC=await fetch('focus.json').then(r=>r.json());ren.localClippingEnabled=true;
const m=(id,n,i,dx=0,dy=0)=>{const q=FC[n][i];return [id,(q[0]+q[2])/2-.5+dx,(q[1]+q[3])/2-.5+dy]};
const X=await wereld({stukken:[
 {id:'PS',s:'schilderij',n:'waterlant',b:25,verte:3.4,helder:1.28,r:64.2,f:6.5,af:z(75)+1},
 {id:'VE',s:'papier',n:'p_vendu',b:30,krul:.4,r:52,f:82,draai:-2,af:z(69)+1.9},
 {id:'VD',s:'schilderij',n:'vierdaagse',b:36,verte:2.3,golf:1,helder:1.12,r:16,f:120},
 {id:'EV',s:'schilderij',n:'evertsen',b:25,verte:1.8,golf:0,wolk:0,helder:1.12,r:58,f:121,op:z(69)+.6},
 {id:'JA',s:'papier',n:'p_james',b:15,krul:.3,r:82,f:101,draai:4,op:z(71)+.4},
 {id:'HD',s:'stuk',n:'hoed',b:13,diep:5,r:70,f:88,licht:.75,op:z(72)+.5},
 {id:'PP',s:'papier',n:'p_pepys',b:19,krul:.35,r:44,f:88,draai:-2,op:z(72)+3.6,af:z(75)+.6},
 {id:'MB',s:'schilderij',n:'middelburg',b:38,verte:2.0,helder:1.1,r:100,f:122,op:z(73)},
 {id:'MG',s:'film',n:'mangrove',b:30,leun:.5,r:100,f:7,op:z(79)+3.6,af:z(82)+.8},
 {id:'FB',s:'film',n:'fortbaksteen',b:18,leun:.62,r:41,f:-3,op:z(81)+1.0,af:z(84)-.6}],
 sleutels:X=>[[z(68)+1.6,m('VE','p_vendu',0,.10,.18),36,0,55],[z(68)+3.2,m('VE','p_vendu',2,.10,.02),19,1,58],[e(68)+.3,m('VE','p_vendu',3,.08,0),14.5,0,59],[z(69)+1.7,[36,96],66,0,42],[z(69)+3.3,['VD',.0,-.06],38,-3,26],[e(69)+.6,['VD',-.03,-.10],29,1,27],
  [z(70)+2.1,['EV',0,.02],46,3,26],[e(70)-.1,['EV',0,.08],33,-3,27],[e(71)+.1,['EV',.0,.13],22,0,28],
  [z(72)+1.5,['JA',0,-.05],32,3,50],[z(72)+3.2,['HD',.52,.5],28,-8,20],[e(72)+.1,['HD',.90,.62],10.5,12,22],
  [z(73)+1.4,m('PP','p_pepys',0,.0,.03),21,0,56],[z(73)+3.0,m('PP','p_pepys',1,0,.02),12.5,1,58],[e(73)+.4,m('PP','p_pepys',3,0,0),11,0,59],
  [z(74)+1.5,[25,87],44,2,52],[e(74)+.2,[25,86.5],34,-2,51],
  [z(75)+1.8,['MB',0,-.04],38,4,25],[e(75)+.0,['MB',.06,-.08],25,-3,26],[z(76)+1.9,[52,94],62,0,42],[z(76)+4.4,[52,62],78,4,43],[z(76)+6.6,[60,24],70,0,43],
  [z(77)+1.0,[64.6,1.5],31,-8,38],[e(77)+.0,[64.4,1],23,-3,35],[e(78)+.0,[64.8,1.3],18.5,9,30],[z(79)+1.6,[63.5,8.5],40,4,34],[e(79)-.6,[63.5,6.5],31,-4,31],
  [z(80)+1.3,['MG',0,-.02],34,4,27],[e(80)+.1,['MG',.03,-.06],25,0,28],[e(81)+.3,['MG',.05,-.10],17.5,-3,28],
  [z(82)+1.2,[60,1],46,0,40],[z(83)+.2,[57,-2.2],39,-3,39],[z(84)+.2,[52,2],62,0,43],[z(85)+.0,[5,2],56,-4,41],[z(85)+1.0,[7,2],54,-3,41]],
 extra:async X=>{X.st=await basis(X,{vlaggen:{ny:[[-9,'EN']],su:[[-9,'EN'],[e(79)-1.4,null],[z(82)+.4,'NL']]},bord:t=>[ss(t,z(83)-1,z(83)),(1-ss(t,z(81)+.2,z(81)+1.2))+ss(t,z(84)-.9,z(84)-.1)]});
  // naamplaatje onder het portret
  {const p=plaatje(['CORNELIS EVERTSEN'],11);p.position.set(0,.9,.55);X.EV.children[0].add(p)}
  const mt=await munten(50,10,[25,87]);const VU=[0,2,3].map((k,i)=>onder(X.VE,FC.p_vendu[k],{b:i?.09:.12}));const P=[0,1,3].map(i=>onder(X.PP,FC.p_pepys[i],{b:.085}));
  // zeven schepen uit Zeeland
  const ze=[47,101];const v=await vloot([0,1,2,3,4,5,6].map(i=>{const dx=[0,-4.2,4.0,-7.6,7.4,-1.8,2.6][i],df=[0,3.6,4.2,8.4,8.8,9.8,13.2][i];return {vlag:'NL',ease:1,voor:.0,weg:z(85)+1.6,baan:[[z(76)-.4+i*.12,ze[0]+dx*.55,ze[1]+df*.4,3.2],[z(76)+2.4,50+dx,80+df,4.6],[z(76)+4.6,54+dx,54+df,4.8],[z(76)+6.8,60+dx*.9,30+df*.8,4.4],[z(77)+2.8,[56.5,51.8,70.5,48.8,75.6,62.6,66.6][i],[12.6,15.4,14.6,20.4,19.6,22.6,26.4][i],3.8]]}}));
  // het fort is pas half gebouwd: de rechterhelft ontbreekt, en komt er later bij
  const vl=new T.Plane(pl(-1,0).normalize(),0),FS=X.F.SU,c0=FS.position.clone();FS.traverse(o=>{if(!o.isMesh)return;let q=o.parent,pg=false;while(q&&q!==FS){if(q===FS.children.find(k=>k.type=='Group'))pg=true;q=q.parent}if(pg)return;for(const mm of [].concat(o.material)){mm.clippingPlanes=[vl];mm.clipShadows=true;mm.needsUpdate=true}});
  // beschieting: schepen en fort om en om
  const F0=pl(63.6,1.2,1.6),sp=[[56.5,12.6],[70.5,14.6],[51.8,15.4],[75.6,19.6]],L=[];for(let i=0;i<15;i++){const t=z(79)+.35+i*.27+rnd(i*3.1)*.12,s=sp[i%4],p=pl(s[0]+(rnd(i)-.5)*1.6,s[1]-1.0,1.0),d=F0.clone().sub(p).normalize();L.push({t,p,d,s:1.5})}for(let i=0;i<7;i++){const s=sp[i%2],p=pl(61+rnd(i*7)*4,3.6,1.7),d=pl(s[0],s[1],1.2).sub(p).normalize();L.push({t:z(79)+.7+i*.52,p,d,s:1.35})}const sc=schoten(L,{wind:[.3,-.5]});
  const zb=plaatje(['FORT ZEELANDIA'],14),ZB=new T.Group();ZB.add(zb);zb.position.y=zb.userData.h*.55;ZB.rotation.y=HOEK;ZB.position.copy(pl(64.5,-7.4,.1));S.add(ZB);
  X.per=(t,c)=>{X.st(t);VU[0](ss(t,z(68)+1.3,z(68)+2.2));VU[1](ss(t,z(68)+2.6,z(68)+3.3));VU[2](ss(t,z(68)+3.4,z(68)+4.1));mt(t,z(74)+.9,.030,z(77));P.forEach((f,i)=>f(ss(t,z(73)+[1.2,2.3,3.4][i],z(73)+[2.2,3.3,4.6][i])));v(t);const h=mix(1.2,30,s5(t,z(82)-1.2,z(82)+1.0));vl.setFromNormalAndCoplanarPoint(pl(-1,.25).normalize(),pl(64,0).add(pl(h-0,0)));sc(t);const k=s5(t,z(83)-.7,z(83)+.4);{const k2=k*(1-s5(t,z(84)-1.1,z(84)-.1));ZB.visible=k2>.01;zb.rotation.x=mix(-1.6,-.35,k2)}}}});
window.klaar=true;
