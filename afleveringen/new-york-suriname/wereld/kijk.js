// kijk.js : proefmodule om het stadje van alle kanten te bekijken
import {wereld} from './wereld.js';import {stadje} from './stadje.js';
const P=[[[-.05,1.75],1.05,18,30,34],[[.75,1.35],1.3,-10,26,34],[[1.2,1.2],7.5,-14,36,30],[[1.5,-.6],2.6,20,18,34],[[2.0,-1.0],1.7,75,13,38],[[2.4,.6],2.3,-28,25,34],[[.2,-.2],1.7,6,24,34],[[-.4,2.6],3.2,-60,26,34],[[3.4,.2],2.0,100,14,38],[[1.6,.9],13,0,56,34]];
const X=await wereld({stukken:[],sleutels:X=>P.flatMap((p,i)=>[[i*6,...p],[i*6+3,...p]]),
 extra:async X=>{const s=await stadje(X);X.lmin=()=>2.2;X.ap=(t,d)=>d<20?2.6:0;X.per=t=>s(t,{aan:[-9,-8],groei:[-7,-6]})}});window.klaar=true;
