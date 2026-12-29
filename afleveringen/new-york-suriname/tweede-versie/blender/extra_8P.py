# Engelse kanonniers bij de stukken van Fort James: drie tot vier man per stuk, plus een paar man op het binnenplein
r=random.Random(4);n=0
for m in exemplaren(lijst()[692]):
    p=V((m[0,3],m[1,3]))
    if hypot(p.x-62,p.y-70)<78:continue      # vlak bij de camera geen figuren
    d=V((m[0,1],m[1,1])).normalized();d=d if d.dot(p-V((-20.7,1.2)))>0 else -d;w_=V((-d.y,d.x));p=p-d
    for a_,b_,h_ in((-2.5,.4,0.),(-1.5,1.75,-1.2),(-1.3,-1.7,1.2),(-3.8,-.9,.2))[:3+(r.random()<.5)]:q=p+d*a_+w_*b_;soldaat(q.x,q.y,10.95,atan2(d.y,d.x)-pi/2+h_+r.uniform(-.3,.3),n*5+2,jas=(2,0,3)[n%3]);n+=1
for x,y,h in((-22,14,.3),(-20,15.4,2.),(-8,-8,1.),(-16,-14,-2.),(-52,-20,.8)):soldaat(x,y,6.45,h,n*3,jas=2);n+=1
print('kanonniers',n,flush=True)
