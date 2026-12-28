// p11.js : 10:54 tot 11:43. Evertsen thuis, 1688, koning Jacobus, en de kolonie die echt verkocht werd
import * as T from 'three';import {wereld,pl,plaatje} from './wereld.js';import {ss,s5,S,cl,mix,rnd} from './kern.js';import {basis,inkt} from './basis.js';import {onder,munten} from './extra.js';import {forten} from './forten.js';import {jaarteller} from './jaarteller.js';import {weegschaal} from './weegschaal.js';import {bord,ring,z,e,FC,regel} from './hulp.js';import {HOEK} from './kaart.js';
let JT,J2,WG;const JA=[[661.75,662.7,1674,1688]],JB=[[679.3,680.2,1688,1682]];
const X=await wereld({stukken:[
 {id:'EV',s:'papier',n:'lb1',b:17,krul:.4,r:33,f:12,draai:-2,in:['A']},
 {id:'EM',s:'schilderij',n:'evertsen',b:27,glad:1.14,helder:1.14,rand:1.9,r:33,f:16,in:['A2']},
 {id:'VL',s:'schilderij',n:'la12',b:46,glad:1.14,leef:.7,helder:1.1,rand:2,r:28,f:29,in:['B']},
 {id:'EZ',s:'papier',n:'evertsz1688',b:32,krul:.3,r:45,f:7,draai:3,in:['B']},
 {id:'W3',s:'schilderij',n:'lb8',b:32,glad:1.14,helder:1.1,rand:1.9,r:33,f:16,in:['C']},
 {id:'JA',s:'schilderij',n:'lb4b',b:25,glad:1.14,helder:1.12,rand:1.9,r:20,f:16,in:['D']},{id:'JD',s:'schilderij',n:'lb4',b:25,glad:1.14,helder:1.12,rand:1.9,r:47,f:16,in:['D']},
 {id:'KA',s:'papier',n:'ld11',b:62,krul:.14,r:33,f:6,in:['E','J2']},
 {id:'PB',s:'schilderij',n:'la14',b:44,glad:1.14,leef:.8,helder:1.08,rand:1.9,r:33,f:16,in:['F']},
 {id:'C2',s:'papier',n:'p_charter1682',b:24,krul:.4,r:19,f:7,draai:-2,in:['F2']},{id:'P2',s:'papier',n:'p_260000',b:27,krul:.35,r:46,f:7,draai:1.5,in:['F2']},{id:'KP',s:'papier',n:'p_k_260',b:24,krul:.12,ruw:.4,r:50,f:-3.4,y:1.6,draai:-2,op:683.6,in:['F2']},
 {id:'DM',s:'schilderij',n:'le13',b:42,glad:1.14,helder:1.08,rand:1.9,r:33,f:16,in:['G']},
 {id:'VA',s:'schilderij',n:'vanaerssen',b:26,glad:1.14,helder:1.2,rand:1.9,r:33,f:16,in:['H']},
 {id:'SH',s:'schilderij',n:'le14',b:44,glad:1.14,helder:1.08,rand:1.9,r:33,f:16,in:['I']},
 {id:'AM',s:'schilderij',n:'la7',b:44,glad:1.15,leef:.8,helder:1.1,rand:1.9,r:33,f:16,in:['J']}],
 sleutels:X=>[
 {van:0,id:'A',K:[[654.3,[28.9,10.6],35,-5,58],[656.0,[29.4,11.4],31,-3,57],[658.4,[32.2,15.0],20,1,56]]},
 {van:658.06,id:'A2',K:[[658.0,['EM',.0,.0],45,5,28,30],[661.9,['EM',-.04,.21],23,-1,28,30]]},
 {van:661.60,id:'B',K:[[661.5,JT.punt(.0,.12),21,-6,15,30],[662.8,JT.punt(.0,.38),19.5,-4,16,30],[664.0,['VL',.02,.0],52,-1,24,30],[665.3,['VL',.06,.02],41,1,26,30]],ap:(t,d)=>2.6*(1-ss(t,663.0,664.0)),mx:9,scherp:[[661.5,JT.punt(0,0)],[663.0,['VL',0,-.05],.7]],lmin:15},
 {van:664.98,id:'C',K:[[664.9,['W3',.02,.06],45,-4,28,30],[667.4,['W3',.08,.18],30,1,28,30]]},
 {van:667.10,id:'D',K:[[667.0,['JA',.0,.0],45,5,28,30],[669.4,['JA',.0,.12],29,1,28,30],[671.4,['JA',.02,.15],25,-2,28,30],[673.3,['JD',-.02,.14],29,1,28,30],[675.2,['JD',.0,.20],21,-1,28,30]]},
 {van:674.98,id:'E',K:[[674.9,WG.punt(.0,.46),62,-12,20,30],[679.2,WG.punt(.03,.47),53,2,17,30]],lmin:15},
 {van:678.98,id:'F',K:[[678.9,['PB',.08,-.12],35,5,28,30],[681.9,['PB',.0,-.16],25,-1,28,30]]},
 {van:681.60,id:'F2',K:[[681.5,[19.5,6,1],31,-5,53,30],[682.9,[20.5,5.6,1],28,-4,53,30],[684.3,[46,4,1],31,1,54,30],[686.2,['KP',-.03,-.04],25,3,55,30]]},
 {van:685.98,id:'G',K:[[685.9,['DM',-.06,.12],60,-4,27,30],[688.2,['DM',-.02,.0],54,0,28,30],[691.0,[33,2.2,2.4],61,2,33,30]]},
 {van:690.85,id:'H',K:[[690.8,['VA',.0,.02],43,4,28,30],[693.1,['VA',.0,.21],24,0,28,30]]},
 {van:692.90,id:'I',K:[[692.8,['SH',.0,.04],41,-4,28,30],[696.2,['SH',.0,-.02],28,1,28,30]]},
 {van:695.60,id:'J',K:[[695.5,['AM',-.10,-.04],38,-4,28,30],[699.2,['AM',.0,-.05],28,1,28,30]]},
 {van:698.90,id:'J2',K:[[698.8,['KA',.0,.0],58,-4,56],[703.4,['KA',.04,.04],48,2,55]]}],
 extra:async X=>{X.st=await basis(X,{vlaggen:{ny:[[-9,'EN']],su:[[-9,'NL']]},bord:()=>[0,0],metZee:0});JT=await jaarteller({b:13});JT.position.copy(pl(27.4,8,.1));WG=await weegschaal({b:36});WG.position.copy(pl(32,7,.6));
  const F2=await forten();F2.NY.visible=false;F2.SU.parent.remove(F2.SU);WG.R.inh.add(F2.SU);F2.SU.scale.set(16,11,16);F2.SU.position.y=.15;F2.maat('su',.92);WG.naam(WG.R,plaatje(['SURINAME'],11.5),11.5);const lp=WG.loop([[674,-.205],[677.3,0]],{van:-.205,tot:20});
  const L=new T.TextureLoader(),[k,a,J]=await Promise.all([L.loadAsync('tex/v_munt.jpg'),L.loadAsync('tex/v_munt_a.png'),fetch('tex/v_munt.json').then(q=>q.json())]);k.colorSpace=T.SRGBColorSpace;const d=2.3,b=d/(J.rechts-J.links),h=b*J.h/J.w,g=new T.PlaneGeometry(b,h).translate(-((J.links+J.rechts)/2-.5)*b,((J.boven+J.onder)/2-.5)*h,0).rotateX(-Math.PI/2),m=new T.MeshStandardMaterial({map:k,alphaMap:a,alphaTest:.5,roughness:.32,metalness:.55,side:T.DoubleSide,emissiveMap:k,emissive:new T.Color(.22,.20,.15)}),ed=new T.MeshStandardMaterial({color:0x8a6a2a,roughness:.4,metalness:.7}),eg=new T.CylinderGeometry(d*.485,d*.485,.2,36),MN=[];for(let i=0;i<40;i++){const G=new T.Group(),t_=new T.Mesh(g,m),c=new T.Mesh(eg,ed);t_.position.y=.105;c.castShadow=c.receiveShadow=t_.receiveShadow=true;G.add(c,t_);const q=Math.sqrt(rnd(i*3.1))*3.9*(1-i/70),an=rnd(i*7.7)*6.28;G.userData={x:Math.cos(an)*q,z:Math.sin(an)*q,y:.35+.055*q*q*.5+i*.060,t:676.7+i*.040,rx:(rnd(i)-.5)*.35,rz:(rnd(i*2)-.5)*.35};WG.L.inh.add(G);MN.push(G)}
  // drie gelijke delen
  const g3=[[14,'WEST INDIA COMPANY'],[33,'A NOBLEMAN'],[52,'AMSTERDAM']],MU=[];for(const [r] of g3)MU.push(await munten(10,5,[r,3.4],{d:2.3,dx:2.7,dy:2.7}));const B=bord(X),PL=g3.map(([r,s],i)=>B([s],13,[r,-3.4],{t0:689.0+i*.35,shots:['G'],hoek:-.75}));
  const U=[onder(X.C2,FC.p_charter1682[1],{b:.12}),onder(X.P2,FC.p_260000[0],{b:.11}),onder(X.P2,FC.p_260000[1],{b:.11})],N=[B(['CORNELIS EVERTSEN','back in Zeeland'],11,[23.5,5.0],{t0:654.7,shots:['A'],plat:1,draai:4}),B(['WILLIAM III','Prince of Orange'],12,[33,8.6],{t0:665.2,shots:['C'],hoek:-.35}),B(['JAMES II','King of England'],12,[20,9.0],{t0:670.6,shots:['D'],hoek:-.35}),B(['JAMES','Duke of York'],10,[47,9.0],{t0:672.3,shots:['D'],hoek:-.35}),B(['A DUTCH NOBLEMAN'],12.5,[33,9.0],{t0:691.2,shots:['H'],hoek:-.35}),B(['THE CITY OF AMSTERDAM'],15,[33,8.2],{t0:693.4,shots:['I'],hoek:-.35})];
  X.minN=t=>JT.rol(t,JA)>.8||t>676.6&&t<679?4:1;
  // een derde van de kaart van Suriname wordt van Amsterdam: rode inkt om het deel
  const D=X.KA,dr=[inkt([[-.165,-.44],[-.165,.36]],{op:D,b:.16,kl:'#8a1c10'}),inkt([[.165,-.44],[.165,.36]],{op:D,b:.16,kl:'#8a1c10'})],NA=B(['AMSTERDAM','one third'],10.5,[50.4,-6.5],{t0:700.9,shots:['J2'],hoek:-.8,y:.8});
  X.per=t=>{X.st(t);const s=X.shot(t).id;X.F.NY.visible=X.F.SU.visible=false;for(const o of Object.values(X.A.lab))o.visible=false;JT.visible=s=='B';JT.zet(t,JA);WG.visible=s=='E';if(WG.visible){lp(t);F2.vlaggen(t,{ny:[[-9,null]],su:[[-9,'NL']]})}for(const q of MN){const u=q.userData,k=(t-u.t)/.5;q.visible=s=='E'&&k>0;const y=k<1?26*(1-Math.pow(Math.max(0,k),2.1)):.25*Math.exp(-(k-1)*6)*Math.abs(Math.sin((k-1)*11));q.position.set(u.x,u.y+y,u.z);q.rotation.set(u.rx+(k<1?6*(1-k):0),0,u.rz+(k<1?4*(1-k):0))}
   MU.forEach((f,i)=>f(s=='G'?t:-99,688.2+i*.35,.03,691));PL.forEach(f=>f(t));N.forEach(f=>f(t));NA(t);U[0](ss(t,682.0,682.8));U[1](ss(t,683.0,683.7));U[2](ss(t,683.7,684.1));dr[0](s=='J2'?ss(t,699.4,700.2):0);dr[1](s=='J2'?ss(t,700.0,700.8):0)}}});
window.klaar=true;
