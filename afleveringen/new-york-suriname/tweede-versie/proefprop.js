import * as T from 'three';import {wereld,pl,plaatje} from './wereld.js';import {ss,S,cl} from './kern.js';import {jaarteller} from './jaarteller.js';import {weegschaal} from './weegschaal.js';import {HOEK} from './kaart.js';import {forten} from './forten.js';
let JT,WG;const X=await wereld({stukken:[],sleutels:X=>[
 {van:0,id:'a',K:[[0,JT.punt(0,0),17,8,22,30],[4,JT.punt(0,0),14,3,20,30]],ap:3},
 {van:4,id:'b',K:[[4,WG.punt(0,.46),64,-10,20,30],[9,WG.punt(0,.46),56,4,17,30]]},
 {van:9,id:'c',K:[[9,WG.punt(-.42,.33),24,-14,24,30],[12,WG.punt(-.42,.33),20,-8,24,30]]}],
 extra:async X=>{JT=await jaarteller({b:13});JT.position.copy(pl(30,-6,.1));WG=await weegschaal({b:40});WG.position.copy(pl(32,6,.1));X.A.vraag.visible=false;X.A.route(0);X.A.lab.ny.klap(0);X.A.lab.su.klap(0);
  const F=await forten();F.NY.parent.remove(F.NY);WG.L.inh.add(F.NY);F.NY.position.set(0,.2,0);F.NY.scale.setScalar(8.2);F.SU.parent.remove(F.SU);WG.R.inh.add(F.SU);F.SU.position.set(0,.2,0);F.SU.scale.set(15,10,15);
  for(const [P,s] of [[WG.L,'NEW YORK'],[WG.R,'SURINAME']]){const p=plaatje([s],8.6);p.position.set(0,-1.05,7.35);p.rotation.x=-.10;P.inh.add(p)}
  const lp=WG.loop([[0,.20],[5,0]],{van:.20});X.per=t=>{JT.zet(t,[[1,2.2,1673,1664]]);lp(t);F.vlaggen(t,{ny:[[-9,'NL'],[7,'EN']],su:[[-9,'EN'],[7,'NL']]})};X.minN=t=>t>1&&t<2.2?4:1}});
window.klaar=true;
