// Thumbnails in de stijl van de film. Tekent met dezelfde wereld en portretten als scene.js/acts.js.
const TW=1920,TH=1080;
function world(ctx,w,h,t,c,f){X=ctx;W=w;H=h;CAMN=c;SWC=c;TS=t;S=w/c.w;X.setTransform(1,0,0,1,0,0);X.globalAlpha=1;X.globalCompositeOperation='source-over';X.filter='none';noSh();X.translate(w/2,h/2);X.rotate(c.r||0);X.scale(S,S);X.translate(-c.x,-c.y);table();sheet();map(t);island(t);paper();if(f)f()}
function screen(w,h,f){X.setTransform(1,0,0,1,0,0);S=w/TW;X.scale(S,S);X.globalAlpha=1;X.globalCompositeOperation='source-over';noSh();f()}
function big(s,x,y,size,col,o={}){X.save();X.translate(x,y);X.rotate(o.rot||0);X.font=`${size}px Fell`;X.textAlign=o.al||'left';X.textBaseline='alphabetic';X.lineJoin='round';if('letterSpacing' in X)X.letterSpacing=(o.ls??.01)*size*1+'px';
  X.shadowColor='rgba(0,0,0,.95)';X.shadowBlur=size*.22*S;X.shadowOffsetY=size*.03*S;X.strokeStyle='#070605';X.lineWidth=size*.16;X.strokeText(s,0,0);noSh();
  X.strokeStyle=col;X.lineWidth=size*.035;X.strokeText(s,0,0);X.fillStyle=col;X.fillText(s,0,0);X.restore()}
const lin=(x0,y0,x1,y1,...c)=>{const g=X.createLinearGradient(x0,y0,x1,y1);c.forEach((q,i)=>g.addColorStop(i/(c.length-1),q));X.fillStyle=g;X.fillRect(0,0,TW,TH)};
function finish(out,src,o={}){const w=out.width,h=out.height,g=out.getContext('2d');g.filter=`contrast(${o.con||1.05}) saturate(${o.sat||1.08}) brightness(${o.br||1.1})`;g.drawImage(src,0,0);g.filter='none';
  const s=new OffscreenCanvas(w>>3,h>>3),q=s.getContext('2d');q.filter=`blur(${w/8*.012}px)`;q.drawImage(src,0,0,s.width,s.height);q.filter='none';q.globalCompositeOperation='multiply';q.drawImage(s,0,0);g.globalCompositeOperation='screen';g.globalAlpha=.45;g.imageSmoothingQuality='high';g.drawImage(s,0,0,w,h);g.globalAlpha=1;
  g.globalCompositeOperation='multiply';const v=g.createRadialGradient(w*.5,h*.5,h*.45,w*.5,h*.5,w*.66);v.addColorStop(0,'#fff');v.addColorStop(1,'#6a6c74');g.fillStyle=v;g.fillRect(0,0,w,h);
  g.globalCompositeOperation='overlay';g.globalAlpha=o.grain??.10;g.fillStyle=g.createPattern(GRAIN[0],'repeat');g.fillRect(0,0,w,h);g.globalAlpha=1;g.globalCompositeOperation='source-over'}
const CREAM='#fbeccb',RED='#ff5232';
function oval(k,cx,cy,h,z,dx,dy,o={}){ // de gouden lijst uit de film, met het portret ver ingezoomd
  const b=h/2,q=b*.82,f=h*.038;X.save();X.translate(cx,cy);X.rotate(o.rot||0);sh(1,90,o.sx??-.25,.35,.95);X.fillStyle='#140c06';ell(0,0,q+f,b+f);X.fill();noSh();
  X.fillStyle=lg(-q,-b,q,b,'#c08a42','#ffe6ab','#7a5526','#ebc27a','#4a2f13');ell(0,0,q+f,b+f);X.fill();X.fillStyle='#22150a';ell(0,0,q+f*.62,b+f*.62);X.fill();X.fillStyle=lg(-q,b,q,-b,'#9a7036','#ffe9b8','#6a4820');ell(0,0,q+f*.26,b+f*.26);X.fill();
  ell(0,0,q,b);X.clip();const H1=h*z,W1=H1*.8;X.filter=`contrast(${o.con||1.14}) saturate(${o.sat||1.12}) brightness(${o.br||1.18})`;X.drawImage(FACE[k][0],-W1/2+dx*h,-H1/2+dy*h,W1,H1);X.filter='none';
  const fill=(c,m)=>{X.globalCompositeOperation=m;X.fillStyle=c;X.fillRect(-b,-b,2*b,2*b);X.globalCompositeOperation='source-over'};
  if(o.tint)fill(o.tint,'soft-light');
  if(o.side)fill(o.side<0?lg(-q*.35,-b*.1,q*.95,b*.12,'#ffffff','#b9b0a8','#4a4442','#201d1d'):lg(q*.35,-b*.1,-q*.95,b*.12,'#ffffff','#c9c0b8','#5a5452','#2a2726'),'multiply');
  fill(rg(0,0,b*.5,b*1.02,'rgba(0,0,0,0)','rgba(0,0,0,.18)','rgba(0,0,0,.72)'),'source-over');X.restore()}
