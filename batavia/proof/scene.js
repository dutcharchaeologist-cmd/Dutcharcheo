// Batavia-proef: elke frame wordt hier op canvas getekend. Tijd in seconden, wereld in kaarteenheden (60 per lengtegraad).
const K=60, merc=la=>Math.log(Math.tan(Math.PI/4+la*Math.PI/360))*180/Math.PI;
const PX=(lo,la)=>[(lo+32)*K,(merc(61)-merc(la))*K];
const MAPW=(156+32)*K, MAPH=(merc(61)-merc(-49))*K;
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)), lerp=(a,b,u)=>a+(b-a)*u;
const smooth=u=>{u=clamp(u);return u*u*u*(u*(6*u-15)+10)}, ss=(a,b,t)=>smooth((t-a)/(b-a));
const outC=u=>1-Math.pow(1-clamp(u),3);
const rng=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const env=(t,a,b,fi=.5,fo=.6)=>ss(a-fi,a,t)*(1-ss(b,b+fo,t));
const T=PX(4.75,53.05), I=PX(111.5,-28.5), J=PX(106.8,-6.1);
const LS=1/32;                                   // eilandschaal: 1920 lokaal = 60 kaarteenheden
const at=(o,x,y)=>[o[0]+x,o[1]+y], isl=(x,y)=>[I[0]+x*LS,I[1]+y*LS];

// ---------- camera: [aankomst, vertrek, centrum, breedte, rotatie] ----------
const CAM=[
 [0,2.7,at(I,-185,0),820,-.02],
 [6.5,9.9,isl(0,-10),58,.012],
 [12.2,13.4,isl(0,20),50,.0],
 [14.7,15.3,isl(560,-300),98,-.012],
 [17.3,17.5,isl(-40,20),40,-.004],
 [19.9,23.7,isl(-140,40),17,.012],
 [25.5,26.7,isl(-60,-60),40,.006],
 [28.9,30.1,isl(90,-70),54,-.008],
 [34.0,37.0,at(T,-55,-14),500,.012],
 [38.7,39.75,at(T,-108,-481),352,-.018],
 [40.8,42.0,at(T,-165,-652),400,.006],
 [45.5,45.7,[MAPW*.5,MAPH*.5],MAPH*16/9*1.06,0],
 [48.3,49.15,PX(80,-9),8600,.006],
 [51.5,53.0,at(T,-118,-16),306,-.01],
 [54.2,57.8,at(T,-137,-184),318,.008],
 [59.15,60.5,at(T,-90,-288),300,-.008],
 [61.6,64.5,at(T,-91,-254),124,.008]];
const rho=1.15;
function wijk(a,b){ // vloeiend zoomen en reizen tegelijk (van Wijk & Nuij)
  const [ux,uy,w0]=a,[vx,vy,w1]=b,dx=vx-ux,dy=vy-uy,d2=dx*dx+dy*dy,r2=rho*rho;
  if(d2<1e-9){const S=Math.log(w1/w0)/rho;return{S:Math.abs(S),f:u=>[ux+u*dx,uy+u*dy,w0*Math.exp(rho*u*S)]}}
  const d=Math.sqrt(d2),b0=(w1*w1-w0*w0+r2*r2*d2)/(2*w0*r2*d),b1=(w1*w1-w0*w0-r2*r2*d2)/(2*w1*r2*d),
  r0=Math.log(Math.sqrt(b0*b0+1)-b0),r1=Math.log(Math.sqrt(b1*b1+1)-b1),S=(r1-r0)/rho;
  return{S,f:u=>{const s=u*S,c=Math.cosh(r0),q=w0/(r2*d)*(c*Math.tanh(rho*s+r0)-Math.sinh(r0));return[ux+q*dx,uy+q*dy,w0*c/Math.cosh(rho*s+r0)]}}
}
const SEG=CAM.slice(1).map((c,i)=>wijk([...CAM[i][2],CAM[i][3]],[...c[2],c[3]]));
const cum=[0];SEG.forEach(s=>cum.push(cum[cum.length-1]+s.S));
const KT=[],KU=[];
CAM.forEach((c,i)=>{const h=c[1]-c[0],v=.045,before=i?Math.min(v*h*.5,SEG[i-1].S*.12):0,after=i<SEG.length?Math.min(v*h*.6,SEG[i].S*.12):0;
  KT.push(c[0],c[1]);KU.push(cum[i]-before,cum[i]+after+1e-4)});
const TAN=(()=>{const n=KT.length,d=[],m=Array(n).fill(0);for(let i=0;i<n-1;i++)d.push((KU[i+1]-KU[i])/(KT[i+1]-KT[i]));
  m[0]=d[0];m[n-1]=d[n-2];for(let i=1;i<n-1;i++){const h0=KT[i]-KT[i-1],h1=KT[i+1]-KT[i],w1=2*h1+h0,w2=h1+2*h0;m[i]=(w1+w2)/(w1/d[i-1]+w2/d[i])}return m})();
function U(t){t=clamp(t,KT[0],KT[KT.length-1]);let i=0;while(i<KT.length-2&&t>KT[i+1])i++;const h=KT[i+1]-KT[i],s=(t-KT[i])/h,a=s*s*(3-2*s);
  // quintic-achtig: begin en eind zacht
  const h10=s*(1-s)*(1-s),h11=s*s*(s-1);return KU[i]*(1-a)+KU[i+1]*a+h*(h10*TAN[i]+h11*TAN[i+1])}
function rawCam(t){const u=U(t);let i=0;while(i<SEG.length-1&&u>cum[i+1])i++;const k=(u-cum[i])/SEG[i].S,[x,y,w]=SEG[i].f(k);return[x,y,Math.log(w),lerp(CAM[i][4],CAM[i+1][4],smooth(k))]}
function camera(t){let s=0,o=[0,0,0,0];for(let j=-4;j<=4;j++){const g=Math.exp(-j*j/7);const c=rawCam(t+j*.055);s+=g;for(let q=0;q<4;q++)o[q]+=g*c[q]}
  o=o.map(v=>v/s);const w=Math.exp(o[2]);
  const n=(a,b,c)=>Math.sin(t*a+b)*.55+Math.sin(t*a*1.73+c)*.3+Math.sin(t*a*2.9+b*c)*.15;
  return{x:o[0]+w*.0021*n(1.1,.3,2.1),y:o[1]+w*.0019*n(1.27,1.9,.7),w,r:o[3]+.0016*n(.83,4,1.3)}}

