import * as T from 'three';import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
const q=new URLSearchParams(location.search),M=q.get('m')||'vlag',W=1920,H=1080;
const ren=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});ren.setSize(W,H,false);document.body.append(ren.domElement);
ren.shadowMap.enabled=true;ren.shadowMap.type=T.PCFSoftShadowMap;ren.toneMapping=T.ACESFilmicToneMapping;ren.toneMappingExposure=1.15;
const S=new T.Scene();S.background=new T.Color(0x020308);S.fog=new T.Fog(0x02050c,9,24);const cam=new T.PerspectiveCamera(32,16/9,.1,100);
const tl=new T.TextureLoader(),tx=async(f,s=1)=>{const t=await tl.loadAsync('tex/'+f);t.anisotropy=8;if(s)t.colorSpace=T.SRGBColorSpace;return t};
const [kaart,pap,aus]=await Promise.all([tx('kaart.jpg'),tx('papier.png',0),tx('aus.png',0)]);pap.wrapS=pap.wrapT=T.RepeatWrapping;pap.repeat.set(9,9);
const V=(...a)=>new T.Vector3(...a);
// zee: de oude kaart, nachtblauw
const zee=new T.Mesh(new T.PlaneGeometry(26,26*5406/6568).rotateX(-Math.PI/2),new T.MeshStandardMaterial({map:kaart,color:new T.Color(...(M=='goud'?[.022,.085,.13]:[.020,.075,.17])),roughness:.55,bumpMap:pap,bumpScale:1.5}));zee.receiveShadow=true;zee.position.set(-1.5,0,1.5);S.add(zee);
// Australie
const AW=6,AH=AW*1494/1610,HT=+(q.get('ht')||.26),g=new T.PlaneGeometry(AW,AH,900,835).rotateX(-Math.PI/2);
const mt=new T.MeshStandardMaterial({color:0xffffff,roughness:.62,side:T.DoubleSide});
mt.onBeforeCompile=s=>{s.uniforms.a={value:aus};
 const f='uniform sampler2D a;varying vec2 vu;float hh(vec2 p){vec4 t=texture2D(a,p);return smoothstep(.25,.75,t.g)*.17+t.r*'+HT.toFixed(3)+'*t.g;}\n';
 s.vertexShader=f+s.vertexShader.replace('#include <beginnormal_vertex>',`vec2 e=vec2(1./900.,1./835.);vec3 objectNormal=normalize(vec3((hh(uv-vec2(e.x,0.))-hh(uv+vec2(e.x,0.)))/(2.*e.x*${AW.toFixed(1)}),1.,(hh(uv+vec2(0.,e.y))-hh(uv-vec2(0.,e.y)))/(2.*e.y*${AH.toFixed(3)})));vu=uv;`).replace('#include <begin_vertex>','vec3 transformed=position+vec3(0.,hh(uv)-.012,0.);');
 const kl=M=='goud'?'vec3 c=mix(vec3(.62,.22,.05),vec3(.95,.62,.24),smoothstep(.0,.5,t.r));':'float yy=vu.y+.012*sin(vu.x*9.)+.004*sin(vu.x*31.);vec3 c=yy>.672?vec3(.62,.015,.02):(yy>.452?vec3(.92,.88,.80):vec3(.015,.075,.36));c*=.86+.5*t.r;';
 s.fragmentShader='uniform sampler2D a;varying vec2 vu;\n'+s.fragmentShader.replace('#include <map_fragment>',`vec4 t=texture2D(a,vu);if(t.g<.12)discard;${kl}diffuseColor.rgb=c;float rd=smoothstep(.80,.30,t.g);`).replace('#include <emissivemap_fragment>','totalEmissiveRadiance+=vec3(1.,.42,.08)*rd*1.5;')};
const au=new T.Mesh(g,mt);au.receiveShadow=true;au.castShadow=false;S.add(au);au.position.set(+(q.get('ax')||1.75),0,+(q.get('az')||0));au.rotation.y=-.03;
// zachte gloed rond de kust
{const gl=new T.Mesh(new T.PlaneGeometry(AW*1.0,AH*1.0).rotateX(-Math.PI/2),new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending,uniforms:{a:{value:aus}},vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec2 v;uniform sampler2D a;void main(){float s=0.,w=0.;for(int i=0;i<90;i++){float r=sqrt(float(i)/90.)*.055,b=float(i)*2.39996,k=1.-r/.06;s+=texture2D(a,v+vec2(cos(b),sin(b))*r).g*k;w+=k;}s/=w;gl_FragColor=vec4(vec3(1.,.40,.10)*s*.85,1.);}'}));gl.position.copy(au.position).setY(.012);gl.rotation.y=-.03;S.add(gl)}
// schip
const sc=(await new GLTFLoader().loadAsync('schip.glb')).scene;sc.traverse(o=>{if(o.isMesh){o.castShadow=o.receiveShadow=true;o.material.side=T.DoubleSide}});const sg=new T.Group();sc.scale.setScalar(+(q.get('ss')||.62));sg.add(sc);sg.position.set(+(q.get('sx')||-2.55),.0,+(q.get('sz')||1.35));sg.rotation.y=+(q.get('sr')||2.75);if(q.get('ss')!='0')S.add(sg);
// licht
const k=new T.SpotLight(new T.Color(1,.86,.66),420,0,.6,.7,2);k.position.set(-4.5,7.5,-4.2);k.target.position.set(.8,0,.3);k.castShadow=true;k.shadow.mapSize.set(4096,4096);k.shadow.radius=4;k.shadow.bias=-.0004;k.shadow.normalBias=.015;S.add(k,k.target);
const vl=new T.SpotLight(new T.Color(.8,.88,1),150,0,.7,1,2);vl.position.set(-3,4.5,8);vl.target.position.set(0,0,0);S.add(vl,vl.target);S.add(new T.HemisphereLight(0x88aaff,0x301808,.5));
const c=(q.get('c')||'0.1,7.6,6.9,0.1,0.1,0.35').split(',').map(Number);cam.position.set(c[0],c[1],c[2]);cam.lookAt(c[3],c[4],c[5]);ren.render(S,cam);window.klaar=1;
