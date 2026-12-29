// foto.js : de kaart van bovenaf, als 'momentopname' van mei 1667 (en begin 1672): Manhattan Engels, Suriname Nederlands
import {wereld} from './wereld.js';import {basis} from './basis.js';
const X=await wereld({stukken:[],sleutels:X=>[[0,[32.5,3.5],112,0,50,32],[9,[32.5,3.5],112,0,50,32]],extra:async X=>{X.st=await basis(X,{vlaggen:{ny:[[-9,'EN']],su:[[-9,'NL']]},bord:t=>[1,1]});X.per=t=>X.st(t+30)}});window.klaar=true;