// ---------- hulpmiddelen ----------
let A={},PATHS={},NOISE,GRAIN=[],WORDS=[],LINES=[];
const word=(line,w)=>{const L=LINES[line-1];const m=WORDS.find(q=>q[1]>=L.start-.03&&q[1]<=L.end+.03&&q[0].toLowerCase().replace(/[^a-z0-9]/g,'')===w);return m?m[1]:L.start};
const toPath=rs=>{const p=new Path2D();for(const r of rs){p.moveTo(r[0][0],r[0][1]);for(let i=1;i<r.length;i++)p.lineTo(r[i][0],r[i][1]);p.closePath()}return p};
function tile(n,oct,seed){ // naadloze ruis
  const c=new OffscreenCanvas(n,n),x=c.getContext('2d'),d=x.createImageData(n,n),v=new Float32Array(n*n);let amp=1,tot=0;const R=rng(seed);
  for(const f of oct){const g=new Float32Array(f*f).map(()=>R());for(let j=0;j<n;j++)for(let i=0;i<n;i++){const a=i/n*f,b=j/n*f,i0=a|0,j0=b|0,u=a-i0,w=b-j0,s=u*u*(3-2*u),q=w*w*(3-2*w),i1=(i0+1)%f,j1=(j0+1)%f;
    v[j*n+i]+=amp*lerp(lerp(g[j0*f+i0],g[j0*f+i1],s),lerp(g[j1*f+i0],g[j1*f+i1],s),q)}tot+=amp;amp*=.62}
  for(let i=0;i<n*n;i++){const q=clamp((v[i]/tot-.5)*2.6+.5)*255;d.data[i*4]=d.data[i*4+1]=d.data[i*4+2]=q;d.data[i*4+3]=255}x.putImageData(d,0,0);return c}
async function init(){
  const im=async n=>createImageBitmap(await(await fetch('assets/'+n)).blob());
  [A.print,A.ship,A.hull,A.taler]=await Promise.all(['print.jpg','ship.png','hull.png','taler.png'].map(im));
  const f=new FontFace('Fell','url(assets/fell-sc.woff2)');await f.load();document.fonts.add(f);
  const c=await(await fetch('assets/coast.json')).json();PATHS.w=toPath(c.w);PATHS.n=toPath(c.n);
  const z=[[4.95,52.96],[5.10,52.83],[5.03,52.77],[5.11,52.77],[5.20,52.74],[5.30,52.70],[5.20,52.65],[5.07,52.63],[5.03,52.55],[5.07,52.50],[5.03,52.42],[4.98,52.38],[5.07,52.35],[5.20,52.32],[5.33,52.30],[5.40,52.26],[5.50,52.30],[5.62,52.36],[5.80,52.43],[5.88,52.53],[5.90,52.62],[5.97,52.66],[5.93,52.73],[5.81,52.79],[5.70,52.84],[5.55,52.84],[5.36,52.87],[5.40,52.95],[5.41,53.02],[5.42,53.08],[5.33,53.13],[5.1,53.03]].map(p=>PX(...p));
  PATHS.z=toPath([z]);
  const R=rng(5);
  const t=await(await fetch('timings.json')).json();WORDS=t.words;LINES=t.lines;
  NOISE=tile(1024,[6,13,29,61,127,255,511],3);
  for(let k=0;k<6;k++){const g=new OffscreenCanvas(960,960),x=g.getContext('2d'),d=x.createImageData(960,960),r=rng(90+k);for(let i=0;i<960*960;i++){const q=128+(r()+r()+r()-1.5)*92;d.data[i*4]=d.data[i*4+1]=d.data[i*4+2]=q;d.data[i*4+3]=255}x.putImageData(d,0,0);GRAIN.push(g)}
  // route
  const pts=[[4.6,53.2],[2.6,51.6],[-5.8,48.8],[-14,42],[-19.5,28],[-22,15],[-17,5],[-21,-6],[-23,-20],[-8,-32],[17,-36.2],[42,-39.5],[75,-38.5],[96,-34],[103.5,-22],[104.5,-9.5],[106.3,-6]].map(p=>PX(...p));
  ROUTE=[];for(let i=0;i<pts.length-1;i++){const p=j=>pts[clamp(j,0,pts.length-1)],[a,b,c,d]=[p(i-1),p(i),p(i+1),p(i+2)];for(let s=0;s<40;s++){const u=s/40,q=k=>.5*(2*b[k]+(c[k]-a[k])*u+(2*a[k]-5*b[k]+4*c[k]-d[k])*u*u+(3*b[k]-a[k]-3*c[k]+d[k])*u*u*u);ROUTE.push([q(0),q(1)])}}ROUTE.push(pts[pts.length-1]);
  RLEN=[0];for(let i=1;i<ROUTE.length;i++)RLEN.push(RLEN[i-1]+Math.hypot(ROUTE[i][0]-ROUTE[i-1][0],ROUTE[i][1]-ROUTE[i-1][1]));
  makeIsland();makePeople();
}
let ROUTE,RLEN,ISL=[],SURV=[],PEOPLE=[];
function blob(cx,cy,rx,ry,seed,am=.15,n=260){const R=rng(seed),h=[...Array(26)].map((_,k)=>[R()*6.28,am*(R()*.8+.3)/(1+k*.62)*(k>1?1:.75)]),o=[];
  for(let i=0;i<n;i++){const a=i/n*Math.PI*2;let q=1;h.forEach(([p,m],k)=>q+=m*Math.sin((k+2)*a+p));o.push([cx+Math.cos(a)*rx*q,cy+Math.sin(a)*ry*q])}return o}
const inside=(P,x,y)=>{let c=false;for(let i=0,j=P.length-1;i<P.length;j=i++){const[a,b]=P[i],[d,e]=P[j];if((b>y)!==(e>y)&&x<(d-a)*(y-b)/(e-b)+a)c=!c}return c};
const DARK=[-150,46];
function makeIsland(){
  ISL=[blob(0,0,560,290,21),blob(-1500,900,900,190,8,.2),blob(900,1150,300,170,4),blob(-5200,-700,1700,1050,13,.2),blob(-3700,-1900,900,700,17,.2)].map(P=>({P,path:toPath([P])}));
  const R=rng(77),P=ISL[0].P;let g=0;
  while(SURV.length<180&&g++<60000){const a=R()*6.28,q=Math.sqrt(R())*.86,x=Math.cos(a)*560*q,y=Math.sin(a)*290*q;
    if(!inside(P,x*1.08,y*1.08))continue;if(Math.hypot(x-DARK[0],y-DARK[1])<30)continue;if(SURV.some(s=>Math.hypot(s.x-x,s.y-y)<26))continue;
    SURV.push({x,y,d:R(),ph:R()*6.28,sx:x*1.25+420+R()*420,sy:y*1.3-260-R()*260,r:4.6+R()*1.8})}
}
function makePeople(){const R=rng(31),n=[190,100,20,20,11];n.forEach((c,g)=>{for(let i=0;i<c;i++){const a=i*2.39996,q=Math.sqrt(i+.5);PEOPLE.push({g,cx:Math.cos(a)*q,cy:Math.sin(a)*q,s:R(),q:R(),ph:R()*6.28})}});
  // instapvolgorde schudden
  PEOPLE.forEach(p=>{p.o=R()})}

