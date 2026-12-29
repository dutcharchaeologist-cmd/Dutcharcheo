// p9.js : 8:46 tot 9:54. twee Nederlandse forten, Colve, wat het kost, de brief zonder ruil, en de vrede met Engeland
import * as T from 'three';import {wereld,pl,plaatje} from './wereld.js';import {ss,s5,S,cl,mix,rnd} from './kern.js';import {basis,inkt} from './basis.js';import {onder,munten} from './extra.js';import {forten} from './forten.js';import {jaarteller} from './jaarteller.js';import {weegschaal} from './weegschaal.js';import {bord,ring,z,e,FC,regel} from './hulp.js';import {HOEK} from './kaart.js';
let JT,WG;const JL=[[-9,-8,1673,1674]];
const X=await wereld({stukken:[
 {id:'PL',s:'papier',n:'lc1',b:60,krul:.2,r:33,f:4,in:['B']},
 {id:'CO',s:'papier',n:'lc11',b:58,krul:.22,r:33,f:4,draai:-1,in:['C']},
 {id:'WM',s:'schilderij',n:'le10',b:46,glad:1.13,leef:.5,rand:1.9,r:33,f:16,in:['D','L']},
 {id:'VG',s:'schilderij',n:'le4',b:44,glad:1.13,helder:1.06,rand:1.9,r:33,f:16,in:['D0']},
 {id:'AM',s:'schilderij',n:'la7',b:44,glad:1.15,leef:.8,helder:1.1,rand:1.9,r:33,f:16,in:['E']},
 {id:'AL',s:'papier',n:'lc3',b:62,krul:.12,r:33,f:6,in:['F']},
 {id:'MK',s:'stuk',n:'musket',b:19,diep:.5,licht:.4,leun:1.52,y:.95,slag:[.007,.009,.55,.006],r:25.5,f:3,op:556.35,in:['F']},
 {id:'KH',s:'stuk',n:'kruithoorn',b:8.4,diep:.9,licht:.45,leun:1.5,y:.95,slag:[.04,.035,.55,.022],r:45.8,f:-4.2,op:558.35,in:['F']},
 {id:'WO',s:'stuk',n:'prinswillem2',b:15,diep:3,licht:.5,r:50.8,f:9.8,y:.9,op:559.2,in:['F']},
 {id:'TX',s:'schilderij',n:'la11',b:44,glad:1.15,leef:.9,helder:1.12,rand:1.9,r:33,f:16,in:['G']},
 {id:'SG',s:'schilderij',n:'le11',b:44,glad:1.14,helder:1.15,rand:1.9,r:33,f:16,in:['H']},
 {id:'DA',s:'schilderij',n:'le12',b:42,glad:1.14,helder:1.08,rand:1.9,r:33,f:16,in:['I']},
 {id:'BF',s:'papier',n:'p_brief74',b:46,krul:.4,r:33,f:6,draai:-2,in:['J','J1']},
 {id:'KB',s:'papier',n:'p_k_brief74',b:27,krul:.12,ruw:.4,r:41,f:-3.6,y:1.6,draai:2.5,op:575.82,in:['J1']}],
 sleutels:X=>[
 {van:0,id:'A',K:[[525.6,[32.6,2.4],98,-3,41,30],[530.3,[32.8,1.8],106,1,43,30]]},
 {van:529.98,id:'B',K:[[529.9,['PL',.27,-.15],33,-5,58],[532.6,['PL',.295,-.05],28,-1,57],[536.0,['PL',.29,.10],25.5,3,57]]},
 {van:535.90,id:'C',K:[[535.8,['CO',-.17,-.05],31,-4,59],[539.0,['CO',-.175,-.085],16.5,1,58],[541.8,['CO',-.02,-.02],36,1,58],[546.4,['CO',.06,-.01],43,3,58]]},
 {van:546.18,id:'D0',K:[[546.1,['VG',-.02,.0],41,4,28,30],[548.4,['VG',.02,.05],32,0,28,30]]},
 {van:548.10,id:'D',K:[[548.0,['WM',.05,-.02],33,3,28,30],[550.7,['WM',-.02,-.03],24,-2,28,30]]},
 {van:550.35,id:'E',K:[[550.3,['AM',.10,-.04],30,4,28,30],[552.9,['AM',.06,-.05],23,0,28,30]]},
 {van:552.60,id:'E2',K:[[552.5,WG.punt(.0,.47),58,-12,19,30],[555.2,WG.punt(.02,.47),52,-3,17,30]],lmin:15},
 {van:555.10,id:'F',K:[[555.0,['AL',.03,-.04],52,-6,48,30],[558.0,['AL',.055,-.08],50.5,-1,45,30],[561.2,['AL',.07,-.10],49.5,3,43,30]]},
 {van:561.06,id:'G',K:[[561.0,['TX',-.04,-.04],38,-4,28,30],[565.0,['TX',.02,-.08],25,1,28,30]]},
 {van:564.85,id:'H',K:[[564.8,['SG',.0,.0],44,4,28,30],[568.4,['SG',-.12,-.12],30,-1,28,30]]},
 {van:568.10,id:'I',K:[[568.0,['DA',.0,.05],45,-4,28,30],[571.2,['DA',.0,-.10],31,0,28,30],[573.9,['DA',.0,-.17],24,2,28,30]]},
 {van:573.65,id:'J',K:[[573.6,regel('BF','p_brief74',1,-.10,.06),33,-3,58],[576.4,regel('BF','p_brief74',0,.0,.02),18,0,59]]},
 {van:576.15,id:'J1',K:[[576.1,['KB',.0,-.04],31.5,-2,55],[579.6,['KB',.0,.0],28.6,2,55]]},
 {van:579.42,id:'J2',K:[[579.3,WG.punt(-.09,.44),64,-10,19,30],[581.7,WG.punt(.24,.48),50,1,16,30]],lmin:15},
 {van:581.10,id:'K',K:[[581.0,[37.6,106],44,-3,46,30],[584.6,[37.8,106.4],33,1,49,30],[588.6,[38.2,107],29,3,50,30]]},
 {van:588.42,id:'L',K:[[588.4,['WM',.0,-.235],62,-6,26,30],[591.2,['WM',.0,-.20],56,-1,26.5,30],[593.9,['WM',.0,-.175],52,2,27,30]],lmin:14}],
 extra:async X=>{X.st=await basis(X,{vlaggen:{ny:[[-9,'NL']],su:[[-9,'NL']]},bord:()=>[0,0],metZee:0});JT=await jaarteller({b:14});JT.position.copy(pl(32,-15,.1));WG=await weegschaal({b:36});WG.position.copy(pl(32,7,.1));
  const J2=await jaarteller({b:12});J2.position.copy(pl(17,9.6,.1));J2.rotation.y=HOEK+.10;
  const F2=await forten();F2.NY.parent.remove(F2.NY);WG.L.inh.add(F2.NY);F2.NY.scale.setScalar(8.8);F2.SU.visible=false;F2.maat('ny',.92);WG.naam(WG.L,plaatje(['NEW NETHERLAND'],13),13);const NPL=WG.L.children[WG.L.children.length-1];
  // een buitgemaakt schip in de ene schaal, geld in de andere
  const {schip}=await import('./schepen.js'),SH=await schip('EN',10);SH.parent?.remove(SH);WG.L.inh.add(SH);SH.position.set(0,1.0,0);SH.rotation.y=.3;
  const MN=[];{const L=new T.TextureLoader(),[k,a,J]=await Promise.all([L.loadAsync('tex/v_munt.jpg'),L.loadAsync('tex/v_munt_a.png'),fetch('tex/v_munt.json').then(q=>q.json())]);k.colorSpace=T.SRGBColorSpace;const d=2.3,b=d/(J.rechts-J.links),h=b*J.h/J.w,g=new T.PlaneGeometry(b,h).translate(-((J.links+J.rechts)/2-.5)*b,((J.boven+J.onder)/2-.5)*h,0).rotateX(-Math.PI/2),m=new T.MeshStandardMaterial({map:k,alphaMap:a,alphaTest:.5,roughness:.32,metalness:.55,side:T.DoubleSide,emissiveMap:k,emissive:new T.Color(.22,.20,.15)}),ed=new T.MeshStandardMaterial({color:0x8a6a2a,roughness:.4,metalness:.7}),eg=new T.CylinderGeometry(d*.485,d*.485,.2,36);for(let i=0;i<34;i++){const G=new T.Group(),t_=new T.Mesh(g,m),c=new T.Mesh(eg,ed);t_.position.y=.105;c.castShadow=c.receiveShadow=t_.receiveShadow=true;G.add(c,t_);const q=Math.sqrt(rnd(i*3.1))*3.9*(1-i/60),an=rnd(i*7.7)*6.28;G.userData={x:Math.cos(an)*q,z:Math.sin(an)*q,y:.35+.055*q*q*.5+i*.062,t:553.0+i*.042,rx:(rnd(i)-.5)*.35,rz:(rnd(i*2)-.5)*.35};WG.R.inh.add(G);MN.push(G)}}
  const lpE=WG.loop([[551,.205],[553.3,.0]],{tot:30}),lpJ=WG.loop([[576,.205]],{van:.205,tot:30});
  // de vaten met eten
  const VT=new T.Group();S.add(VT);{const h=new T.MeshStandardMaterial({color:0x7a5230,roughness:.75}),ij=new T.MeshStandardMaterial({color:0x4a4a4c,roughness:.5,metalness:.6}),P=[[0,0],[1.75,0],[2.05,1.2],[2.2,2.6],[2.05,4.0],[1.75,5.2],[1.6,5.2],[1.6,5.0],[0,5.0]].map(q=>new T.Vector2(...q)),g=new T.LatheGeometry(P,28);h.onBeforeCompile=q=>{q.vertexShader='varying vec3 vK;\n'+q.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvK=position;');q.fragmentShader='varying vec3 vK;float h_(float x){return fract(sin(x*127.1)*43758.5);}\n'+q.fragmentShader.replace('#include <map_fragment>','#include <map_fragment>\n{float a=atan(vK.x,vK.z)*3.5,d=fract(a);diffuseColor.rgb*=.72+.42*h_(floor(a)+3.);diffuseColor.rgb*=1.-.55*smoothstep(.06,.0,min(d,1.-d));}')};for(const [i,[x,y,l]] of [[0,0,0],[4.7,.4,0],[2.3,3.9,0],[2.2,1.6,1]].entries()){const G=new T.Group(),o=new T.Mesh(g,h);o.castShadow=o.receiveShadow=true;G.add(o);for(const yy of [.55,1.5,3.7,4.65]){const r=yy<1||yy>4?1.93:2.13,b=new T.Mesh(new T.CylinderGeometry(r,r,.30,28,1,true),ij);b.position.y=yy;b.castShadow=true;G.add(b)}G.userData={x,y,l,i};G.rotation.y=rnd(i)*3;VT.add(G)}VT.position.copy(pl(37.0,2.2,.95));VT.rotation.y=HOEK;VT.scale.setScalar(.82)}
  const p1=inkt([[33.2,103.6],[34.4,106.6],[36.2,109.2]],{b:.55,kl:'#8a1c10'}),k1=inkt([[34.5,108.9],[36.5,109.6],[36.3,107.5]],{b:.55,glad:0,kl:'#8a1c10'}),p2=inkt([[43.4,103.6],[41.8,107.2],[39.4,109.7]],{b:.55,kl:'#8a1c10'}),k2=inkt([[39.7,107.9],[39.1,109.9],[41.2,109.7]],{b:.55,glad:0,kl:'#8a1c10'});
  const B=bord(X),N=[B(['GARRISON'],8,[25.0,6.4],{t0:556.5,shots:['F'],hoek:-.8,y:.95}),B(['PROVISIONS'],8,[34.6,15.0],{t0:557.3,shots:['F'],hoek:-.8,y:.95}),B(['AMMUNITION'],7.2,[51.9,-2.6],{t0:558.4,shots:['F'],hoek:-.8,y:.95}),B(['SHIPS'],6,[52.0,5.2],{t0:559.15,shots:['F'],hoek:-.8,y:.95}),B(['NEW ORANGE'],20,[3,-12.5],{t0:0,shots:['A'],hoek:-.95}),B(['SURINAME'],20,[61,-12.5],{t0:0,shots:['A'],hoek:-.95}),B(['ANTHONY COLVE','Military governor'],10.4,[55.9,3.2],{t0:530.15,shots:['B'],hoek:-.8,y:1}),B(['ENGLAND'],8.4,[31.2,99.6],{t0:581.4,t1:586.2,shots:['K'],hoek:-.62}),B(['FRANCE'],7.6,[46.4,100.2],{t0:581.7,shots:['K'],hoek:-.62}),B(['THE NETHERLANDS'],11.5,[39.6,112.8],{t0:581.5,shots:['K'],hoek:-.62}),B(['WESTMINSTER','February 1674'],13,[30.2,11],{t0:590.4,shots:['L'],hoek:-.35})];
  // Colve: de kring om het fort; huizen te dicht bij de wal doorgestreept; de ronde van de wacht
  const R1=inkt([[.262,-.425],[.2655,-.25],[.2665,-.05],[.2655,.12],[.2660,.28],[.2690,.425]],{op:X.PL,b:.34,kl:'#a01c10'}),kr=[],vink=(u,v,s)=>{const o={op:X.CO,b:.13,kl:'#a01c10',glad:0},a=inkt([[u-s,v-s*1.35],[u+s,v+s*1.35]],o),b=inkt([[u-s,v+s*1.35],[u+s,v-s*1.35]],o);return k=>{a(cl(k*2));b(cl(k*2-1))}};for(const [u,v] of [[-.257,-.144],[-.264,-.121],[-.266,-.109],[-.262,-.062],[-.133,-.017],[-.112,-.044],[-.102,-.060],[-.095,-.070],[-.086,-.085]])kr.push(vink(u,v,.0085));
  const U=[onder(X.BF,FC.p_brief74[1],{b:.10}),onder(X.BF,FC.p_brief74[0],{b:.12})];
  X.minN=t=>JT.rol(t,JL)>.8||t>552.9&&t<555||t>556&&t<560?4:1;
  X.per=t=>{X.st(t);const s=X.shot(t).id;X.F.NY.visible=X.F.SU.visible=s=='A';for(const o of Object.values(X.A.lab))o.visible=false;JT.visible=s=='A';JT.zet(t,[[-9,-8,1672,1673]]);J2.visible=s=='L';J2.zet(t,JL);WG.visible=s=='E2'||s=='J2';NPL.visible=s=='J2';
   if(s=='E2')lpE(t);if(s=='J2')lpJ(t);SH.visible=s=='E2';F2.NY.visible=s=='J2';F2.NY.position.set(0,.15,0);if(WG.visible)F2.vlaggen(t,{ny:[[-9,'NL']],su:[[-9,null]]});for(const g of MN){const u=g.userData,k=(t-u.t)/.5;g.visible=s=='E2'&&k>0;const y=k<1?26*(1-Math.pow(Math.max(0,k),2.1)):.25*Math.exp(-(k-1)*6)*Math.abs(Math.sin((k-1)*11));g.position.set(u.x,u.y+y,u.z);g.rotation.set(u.rx+(k<1?6*(1-k):0),0,u.rz+(k<1?4*(1-k):0))}
   VT.visible=s=='F';for(const g of VT.children){const u=g.userData,t0=557.15+u.i*.12,k=(t-t0)/.5;g.visible=k>0;const y=k<1?26*(1-Math.pow(Math.max(0,k),2.1)):.35*Math.exp(-(k-1)*5)*Math.abs(Math.sin((k-1)*9));g.position.set(u.x*1.05,y+(u.l?5.1:0),-u.y*1.05)}
   N.forEach(f=>f(t));R1(ss(t,532.5,535.0));kr.forEach((f,i)=>f(ss(t,536.5+i*.28,537.0+i*.28)));const K=s=='K';p1(K?ss(t,582.0,582.8):0,ss(t,586.0,587.0));k1(K?ss(t,582.7,583.0):0,ss(t,586.0,587.0));p2(K?ss(t,582.3,583.1):0);k2(K?ss(t,583.0,583.3):0);U[0](ss(t,573.9,574.9));U[1](ss(t,574.9,575.7))}}});
window.klaar=true;
