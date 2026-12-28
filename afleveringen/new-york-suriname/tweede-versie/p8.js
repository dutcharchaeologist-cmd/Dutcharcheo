// p8.js : 7:17 tot 8:46. 1672, de Franse inval, het water, Evertsen op jacht, en augustus 1673: het kanon, de landing, Nieuw-Oranje
import * as T from 'three';import {wereld,pl} from './wereld.js';import {ss,s5,S,cl,mix,rnd,G} from './kern.js';import {basis,inkt} from './basis.js';import {onder,vloot,schoten,woord,krt} from './extra.js';import {stadje,naambord} from './stadje.js';import {hemel} from './hemel.js';import {geschut,Q} from './geschut.js';import {sloep,mannen,strand,dek} from './dek.js';import {jaarteller} from './jaarteller.js';import {bord,ring,EN,baan,z,e,FC,regel} from './hulp.js';import {V} from './stad64.js';
let JT,HE,DK,D2;const N0=62.8,JL=[[437.75,438.75,1668,1672]],JW=[[500,501,1673,1673]],dk=(x,y,q)=>DK.p(x,y,q),d2=(x,y,q)=>D2.p(x,y,q);
const mar=krt(735,742),che=[12.5,-8.6],SQ=[[0,0],[2.6,-1.8],[-2.4,-2.4],[.6,-4.4]];
const X=await wereld({stukken:[
 {id:'NA',s:'schilderij',n:'naarden',b:46,glad:1.14,helder:1.14,rand:2,r:28,f:29,in:['A']},
 {id:'LO',s:'schilderij',n:'le7',b:42,glad:1.14,helder:1.08,rand:1.9,r:33,f:16,in:['B']},
 {id:'BO',s:'schilderij',n:'le8',b:42,glad:1.13,rand:1.9,r:33,f:16,in:['B2']},
 {id:'CA',s:'papier',n:'le9',b:56,krul:.22,r:33,f:6,draai:1,in:['D2']},
 {id:'ST',s:'schilderij',n:'la10',b:44,glad:1.16,leef:1,helder:1.12,rand:1.9,r:33,f:16,in:['E','E2']},
 {id:'BK',s:'stuk',n:'binkes',b:15,diep:2.2,licht:.5,leun:.10,voet:.30,r:33,f:16,in:['G']},
 {id:'PL',s:'papier',n:'lc1',b:60,krul:.2,r:33,f:4,in:['J']},
 {id:'EV',s:'papier',n:'lb1',b:17,krul:.4,r:22,f:8,draai:2,in:['K']},{id:'B2',s:'stuk',n:'binkes',b:15,diep:2.2,licht:.5,leun:.10,voet:.30,r:46,f:13,in:['K']},
 {id:'ZE',s:'schilderij',n:'la1',b:34,glad:1.15,leef:1,helder:1.04,rand:1.8,r:33,f:16,in:['L']},
 {id:'KS',s:'schilderij',n:'kanonschot',b:30,glad:1.16,r:33,f:14,in:['N']},
 {id:'ND',s:'papier',n:'lc2',b:40,krul:.3,r:33,f:7,draai:-1,in:['S']},
 {id:'E3',s:'papier',n:'lb1',b:17,krul:.4,r:20,f:9,draai:3,in:['S2']},{id:'J3',s:'schilderij',n:'lb6',b:19,glad:1.14,helder:1.22,rand:1.5,r:46,f:14,in:['S2']},
 {id:'AL',s:'papier',n:'lc3',b:52,krul:.30,r:33,f:8,draai:1,in:['T']}],
 sleutels:X=>[
 {van:0,id:'A',K:[[437.3,JT.punt(.0,.10),21,-6,15,30],[438.9,JT.punt(.0,.38),19,-4,16,30],[440.3,['NA',.0,-.04],52,-1,24,30],[442.6,['NA',.03,-.03],38,1,26,30]],ap:(t,d)=>2.6*(1-ss(t,439.0,440.2)),mx:9,scherp:[[437.3,JT.punt(0,0)],[439.0,['NA',0,-.05],.8]],lmin:15},
 {van:442.35,id:'B',K:[[442.3,['LO',-.05,-.02],43,-4,28,30],[445.6,['LO',.10,-.05],29,0,28,30],[449.5,['LO',.17,-.07],19.5,2,28,30]]},
 {van:449.27,id:'B2',K:[[449.2,['BO',.02,.03],40,4,28,30],[451.6,['BO',-.06,.08],29,0,28,30],[454.1,['BO',-.12,.10],21.5,-2,28,30]]},
 {van:453.98,id:'D',K:[[453.9,[36.4,97,1],31,12,23,30],[455.6,[37.6,85],41,8,29,30],[457.3,[52,63],54,4,35,30],[458.9,[77,42],57,0,36,30],[460.4,[101,42.5],50,-3,33,30],[461.8,[115,50],43,-5,31,30]]},
 {van:461.60,id:'E',K:[[461.5,['ST',.02,.0],43,-3,28,30],[464.2,['ST',.02,-.02],34,0,28,30]]},
 {van:463.98,id:'E2',K:[[463.9,['ST',-.02,-.04],25,4,28,30],[467.6,['ST',.05,-.06],19.4,-2,28,30]]},
 {van:467.36,id:'D2',K:[[467.3,['CA',-.02,.03],50,-4,60],[469.9,['CA',.20,.05],27,1,58]]},
 {van:469.68,id:'F',K:[[469.6,[mar[0]-6,mar[1]+7],47,-6,38,30],[472.5,[mar[0]+.5,mar[1]+1.5],37,0,37,30]]},
 {van:472.27,id:'G',K:[[472.2,['BK',.66,.66],47,8,14,28],[475.5,['BK',.70,.60],39,1,13,28]],ap:1.4,scherp:[[472.2,['BK',.5,.5]]]},
 {van:475.35,id:'H',K:[[475.3,[9.6,-2.2,1],35,-20,28,30],[478.2,[9.2,-1.4,1],32,-10,27,30],[480.4,[8.2,-.4,1],31,-4,28,30]],lmin:14},
 {van:480.19,id:'I',K:[[480.1,EN(-58,-356,10),2.35,N0-114,6.0,28],[483.0,EN(-64,-364,9),1.75,N0-109,6.6,28],[485.5,EN(-70,-368,8),1.3,N0-104,7.2,28]],rol:0,lmin:1.6,hand:1.5},
 {van:485.35,id:'J',K:[[485.3,['PL',-.10,.0],38,-4,59],[488.0,['PL',-.225,-.07],19,1,57],[490.0,['PL',-.235,-.078],15,3,57]]},
 {van:489.85,id:'K',K:[[489.8,[33,7.4,2.6],69,-5,31,30],[492.8,[33,8.0,3.2],60,2,30,30]]},
 {van:492.60,id:'L',K:[[492.5,['ZE',-.06,-.24],20,-4,28,30],[495.6,['ZE',-.02,-.27],17,1,28,30]]},
 {van:495.48,id:'M',K:[[495.4,dk(4.6,26,-44),118*Q,N0-3.5+146,9.4,30],[497.6,dk(3,22,-62),84*Q,N0-3.5+150,8,30],[499.2,dk(1,18.2,-78),40*Q,N0-3.5+154,6,30],[500.9,dk(.3,17.4,-82),21*Q,N0-3.5+157,5,30]],rol:0,lmin:.55,ap:1.3},
 {van:500.94,id:'N',K:[[500.9,['KS',-.02,-.10],27,-4,28,30],[502.6,['KS',-.05,-.11],19,1,28,30]]},
 {van:502.35,id:'O',K:[[502.3,EN(20,-250,14),2.9,N0+18,7,28],[504.4,EN(0,-190,14),2.6,N0+8,7,28]],rol:0,lmin:1.7,hand:2.2},
 {van:504.19,id:'P',K:[[504.1,EN(-34,-14,9),1.75,N0-13,16,31],[506.8,EN(-34,-20,9),1.35,N0-4,14,31]],rol:0,lmin:1.5,hand:2.4},
 {van:506.52,id:'Q',K:[[506.4,EN(-76,-20,3),1.75,N0-62,15,32],[510.7,EN(-66,4,4),1.02,N0-46,20,32]],rol:0,lmin:1.2,hand:1.8},
 {van:510.56,id:'R',K:[[510.5,EN(-30,0,14),2.0,N0-10,18,32],[514.2,EN(-34,-24,18),1.5,N0+2,17,32]],rol:0,lmin:1.6,hand:1.4},
 {van:514.06,id:'S2',K:[[514.0,[33,8.3,5.8],69,-5,28,30],[517.6,[32.5,9.3,6.4],58,2,28,30]]},
 {van:517.48,id:'S',K:[[517.4,['ND',.02,.02],38,-4,60],[521.4,['ND',-.12,.10],24,1,58]]},
 {van:521.27,id:'T',K:[[521.2,['AL',.135,.345],27,-3,57],[523.0,['AL',.15,.355],21,1,56]]},
 {van:522.94,id:'U',K:[[522.9,[1.6,-2.9,.6],13,-9,30,32],[525.9,[1.6,-3.8,.6],9.4,1,31,32]],lmin:8}],
 extra:async X=>{X.st=await basis(X,{vlaggen:{ny:[[-9,'EN']],su:[[-9,'NL']]},bord:()=>[0,0],metZee:0});JT=await jaarteller({b:13});JT.position.copy(pl(27.4,8,.1));X.dorp=await stadje(X,{zonder:[0,1,2,4],molen:0});X.naam=await naambord('NEW YORK','NEW ORANGE');HE=await hemel({draai:.072,top:9.5});DK=await geschut();
  const B=bord(X),N=[B(['LOUIS XIV','King of France'],11.5,[33,8.6],{t0:442.9,shots:['B'],hoek:-.35}),B(['JACOB BENCKES','Amsterdam squadron'],12,[32.4,10.6],{t0:471.75,shots:['G'],hoek:-.35,draai:2}),B(['SOUTH ATLANTIC'],14,[117,35.5],{t0:459.85,shots:['D'],hoek:-.8}),B(['MARTINIQUE'],10,[mar[0]+1,mar[1]-6.4],{t0:470.05,shots:['F'],hoek:-.8}),B(['CHESAPEAKE BAY'],10,[3.4,-9.4],{t0:475.8,shots:['H'],hoek:-.7}),B(['CORNELIS EVERTSEN'],11,[20,-2.6],{t0:489.0,shots:['K'],hoek:-.5}),B(['JACOB BENCKES'],11,[46,8.6],{t0:489.0,shots:['K'],hoek:-.4})];
  const R1=ring(X.PL,-.238,-.082,.082,.105);
  // Martinique en Chesapeake Bay op de kaart
  const zf=(r,f,i)=>[r+SQ[i%4][0]*1.6,f+SQ[i%4][1]*1.5],v=await vloot([...[[0,0],[4.2,1.5],[-4.0,1.9]].map((o,i)=>({vlag:'NL',weg:462,baan:[[452.5+i*.3,35.5,107,.9],[453.1+i*.3,35.35,103.2,1.15],[453.8+i*.28,34.6,99.6,1.45],[454.6+i*.24,33.7,95.4,1.85],[455.7+i*.12,35.0+o[0]*.38,86.6+o[1]*.6,2.8],[457.3,52.5+o[0]*.9,61.5+o[1],3.9],[458.9,78+o[0],39.5+o[1],4.2],[460.4,101+o[0],41+o[1],4.2],[462.4,113+o[0],47.5+o[1],4.2]]})),...[[0,0],[4.4,-1.2],[3.4,4.0],[8.2,2.6],[-1.6,-4.4]].map(o=>({vlag:'EN',weg:462,baan:[[455,129+o[0],61+o[1],3.7],[462.4,125.4+o[0],58+o[1],3.7]]})),...[0,1,2].map(i=>({vlag:'NL',weg:475.3,baan:[[467,...zf(mar[0]-16,mar[1]+17,i),4.4],[473,...zf(mar[0]-2.6,mar[1]+4.6,i),4.4]]})),...[0,1,2].map(i=>({vlag:'NL',weg:475.3,baan:[[467,...zf(mar[0]+17,mar[1]+15,i),4.4],[473,...zf(mar[0]+5.4,mar[1]+6,i),4.4]]})),
   ...[0,1,2,3].map(i=>({vlag:'NL',weg:481,baan:[[474.6,...[[16.4,3.0],[20.8,1.4],[13.2,5.6],[18.0,6.6]][i],3.5],[477.6,...[[13.4,1.4],[17.6,-.1],[10.4,3.9],[15.0,4.9]][i],3.5],[481.5,...[[6.6,2.0],[10.8,.8],[5.4,5.4],[9.6,5.0]][i],3.4]]})),...[0,1,2,3].map(i=>({vlag:'EN',weg:481,baan:[[474.6,...[[7.6,-3.5],[11.2,-5.2],[15.2,-4.6],[11.4,-2.0]][i],2.9],[481.5,...[[7.3,-3.9],[10.9,-5.8],[15.0,-5.3],[11.1,-2.6]][i],2.9]]}))]);
  const LC=[];for(let i=0;i<9;i++){const p=pl(12.4+rnd(i)*6.2,1.5-rnd(i*3)*1.8,1.0),d=pl(-.7,-.8,.1).normalize();LC.push({t:475.7+i*.24,p,d,s:1.2})}const scC=schoten(LC,{wind:[.4,.4]});
  // de haven: hetzelfde eskader als in de opening
  const vh=await vloot([{vlag:'NL',y:0,baan:baan([[470,66,-344],[530,30,-236]])},{vlag:'NL',y:0,baan:baan([[470,-62,-396],[530,-90,-300]])},{vlag:'NL',y:0,baan:baan([[470,-116,-212],[530,-136,-140]])},{vlag:'NL',y:0,baan:baan([[470,44,-214],[530,26,-168]])},{vlag:'NL',y:0,baan:baan([[470,190,-300],[530,160,-230]])}]);
  const SL=sloep({len:.115}),bp=new T.CatmullRomCurve3([[-70,-316],[-79,-336],[-84,-354],[-82.5,-368]].map(q=>EN(...q)),false,'centripetal');
  const doel=EN(-6,-8,8),sch=[[52,-300],[-74,-352],[-124,-190],[36,-196]],L=[];for(let i=0;i<30;i++){const s=sch[i%4],t=501.0+i*.115+rnd(i*3.1)*.10,p=EN(s[0]+(rnd(i)-.5)*30,s[1]+5,5+rnd(i*2)*2),d=doel.clone().sub(p).normalize();L.push({t,p,d,s:.17+.05*rnd(i*7)})}for(let i=0;i<18;i++){const b=[[-52,-30],[-34,-58],[8,-52],[30,-20]][i%4],p=EN(b[0],b[1],9),s=sch[(i+1)%4],d=EN(s[0],s[1],6).sub(p).normalize();L.push({t:504.0+i*.15+rnd(i*9)*.08,p,d,s:.14+.04*rnd(i*3)})}const sc=schoten(L,{wind:[.45,-.25]}),LF=[];for(let i=0;i<11;i++){const b=[[-66,-36],[-19,-30],[3,-49],[-55,-34],[-33,-29],[-2,-45]][i%6],s=sch[(i+1)%4],p=EN(b[0],b[1],7.5),d=EN(s[0],s[1],5).sub(p).normalize();LF.push({t:504.12+i*.2+rnd(i*9)*.06,p,d,s:.072+.02*rnd(i*3)})}const scF=schoten(LF,{wind:[1.3,-.2]});
  // zeshonderd mannen, precies geteld, in zes vakken
  const hk=Math.atan2(100,22),vk=[[-82,-17],[-78.2,.2],[-74.4,17.4],[-65.6,-20.6],[-61.8,-3.4],[-58,13.8]].map(q=>[...q,hk]),MN=mannen(600,vk,{per:100,rij:10,maat:.0165,dx:1.42,dy:1.42,van:[-22,5]}),LB=[],SR=strand(X.dorp.W);for(let i=0;i<12;i++){const o=sloep({len:.10});o.rotation.y=.15+(rnd(i)-.5)*.3;const n=-46+i*8.4,ee=SR.rand(n,-8.4+1.8*(rnd(i*2.7)-.5));o.userData.p=EN(ee,n,SR.h(ee,n)+.15);o.userData.q=EN(ee-62-6*rnd(i*1.9),n-10,.25);LB.push(o)}
  // de opgerolde brief in de loop: papier in de mond van het kanon
  const PR=new T.Group();{const nu=130,nv=10,g=new T.BufferGeometry(),P=[],I=[],LG=15;for(let i=0;i<=nu;i++){const u=i/nu,a=6.2832*3.4*u,r=1.0+1.02*u+.05*Math.sin(a*2.3);for(let j=0;j<=nv;j++){const w=j/nv;P.push(r*Math.cos(a),r*Math.sin(a),-w*LG+(1-u)*.55*w)}}for(let i=0;i<nu;i++)for(let j=0;j<nv;j++){const q=i*(nv+1)+j;I.push(q,q+1,q+nv+1,q+1,q+nv+2,q+nv+1)}g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setIndex(I);g.computeVertexNormals();const o=new T.Mesh(g,new T.MeshStandardMaterial({color:0xe9dcb8,roughness:.92,side:T.DoubleSide}));o.castShadow=true;PR.add(o)}PR.position.set(0,0,-38);DK.KN[1].LP.add(PR);const L_=new T.Mesh(new T.TorusGeometry(2.14,.20,10,36),new T.MeshStandardMaterial({color:0x9a2a20,roughness:.7}));L_.position.set(0,0,-50.2);DK.KN[1].LP.add(L_);
  X.nabij=(t,d)=>Math.max(.0016,cl(d*.02,.0016,1.2));X.zeeaan=()=>0;X.minN=t=>JT.rol(t,JL)>.8?4:1;const ZEE=['I','M','O','P','Q','R'];
  X.per=(t,c)=>{const s=X.shot(t).id,zee=ZEE.includes(s),st=zee||s=='U';X.st(t);X.A.G.visible=!zee;HE.zet(zee);X.F.NY.visible=X.F.SU.visible=false;for(const o of Object.values(X.A.lab))o.visible=false;JT.visible=s=='A';JT.zet(t,JL);
   X.dorp(t,{aan:[-9,-8],groei:[-7,-6],vlaggen:[[-9,'EN'],[512.0,'NL']]});if(!st)X.dorp.W.G.visible=X.dorp.W.FG.visible=false;for(const k of ['NL','EN'])X.dorp.L.vl[k].scale.multiplyScalar(zee?1.9:1.3);if(X.dorp.L.bos)for(const b of X.dorp.L.bos)b.visible=zee;X.naam(s=='U'?1:0,ss(t,523.6,524.6));
   v(t,['D','F','H'].includes(s)?1:0);vh(t,zee?1:0);DK.zet(s=='M',t,[1,1,1]);PR.visible=L_.visible=s=='M';scC(s=='H'?t:-99);sc(zee&&s!='P'?t:-99);scF(s=='P'?t:-99);N.forEach(f=>f(t));R1(ss(t,487.2,488.5));
   SL.visible=s=='I';if(SL.visible){const u=s5(t,476.5,485.0),p=bp.getPoint(u),d=bp.getTangent(cl(u,.01,.99));SL.position.copy(p);SL.position.y=.002+.0012*Math.sin(t*2.1);SL.rotation.set(.03*Math.sin(t*1.7),Math.atan2(-d.z,d.x),.02*Math.sin(t*2.3));SL.roei(t)}
   const ld=s=='Q'||s=='R';for(const [i,o] of LB.entries()){o.visible=ld;const k=s5(t,505.6+i*.05,506.7+i*.05);o.position.copy(o.userData.q).lerp(o.userData.p,k);o.roei(k<1?t+i:0)}SR.zet(t,ld||s=='P'?1:0);MN(ld?t:-99,506.1,1.9,X.dorp.W.hoogte)}}});
window.klaar=true;
