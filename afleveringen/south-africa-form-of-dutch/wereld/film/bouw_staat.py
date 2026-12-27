p='/tmp/claude-0/s/482401277063/scratchpad/kaap/film/'
def R(s,x,y,n=1):
    assert s.count(x)==n,(s.count(x),x[:170]);return s.replace(x,y)
h=open(p+'hal.js').read()
# de mensen schuiven op eigen banen langs elkaar, niemand gaat meer door een ander heen
h=R(h,"rij(k){for(const q of PL)q.g.position.set(mix(q.a,q.b,typeof k=='function'?k(q):k),0,-.60)},","rij(k){for(const q of PL){const e=typeof k=='function'?k(q):k,l={2:-.80,5:-.80,9:-.80,8:.76}[PL.indexOf(q)]||0;q.g.position.set(mix(q.a,q.b,e),0,-.60+l*ss(e,0,.15)*(1-ss(e,.86,1)))}},")
h=R(h,"for(const z of [-.86,-.34])D(10.4,.022,.035,0,.011,z,dk);","for(const z of [-1.66,-1.14,-.86,-.34,-.10,.42])D(10.4,.022,.035,0,.011,z,dk);")
h=R(h,"if(mensen)ECHT.push(f);M.push(f);","if(mensen){ECHT.push(f);if(n=='m9'||n=='m7')f.mz.forEach(q=>{if(q.naam=='haar')q.material.userData.licht.value=n=='m9'?.42:.70})}M.push(f);")
open(p+'hal.js','w').write(h)
a=open(p+'staat_a.js').read()
a=R(a,"ezel('malan.jpg'","ezel('malan2.jpg'")
i=a.index("const TVL=[[25.3,-24.9]");j=a.index("\n",i);a=a[:i]+"const TVL=await (await fetch('tex/tvl.json')).json();"+a[j:]
i=a.index("const k=lint([[26.9,-22.6]");j=a.index(".map(([a,b])=>zpt(a,b,s)),.006",i)
# de krijtlijn van de Transvaal volgt de landsgrens
tv=a[a.index("// wandkaart: de Transvaal"):a.index("const TVL=await")+len("const TVL=await (await fetch('tex/tvl.json')).json();")]
a=a.replace(tv,"");i=a.index("const k=lint([[26.9,-22.6]");j=a.index(".map(([a,b])=>zpt(a,b,s)),.006",i)
a=a[:i]+"const k=lint(TVL.filter((_,i)=>i%3==0||i>100).concat([TVL[0]])"+a[j:]
k0=a.index("{const s=.036,o=lint(ZAF['710']");a=a[:k0]+tv.strip()+"\n"+a[k0:]
a=R(a,"const s=205,cx=W_*.50,cy=H_*.545,","const s=172,cx=W_*.50,cy=H_*.605,")
a=R(a,"[['Pretoria',28.19,-25.75,150,8],['Johannesburg',28.05,-26.2,232,34],['Soweto',27.86,-26.27,-150,40]]","[['Pretoria',28.19,-25.75,150,2],['Johannesburg',28.05,-26.2,232,34],['Soweto',27.86,-26.27,-138,46]]")
# leerlingen en banken op kindermaat
a=R(a,"zetop(g,x,0,z,0,LK);for(const s of [-1,1]){const f=await MF(N[n],x-.02,z+s*.27,.02*(rnd(n)-.5),1,-.012,LK);LL.push(f);const bk=schrift(.20,.14,.10);zetop(bk,x+.36,.366,z+s*.27,Math.PI/2+.1*(rnd(n*3)-.5),LK);","zetop(g,x,0,z,0,LK);const sc=.925;g.scale.setScalar(sc);for(const s of [-1,1]){const f=await MF(N[n],x-.02*sc,z+s*.27*sc,.02*(rnd(n)-.5),sc,-.011,LK);LL.push(f);const bk=schrift(.20,.14,.10);zetop(bk,x+.36*sc,.366*sc,z+s*.27*sc,Math.PI/2+.1*(rnd(n*3)-.5),LK);bk.scale.setScalar(sc);")
a=R(a,"pt.position.set(x+.30,.369,z+s*.27-.12)","pt.position.set(x+.30*sc,.3695*sc,z+s*.27*sc-.11)")
open(p+'staat_a.js','w').write(a)
b=open(p+'staat_b.js').read()
b=R(b,"add(new T.CylinderGeometry(.0028,.0028,56,4).rotateX(Math.PI/2),ijz,SOW,0);","add(new T.CylinderGeometry(.0028,.0028,56,5,140).rotateX(Math.PI/2),ijz,SOW,0);")
b=R(b,"f=await MF(nm,0,0,kz,.97+.06*rnd(n*3),-.045,SOW);","f=await MF(nm,0,0,kz,nm=='Lst6'?.95:(r==0?.90:.89)+.07*rnd(n*3),-.045,SOW);")
# de schoen: een leren schoolschoen met zool, veters en een tong
i=b.index("const RST=new T.Group();SOW.add(RST);{const lm=");j=b.index("{/* voetafdrukken van velen",i)
b=b[:i]+"""const RST=new T.Group();SOW.add(RST);const SCHOEN=(()=>{const g=new T.Group(),in_=(P,u)=>{let i=0;while(i<P.length-2&&u>=P[i+1][0])i++;const a=P[Math.max(0,i-1)],b=P[i],c=P[i+1],d=P[Math.min(P.length-1,i+2)],k=cl((u-b[0])/(c[0]-b[0])),m0=(c[1]-a[1])/(c[0]-a[0]||1)*(c[0]-b[0]),m1=(d[1]-b[1])/(d[0]-b[0]||1)*(c[0]-b[0]),k2=k*k,k3=k2*k;return b[1]*(2*k3-3*k2+1)+m0*(k3-2*k2+k)+c[1]*(3*k2-2*k3)+m1*(k3-k2)};
 const BR=[[0,.004],[.02,.062],[.07,.100],[.15,.117],[.30,.106],[.42,.101],[.56,.126],[.70,.146],[.82,.137],[.92,.103],[.97,.062],[1,.006]],HO=[[0,.235],[.06,.262],[.16,.250],[.28,.232],[.38,.262],[.46,.285],[.56,.232],[.66,.180],[.76,.150],[.87,.132],[.95,.098],[1,.045]],lk=u=>.016*Math.sin(u*Math.PI)*(u>.4?1:.4),n=72,m=46,y0=.045;
 const leer=mat({color:0x4a3222,roughness:.40,envMapIntensity:1.9,bumpMap:bult(4),bumpScale:.45,side:T.DoubleSide}),voer=mat({color:0xb59a72,roughness:.95,side:T.DoubleSide}),zool=mat({color:0x2a2019,roughness:.85}),rand=mat({color:0xa88a5c,roughness:.85}),vet=mat({color:0x1b1512,roughness:.9});
 const vl=(kx,ky,open)=>{const P=[],U=[],I=[];for(let i=0;i<=n;i++)for(let j=0;j<=m;j++){const u=i/n,h=j/m*Math.PI,c=Math.cos(h),s=Math.sin(h),B=in_(BR,u)*kx,H=in_(HO,u)*ky;P.push(u-.5,y0+H*Math.pow(s,.62),lk(u)+Math.sign(c)*B*Math.pow(Math.abs(c),.80));U.push(u*3,j/m*2)}for(let i=0;i<n;i++)for(let j=0;j<m;j++){const u=(i+.5)/n,k=i*(m+1)+j,z=Math.cos((j+.5)/m*Math.PI),B=1;if(open&&Math.pow((u-.225)/.195,2)+Math.pow(z/.80,2)<1)continue;I.push(k,k+1,k+m+1,k+1,k+m+2,k+m+1)}const q=new T.BufferGeometry();q.setAttribute('position',new T.Float32BufferAttribute(P,3));q.setAttribute('uv',new T.Float32BufferAttribute(U,2));q.setIndex(I);q.computeVertexNormals();return q};
 add(vl(1,1,1),leer,g);add(vl(.955,.975,1),voer,g);
 const om=(k,x0=0,x1=1)=>{const s=new T.Shape(),L=[];for(let i=0;i<=48;i++){const u=x0+(x1-x0)*i/48;L.push([u-.5,lk(u)+in_(BR,u)*k])}for(let i=48;i>=0;i--){const u=x0+(x1-x0)*i/48;L.push([u-.5,lk(u)-in_(BR,u)*k])}L.forEach(([x,z],i)=>i?s.lineTo(x,-z):s.moveTo(x,-z));s.closePath();return s},ex=(s,d)=>new T.ExtrudeGeometry(s,{depth:d,bevelEnabled:true,bevelSize:.004,bevelThickness:.004,bevelSegments:2}).rotateX(-Math.PI/2);
 add(ex(om(1.10),.016),zool,g).position.y=.018;add(ex(om(1.12),.006),rand,g).position.y=.036;add(ex(om(1.08,0,.30),.018),zool,g).position.y=0;const bz=add(new T.ShapeGeometry(om(.90)).rotateX(-Math.PI/2),voer,g);bz.position.y=.062;
 // neusnaad en hielstuk
 const naad=(u0,k)=>{const L=[];for(let j=0;j<=26;j++){const h=(.04+.92*j/26)*Math.PI,c=Math.cos(h),u=u0+k*Math.pow(Math.abs(c),1.6);L.push(new T.Vector3(u-.5,y0+in_(HO,u)*Math.pow(Math.sin(h),.62)+.003,lk(u)+Math.sign(c)*(in_(BR,u)+.002)*Math.pow(Math.abs(c),.80)))}return new T.TubeGeometry(new T.CatmullRomCurve3(L),60,.0034,5)};add(naad(.74,-.06),vet,g);add(naad(.765,-.06),vet,g);
 // tong
 {const t=new T.PlaneGeometry(.20,.105,10,8),a=t.attributes.position;for(let i=0;i<a.count;i++){const x=a.getX(i),y=a.getY(i),w=(x+.10)/.20;a.setXYZ(i,.02-w*.17,.275+w*.105-.9*y*y*3+(w>.7?.02*(w-.7):0),y*(1-.15*w)+.008)}t.computeVertexNormals();add(t,leer,g)}
 // veters: kruislings, met twee losse einden op de grond
 const op=(u,z)=>{const B=in_(BR,u),c=cl(Math.abs(z)/B,0,1),s=Math.sqrt(1-Math.pow(c,2.5));return new T.Vector3(u-.5,y0+in_(HO,u)*Math.pow(s,.62)+.010,lk(u)+z)};const V=(L,r=.0052)=>add(new T.TubeGeometry(new T.CatmullRomCurve3(L),40,r,6),vet,g);for(let i=0;i<4;i++){const u=.44+i*.058,z=.044-.002*i;V([op(u,-z),op(u+.012,0).add(new T.Vector3(0,.006,0)),op(u,z)]);if(i<3)for(const s of [-1,1])V([op(u,s*z),op(u+.030,0).add(new T.Vector3(0,.010,0)),op(u+.058,-s*z)]);for(const s of [-1,1]){const o=add(new T.TorusGeometry(.0085,.0032,6,14).rotateX(Math.PI/2),rand,g);o.position.copy(op(u,s*z)).add(new T.Vector3(0,-.004,0));o.rotation.x=s*.7}}
 V([op(.44,.046),new T.Vector3(-.03,.36,.085),new T.Vector3(.04,.20,.170),new T.Vector3(.10,.020,.205),new T.Vector3(.20,.008,.230),new T.Vector3(.27,.008,.290)]);V([op(.44,-.046),new T.Vector3(-.10,.37,-.04),new T.Vector3(-.17,.24,.128),new T.Vector3(-.20,.030,.180),new T.Vector3(-.13,.008,.250),new T.Vector3(-.20,.008,.310)]);
 return g})();{const lm=0,g=SCHOEN;
 zetop(g,XC-.105,-.0415,-6.735,.38,RST);g.scale.setScalar(.172);"""+b[j:]