// ---------- tekenen ----------
let X,W,H,S,CAMN; // S = pixels per kaarteenheid
const px=n=>n*W/3840/S; // schermpixels (op 4K) naar kaarteenheden
function local(o,s,f){X.save();X.translate(o[0],o[1]);X.scale(s,s);f();X.restore()}
const rgba=(r,g,b,a)=>`rgba(${r},${g},${b},${a})`;
function glow(x,y,r,a,c=[255,186,96]){if(a<=0)return;const g=X.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,rgba(...c,a));g.addColorStop(.35,rgba(...c,a*.32));g.addColorStop(1,rgba(...c,0));X.fillStyle=g;X.fillRect(x-r,y-r,2*r,2*r)}
function text(s,x,y,size,t,cue,out=1e9,o={}){ // letters verschijnen op het woord, als inkt die oplicht
  const fade=1-ss(out,out+(o.fo||.55),t);if(t<cue-.12||fade<=0)return;
  X.save();X.font=`${size}px Fell`;X.textBaseline='alphabetic';const sp=size*(o.sp??.05);const w=[...s].map(c=>X.measureText(c).width);const tot=w.reduce((a,b)=>a+b+sp,-sp);let cx=x-tot/2;
  X.translate(0,0);
  [...s].forEach((c,i)=>{const u=outC((t-(cue-.1)-i*(o.st??.022))/.34);if(u>0){X.globalAlpha=u*fade;X.shadowColor='rgba(4,8,10,.85)';X.shadowBlur=size*S*.16;X.shadowOffsetY=size*S*.02;X.fillStyle=o.col||'#f3e6c8';X.fillText(c,cx,y+(1-u)*size*.10)}cx+=w[i]+sp});X.restore()}
function table(){X.fillStyle='#0d0907';X.fillRect(CAMN.x-CAMN.w,CAMN.y-CAMN.w,CAMN.w*2,CAMN.w*2);
  if(CAMN.w>3000){X.save();X.globalAlpha=.5;const R=rng(4);for(let i=0;i<16;i++){const y=-2600+i*900;X.fillStyle=rgba(58+R()*16,36+R()*8,20,.42);X.fillRect(-6000,y,24000,880);X.strokeStyle='rgba(0,0,0,.7)';X.lineWidth=16;X.beginPath();X.moveTo(-6000,y);X.lineTo(18000,y);X.stroke();
    X.strokeStyle='rgba(14,7,3,.28)';X.lineWidth=7;for(let k=0;k<9;k++){const q=y+60+k*92+R()*30,p=R()*6;X.beginPath();for(let u=-6000;u<18000;u+=400)X.lineTo(u,q+Math.sin(u/1900+p)*26);X.stroke()}}X.restore()}}
function sheet(){const m=330;X.save();if(CAMN.w>2000){X.shadowColor='rgba(0,0,0,.9)';X.shadowBlur=260*S;X.shadowOffsetX=70*S;X.shadowOffsetY=110*S}X.fillStyle='#6f5d40';X.fillRect(-m,-m,MAPW+2*m,MAPH+2*m);X.restore();X.fillStyle='#23363b';X.fillRect(0,0,MAPW,MAPH)}
function map(t){
  X.save();X.beginPath();X.rect(0,0,MAPW,MAPH);X.clip();
  // kompaslijnen
  X.lineWidth=px(2.2);X.strokeStyle='rgba(214,190,140,.13)';X.beginPath();for(const c of [[1900,5900],[7300,6300],[1100,2700]])for(let k=0;k<32;k++){const a=k*Math.PI/16;X.moveTo(c[0],c[1]);X.lineTo(c[0]+Math.cos(a)*14000,c[1]+Math.sin(a)*14000)}X.stroke();
  const nl=CAMN.x-CAMN.w*.53>1575&&CAMN.x+CAMN.w*.53<2690&&CAMN.y+CAMN.w*.32<1200, far=CAMN.w<200;
  if(!far){const P=nl?PATHS.n:PATHS.w;X.lineJoin='round';
    for(const[w,a]of[[64,.05],[38,.07],[18,.12]]){X.lineWidth=px(w)*(nl?1.2:1);X.strokeStyle=rgba(190,205,190,a);X.stroke(P)}
    const g=X.createLinearGradient(PX(113,0)[0],0,PX(131,0)[0],0);
    X.fillStyle='#927a50';X.fill(P);
    X.save();X.beginPath();X.rect(0,0,MAPW,MAPH);X.clip();X.lineWidth=px(3.4);X.strokeStyle='rgba(30,20,10,.85)';X.stroke(P);
    X.restore();
    if(CAMN.x<5200){X.fillStyle='#23363b';X.fill(PATHS.z);X.lineWidth=px(18);X.strokeStyle='rgba(190,205,190,.08)';X.stroke(PATHS.z);X.lineWidth=px(3.4);X.strokeStyle='rgba(30,20,10,.85)';X.stroke(PATHS.z);
      X.lineWidth=px(9);X.strokeStyle='#23363b';const a=PX(4.99,52.955),b=PX(5.35,53.12);X.beginPath();X.moveTo(...a);X.quadraticCurveTo((a[0]+b[0])/2,(a[1]+b[1])/2-2,...b);X.stroke();
      X.fillStyle='#927a50';const u=PX(5.6,52.66);X.beginPath();X.ellipse(u[0],u[1],1.1,.8,0,0,7);X.fill()}
    // Australie was in 1628 nauwelijks bekend: de kaart loopt daar leeg
    if(!nl){const x0=PX(110,0)[0],y0=PX(0,-9.8)[1];const q=X.createLinearGradient(PX(115.5,0)[0],0,PX(127,0)[0],0);q.addColorStop(0,'rgba(35,54,59,0)');q.addColorStop(1,'rgba(35,54,59,1)');X.fillStyle=q;X.beginPath();X.moveTo(x0,PX(0,-12)[1]);X.lineTo(PX(129,0)[0],PX(0,-11.2)[1]);X.lineTo(PX(140,0)[0],PX(0,-9.6)[1]);X.lineTo(MAPW,PX(0,-9.6)[1]);X.lineTo(MAPW,MAPH);X.lineTo(x0,MAPH);X.fill()}
  }
  // windroos
  if(CAMN.w>1200)local([1900,5900],.8,()=>{for(let k=0;k<16;k++){const a=k*Math.PI/8,L=k%4==0?560:k%2==0?400:250;for(const s of[-1,1]){X.fillStyle=s>0?'rgba(222,196,142,.62)':'rgba(16,22,24,.7)';X.beginPath();X.moveTo(0,0);X.lineTo(Math.cos(a)*L,Math.sin(a)*L);X.lineTo(Math.cos(a+s*.2)*L*.28,Math.sin(a+s*.2)*L*.28);X.fill()}}});
  X.restore();
  if(CAMN.w>2500){X.strokeStyle='rgba(28,18,8,.8)';X.lineWidth=14;X.strokeRect(-60,-60,MAPW+120,MAPH+120);X.lineWidth=5;X.strokeRect(-20,-20,MAPW+40,MAPH+40);X.fillStyle='rgba(28,18,8,.75)';for(let i=0;i<188/5;i+=2){X.fillRect(i*300,-54,300,30);X.fillRect(i*300,MAPH+24,300,30)}}
}
function paper(){ // papierstructuur op elke zoomhoogte, overlopend tussen schalen
  X.save();X.globalCompositeOperation='overlay';const lv=Math.log2(CAMN.w/1400);const b=Math.floor(lv),f=lv-b;
  for(const[k,a]of[[b,(1-f)],[b+1,1],[b+2,f]]){const s=Math.pow(2,k)*.62,n=1024*s;X.globalAlpha=.27*a;const p=X.createPattern(NOISE,'repeat');p.setTransform(new DOMMatrix([s,0,0,s,37*k,91*k]));X.fillStyle=p;X.fillRect(CAMN.x-CAMN.w*.8,CAMN.y-CAMN.w*.6,CAMN.w*1.6,CAMN.w*1.2)}X.restore()}
