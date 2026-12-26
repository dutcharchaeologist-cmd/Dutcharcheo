// zelfde aanroep als figlaad.js, maar met echte mensen en echt vee. alleen de houten telpoppen blijven zoals ze waren
import * as O from './figlaad.js';import * as T from 'three';import {mens} from './menslaad3.js';
export const RUIS3=O.RUIS3,HOUT=O.HOUT,figmat=O.figmat,figdata=O.figdata,ECHT=[];
export const figuur=async(u,m,o={})=>{if(/\/pop/.test(u))return O.figuur(u,m);const n=u.split('/').pop().replace('.fig',''),f=await mens('mensv/'+n+'.mens',o);f.naam=n;ECHT.push(f);return f};
// ademen en knipperen voor iedereen; per persoon mag een scene iets extra's meegeven (dicht, mond, adem)
export const leven=(t,extra={})=>ECHT.forEach(f=>f.leef(t,{adem:1.1,...(extra[f.naam]||{})}));
// lopen: s = afgelegde weg in de scene. de fase volgt uit de weg, dus een voet kan nooit glijden
export const loop=(f,s,zaad=0,sta=0)=>{if(f.loop)f.loop(s/(f.pas*f.scale.x)+zaad,sta);if(f.staf)f.staf.zet()};
// wandelstok: de punt staat stil op de grond en gaat tegelijk met het linkerbeen vooruit
export const geefstaf=(f,mt,L=1.02,r=.0075)=>{const g=new T.Group(),m=new T.Mesh(new T.CylinderGeometry(r*.82,r,L,10),mt);m.castShadow=m.receiveShadow=true;g.add(m);f.add(g);f.staf=g;g.zet=()=>{const h=f.nu?f.nu.greepR:f.info.greep.R,H=new T.Vector3(h[0]-.012,h[1]-.004,h[2]-.004),S=f.pas||0,q=((((f.fase||0)+.5)%1)+1)%1,x0=.205+S*.30;let x=x0-S*q,y=0;if(!f.nu){x=H.x+.02}else if(q>.62){const u=(q-.62)/.38,e=u*u*(3-2*u);x=x0-S*.62*(1-e);y=.045*Math.sin(Math.PI*u)}const P=new T.Vector3(x,y,H.z+.018),d=H.clone().sub(P).normalize();g.position.copy(P).addScaledVector(d,L/2);g.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),d)};g.zet();return g};
