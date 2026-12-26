# klas3.js: versie 3 van de opening, met verbeteringen na de strenge keuring van versie 2 (bouwt voort op klas2.js)
h=open('klas2.js').read()
def v(a,b,n=1):
    global h
    assert h.count(a)==n,(h.count(a),a[:110]);h=h.replace(a,b)
i_=h.index('const K=[[')
K2=h[i_:h.index(']];',i_)+3].replace('const K=','const K_2=')          # de camerabaan van versie 2, voor een onzichtbare las
v("import {mens} from './menslaad.js';","import {mens,praat} from './menslaad3.js';")
v("const f=await mens('mens/'+n+'.mens').catch(","const f=await mens('mens3/'+n+'.mens').catch(")
# 8-13 s: de camera glijdt laag langs de inkt, van rechts naar links, en zakt dan naar de houten letters
v("[8.3,0,0,.0024,.0300,4,57,0,30,30],[9.9,.0006,0,.0014,.0292,9,46,0,30,38],[11.2,0,0,.0068,.0268,4,43,0,30,40],[13.3,0,0,.0062,.0286,-4,39,0,30,40],","[7.9,0,0,.0026,.0298,4,57,0,30,30],[9.05,.0022,0,.0020,.0236,11,41,0,30,34],[10.15,-.0012,0,.0026,.0224,7,36,0,30,36],[11.35,-.0010,0,.0070,.0220,2,36,0,30,34],[12.7,.0006,0,.0070,.0228,-5,34,0,30,36],[13.45,.0002,0,.0060,.0285,-7,38,0,30,38],")
# de bladzijde krijgt haar tekst terug voordat de camera wegtrekt
v("(1-ss(t,14,15.5))+ss(t,51.8,52.9)","(1-ss(t,13.25,14.35))+ss(t,52.7,53.5)")
# de meester leest voor: arm en stok bewegen samen, de punt volgt de regel
v("const d=HD.clone().sub(v1),L=d.length();","const lz=ss(t,14.8,15.8)*(1-ss(t,50.6,51.6)),cy=(t*1.15)%5,qq=cy<4?(Math.floor(cy)+ss(cy%1,.45,.75))/4:1-ss(cy%1,.1,.8),fi=lz*(.024*(1-2*qq)+.004*Math.sin(t*2.3)),PR=S.userData.schouder||(S.userData.schouder=F.leraar.armR.getWorldPosition(new T.Vector3())),HD_=HD.clone().sub(PR).applyAxisAngle(up,fi).add(PR);v1.sub(PR).applyAxisAngle(up,fi).add(PR);S.userData.fi=fi;const d=HD_.clone().sub(v1),L=d.length();")
v("F.leraar.armR.rotation.set(0,0,0);","F.leraar.armR.rotation.set(0,S.userData.fi||0,0);")
v("adem:1.15});","adem:1.15,mond:({leraar:ss(t,15.6,16.4)*(1-ss(t,22,23))+ss(t,27,27.6)*(1-ss(t,31,32))+ss(t,43.5,44.5)*(1-ss(t,48.6,49.4)),k1:ss(t,27.2,27.8)*(1-ss(t,31,32))*.8,k3:ss(t,27.4,28)*(1-ss(t,31,32)),k4:ss(t,17,18)*(1-ss(t,22,23))*.6+ss(t,27.3,28)*(1-ss(t,31,32)),k7:ss(t,27.6,28.2)*(1-ss(t,31,32))*.9,k8:ss(t,28,28.6)*(1-ss(t,31,32))*.7}[n]||0)*praat(t,f.zaad*7)});")
# 28-30 s: dichterbij en scherp op de voorste rij: dit spraken ze thuis
v("[28.75,.20,.04,-1.06,3.10,3,28,0,36,13],[29.5,.60,0,-1.9,4.0,8,33,0,37,12],","[28.5,.16,.10,-.66,2.35,-2,19,0,36,14],[29.3,.26,.07,-.74,2.75,2,23,0,37,13],")
v("[30.3,2.3,0,-4.7,5.9,19,40,0,37,11],","[30.65,2.6,0,-5.1,6.1,20,40,0,37,11],")
# 25-26,5 s: het schip waar we mee meevaren staat groter, midden in beeld en van boeg tot spiegel scherp
v("s1=SP(3,25.0),s2=SP(3,26.2)","SPm=(i,t)=>{const a=SP(i,t),b=SP(i,t+.03).sub(a);if(b.lengthSq()>1e-10)a.addScaledVector(b.normalize(),.30);return a},s1=SPm(3,25.05),s2=SPm(3,26.25)")
v("[25.2,s1.x-.25,s1.y,s1.z+.15,3.6,24,15,0,36,14],[26.35,s2.x-.15,s2.y,s2.z+.1,2.8,14,11,0,36,14],","[25.2,s1.x-.10,s1.y,s1.z+.05,3.0,26,14,0,35,15],[26.4,s2.x-.05,s2.y,s2.z,2.25,15,10,0,35,15],")
v("const c=SP(i,t),d=SP(i,t+dt/2).sub(SP(i,t-dt/2));return {c,d,r:.62,y0:Y0+.10}","const c=SPm(i,t),d=SP(i,t+dt/2).sub(SP(i,t-dt/2));return {c,d,r:.74,y0:Y0+.10}")
v("const camf=t=>{const c=cb(t);if(t<53.1)return c;","const camf=t=>{const c=cb(t);if(t>24&&t<26.9){const k=s5(t,24.0,25.25)*(1-s5(t,25.95,26.82)),q=SPm(3,t).sub(c.g);q.y=0;q.multiplyScalar(k);c.g.add(q);c.p.add(q);return c}if(t<53.1)return c;")
v("minN:t=>(t>3.7&&t<8.2)?3:","minN:t=>(t>3.7&&t<8.2)?3:(t>25.7&&t<26.9)?5:")
# de jongen naast de kaars werd te fel verlicht: het lamplicht komt iets hoger en verder weg te hangen zodra de klas in beeld is
v("lamp.visible=t<31.5||t>42;","lamp.visible=t<31.5||t>42;{const k_=ss(c.d,.15,1.2);lamp.position.set(LA[0]+.05-.16*k_,Y0+.56+.30*k_,LA[1]+.04+.10*k_);lamp.intensity*=1+.28*k_;gloed.position.set(LA[0]+.02-.12*k_,Y0+.50+.22*k_,LA[1]+.05+.06*k_)}")
# 43-47 s: de scherpte vertelt mee. eerst het bord ("that system"), dan terug naar de kinderen ("whose is it now?")
v("if(t<53.1)return c;const e=dc(t)","if(t>42.6&&t<48.4){const D=c.g.clone().sub(c.p).normalize(),af=q=>Math.max(.2,q.clone().sub(c.p).dot(D)),bd=af(new T.Vector3(B0.x,Y0+1.4,B0.z)),kd=af(new T.Vector3(.80,Y0+.30,-.52)),a=s5(t,43.7,44.55)*(1-s5(t,45.7,46.35)),b=s5(t,45.7,46.35)*(1-s5(t,47.2,48.3));let f=Math.exp(mix(Math.log(c.d),Math.log(bd),a));if(t>45.7)f=Math.exp(mix(Math.log(f),Math.log(t<47.2?mix(bd,kd,s5(t,45.7,46.35)):kd),b));c.fd=f;c.ap=c.ap*(1+.45*a+.25*b)}if(t<53.1)return c;const e=dc(t)")
v("const cb=baan(K,.11);",K2.replace("s1.","S1_.").replace("s2.","S2_.").replace("const K_2=","const S1_=SP(3,25.0),S2_=SP(3,26.2),K_2=")+"const cb2=baan(K_2,.11),cb3=baan(K,.11),cb=t=>{const w=s5(t,5.0,6.4)*(1-s5(t,31.05,32.05));if(w<=0)return cb2(t);const b=cb3(t);if(w>=1)return b;const a=cb2(t),q=k=>mix(a[k],b[k],w);return {p:a.p.lerp(b.p,w),g:a.g.lerp(b.g,w),d:q('d'),ro:q('ro'),fov:q('fov'),ap:q('ap')}};")
# minder glans op het schilderij, zodat het gezicht leesbaar blijft
v("mat({map:await tx('riebeeck.jpg'),roughness:.42,envMapIntensity:1.2,","mat({map:await tx('riebeeck.jpg'),roughness:.74,envMapIntensity:.55,")
# vlak langs de lens: meer tussenstappen, zodat niemand een dubbele rand krijgt
v("(t>25.7&&t<26.9)?5:","(t>25.7&&t<26.9)?5:(t>49.75&&t<50.62)||(t>51.55&&t<52.75)?7:")
open('klas3.js','w').write(h);print('klas3',len(h))