function island(t){
  const cl=1-ss(120,420,CAMN.w); // dichtbij detail
  local(I,LS,()=>{
    const L=n=>n*W/3840/S/LS;
    ISL.forEach(({path,P},k)=>{const al=k?ss(29.5,31,t):1;if(al<=0)return;X.globalAlpha=al;X.lineJoin='round';
      for(let q=5;q>0;q--){X.lineWidth=q*46;X.strokeStyle=rgba(120,168,160,.055);X.stroke(path)}
      if(cl>0)for(let q=0;q<3;q++){const u=(t*.16+q/3)%1;X.lineWidth=2*(18+(1-u)*120);X.strokeStyle=rgba(214,226,212,.16*Math.sin(u*Math.PI)*cl);X.save();X.lineWidth=5;const s=1+(.05+(1-u)*.13);const c=k?[P.reduce((a,p)=>a+p[0],0)/P.length,P.reduce((a,p)=>a+p[1],0)/P.length]:[0,0];X.translate(c[0]*(1-s),c[1]*(1-s));X.scale(s,s);X.stroke(path);X.restore()}
      const g=X.createRadialGradient(P[0][0]-500,-100,60,0,0,k?5000:640);g.addColorStop(0,'#a88f63');g.addColorStop(1,'#6d5a3b');X.fillStyle=k?'#7d6845':g;X.fill(path);
      X.lineWidth=Math.max(5,L(3));X.strokeStyle='rgba(236,220,180,.55)';X.stroke(path);X.globalAlpha=1});
    if(cl>0){X.save();X.globalAlpha=cl;X.clip(ISL[0].path);const R=rng(9);
      for(let i=0;i<420;i++){const a=R()*6.28,q=Math.sqrt(R()),x=Math.cos(a)*600*q,y=Math.sin(a)*320*q,r=2+R()*R()*9;X.fillStyle=R()<.5?'rgba(52,40,24,.30)':'rgba(232,214,172,.22)';X.beginPath();X.ellipse(x,y,r*1.5,r,R()*3,0,7);X.fill()}
      X.strokeStyle='rgba(50,38,22,.22)';X.lineWidth=2.4;for(let k=1;k<4;k++){X.save();X.scale(1-k*.17,1-k*.17);X.stroke(ISL[0].path);X.restore()}X.restore();
      // rif
      const Q=rng(12);for(let i=0;i<120;i++){const u=i/120,x=700+u*1000+Q()*70,y=-820+Math.sin(u*3)*190+Q()*110-u*40,r=8+Q()*26;X.fillStyle=rgba(150,186,172,.12*cl);X.beginPath();X.ellipse(x,y,r*1.6,r,.3,0,7);X.fill()}
      for(let i=0;i<4;i++){X.strokeStyle=rgba(230,238,226,(.20-.03*i)*cl*(.8+.2*Math.sin(t*1.3+i)));X.lineWidth=7;X.beginPath();for(let u=0;u<=1;u+=.02)X.lineTo(690+u*1040,-740+Math.sin(u*3)*190+i*34+Math.sin(u*34+i*2+t*1.1)*10);X.stroke()}}
  })}
function dot(x,y,r,a,b=1){if(a<=0)return;X.globalCompositeOperation='lighter';glow(x,y,r*5.2,.34*a*b);X.globalCompositeOperation='source-over';X.globalAlpha=a;X.fillStyle=b>.5?'#ffe3ae':'#c79a5c';X.beginPath();X.arc(x,y,r,0,7);X.fill();X.globalAlpha=1}
function veil(a){if(a>0){X.fillStyle=rgba(5,10,13,a);X.fillRect(CAMN.x-CAMN.w,CAMN.y-CAMN.w,CAMN.w*2,CAMN.w*2)}}
function wreck(t){const lit=env(t,14.55,15.3,.7,1.0);local(isl(1130,-690),LS,()=>{X.rotate(-.24);const w=760,h=w*A.hull.height/A.hull.width;
    glow(0,40,760,.34*lit,[206,226,214]);
    X.lineCap='round';X.strokeStyle='#15110c';X.lineWidth=17;X.beginPath();X.moveTo(-60,20);X.lineTo(-30,-250);X.lineTo(-44,-262);X.moveTo(130,30);X.lineTo(250,-150);X.stroke();X.lineWidth=8;X.beginPath();X.moveTo(-190,-150);X.lineTo(110,-205);X.moveTo(-30,-250);X.lineTo(-290,20);X.moveTo(-36,-200);X.lineTo(300,60);X.stroke();
    X.shadowColor='rgba(0,0,0,.7)';X.shadowBlur=30*S*LS;X.shadowOffsetY=14*S*LS;X.drawImage(A.hull,-w/2,-h/2,w,h);X.shadowColor='transparent';
    X.globalCompositeOperation='source-atop';X.globalCompositeOperation='source-over';X.globalAlpha=1;
    X.fillStyle='rgba(190,214,204,.30)';for(let i=0;i<26;i++){const R=rng(i+50);X.beginPath();X.ellipse(-380+i*30,120+R()*34+Math.sin(t*1.6+i)*7,34+R()*30,11+R()*9,0,0,7);X.fill()}})}
