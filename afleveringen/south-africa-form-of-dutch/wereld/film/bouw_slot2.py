p='/tmp/claude-0/s/482401277063/scratchpad/kaap/film/'
def R(s,x,y,n=1):
    assert s.count(x)==n,(s.count(x),x[:170]);return s.replace(x,y)
a=open(p+'slot_a.js').read()
a=R(a,"[['krotoa3',-2.72,kz+.06],['herder1s',-2.08,kz-.05],['oud25',-1.00,kz+.10],['jong25',.17,kz-.04],['kok25',.81,kz+.05],['gurus',2.92,kz-.10]]","[['krotoa3',-1.78,kz-.06],['herder1s',-1.06,kz-.05],['oud25',-.36,kz-.02],['jong25',.36,kz+.02],['kok25',1.06,kz+.05],['gurus',1.80,kz+.08]]")
a=R(a,"VO.push({g,f,x})}","VO.push({g,f,x,kol:HAL.D(.36,1,.36,0,-.5,0,HAL.st,g)})}HAL.PL.forEach(q=>q.kol=HAL.D(.36,1,.42,0,-.5,0,HAL.st,q.g));")
open(p+'slot_a.js','w').write(a)
z=open(p+'slot_z.js').read()
i=z.index("[663.4,.46,1.18,6.72");j=z.index("[679.8,.98,1.88,.30",i)
z=z[:i]+"[663.5,-.85,1.20,5.15,-.05,.66,-.2,5.4,37,7],[666.2,.55,1.06,4.36,.05,.58,-.1,4.45,37,7],[668.2,.42,1.14,4.38,.04,.58,-.1,4.5,37,7],[670.4,.05,1.16,4.42,.02,.58,-.1,4.6,37,7],[672.8,-.55,1.12,4.36,-.02,.58,-.1,4.55,37,7],[674.8,-.42,1.08,4.40,-.02,.66,-.3,4.75,37,7],[676.6,-.05,1.14,4.62,.02,.84,-.6,5.6,37,6.5],[678.5,.35,1.24,4.55,.12,.92,-.8,5.8,37,6.5],"+z[j:]
i=z.index("HAL.rij(q=>{const i=HAL.PL.indexOf(q);return 1-s5(t,661.95");j=z.index("HAL.schot(i=>1-s5(t,661.30",i);z=z[:i]+z[j:]
i=z.index("const tel={w:0,k:0,z:0};HAL.PL.forEach((q,i)=>{const j=tel[q.s]++;");j=z.index("// de lade en de kaarten",i)
z=z[:i]+"""const tel={w:0,k:0,z:0};
  // een groepsportret in twee rijen. wie genoemd wordt, staat hoger en in het licht
  HAL.PL.forEach((q,i)=>{const j=tel[q.s]++,A_=[661.95,662.0,662.0,662.05,662.05,662.05,662.0,661.95,662.0,662.20][i],B_=[663.5,663.4,663.6,663.4,663.5,663.75,663.4,663.15,663.4,663.95][i],k=s5(t,A_,B_),e=1-k,[l,r]=({2:[-.80,.14],5:[.80,.09],9:[.80,.07],7:[.34,.10]})[i]||[0,.1],n=HAL.M[i];
   const x=mix(q.b,(i-4.5)*.44,k),z=mix(-.60,i%2?.16:-.60,k)+l*ss(e,0,r)*(1-ss(e,.86,1)),wit=q.s=='w'?s5(t,668.0+j*.20,668.65+j*.20)*(1-s5(t,670.25+j*.05,670.95+j*.05)):0,kl_=q.s=='k'?s5(t,670.85+j*.18,671.5+j*.18):0,op=.17*(wit+kl_*(1-s5(t,679.0,679.6)));
   q.g.position.set(x,op,z);q.kol.visible=op>.002;q.kol.scale.y=Math.max(op,.001);q.kol.position.y=-op/2;
   const A1=ss(t,667.9,668.5)*(1-ss(t,670.3,670.9)),A2=ss(t,670.8,671.5),L=mix(mix(1.18,q.s=='w'?1.40:.62,A1),q.s=='k'?1.40:q.s=='z'?.85:.50,A2);if(n.licht){n.licht(L);if(n.mz&&(i==9||i==5))n.mz.forEach(m=>{if(m.naam=='haar')m.material.userData.licht.value=L*(i==9?.40:.66)})}
   const yw=cl(Math.atan2(c.p.x-x,c.p.z-z)*.75,-.62,.62),kj=ss(t,663.6,664.6)*(1-ss(t,674.4,675.4)),om=ss(t,661.6,662.6)*(1-ss(t,663.2,664.2)),vr=(q.s=='w'?0:1)*ss(t,676.0,677.2)*(1-ss(t,678.4,679.4));n.hoofd.rotation.set(.02*Math.sin(t*.5+i*2),.10*Math.sin(t*.43+i*1.9)*(1-kj*.6)+yw*kj+.62*vr*(i%2?1:-1),-.03+.03*Math.sin(t*.7+i*1.3)+.20*om+.10*vr)});
  // de voorouders rollen achter hen binnen en rijzen boven hen uit: eerst de Khoekhoe, dan de tot slaaf gemaakte mensen
  VO.forEach((q,i)=>{const a=673.7+(i<2?i*.2:(5-i)*.14),k=s5(t,a,a+2.0),op=.66*(i<2?s5(t,675.75+i*.22,677.0+i*.22):s5(t,676.75+(i-2)*.17,678.05+(i-2)*.17));q.g.visible=t>673.6;q.g.position.set(mix(i<2?-6.6-(1-i)*.8:6.4+(i-2)*.8,q.x,k),op,-1.40);q.kol.visible=op>.002;q.kol.scale.y=Math.max(op,.001);q.kol.position.y=-op/2;if(q.f.licht&&q.f.mz.length)q.f.licht(mix(.9,1.55,s5(t,675.6,677.4)));q.f.hoofd.rotation.set(.02*Math.sin(t*.6+i),cl(Math.atan2(c.p.x-q.g.position.x,c.p.z+1.4)*.6,-.5,.5)+.06*Math.sin(t*.4+i*2),-.06+.03*Math.sin(t*.7+i))});
  """+z[j:]
# de zaal krijgt meer daglicht
z=R(z,"mix(mix(3.0,2.9,warm),mix(2.15,1.95,kr),dg)","mix(mix(3.0,3.5,warm),mix(2.15,1.95,kr),dg)")
z=R(z,"mix(mix(mix(.20,.42,warm),.50,dg),.46,ev)","mix(mix(mix(.20,.58,warm),.50,dg),.46,ev)")
z=R(z,"G.exp.value=mix(mix(mix(1.0,1.0,w),.90,dg),1.04,e)","G.exp.value=mix(mix(mix(1.0,1.12,w),.90,dg),1.04,e)")
open(p+'slot_z.js','w').write(z)