b=R(b,"const s=schrift(.24,.17,.22);zetop(s,XC+.42,-.036,-6.98,.5,RST);","const s=schrift(.24,.17,.22);zetop(s,XC+.27,-.036,-6.90,.42,RST);")
b=R(b,"lbl(['Desmond Tutu','1984'],13.02,.565,.40);","")
open(p+'staat_b.js','w').write(b)
z=open(p+'staat_z.js').read()
def K(a,b,n):
    global z
    i=z.index(a);j=z.index(b,i);z=z[:i]+n+z[j:]
K("[574.7,-.9,2.60,6.05","[585.35,6.60","[574.7,-.72,2.72,6.50,-.36,1.12,-.8,7.2,38,6],[576.1,.04,3.08,7.40,.03,1.36,-1.2,8.3,37,5],[578.35,.02,2.98,7.02,.03,1.33,-1.2,8.0,37,5],[579.35,-1.55,1.66,4.70,-1.75,.86,.4,3.6,37,8],[580.3,-2.36,1.42,3.70,-2.16,.76,.95,2.40,36,9],[581.75,.80,1.14,4.62,1.36,1.04,1.95,2.72,37,8],[583.45,1.62,1.16,4.28,1.82,1.07,1.95,2.36,36,8],[584.65,4.55,1.54,4.0,5.95,2.06,1.5,2.9,37,8],")
K("[588.3,11.95,1.02,1.62","[592.35,","[588.15,11.95,1.02,1.62,13.28,.45,1.16,1.45,36,11],[589.15,12.80,.99,1.32,11.90,.70,-.20,1.7,37,10],[590.25,12.80,.86,.74,11.76,.60,-.88,1.7,37,11],[591.2,12.42,.90,.32,10.92,.96,-1.90,2.3,37,10],")
K("[622.5,12.18,.92,-6.12","[628.75,","[622.4,12.08,.93,-6.02,13.36,1.03,-7.12,1.95,37,10],[623.65,12.14,.95,-5.94,13.42,1.07,-7.18,1.95,37,10],[624.7,12.10,1.02,-5.90,12.55,2.9,-9.0,5.0,38,8],[625.35,12.02,.88,-5.86,11.95,.88,-8.2,2.8,38,8],[626.15,11.86,.46,-5.98,11.66,.0,-6.76,.90,37,10],[627.55,11.72,.385,-6.09,11.62,.0,-6.78,.80,37,10],")
K("[642.9,12.05,.98,-7.55","[648.2,","[642.5,11.60,.6965,-8.665,11.60,.580,-9.235,.58,36,12],[643.85,12.05,.98,-7.55,12.35,.92,-9.7,2.1,37,10],[645.2,12.86,1.18,-7.62,13.28,1.24,-9.86,2.2,37,10],")
K("[655.6,15.34,1.15,-6.48","[658.9,","[656.95,15.42,1.15,-6.46,15.50,1.14,-9.9,3.42,36,7],[658.3,16.62,1.16,-7.45,16.92,1.00,-9.7,2.1,36,9],")
z=R(z,"map:'pls',van:15716,tot:15888,exp:.98})","map:'pls2',van:15716,tot:15888,exp:.98,ruim:1.32})")
z=R(z,"ss(t,572.8,574.5)*(1-ss(t,577.4,579))","ss(t,572.8,574.5)*(1-ss(t,578.3,579.8))")
z=R(z,"s=ss(t,573,574)*(1-ss(t,577.8,579));","s=ss(t,573,574)*(1-ss(t,577.8,579));")
for y in ['.372,.55','.372,.02','.372,-.88','.372,-1.42','.372,.56','.372,-.18']:z=z.replace(y,'.3445'+y[4:])
z=R(z,"const stoet=t>606.8&&t<625.35;","const stoet=t>606.8&&t<624.93;");z=R(z,"RST.visible=t>625.3&&sow;","RST.visible=t>624.9&&sow;")
z=R(z,"SGN.position.copy(mid).add(new T.Vector3(0,-.150,.016));","SGN.position.copy(mid).add(new T.Vector3(0,-.146,.0));")
z=R(z,"const a=623.95+.75*rnd(i*3.1)","const a=623.85+.70*rnd(i*3.1)")
z=R(z,"TQ.forEach((w,i)=>w.zet(cl((t-[649.3,650.55,652.3,653.8,655.0,655.75,656.0][i])/[1.2,.9,1.1,.9,.9,.55,.6][i])));","{const weg=1-ss(t,657.05,658.2);TQ.forEach((w,i)=>{w.zet(cl((t-[649.4,650.4,651.35,652.3,653.05,653.8,654.2][i])/[1.0,.9,.95,.75,.75,.45,.4][i]));w.o.material.transparent=true;w.o.material.opacity=weg;w.o.visible=weg>.01&&t>649})}")
# de zaal wordt pas licht als de camera loskomt van de kaart
z=R(z,"mus=t>=640.4;HAL.G.visible","mus=t>=640.4,mm=ss(t,640.4,642.7);HAL.G.visible")
z=R(z,"koud=ss(t,624.0,625.6)*(1-ss(t,640.2,640.5));","koud=ss(t,624.0,625.6)*(1-mm);")
z=R(z,"S.environmentIntensity=mus?.42:","S.environmentIntensity=mus?mix(.19,.42,mm):")
z=R(z,"zon.intensity=1.05;zon.color.setRGB(1,.97,.90)","zon.intensity=1.05*mm;zon.color.setRGB(1,.97,.90)")
z=R(z,"vul.intensity=mus?.25:","vul.intensity=mus?mix(.34,.25,mm):")
z=R(z,"else if(mus){hem.intensity=.66;hem.color.setRGB(.95,.97,1);hem.groundColor.setRGB(.62,.56,.48)}","else if(mus){hem.intensity=mix(.34,.66,mm);kl(hem.color,[.62,.72,.86],[.95,.97,1],mm);kl(hem.groundColor,[.34,.31,.28],[.62,.56,.48],mm)}")
z=R(z,"d=ss(t,624,625.6)*(1-ss(t,640.2,640.5)),mu=t>=640.4?1:0,","d=ss(t,624,625.6)*(1-ss(t,640.4,642.7)),mu=ss(t,640.4,642.7),")
z=R(z,"if(mu)G.tint.value.set(1.01,1,.985);","if(mu>0)G.tint.value.lerp(new T.Vector3(1.01,1,.985),mu);")
open(p+'staat_z.js','w').write(z)