function bottle(t){const land=25.62,u=clamp((t-(land-.55))/.55);if(u<=0)return;const e=u*u,z=(1-e),im=t>land?Math.exp(-(t-land)*7)*Math.sin((t-land)*30)*.012:0;
  local(isl(DARK[0],DARK[1]),LS,()=>{
    // schaduw groeit over het eiland
    const g=ss(26.7,29.2,t),len=lerp(250,1050,g);X.save();X.globalAlpha=e;const q=X.createLinearGradient(0,0,len,-len*.10);q.addColorStop(0,'rgba(2,4,6,.86)');q.addColorStop(.7,`rgba(2,4,6,${.45+.33*g})`);q.addColorStop(1,'rgba(2,4,6,0)');X.fillStyle=q;
    X.filter=`blur(${lerp(5,15,g)*S*LS}px)`;const o2=lerp(80,205,g),sl=-len*.10;X.beginPath();X.moveTo(-70,6);X.bezierCurveTo(-60,36,40,42,80,30);X.lineTo(len*.60,sl*.6+o2*.62);X.bezierCurveTo(len*.74,sl*.74+o2*.66,len*.76,sl*.8+o2*.26,len*.85,sl*.85+o2*.24);X.lineTo(len,sl+o2*.26);X.lineTo(len,sl-o2*.26);X.lineTo(len*.85,sl*.85-o2*.24);X.bezierCurveTo(len*.76,sl*.8-o2*.26,len*.74,sl*.74-o2*.66,len*.60,sl*.6-o2*.62);X.lineTo(60,-24);X.closePath();X.fill();X.restore();
    X.save();X.globalAlpha=clamp(u*3);X.translate(-40*z,-420*z);const k=1+.5*z+im;X.scale(k,k*(1-im));
    const b=new Path2D('M-74,0 C-80,-4 -82,-14 -82,-30 L-82,-196 C-82,-236 -34,-240 -30,-268 L-30,-300 L-42,-304 L-42,-322 L42,-322 L42,-304 L30,-300 L30,-268 C34,-240 82,-236 82,-196 L82,-30 C82,-14 80,-4 74,0 C40,10 -40,10 -74,0Z');
    X.shadowColor='rgba(0,0,0,.6)';X.shadowBlur=40*S*LS;const l=X.createLinearGradient(-82,0,82,0);l.addColorStop(0,'#33483a');l.addColorStop(.16,'#6d8a62');l.addColorStop(.3,'#24392c');l.addColorStop(.72,'#0c1712');l.addColorStop(.93,'#2c4334');l.addColorStop(1,'#0a120e');X.fillStyle=l;X.fill(b);X.shadowColor='transparent';
    X.save();X.clip(b);const v=X.createLinearGradient(0,-170,0,10);v.addColorStop(0,'rgba(10,6,4,.15)');v.addColorStop(.06,'rgba(8,4,3,.78)');v.addColorStop(1,'rgba(4,2,2,.92)');X.fillStyle=v;const lq=new Path2D('M-73,-170 C-40,-162 40,-162 73,-170 L73,-30 C72,-14 66,-10 58,-8 C30,-1 -30,-1 -58,-8 C-66,-10 -72,-14 -73,-30Z');X.fill(lq);
    const sd=X.createLinearGradient(-73,0,73,0);sd.addColorStop(0,'rgba(120,70,30,.42)');sd.addColorStop(.14,'rgba(60,30,14,.12)');sd.addColorStop(.7,'rgba(0,0,0,0)');sd.addColorStop(1,'rgba(190,104,44,.46)');X.fillStyle=sd;X.fill(lq);
    X.fillStyle='rgba(118,74,38,.55)';X.beginPath();X.ellipse(0,-170,73,7,0,0,7);X.fill();X.fillStyle='rgba(12,6,3,.6)';X.beginPath();X.ellipse(0,-170,64,4.6,0,0,7);X.fill();
    const wg=X.createLinearGradient(0,-300,0,-200);wg.addColorStop(0,'rgba(160,190,140,.30)');wg.addColorStop(1,'rgba(160,190,140,0)');X.fillStyle=wg;X.fillRect(-14,-300,9,100);
    X.filter=`blur(${2.2*S*LS}px)`;X.fillStyle='rgba(236,246,214,.55)';X.beginPath();X.ellipse(-59,-118,4.5,70,0,0,7);X.fill();X.fillStyle='rgba(255,206,140,.34)';X.beginPath();X.ellipse(66,-112,3,64,0,0,7);X.fill();X.fillStyle='rgba(240,250,220,.40)';X.beginPath();X.ellipse(-43,-224,22,4,-.72,0,7);X.fill();X.filter='none';X.restore();
    const c=X.createLinearGradient(-26,0,26,0);c.addColorStop(0,'#b08a58');c.addColorStop(.5,'#8a6539');c.addColorStop(1,'#4d3419');X.fillStyle=c;X.beginPath();X.roundRect(-26,-356,52,38,6);X.fill();
    X.lineWidth=2.4;X.strokeStyle='rgba(208,226,190,.4)';X.stroke(b);X.restore()})}
