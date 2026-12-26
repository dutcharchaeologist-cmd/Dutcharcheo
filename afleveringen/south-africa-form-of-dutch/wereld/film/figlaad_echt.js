// zelfde aanroep als figlaad.js, maar met echte mensen en echt vee. alleen de houten telpoppen blijven zoals ze waren
import * as O from './figlaad.js';import * as T from 'three';import {mens} from './menslaad3.js';
export const RUIS3=O.RUIS3,HOUT=O.HOUT,figmat=O.figmat,figdata=O.figdata,ECHT=[];
export const figuur=async(u,m,o={})=>{if(/\/pop/.test(u))return O.figuur(u,m);const n=u.split('/').pop().replace('.fig',''),f=await mens('mensv/'+n+'.mens',o);f.naam=n;if(HELDER[n])f.licht(HELDER[n]);ECHT.push(f);return f};
// donkere gezichten in vlak licht een beetje helpen, zodat je hun ogen en gezicht goed ziet
const HELDER={jong25:1.32,jong25w:1.32,oud25:1.30,oud25b:1.30,kok25:1.25,kind25:1.28,Ldien1:1.30,Ldien2:1.22,Ldien3:1.18,Ldien4:1.25,leer1:1.35,leer2:1.35,leer3:1.30,kh85:1.15,herder1s:1.35,herder2:1.12,krotoa2:1.10};
// ademen en knipperen voor iedereen; per persoon mag een scene iets extra's meegeven (dicht, mond, adem)
export const leven=(t,extra={})=>ECHT.forEach(f=>f.leef(t,{adem:1.1,...(extra[f.naam]||{})}));
// lopen: s = afgelegde weg in de scene. de fase volgt uit de weg, dus een voet kan nooit glijden
export const loop=(f,s,zaad=0,sta=0)=>{if(f.loop)f.loop(s/(f.pas*f.scale.x)+zaad,sta);if(f.staf)f.staf.zet()};
// wandelstok: de punt staat stil op de grond en gaat tegelijk met het linkerbeen vooruit
export const geefstaf=(f,mt,L=1.02,r=.0075)=>{const g=new T.Group(),m=new T.Mesh(new T.CylinderGeometry(r*.82,r,L,10),mt);m.castShadow=m.receiveShadow=true;g.add(m);f.add(g);f.staf=g;g.zet=()=>{const h=f.nu?f.nu.greepR:f.info.greep.R,H=new T.Vector3(h[0]-.012,h[1]-.004,h[2]-.004),S=f.pas||0,q=((((f.fase||0)+.5)%1)+1)%1,x0=.205+S*.30;let x=x0-S*q,y=0;if(!f.nu){x=H.x+.02}else if(q>.62){const u=(q-.62)/.38,e=u*u*(3-2*u);x=x0-S*.62*(1-e);y=.045*Math.sin(Math.PI*u)}const P=new T.Vector3(x,y,H.z+.018),d=H.clone().sub(P).normalize();g.position.copy(P).addScaledVector(d,L/2);g.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),d)};g.zet();return g};
// notitieboek op de linkerhand en een veer in de rechter, loopt mee met de armen
export const geefboek=(f,kaft,papier,veer,B=.105,D=.145)=>{const g=new T.Group(),bk=new T.Group(),m=(o,q)=>{o.castShadow=o.receiveShadow=true;q.add(o);return o};m(new T.Mesh(new T.BoxGeometry(B,.004,D*2),kaft),bk).position.y=-.007;for(const s of [-1,1]){const p=m(new T.Mesh(new T.BoxGeometry(B-.008,.011,D-.006),papier),bk);p.position.set(0,0,s*D/2);p.rotation.x=s*.06}
 const v=new T.Group();m(new T.Mesh(new T.CylinderGeometry(.0012,.0018,.150,6),papier),v).position.y=.075;const b=m(new T.Mesh(new T.PlaneGeometry(.020,.105,2,8),veer),v);b.position.y=.112;g.add(bk,v);f.add(g);f.staf=g;
 g.zet=()=>{const a=f.nu?f.nu.greepL:f.info.greep.L,r=f.nu?f.nu.greepR:f.info.greep.R;bk.position.set(a[0]+.020,a[1]+.026,a[2]*.35+r[2]*.25);bk.rotation.set(0,0,.30);const t=new T.Vector3(bk.position.x+.004,bk.position.y+.010,bk.position.z+.030),d=new T.Vector3(r[0]-.006,r[1]+.055,r[2]).sub(t).normalize();v.position.copy(t);v.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),d)};g.zet();return g};
// plek van de vuist ten opzichte van het schoudergewricht: voor dingen die met de arm meedraaien
export const inhand=(f,z='R',dx=0,dy=0,dz=0)=>new T.Vector3(...f.info.greep[z]).sub(new T.Vector3(...f.info.piv['arm'+z])).add(new T.Vector3(dx,dy,dz));
