// stadnu.js : Manhattan van nu. echte gebouwvormen (stad New York) met de echte luchtfoto (CC0) erop geprojecteerd
import * as T from 'three';import {S,ren,tx,cl} from './kern.js';
export const RUIS=`float h1(vec2 q){return fract(sin(dot(q,vec2(127.1,311.7)))*43758.5453);}float ns(vec2 q){vec2 i=floor(q),f=fract(q);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}
 float fb(vec2 q){return ns(q)*.5+ns(q*2.03+7.1)*.27+ns(q*4.1+3.7)*.15+ns(q*8.3+1.3)*.08;}`;
// de grens tussen nu en 1664: een ring vanaf het fort, met een onregelmatige rand. R in eenheden van 100 m
export const RING={P:{value:-1},R:{value:-1},M:{value:new T.Vector2(-.05,.05)}};
export const RINGF=`uniform float uR,uP;uniform vec2 uM;float ring_(vec2 q,float R){float d=length(q-uM);return R-d*(1.+.10*(ns(q*.55)-.5)*2.)-(ns(q*2.2)-.5)*min(.55,.04+R*.10)-(ns(q*9.)-.5)*min(.10,R*.03);}float ring(vec2 q){return ring_(q,uR);}float ring2(vec2 q){return ring_(q,uP);}`;
export async function stadNu(){
 const bin=async(f,A)=>new A(await(await fetch('bin_/'+f)).arrayBuffer()),[p,n,c,k,J,nl,NJ,foto,wm]=await Promise.all([bin('stad_p.bin',Float32Array),bin('stad_n.bin',Int8Array),bin('stad_c.bin',Float32Array),bin('stad_k.bin',Uint8Array),fetch('tex/pose.json').then(r=>r.json()),tx('nuland.png',0,1),fetch('tex/nuland.json').then(r=>r.json()),tx('battery.jpg',1,8),tx('water_m.png',0,4)]);
 for(const t of [foto,wm]){t.wrapS=t.wrapT=T.ClampToEdgeWrapping}
 // rijen van de fotocamera, in onze assen (x oost, y omhoog, z zuid, 1 = 100 m)
 const rij=(a,b)=>{const m=J.M[a],P=J.pos;return new T.Vector4(m[0]*100,m[2]*100,-m[1]*100,-(m[0]*P[0]+m[1]*P[1]+m[2]*P[2]))},r0=rij(0),r1=rij(1),r2=rij(2),
  U0=r0.clone().multiplyScalar(J.f/J.W).add(r2.clone().multiplyScalar(J.cx/J.W)),U1=r1.clone().multiplyScalar(J.f/J.H).add(r2.clone().multiplyScalar(1-J.cy/J.H)),U2=r2;
 const uF={u0:{value:U0},u1:{value:U1},u2:{value:U2},foto:{value:foto},wm:{value:wm},dz:{value:null},nl:{value:nl},nj:{value:new T.Vector3(...NJ)},uR:RING.R,uM:RING.M,tijd:{value:0},fp:{value:new T.Vector3(J.pos[0]/100,J.pos[2]/100,-J.pos[1]/100)},zon:{value:new T.Vector3(-.72,.42,.25).normalize()},nevel:{value:new T.Color(.30,.36,.45)}};
 const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(p,3));g.setAttribute('normal',new T.BufferAttribute(n,3,true));g.setAttribute('aC',new T.BufferAttribute(c,4));g.setAttribute('aK',new T.BufferAttribute(k,3,true));g.boundingSphere=new T.Sphere(new T.Vector3(10,1,-3),60);
 // dieptekaart van de fotograaf: wat zag de foto wel en niet
 const D=new T.WebGLRenderTarget(2304,1536,{type:T.FloatType,format:T.RedFormat,minFilter:T.NearestFilter,magFilter:T.NearestFilter}),dm=new T.ShaderMaterial({side:T.DoubleSide,uniforms:{u0:uF.u0,u1:uF.u1,u2:uF.u2},vertexShader:'uniform vec4 u0,u1,u2;varying float w;void main(){vec4 P=vec4(position,1.);w=dot(P,u2);gl_Position=vec4(dot(P,u0)*2.-w,dot(P,u1)*2.-w,(w-2.*60.)*1.0,w);gl_Position.z=w*((12000.+60.)/(12000.-60.))-2.*12000.*60./(12000.-60.);}',fragmentShader:'varying float w;void main(){gl_FragColor=vec4(w,0.,0.,1.);}'});
 {const s=new T.Scene(),m=new T.Mesh(g,dm);m.frustumCulled=false;s.add(m);const a=ren.autoClear;ren.setRenderTarget(D);ren.setClearColor(0xffffff,1);ren.autoClear=true;ren.clear();ren.render(s,new T.Camera());ren.setRenderTarget(null);ren.autoClear=a;ren.setClearColor(0,1)}
 uF.dz.value=D.texture;
 const HULP=RUIS+RINGF+`uniform vec4 u0,u1,u2;uniform sampler2D foto,wm,dz,nl;uniform vec3 nj;uniform vec3 fp,zon,nevel;uniform float tijd;
  float zicht(vec3 q,float w){vec2 e=vec2(1./2304.,1./1536.);float s=0.;for(int i=0;i<4;i++){vec2 o=vec2(i<2?-.6:.6,i%2==0?-.6:.6);float d=texture2D(dz,q.xy+e*o).r;if(d<2.)d=1e6;s+=1.-smoothstep(3.5+w*.003,8.+w*.006,w-d);}return s*.25;}
  float rand(vec2 u){vec2 a=min(u,1.-u);return smoothstep(0.,.03,a.x)*smoothstep(0.,.03,a.y);}`;
 const bm=new T.ShaderMaterial({uniforms:uF,side:T.DoubleSide,vertexShader:RUIS+RINGF+`attribute vec4 aC;attribute vec3 aK;varying vec3 vW,vRr,vN,vKk;varying float vZak,vTop;
   void main(){vRr=position;vTop=aC.z;vN=normal;vKk=aK;float r=ring(aC.xy)+.55*(aC.w-.35);float s=clamp(r/ (.55+aC.z*.42),0.,1.);s=s*s*(3.-2.*s);vZak=s*(aC.z+.12);vec3 q=position;q.y-=vZak;q.xz+=vec2(sin(aC.w*90.+position.y*3.),cos(aC.w*70.))*.0025*s*(1.-s)*4.;vW=q;gl_Position=projectionMatrix*viewMatrix*vec4(q,1.);}`,
  fragmentShader:HULP+`varying vec3 vW,vRr,vN,vKk;varying float vZak,vTop;void main(){if(vW.y<.012)discard;vec4 P=vec4(vRr,1.);float w=dot(P,u2);vec3 uv=vec3(dot(P,u0)/w,dot(P,u1)/w,w);vec3 n=normalize(vN);if(!gl_FrontFacing&&abs(n.y)<.5)n=n;
   float zl=max(dot(n,zon),0.);vec3 k0=pow(vKk,vec3(2.2));float muur=1.-smoothstep(.35,.7,abs(n.y));vec2 t=normalize(vec2(-n.z,n.x)+1e-5);float h=dot(vRr.xz,t)*100.,y=vRr.y*100.;vec2 cel=vec2(h/3.4,y/3.9),f=fract(cel);float raam=smoothstep(.16,.24,f.x)*smoothstep(.86,.78,f.x)*smoothstep(.20,.30,f.y)*smoothstep(.88,.78,f.y);float hr=h1(floor(cel)+floor(vKk.xy*40.));
   vec3 fc=k0*(.42+.95*zl)*1.15;float pxr=length(fwidth(cel));fc=mix(fc,mix(vec3(.03,.036,.045),vec3(.10,.12,.15),hr*hr)*(.6+zl)+k0*.10,raam*muur*.62*(1.-smoothstep(.35,.9,pxr)));fc*=mix(1.,.86,step(.86,f.y)*muur);fc*=mix(.62,1.,smoothstep(0.,.5,y/max(vTop*100.,1.)));fc=mix(fc,k0*(.55+.7*zl)*(.75+.5*ns(vRr.xz*60.)),1.-muur);
   float vs=0.;if(uv.x>0.&&uv.x<1.&&uv.y>0.&&uv.y<1.&&w>50.){float kijk=dot(n,normalize(fp-vRr));vs=zicht(uv,w)*smoothstep(.01,.06,abs(kijk))*rand(uv.xy);}
   vec3 fk=texture2D(foto,uv.xy).rgb;float vo=vs;
   // wat de foto niet zag: neem dezelfde gevel een paar verdiepingen hoger, daar was hij wel zichtbaar
   if(vs<.98&&muur>.5&&vTop>1.05){for(int i=1;i<6;i++){vec4 P2=vec4(vRr+vec3(0.,float(i)*.312,0.),1.);if(P2.y>vTop-.32)break;float w2=dot(P2,u2);vec3 q=vec3(dot(P2,u0)/w2,dot(P2,u1)/w2,w2);if(q.x<.01||q.x>.99||q.y<.01||q.y>.985)continue;float v2=zicht(q,w2)*smoothstep(.01,.06,abs(dot(n,normalize(fp-vRr))));if(v2>.9){fk=mix(texture2D(foto,q.xy).rgb*.86,fk,vs);vo=1.;break;}}}
   vec3 kl=mix(fc,fk,vo);float af=length(cameraPosition-vW);kl=mix(kl,nevel,(1.-vo)*(1.-exp(-af*.006)));gl_FragColor=vec4(kl,1.);}`});
 const stad=new T.Mesh(g,bm);stad.frustumCulled=false;S.add(stad);
 // grond en water van nu: een vlak met de foto erop, en het park als bobbelig bladerdak
 const gv=`varying vec3 vW,vRr;varying float vB;uniform float park;`+RUIS+`void main(){vec3 q=(modelMatrix*vec4(position,1.)).xyz;vB=0.;if(park>.5){vec2 m=q.xz;float r=ns(m*7.)*.55+ns(m*17.+3.)*.35+ns(m*39.)*.1;vB=smoothstep(.25,.75,r)*uv.x;q.y+=.02+vB*.105;}vRr=q;vW=q;gl_Position=projectionMatrix*viewMatrix*vec4(q,1.);}`;
 const gf=HULP+`varying vec3 vW,vRr;varying float vB;uniform float park;
   float golf(vec2 q,float t){return ns(q*vec2(1.3,2.6)+vec2(t*.55,t*.2))*.5+ns(q*mat2(.8,-.6,.6,.8)*vec2(3.4,6.)-vec2(t*.7,-t*.35))*.3+ns(q*mat2(.6,.8,-.8,.6)*13.+vec2(t*1.1,t*.8))*.2;}
   void main(){float rr=ring(vRr.xz);if(rr>0.)discard;vec4 P=vec4(vRr,1.);float w=dot(P,u2);vec3 uv=vec3(dot(P,u0)/w,dot(P,u1)/w,w);float af=length(cameraPosition-vW);vec3 wat=mix(vec3(.014,.028,.046),vec3(.016,.045,.092),smoothstep(6.,22.,length(vRr.xz-fp.xz)));
   bool in_=uv.x>0.&&uv.x<1.&&uv.y>0.&&uv.y<1.&&w>1.;float ra=in_?rand(uv.xy):0.,m=in_?texture2D(wm,uv.xy).r:1.;float g=golf(vRr.xz*2.4,tijd)-.5,g2=golf(vRr.xz*.6+9.,tijd*.6)-.5;
   vec3 kl=mix(wat*1.15,texture2D(foto,uv.xy).rgb,ra);float ver=exp(-af*.03);kl*=mix(1.,1.+g*1.25*ver+g2*.5,mix(1.,m,ra));kl+=vec3(.05,.065,.085)*smoothstep(.13,.34,g+g2*.5)*ver*mix(1.,m,ra)*.55;
   float vs=in_?zicht(uv,w):1.;vec2 un=(vec2(vRr.x,-vRr.z)*100.-nj.xy)/nj.z;float isl=un.x>0.&&un.x<1.&&un.y>0.&&un.y<1.?texture2D(nl,un).r:1.;vec3 stoep=mix(wat*(1.1+g),mix(vec3(.040,.042,.046),vec3(.075,.075,.075),ns(vRr.xz*30.)),smoothstep(.35,.65,isl));if(isl<.5&&uv.y>.25&&uv.y<.75){vec2 qw=vec2(uv.y<.50?.80:uv.y<.60?.61:.475,uv.y)+vec2((ns(vRr.xz*1.7)-.5)*.02,0.);stoep=texture2D(foto,qw,1.5).rgb*(1.+g*.9);}
   kl=mix(mix(stoep,kl,max(vs,1.-ra)),kl,mix(1.,m,ra));
   float zoom_=smoothstep(-.05,-.0,rr);kl*=1.-zoom_*.72;gl_FragColor=vec4(kl,1.);}`;
 const mk=(park)=>new T.ShaderMaterial({uniforms:{...uF,park:{value:park}},vertexShader:gv,fragmentShader:gf});
 const gr=new T.Mesh(new T.PlaneGeometry(1400,1400,1,1).rotateX(-Math.PI/2),mk(0));gr.position.set(560,.02,-120);gr.frustumCulled=false;S.add(gr);
 const PK=[[-3.3,-.30],[-1.07,-.62],[-.62,.20],[-.62,1.15],[-.10,2.0],[.40,2.15],[-.10,3.3],[-1.4,2.7],[-2.5,1.7],[-3.3,.6]],in2=(x,y)=>{let q=false,d=9;for(let i=0,j=PK.length-1;i<PK.length;j=i++){const [a,b]=PK[i],[e,f]=PK[j];if((b>y)!=(f>y)&&x<(e-a)*(y-b)/(f-b)+a)q=!q;const L=(e-a)**2+(f-b)**2,t=cl(((x-a)*(e-a)+(y-b)*(f-b))/L);d=Math.min(d,Math.hypot(x-a-t*(e-a),y-b-t*(f-b)))}return q?Math.min(1,d/.22):0};
 const pg=new T.PlaneGeometry(4.2,4.2,150,150).rotateX(-Math.PI/2);{const a=pg.attributes.position,u=pg.attributes.uv,X=-1.4,Z=1.35,ix=[],I=pg.index.array;for(let i=0;i<a.count;i++){a.setXYZ(i,a.getX(i)+X,0,a.getZ(i)+Z);u.setXY(i,in2(a.getX(i),a.getZ(i)),0)}for(let i=0;i<I.length;i+=3)if(u.getX(I[i])+u.getX(I[i+1])+u.getX(I[i+2])>0)ix.push(I[i],I[i+1],I[i+2]);pg.setIndex(ix)}
 const park=new T.Mesh(pg,mk(1));park.frustumCulled=false;S.add(park);
 // hemel: de foto zelf, op oneindig
 const hm=new T.ShaderMaterial({uniforms:{...uF,warm:{value:0}},side:T.BackSide,depthWrite:false,vertexShader:'varying vec3 d;void main(){d=position;vec4 q=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.);gl_Position=q.xyww;}',fragmentShader:RUIS+`varying vec3 d;uniform vec4 u0,u1,u2;uniform sampler2D foto;uniform float warm,tijd;void main(){vec3 q=normalize(d);float w=dot(q,u2.xyz);vec2 uv=vec2(dot(q,u0.xyz),dot(q,u1.xyz))/max(w,1.);float el=q.y;vec3 bl=mix(vec3(.40,.50,.64),vec3(.16,.27,.45),smoothstep(0.,.55,el));float ok=w>5.?smoothstep(.0,.05,uv.x)*smoothstep(1.,.95,uv.x)*smoothstep(.999,.975,uv.y):0.;vec3 f=texture2D(foto,clamp(uv,vec2(.02,.835),vec2(.98,.97)),2.).rgb;vec3 kl=mix(bl,f,ok*smoothstep(-.03,.0,el));gl_FragColor=vec4(kl,1.);}`});
 const hemel=new T.Mesh(new T.SphereGeometry(1,48,32),hm);hemel.frustumCulled=false;hemel.renderOrder=-5;S.add(hemel);
 return {uF,J,stad,gr,park,hemel,zet(t){uF.tijd.value=t}}}