function survivors(t){const D=env(t,18.4,23.9,1.1,1.0);local(I,LS,()=>{const g=ss(26.9,29.2,t);
    for(const s of SURV){const a=10.35+s.d*2.7,u=smooth((t-a)/1.5);if(u<=0)continue;const x=lerp(s.sx,s.x,u)+Math.sin(t*.7+s.ph)*1.6,y=lerp(s.sy,s.y,u)+Math.cos(t*.6+s.ph)*1.4;
      const calm=ss(15.6,17,t),fl=1-(1-calm*.6)*.22*(.5+.5*Math.sin(t*3.1+s.ph*3));
      const dx=s.x-DARK[0],dy=s.y-DARK[1]+dx*.10;const sh=g*(dx>0&&Math.abs(dy)<lerp(40,135,clamp(dx/620))?1:0)*ss(0,1,(g*1.25*1000-dx)/220);
      dot(x,y,s.r*(1+.1*calm),clamp(u*2)*fl*(1-.62*D)*(1-.86*sh),1-.5*D-.4*sh)}
    // het ene puntje dat zwart wordt
    const cue=word(7,'dangerous'),u=smooth((t-10.4)/1.4),k=ss(cue-.12,cue+.55,t);if(u>0&&t<26){const x=DARK[0],y=DARK[1];if(k<1)dot(x,y,6,(1-k)*u);
      if(k>0){X.globalAlpha=k;const q=X.createRadialGradient(x,y,4,x,y,74+6*Math.sin(t*2));q.addColorStop(0,'rgba(0,0,0,.96)');q.addColorStop(.4,'rgba(0,0,0,.6)');q.addColorStop(1,'rgba(0,0,0,0)');X.fillStyle=q;X.fillRect(x-90,y-90,180,180);X.fillStyle='#020202';X.beginPath();X.arc(x,y,lerp(6,13,k),0,7);X.fill();X.lineWidth=1.6;X.strokeStyle='rgba(226,120,70,.85)';X.stroke();X.globalAlpha=1}}
  })}
function drop(t,cue,o,rot,h,f,D=.62){const u=clamp((t-(cue-D))/D);if(u<=0)return;const e=u*u*(3-2*u)*.35+u*u*u*.65,z=1-e,b=t>cue?Math.exp(-(t-cue)*8)*Math.sin((t-cue)*26)*.006:0;
  X.save();X.translate(o[0]-z*h*.12,o[1]-z*h*.5);X.rotate(rot+z*.10);X.scale(1+z*.42+b,1+z*.42+b);X.globalAlpha=clamp(u*3.2);X.shadowColor=rgba(0,0,0,.78-.3*z);X.shadowBlur=(h*.035+z*h*.22)*S;X.shadowOffsetX=(h*.012+z*h*.22)*S;X.shadowOffsetY=(h*.022+z*h*.30)*S;f();X.restore()}
const PO=at(T,-112,-480);
function print(t){drop(t,word(12,'ship'),PO,-.035,190,()=>{const w=304,h=w*A.print.height/A.print.width;X.fillStyle='#d9cdb0';X.fillRect(-w/2,-h/2,w,h);X.shadowColor='transparent';X.drawImage(A.print,-w/2,-h/2,w,h);X.globalCompositeOperation='multiply';X.fillStyle='#efe0c2';X.fillRect(-w/2,-h/2,w,h);X.globalCompositeOperation='source-over'},.95)}
function route(t){const a=43.0,b=47.2;if(t<a)return;const u=ss(a,b,t)*RLEN[RLEN.length-1],al=1-.55*ss(50,51.5,t);X.save();X.globalAlpha=al;X.lineCap='round';X.lineJoin='round';const p=new Path2D();let hx,hy;for(let i=0;i<ROUTE.length&&RLEN[i]<=u;i++){p.lineTo(...ROUTE[i]);[hx,hy]=ROUTE[i]}
  const w=Math.min(CAMN.w,14000);X.lineWidth=w*.0095;X.strokeStyle='rgba(255,170,80,.15)';X.stroke(p);X.lineWidth=w*.0036;X.strokeStyle='#f3bd74';X.stroke(p);if(hx&&t<50){X.globalCompositeOperation='lighter';glow(hx,hy,w*.035,.8*(1-ss(48.9,50,t)))}X.restore();
  const j=ss(47.0,47.6,t)*(1-ss(50.3,51.2,t));if(j>0){X.save();X.globalCompositeOperation='lighter';glow(...J,520+30*Math.sin(t*3),.75*j);X.restore();X.fillStyle=rgba(255,232,186,j);X.beginPath();X.arc(...J,62,0,7);X.fill()}}
const SHO=at(T,-92,-8);
function boardShip(t){const a=ss(49.4,50.6,t);if(a<=0)return;const dim=ss(53.3,54.2,t);const h=138,w=h*A.ship.width/A.ship.height;X.save();X.translate(SHO[0],SHO[1]+Math.sin(t*1.1)*.7);X.rotate(Math.sin(t*.9)*.008);X.globalAlpha=a;X.shadowColor='rgba(0,0,0,.75)';X.shadowBlur=9*S;X.shadowOffsetX=4*S;X.shadowOffsetY=6*S;X.drawImage(A.ship,-w/2,-h/2,w,h);X.shadowColor='transparent';X.restore();
  X.save();X.globalCompositeOperation='lighter';glow(SHO[0]-4,SHO[1]+44,70,.42*ss(50.6,53,t)*(1-.7*dim));X.restore()}
const GC=[[-118,0,2.55],[-38,0,2.55],[22,0,2.9],[66,0,2.9],[106,0,3.1]];
function people(t){if(t<50)return;const c=['sailors','soldiers','merchants','women','children'].map(w=>word(17,w));const off=ss(57.9,59.0,t);if(off>=1)return;
  for(const p of PEOPLE){const s=50.25+p.o*2.35,u=smooth((t-s)/1.05);if(u<=0)continue;const x0=T[0]+14+p.s*34,y0=T[1]-4+p.q*66,hx=SHO[0]-44+p.s*82,hy=SHO[1]+44+p.q*13+(p.s-.5)*5;
    const arc=Math.sin(u*Math.PI)*-(16+p.q*22);let x=lerp(x0,hx,u),y=lerp(y0,hy,u)+arc;
    const g=c[p.g]-.62+p.o*.30,v=smooth((t-g)/.62),G=GC[p.g],gx=T[0]-120+G[0]+p.cx*G[2],gy=T[1]-188+p.cy*G[2];x=lerp(x,gx,v)+Math.sin(v*Math.PI)*(p.q-.5)*26;y=lerp(y,gy,v);
    const old=v>=1?1-.42*ss(0,.5,t-(c[p.g+1]??99)):1;dot(x,y,1.02,clamp(u*3)*(1-off)*old*(.86+.14*Math.sin(t*3+p.ph)))}}