const FING=[-.52,-.25,.0,.25,.52];
const THUMBS={
  // A: hij beslist wie er leeft. Zijn schaduw valt als een hand over het eiland en dooft de lichtjes
  a(ctx,w,h){const cw=80,c={x:I[0]+cw*.232,y:I[1]-cw*.145,w:cw,r:-.02};world(ctx,w,h,284,c,()=>{
      const M=X.getTransform(),L0=new OffscreenCanvas(w,h);L0.getContext('2d').drawImage(ctx.canvas,0,0);X.setTransform(1,0,0,1,0,0);X.filter=`blur(${w*.0011}px) saturate(1.05)`;X.drawImage(L0,0,0);X.filter='none';X.fillStyle='rgba(4,8,11,.16)';X.fillRect(0,0,w,h);X.setTransform(M);
      loc(I,LS,()=>{const src=[640,-30];SURV.forEach((s,i)=>{if(i%2)return;const dx=src[0]-s.x,dy=s.y-src[1],a=Math.atan2(dy,dx),f=Math.min(...FING.map(q=>Math.abs(a-q)));if(f>=.105+s.r*2.2/Math.hypot(dx,dy)-.02&&s.x>-470)dot(s.x,s.y,s.r*3.4,1)});
        X.save();X.filter=`blur(${9*S*LS}px)`;for(const q of FING){const L=1010-Math.abs(q)*420;X.save();X.translate(src[0]+110,src[1]);X.rotate(-q);X.fillStyle='rgba(3,4,5,.93)';X.beginPath();X.moveTo(0,-66);X.quadraticCurveTo(-L*.72,-74,-L,0);X.quadraticCurveTo(-L*.72,74,0,66);X.fill();X.restore()}X.restore()})});
    screen(w,h,()=>{lin(TW*.40,0,TW*.62,0,'rgba(4,6,8,0)','rgba(4,6,8,.80)');lin(0,0,0,TH*.55,'rgba(4,7,9,.60)','rgba(4,7,9,0)');
      oval('cor',1448,545,1190,1.42,-.015,.085,{side:-1,br:1.22});
      big('WHO',56,264,250,CREAM);big('LIVES?',56,492,250,RED)})},
  // B: de moordenaar tegenover de soldaat die weigerde
  b(ctx,w,h){world(ctx,w,h,284,{x:I[0],y:I[1]+4,w:60,r:.02});
    screen(w,h,()=>{X.fillStyle='rgba(4,6,8,.66)';X.fillRect(0,0,TW,TH);add(()=>{glow(480,400,900,.42,[200,34,16]);glow(1440,400,900,.36,[255,180,96])});
      oval('cor',500,400,900,1.40,-.015,.08,{side:-1,tint:'rgba(214,30,8,.55)',br:1.12,sx:.1,rot:-.03});oval('hay',1420,400,900,1.34,.0,.035,{side:0,br:1.2,con:1.1,sx:.1,rot:.03});
      lin(0,TH*.62,0,TH*.96,'rgba(4,6,8,0)','rgba(4,6,8,.92)');big('ONE',64,988,212,RED);big('REFUSED',622,988,212,CREAM)})},
  // C: de storm (The Gust, Willem van de Velde de Jonge) met ironische tekst
  c(ctx,w,h){world(ctx,w,h,284,{x:I[0],y:I[1],w:70});
    screen(w,h,()=>{const k=TW/A.gust.width,gw=TW,gh=A.gust.height*k,gx=150,gy=-918;X.filter='contrast(1.22) saturate(1.25) brightness(.98)';X.drawImage(A.gust,gx,gy,gw,gh);X.save();X.translate(gx+1,0);X.scale(-1,1);X.drawImage(A.gust,0,gy,gw,gh);X.restore();X.filter='none';
      X.save();X.globalCompositeOperation='soft-light';lin(0,0,0,TH,'rgba(20,60,80,.75)','rgba(10,40,54,.55)');X.restore();
      lin(0,0,TW*.62,0,'rgba(3,6,9,.80)','rgba(3,6,9,.42)','rgba(3,6,9,0)');lin(0,TH*.7,0,TH,'rgba(3,6,9,0)','rgba(3,6,9,.55)');
      big('THE',70,270,200,CREAM);big('EASY',62,560,330,RED);big('PART',62,850,330,CREAM)})}
};
// De echte (nagebouwde) Batavia onder zeil: foto ADZee, publiek domein
let SHIP;async function loadShip(){SHIP=await createImageBitmap(await(await fetch('batavia_schip.png')).blob())}
function storm(){ // donkere stormlucht en zee met een gloed aan de horizon
  lin(0,0,0,TH,'#050a0f','#0d1d27','#1c3a46','#3b4a45');X.save();X.globalCompositeOperation='overlay';for(const[sz,a,ox]of[[2.6,.9,0],[1.2,.55,300]]){const p=X.createPattern(NOISE,'repeat');p.setTransform(new DOMMatrix([sz*1.7,0,0,sz*.8,ox,0]));X.globalAlpha=a;X.fillStyle=p;X.fillRect(0,0,TW,TH)}X.restore()}
