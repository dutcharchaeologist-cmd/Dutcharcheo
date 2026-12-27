// stadje.js : Nieuw-Amsterdam dat uit de echte kaart van 1660 omhoogkomt, voor gebruik in elk hoofdstuk op de tafel
import * as T from 'three';import {S,cl,ss,s5,mix} from './kern.js';import {RING} from './stadnu.js';import {stad1660,ZONE,MAQ} from './stad64.js';import {leven} from './leven64.js';
const ex=(a,b,k)=>Math.exp(mix(Math.log(a+.02),Math.log(b+.02),k))-.02;
export async function stadje(X,{schepen}={}){const mist=S.fog;MAQ.value=1;const W=await stad1660();S.remove(W.zon,W.zon.target,W.lucht);S.fog=mist;const L=await leven(W);
 // vlag wisselt: soort null = geen, k = hoogte in de mast
 const hijs=(V,k)=>{V.visible=k>.001;const e=s5(k,0,1);V.position.y=mix(.05,.267,e);V.scale.set(Math.max(.02,ss(k,0,.45)),1,1)};
 // aan: [begin, eind] van het vel ; groei: wanneer de huizen omhoogkomen ; vlaggen: [[t,'WIC'|'NL'|'EN']] ; uit: vanaf wanneer het vel weer plat wordt en verdwijnt
 return Object.assign((t,{aan,groei,uit=1e9,vlaggen=[[-9,'WIC']]})=>{const k=ss(t,aan[0],aan[1])*(1-ss(t,uit+.6,uit+1.9)),r=t<groei[0]?-1:t>=groei[1]?1e5:.4*(Math.exp(3.7*(t-groei[0])/(groei[1]-groei[0]))-1),plat=ss(t,uit,uit+1.0);
  const zicht=k>.002;W.G.visible=W.FG.visible=zicht;if(!zicht){ZONE[0].uK.value=0;return}
  ZONE[0].uK.value=k>=1?1e5:ex(0,17,k);ZONE[0].uKb.value=cl(ZONE[0].uK.value*.45,.4,14);RING.M.value.set(-.15,0);RING.R.value=r;RING.P.value=t<groei[0]+.35?-1:t>=groei[1]?1e5:.4*(Math.exp(3.7*(t-groei[0]-.35)/(groei[1]-groei[0]))-1);
  L.zet(t);const op=Math.max(.02,ss(t,groei[0]+.1,groei[0]+1.3)*(1-plat));W.FG.scale.set(1,op,1);W.G.scale.y=Math.max(.02,1-plat);L.PG.scale.setScalar(1);
  for(const s of ['WIC','NL','EN']){let i=-1;vlaggen.forEach((q,j)=>{if(t>=q[0]-1.1)i=j});const nu=vlaggen[Math.max(0,i)],vo=vlaggen[Math.max(0,i-1)],x=t-nu[0];let h=0;if(nu[1]==s)h=i<=0?1:ss(x,-.1,1.0);else if(i>0&&vo[1]==s)h=1-ss(x,-1.1,-.15);hijs(L.vl[s],h*ss(t,groei[0]+.9,groei[0]+1.6)*(1-plat))}
 },{W,L})}
