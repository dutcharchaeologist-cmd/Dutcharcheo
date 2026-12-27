// stuk.js : echte museumstukken (kanon, hoed, ketel, scheepsmodel) als voorwerp op de kaart, met het relief dat uit de foto is gemeten
import * as T from 'three';import {S,tx,cl,mix} from './kern.js';
export async function stuk(n,{b=20,diep=7,E=1.7,leun=.0,licht=.55,ruw=.6,metaal=0}={}){
 const J=await fetch(`tex/v_${n}.json`).then(r=>r.json()),h=b*J.h/J.w,[k,a,D]=await Promise.all([tx(`v_${n}.jpg`,1,8),tx(`v_${n}_a.png`,0,4),fetch(`bin_/v_${n}.bin`).then(r=>r.arrayBuffer()).then(q=>new Float32Array(q))]),{gx,gy}=J,G=new T.Group(),K=new T.Group();G.add(K);
 const g=new T.PlaneGeometry(b,h,gx,gy),p=g.attributes.position,e=E*b,my=(.5-(J.onder+J.boven)/2)*h;for(let i=0;i<p.count;i++){const s=1-D[i]*diep/e,x=p.getX(i),y=p.getY(i)-my;p.setXYZ(i,x*s,y*s+my,e*(1-s))}g.computeVertexNormals();
 const m=new T.MeshStandardMaterial({map:k,alphaMap:a,alphaTest:.45,alphaToCoverage:true,side:T.DoubleSide,roughness:ruw,metalness:metaal,color:new T.Color(1-licht*.55,1-licht*.55,1-licht*.55),emissiveMap:k,emissive:new T.Color(licht*.75,licht*.72,licht*.66)}),o=new T.Mesh(g,m);o.castShadow=o.receiveShadow=true;o.position.y=(J.onder-.5)*h;K.add(o);K.rotation.x=-leun;
 G.punt=(u,v)=>{G.updateWorldMatrix(true,true);const i=Math.round(u*gx),j=Math.round(v*gy),q=j*(gx+1)+i;return o.localToWorld(new T.Vector3().fromBufferAttribute(p,q))};G.h=h;G.b=b;S.add(G);return G}
