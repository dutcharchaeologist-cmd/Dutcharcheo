// doorkijk.js : een opening (deur, raam) waarachter de volgende scene al echt te zien is.
// op tijd ts vult die scene precies het beeld; daarna gaat de volgende module verder. zo is er geen snede en geen overvloeier
import * as T from 'three';
export function doorkijk({cam,ts,dist,map,van,tot,exp=1,ruim=1}){
 const c=cam(ts),dir=c.g.clone().sub(c.p).normalize(),o=new T.PerspectiveCamera();o.position.copy(c.p);o.up.set(0,1,0);o.lookAt(c.g);o.rotateZ(c.ro*Math.PI/180);
 const X=new T.Vector3(1,0,0).applyQuaternion(o.quaternion),Y=new T.Vector3(0,1,0).applyQuaternion(o.quaternion),hh=dist*Math.tan(c.fov*Math.PI/360)*ruim,U={t:{value:null},C:{value:c.p.clone().addScaledVector(dir,dist)},X:{value:X},Y:{value:Y},N:{value:dir},h:{value:new T.Vector2(hh*16/9,hh)},li:{value:1},al:{value:1},ex:{value:exp}},TX={};
 const m=new T.ShaderMaterial({uniforms:U,side:T.DoubleSide,vertexShader:'varying vec3 w;void main(){vec4 q=modelMatrix*vec4(position,1.);w=q.xyz;gl_Position=projectionMatrix*viewMatrix*q;}',
  fragmentShader:`uniform sampler2D t;uniform vec3 C,X,Y,N;uniform vec2 h;uniform float li,ex,al;varying vec3 w;
  vec3 terug(vec3 y){vec3 q=pow(clamp(y,0.,.985),vec3(2.2)),a=2.51-2.43*q,b=.03-.59*q;return (-b+sqrt(b*b+4.*a*.14*q))/(2.*a)/1.05;}
  void main(){vec3 r=normalize(w-cameraPosition),p=cameraPosition+r*(dot(C-cameraPosition,N)/max(dot(r,N),.02))-C;vec2 u=vec2(dot(p,X)/h.x,dot(p,Y)/h.y)*.5+.5;u=1.-abs(mod(u,2.)-1.);gl_FragColor=vec4(terug(texture2D(t,u).rgb)/ex*li,al);}`});
 const laad=async f=>{const n=Math.max(van,Math.min(tot-1,f));if(!TX[n]){for(const k in TX)if(+k<n-2){TX[k].dispose();delete TX[k]}const x=await new T.TextureLoader().loadAsync(`${map}/${String(n).padStart(5,'0')}.jpg`);x.colorSpace=T.NoColorSpace;x.minFilter=x.magFilter=T.LinearFilter;x.generateMipmaps=false;TX[n]=x}U.t.value=TX[n]};
 return {m,U,laad,ts,c}}
