// h10.js : 517 tot 570 s. de hele kaart met twee Nederlandse vlaggen, en waarom je zoiets teruggeeft: geld, oorlog thuis, de brief aan koning Karel
import * as T from 'three';import {wereld,pl,plaatje} from './wereld.js';import {basis,inkt} from './basis.js';import {ss,s5,cl,mix,S,rnd} from './kern.js';import {vloot,onder,munten,woord} from './extra.js';import {HOEK} from './kaart.js';import {scheurbrief} from './brief.js';
const Z=await fetch('zinnen.json').then(r=>r.json()),z=i=>Z[i].van,e=i=>Z[i].tot,FC=await fetch('focus.json').then(r=>r.json());
const m=(id,n,i,dx=0,dy=0)=>{const q=FC[n][i];return [id,(q[0]+q[2])/2-.5+dx,(q[1]+q[3])/2-.5+dy]};
const X=await wereld({stukken:[
 {id:'F7',s:'papier',n:'p_foto1667',b:40,krul:.14,ruw:.42,r:86,f:61.5,draai:3},
 {id:'F2',s:'papier',n:'p_foto1672',b:40,krul:.14,ruw:.42,r:41,f:63,draai:-3},
 {id:'RC',s:'schilderij',n:'royalcharles',b:42,glad:1.14,helder:1.18,r:24,f:123,op:z(141)+1.2,af:z(145)+1},
 {id:'MK',s:'stuk',n:'musket',b:27,diep:.5,licht:.4,leun:1.52,y:.12,slag:[.007,.009,.55,.006],r:17,f:-7,op:z(144)-.1,af:z(146)+1},
 {id:'KH',s:'stuk',n:'kruithoorn',b:11,diep:.9,licht:.45,leun:1.5,y:.12,slag:[.04,.035,.55,.022],r:41,f:-8,op:z(144)+1.7,af:z(146)+1},
 {id:'NA',s:'schilderij',n:'naarden',b:42,glad:1.14,helder:1.14,r:80,f:123,op:z(143)},
 {id:'RZ',s:'schilderij',n:'raadzaal',b:38,glad:1.14,helder:1.12,r:24,f:124,op:z(146)+.8},
 {id:'BF',s:'papier',n:'p_brief74',b:46,krul:.4,r:82,f:99,draai:-2,op:z(147)+.6},
 {id:'KB',s:'papier',n:'p_k_brief74',b:28,krul:.12,ruw:.4,r:91,f:90.5,y:1.25,draai:3,op:z(149)+2.2}],
 sleutels:X=>[[z(138)-1.0,[12,2],48,0,42,34],[z(139)+.2,[40,20],172,0,57,33],[z(140)+.5,[38,15],158,0,53,33],[e(140)+.7,[35,8],124,0,48,33],[z(141)+2.4,[32,4],97,0,45,33],
  [z(142)+.7,['RC',.0,-.04],44,-4,26,31],[z(142)+1.7,['RC',-.02,-.02],36,-1,27,31],[e(142)+.2,[25,108.5],34,2,38,32],
  [z(143)+1.2,[9,3.5],47,-3,42,33],[e(143)+.4,[10,3],40,0,41,33],[z(144)+1.0,[17,-6],33,-3,45,32],[z(144)+2.2,[28.5,-2.4],32,0,43,32],[z(144)+3.2,['KH',.5,.5],25,3,40,32],[e(144)-.1,['KH',.46,.55],22,0,42,32],
  [z(145)+1.3,[10,14],42,-3,42,33],[z(145)+2.6,[20,29],38,0,41,33],[e(145)+.2,[25,37],32,2,41,33],
  [z(146)+1.1,['NA',-.05,.0],43,2,26,31],[e(146)+.0,['NA',.03,-.03],33,-3,27,31],
  [z(147)+.9,[37.6,106],34,-2,49,32],[e(147)+.1,[37.8,106.4],29,1,50,32],
  [z(148)+1.0,['RZ',0,-.10],40,-3,26,31],[z(148)+2.7,['RZ',.0,-.24],25,1,27,31],[e(148)+.1,m('BF','p_brief74',1,-.12,.20),44,0,54,31],
  [z(149)+1.4,m('BF','p_brief74',1,-.03,.04),21,1,57,31],[z(149)+2.9,m('BF','p_brief74',0,.0,.012),12.5,0,59,31],[z(149)+4.6,['KB',0,-.02],30,1,54,31],[e(149)+.2,['KB',0,0],26,0,55,31],
  [z(150)+1.5,[31,93],40,-3,45,32],[e(150)-.2,[31.5,94],32,0,44,32],[z(151)+1.5,[62,9],56,-2,42,33],[z(152)+.4,[63.3,9.5],43,2,37,33],[e(152)+.4,[63.5,10.5],38,0,35,33],[z(153)+1.4,[22,92],46,-2,49,32],[z(154)-.2,[21.5,88],27,1,53,32]],
 extra:async X=>{X.st=await basis(X,{vlaggen:{ny:[[-9,'NL']],su:[[-9,'NL']]},bord:t=>[1,1]});
  const J=X.A.jaar('1673');J.visible=true;
  // geld: veertig munten bij het buitgemaakte schip; bij de stad verdwijnen ze weer
  const M1=await munten(40,10,[26,106.5]),M2=await munten(40,8,[20,6]),M3=await munten(40,8,[31.5,94]);
  // vaten met eten (nagebouwd)
  const VT=new T.Group();S.add(VT);{const h=new T.MeshStandardMaterial({color:0x7a5230,roughness:.75}),ij=new T.MeshStandardMaterial({color:0x4a4a4c,roughness:.5,metalness:.6}),P=[[0,0],[1.75,0],[2.05,1.2],[2.2,2.6],[2.05,4.0],[1.75,5.2],[1.6,5.2],[1.6,5.0],[0,5.0]].map(q=>new T.Vector2(...q)),g=new T.LatheGeometry(P,28);h.onBeforeCompile=q=>{q.vertexShader='varying vec3 vK;\n'+q.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvK=position;');q.fragmentShader='varying vec3 vK;float h_(float x){return fract(sin(x*127.1)*43758.5);}\n'+q.fragmentShader.replace('#include <map_fragment>','#include <map_fragment>\n{float a=atan(vK.x,vK.z)*3.5,d=fract(a);diffuseColor.rgb*=.72+.42*h_(floor(a)+3.);diffuseColor.rgb*=1.-.55*smoothstep(.06,.0,min(d,1.-d));}')};for(const [i,[x,y,l]] of [[0,0,0],[4.7,.4,0],[2.3,3.9,0],[-3.4,3.3,0],[2.2,1.6,1]].entries()){const G=new T.Group(),o=new T.Mesh(g,h);o.castShadow=o.receiveShadow=true;G.add(o);for(const yy of [.55,1.5,3.7,4.65]){const r=yy<1||yy>4?1.93:2.13,b=new T.Mesh(new T.CylinderGeometry(r,r,.30,28,1,true),ij);b.position.y=yy;b.castShadow=true;G.add(b)}G.userData={x,y,l,i};G.rotation.y=rnd(i)*3;VT.add(G)}VT.position.copy(pl(28.6,.6,.05));VT.rotation.y=HOEK}
  // de brief om hulp: verzegeld papier dat met het schip meevaart en onderweg wordt afgepakt
  const BR=new T.Group();S.add(BR);{const b=scheurbrief({b:38,h:27});b.zet(0,0);b.scale.setScalar(.155);BR.add(b)}
  const v=await vloot([{vlag:'NL',ease:0,voor:.2,weg:z(146)+2,baan:[[z(145)-.9,5,6,4.2],[z(145)+.6,10,14,5],[z(145)+2.2,19,26,5.2],[z(145)+3.4,23.6,31.5,5.2],[z(146)+2,24.6,33.4,5.2]]},{vlag:'EN',ease:0,voor:.2,weg:z(146)+2,baan:[[z(145)-.4,46,48,5],[z(145)+1.4,37,42,5.4],[z(145)+2.7,29.4,35.2,5.6],[z(145)+3.6,26.8,31.4,5.6],[z(146)+2.2,25.4,28.6,5.6]]}]);
  // twee pijlen naar Nederland; bij vrede valt de Engelse weg
  const p1=inkt([[33.2,103.6],[34.4,106.6],[36.2,109.2]],{b:.55,kl:'#8a1c10'}),k1=inkt([[34.5,108.9],[36.5,109.6],[36.3,107.5]],{b:.55,glad:0,kl:'#8a1c10'}),p2=inkt([[43.4,103.6],[41.8,107.2],[39.4,109.7]],{b:.55,kl:'#8a1c10'}),k2=inkt([[39.7,107.9],[39.1,109.9],[41.2,109.7]],{b:.55,glad:0,kl:'#8a1c10'});
  const LB=(s,r,f,b)=>{const p=plaatje([s],b),G=new T.Group();G.add(p);p.position.y=p.userData.h*.56;G.rotation.y=HOEK;G.position.copy(pl(r,f,.1));S.add(G);return k=>{G.visible=k>.01;p.rotation.x=mix(-1.6,-.62,k)}},we=LB('ENGLAND',31.2,99.6,8.4),wf=LB('FRANCE',46.4,100.2,7.6),wn=LB('THE NETHERLANDS',39.6,112.8,11.5);
  X.KB.position.y=X.BF.position.y+X.BF.hoogte((91-82)/X.BF.b,(99-90.5)/X.BF.h)+.30;
  const U=[onder(X.BF,FC.p_brief74[1],{b:.10}),onder(X.BF,FC.p_brief74[0],{b:.12})];
  X.zeeaan=t=>t>z(145)-.6&&t<z(146)+1.4?0:1;
  X.per=(t,c)=>{X.st(t);X.F.NY.visible=true;X.F.NY.scale.setScalar(9.5);J.material.opacity=1-ss(t,z(144)-1,z(144));
   X.A.vraag.visible=t>z(141)&&t<z(142)+1.6;X.A.vraagV.value=t<z(141)+1.9?ss(t,z(141)+.1,z(141)+1.6):1+ss(t,z(142)+.2,z(142)+1.2);
   M1(t,z(142)+.7,.022,z(145));M2(t,z(142)+.6,.018,1e9,z(143)+1.3);M3(t,z(150)+1.5,.028,z(151)+1.3);for(const g of VT.children){const u=g.userData,t0=z(144)+.75+u.i*.10,k=(t-t0)/.5;g.visible=k>0;const y=k<1?26*(1-Math.pow(Math.max(0,k),2.1)):.35*Math.exp(-(k-1)*5)*Math.abs(Math.sin((k-1)*9));g.position.set(u.x*1.05,y+(u.l?5.1:0),-u.y*1.05)}VT.visible=t<z(147);
   v(t);const k=s5(t,z(145)+2.75,z(145)+3.45);BR.visible=t>z(145)-.6&&t<z(146)+2;if(BR.visible){const a=v.plek(0,t),b=v.plek(1,t),p=a.lerp(b,k);BR.position.copy(p);BR.position.add(pl(-2.2*k,1.6*k));BR.position.y=5.2+1.6*k+1.8*Math.sin(k*3.14)+.12*Math.sin(t*1.9);BR.scale.setScalar(ss(t,z(145)-.6,z(145)+.1)*mix(1,.68,k));BR.rotation.set(.55,HOEK+.12*Math.sin(t*1.3),.05*Math.sin(t*1.7))}
   {const w=s5(t,z(147)-.2,z(147)+.5)*(1-ss(t,z(149),z(149)+.8));we(w*(1-s5(t,z(147)+1.2,z(147)+1.9)));wf(w);wn(w)}p1(ss(t,z(147)-.1,z(147)+.5),ss(t,z(147)+1.25,z(147)+1.9));k1(ss(t,z(147)+.4,z(147)+.65),ss(t,z(147)+1.25,z(147)+1.9));p2(ss(t,z(147)+.0,z(147)+.6),ss(t,z(149),z(149)+1));k2(ss(t,z(147)+.5,z(147)+.75),ss(t,z(149),z(149)+1));
   U[0](ss(t,z(149)+.4,z(149)+1.7));U[1](ss(t,z(149)+2.0,z(149)+3.0))}}});
window.klaar=true;