function chest(x,y,w,open,t){local([x,y],w/100,()=>{ // vooraanzicht, 100 breed
    X.save();X.shadowColor='rgba(0,0,0,.8)';X.shadowBlur=14*S*w/100;X.shadowOffsetY=7*S*w/100;X.shadowOffsetX=4*S*w/100;X.fillStyle='#2c1a0d';X.beginPath();X.roundRect(-50,-34,100,62,3);X.fill();X.restore();
    const wood=(p,a,b)=>{const g=X.createLinearGradient(0,a,0,b);g.addColorStop(0,'#6e5136');g.addColorStop(.5,'#4a3320');g.addColorStop(1,'#24170d');X.fillStyle=g;X.fill(p)};
    const iron=X.createLinearGradient(-50,0,50,0);iron.addColorStop(0,'#45423c');iron.addColorStop(.3,'#7b756b');iron.addColorStop(1,'#35322d');
    // deksel
    X.save();X.translate(0,-30);if(open>0){const k=1-open*1.0;const inn=new Path2D();inn.roundRect(-49,-30*open-4,98,30*open+6,3);X.fillStyle='#1d1008';X.fill(inn);X.strokeStyle='#6d6a62';X.lineWidth=2;X.stroke(inn);X.scale(1,Math.max(.001,k))}
    const lid=new Path2D('M-51,2 L-51,-12 C-46,-26 46,-26 51,-12 L51,2Z');if(open<.98){wood(lid,-26,2);X.strokeStyle=iron;X.lineWidth=5;for(const q of[-32,32]){X.beginPath();X.moveTo(q,2);X.lineTo(q*.98,-21);X.stroke()}X.lineWidth=2;X.strokeStyle='rgba(18,9,3,.8)';X.stroke(lid)}X.restore();
    if(open>0){X.save();X.beginPath();X.rect(-47,-30-26*open,94,29+26*open);X.clip();const R=rng(3);for(let i=0;i<150;i++){const cx=-43+R()*86,cy=-27-R()*16*(1-Math.pow(cx/52,2))*open,r=4.6;const s=R();X.fillStyle=`rgb(${120+s*110|0},${116+s*106|0},${106+s*98|0})`;X.beginPath();X.ellipse(cx,cy+6,r,r*.55,(s-.5),0,7);X.fill();X.strokeStyle='rgba(30,26,20,.55)';X.lineWidth=.5;X.stroke()}X.restore();X.save();X.globalCompositeOperation='lighter';glow(0,-36,78,.42*open,[255,226,176]);X.restore()}
    const body=new Path2D('M-50,-28 L50,-28 L48,28 L-48,28Z');wood(body,-28,28);{const r=rng(x*7|0);X.save();X.clip(body);X.lineWidth=.5;for(let k=0;k<26;k++){const q=-27+r()*54;X.strokeStyle=r()<.6?'rgba(18,9,4,.42)':'rgba(190,150,100,.16)';X.beginPath();X.moveTo(-50,q);X.bezierCurveTo(-20,q+r()*3-1.5,20,q+r()*3-1.5,50,q+r()*2-1);X.stroke()}X.restore()}X.strokeStyle='rgba(22,11,4,.6)';X.lineWidth=1;for(const q of[-9,10]){X.beginPath();X.moveTo(-49,q);X.lineTo(49,q);X.stroke()}
    X.strokeStyle=iron;X.lineWidth=5;for(const q of[-32,32]){X.beginPath();X.moveTo(q,-28);X.lineTo(q,28);X.stroke()}X.lineWidth=3;X.beginPath();X.moveTo(-50,-27);X.lineTo(50,-27);X.stroke();
    X.fillStyle=iron;X.beginPath();X.roundRect(-8,-24,16,19,2);X.fill();X.fillStyle='#0d0a07';X.beginPath();X.arc(0,-16,2.4,0,7);X.fill();X.fillRect(-1,-16,2,6);
    X.lineWidth=1.4;X.strokeStyle='rgba(16,8,3,.85)';X.stroke(body)})}
const CO=at(T,-90,-280);
function chests(t){if(t<57.5)return;const focus=ss(60.7,61.4,t);for(let i=0;i<12;i++){const r=i/6|0,q=i%6,s=57.55+q*.10+r*.12,u=smooth((t-s)/1.0);if(u<=0)continue;const x=CO[0]+(q-2.5)*39+(1-u)*-210,y=CO[1]+r*32;const m=i===8;const k=m?1:1-.72*focus;X.globalAlpha=clamp(u*2);X.save();chest(x,y,33,m?ss(60.95,61.55,t):0,t);X.restore();X.globalAlpha=1;if(!m&&focus>0){X.fillStyle=rgba(5,10,13,.62*focus);X.beginPath();X.roundRect(x-18,y-15.5,36,26,2);X.fill()}}
  const cue=word(19,'fortune'),o=[CO[0]+(8%6-2.5)*39+34,CO[1]+24];drop(t,cue,o,.12,44,()=>{const d=46;const q=d*A.taler.height/A.taler.width;X.drawImage(A.taler,-d/2,-q/2,d,q);X.shadowColor='transparent';X.globalAlpha*=.38;X.globalCompositeOperation='screen';X.drawImage(A.taler,-d/2,-q/2,d,q)});
  if(t>cue){const g=clamp((t-cue)/1.3);if(g<1){X.save();X.beginPath();X.arc(o[0],o[1],21.5,0,7);X.clip();X.globalCompositeOperation='lighter';const sx=o[0]-34+g*68;const q=X.createLinearGradient(sx-8,o[1]-5,sx+8,o[1]+5);q.addColorStop(0,'rgba(255,240,210,0)');q.addColorStop(.5,`rgba(255,240,210,${.42*Math.sin(g*Math.PI)})`);q.addColorStop(1,'rgba(255,240,210,0)');X.fillStyle=q;X.fillRect(o[0]-30,o[1]-30,60,60);X.restore()}}}