function sea(y0){const g=X.createLinearGradient(0,y0,0,TH);g.addColorStop(0,'#31504f');g.addColorStop(.25,'#12272d');g.addColorStop(1,'#04090c');X.fillStyle=g;X.fillRect(0,y0,TW,TH-y0);
  X.save();X.beginPath();X.rect(0,y0,TW,TH-y0);X.clip();const R=rng(5);for(let i=0;i<520;i++){const v=Math.pow(R(),1.6),y=y0+v*(TH-y0),w=(20+R()*70)*(.4+v*2.2),x=R()*TW;X.fillStyle=R()<.55?`rgba(150,190,190,${.05+.09*R()})`:`rgba(2,6,8,${.10+.16*R()})`;X.beginPath();X.ellipse(x,y,w,(1+v*5)*(.6+R()*.7),0,0,7);X.fill()}X.restore()}
function realShip(cx,wl,h,o={}){ // cx = midden van het schip, wl = waterlijn, h = hoogte van kiel tot top
  const PH=h/.885,PW=PH*4/3,x=cx-.495*PW,y=wl-.945*PH;X.save();
  add(()=>{glow(cx,wl-h*.36,h*.95,o.gl??.5,[255,120,52]);glow(cx,wl-h*.10,h*.7,(o.gl??.5)*.8,[255,176,96])});
  X.filter=`contrast(${o.con||1.22}) saturate(${o.sat||1.35}) brightness(${o.br||1.12})`;X.drawImage(SHIP,x,y,PW,PH);X.filter='none';
  // spiegeling en schuim langs de romp
  X.save();X.globalAlpha=.30;X.translate(0,2*wl);X.scale(1,-1);X.beginPath();X.rect(0,wl-h*.26,TW,h*.26);X.clip();X.filter='blur(5px) brightness(.55)';X.drawImage(SHIP,x,y,PW,PH);X.restore();X.filter='none';
  const R=rng(8);X.filter=`blur(${2*S}px)`;for(let i=0;i<150;i++){const u=R(),fx=cx-h*.47+u*h*.80,fy=wl-6+R()*22;X.fillStyle=`rgba(226,238,236,${.10+.34*R()})`;X.beginPath();X.ellipse(fx,fy,10+R()*46,2+R()*5,0,0,7);X.fill()}X.restore()}
// D: het echte schip en de man die het overnam
THUMBS.d=(ctx,w,h)=>{X=ctx;W=w;H=h;screen(w,h,()=>{storm();sea(735);realShip(505,790,752,{gl:.55});lin(TW*.40,0,TW*.60,0,'rgba(4,6,8,0)','rgba(4,6,8,.70)');
  oval('cor',1462,432,945,1.42,-.015,.085,{side:-1,br:1.22});lin(0,TH*.76,0,TH,'rgba(3,6,8,0)','rgba(3,6,8,.80)');big('WHO',58,1026,206,CREAM);big('LIVES?',662,1026,206,RED)})};
// E: alleen het echte schip, heel groot
THUMBS.e=(ctx,w,h)=>{X=ctx;W=w;H=h;screen(w,h,()=>{storm();sea(885);realShip(1385,955,915,{gl:.62});lin(0,0,TW*.55,0,'rgba(3,6,8,.72)','rgba(3,6,8,0)');
  big('WHO',60,400,262,CREAM);big('LIVES?',60,645,262,RED)})};
async function thumb(k,out){if('de'.includes(k)&&!SHIP)await loadShip();const s=new OffscreenCanvas(out.width,out.height);THUMBS[k](s.getContext('2d'),out.width,out.height);finish(out,s,k==='a'?{grain:0}:{})}