function scene(ctx,w,h,t,c){X=ctx;W=w;H=h;CAMN=c;S=w/c.w;
  X.setTransform(1,0,0,1,0,0);X.globalAlpha=1;X.globalCompositeOperation='source-over';X.filter='none';X.shadowColor='transparent';
  X.translate(w/2,h/2);X.rotate(c.r);X.scale(S,S);X.translate(-c.x,-c.y);
  table();sheet();map(t);
  if(c.x>7000||c.w>3000)island(t);
  paper();
  route(t);
  if(t<33&&c.w<2500){ // eilandscène
    if(t<4){const u=env(t,word(2,'speck')+.1,5.2,.35,1.2);X.save();X.globalCompositeOperation='lighter';glow(...I,c.w*.075,.7*u*ss(120,420,c.w));X.restore()}
    const lit=env(t,14.55,15.3,.7,1);veil(.50*env(t,12.6,30,2.8,1.2));if(t>9.5&&t<22)wreck(t);
    veil(.16*env(t,18.5,24.6,1,.8)+.30*env(t,28.6,40,1.4));
    if(lit>0){X.save();X.beginPath();X.rect(c.x-c.w,c.y-c.w,c.w*2,c.w*2);X.restore()}
    survivors(t);bottle(t);
    if(lit>0){const b=isl(0,0);const g=X.createRadialGradient(...b,2,...b,26);g.addColorStop(0,rgba(5,10,13,.55*lit));g.addColorStop(.7,rgba(5,10,13,.5*lit));g.addColorStop(1,'rgba(5,10,13,0)');X.fillStyle=g;X.fillRect(b[0]-28,b[1]-28,56,56)}
  }
  text('JUNE 1629',I[0]-262,I[1]+30,84,t,word(1,'june')+.12,2.95,{st:.035,fo:.8});
  {const q=isl(215,-352);text('WHO LIVES?',q[0],q[1],4.9,t,word(10,'lives'),30.3,{fo:.6})}
  // Nederland
  if(c.x<4500||c.w>3000){
    const nl=env(t,33.9,37.2,.9,1.0);if(nl>0){X.save();X.globalCompositeOperation='lighter';glow(...at(T,20,40),190,.30*nl);X.restore()}
    text('THE NETHERLANDS',T[0]-55,T[1]-62,37,t,word(11,'netherlands'),37.0,{st:.016,sp:.03});
    veil(.34*env(t,38.6,39.9,.8,.6));
    print(t);
    veil(.42*env(t,40.5,42.1,.7,.8));
    text('BATAVIA',T[0]-165,T[1]-632,62,t,word(13,'batavia'),42.4,{st:.035});
    veil(.30*env(t,51,52.9,1,.7)+.46*env(t,54,57.5,.8,.6)*(t<57.9?1:0));
    if(t>49)boardShip2(t);
    people(t);
    text('341',T[0]-196,T[1]-22,74,t,word(16,'341')||51.17,53.2,{st:.07,sp:.02});
    veil(.40*env(t,58.4,99,.7));
    chests(t);
    text('12 CHESTS',CO[0],CO[1]-32,38,t,word(18,'12'),60.6,{st:.022});
  }
  text('JAKARTA',PX(75.5,0)[0],PX(0,-21)[1],610,t,word(15,'jakarta'),49.45,{st:.03,fo:.7});
}
function boardShip2(t){boardShip(t);const d=.62*ss(53.3,54.2,t);if(d>0){const g=X.createRadialGradient(SHO[0],SHO[1],20,SHO[0],SHO[1],100);g.addColorStop(0,rgba(5,10,13,d));g.addColorStop(.75,rgba(5,10,13,d));g.addColorStop(1,'rgba(5,10,13,0)');X.fillStyle=g;X.fillRect(SHO[0]-100,SHO[1]-100,200,200)}}

// ---------- frame: bewegingsonscherpte + afwerking ----------
let CA,CB,CS;
const FPS=30, DUR=63.5;
function speed(t){const a=camera(t-.25/FPS),b=camera(t+.25/FPS);const s=3840/a.w;return Math.hypot((b.x-a.x)*s,(b.y-a.y)*s)+Math.abs(Math.log(b.w/a.w))*1500+Math.abs(b.r-a.r)*1500}
function renderAt(t,out){const w=out.width,h=out.height,o=out.getContext('2d');
  if(!CA||CA.width!==w){CA=new OffscreenCanvas(w,h);CB=new OffscreenCanvas(w,h);CS=new OffscreenCanvas(w>>3,h>>3)}
  const a=CA.getContext('2d'),b=CB.getContext('2d');const v=speed(t),n=v<2.5?1:Math.min(18,Math.ceil(v/6)+1);
  for(let i=0;i<n;i++){const tt=t+(n>1?(i/(n-1)-.5)*.5/FPS:0);scene(a,w,h,tt,camera(tt));b.globalAlpha=1/(i+1);b.drawImage(CA,0,0)}b.globalAlpha=1;
  o.setTransform(1,0,0,1,0,0);o.globalCompositeOperation='source-over';o.globalAlpha=1;o.drawImage(CB,0,0);
  // zachte gloed
  const s=CS.getContext('2d');s.globalCompositeOperation='source-over';s.filter=`blur(${w/8*.012}px)`;s.drawImage(CB,0,0,CS.width,CS.height);s.filter='none';s.globalCompositeOperation='multiply';s.drawImage(CS,0,0);
  o.globalCompositeOperation='screen';o.globalAlpha=.55;o.imageSmoothingQuality='high';o.drawImage(CS,0,0,w,h);o.globalAlpha=1;
  // kaarslicht en vignet
  const open=1-ss(3,6.5,t),fl=1+.018*Math.sin(t*5.1)+.012*Math.sin(t*8.7+1);const cx=w*(.5+.03*Math.sin(t*.31)+.0*open),cy=h*(.47+.03*Math.sin(t*.23+1));
  o.globalCompositeOperation='multiply';let g=o.createRadialGradient(cx,cy,h*.12,cx,cy,w*.64*fl);g.addColorStop(0,'rgb(255,244,226)');g.addColorStop(.42,'rgb(232,220,204)');g.addColorStop(.72,'rgb(142,138,138)');g.addColorStop(1,'rgb(42,46,54)');o.fillStyle=g;o.fillRect(0,0,w,h);
  o.globalCompositeOperation='soft-light';g=o.createRadialGradient(cx,cy,0,cx,cy,w*.5);g.addColorStop(0,'rgba(255,190,110,.34)');g.addColorStop(1,'rgba(40,70,90,.18)');o.fillStyle=g;o.fillRect(0,0,w,h);
  // korrel
  const fr=Math.round(t*FPS),r=rng(fr*7+1),G=GRAIN[fr%GRAIN.length];o.globalCompositeOperation='overlay';o.globalAlpha=.15;const p=o.createPattern(G,'repeat');const gs=w/3840*1.5;p.setTransform(new DOMMatrix([gs,0,0,gs,r()*900,r()*900]));o.fillStyle=p;o.fillRect(0,0,w,h);
  o.globalAlpha=1;o.globalCompositeOperation='source-over';
  const bl=Math.max(1-ss(-.1,1.1,t),ss(DUR-.75,DUR-.05,t));if(bl>0){o.fillStyle=`rgba(0,0,0,${bl})`;o.fillRect(0,0,w,h)}
}
