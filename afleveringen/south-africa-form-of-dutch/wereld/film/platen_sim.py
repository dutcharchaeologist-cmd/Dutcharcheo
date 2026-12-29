# kijkt of de platen van de tien sprekers elkaar raken terwijl ze naar de groepsfoto rollen (662-664 s)
import itertools,random
def s5(t,a,b):
    x=max(0,min(1,(t-a)/(b-a)));return x*x*x*(x*(6*x-15)+10)
def ss(t,a,b):
    x=max(0,min(1,(t-a)/(b-a)));return x*x*(3-2*x)
B0=[-4.02,-.86,-3.36,-.16,.54,-2.70,1.24,3.36,1.94,-2.04]
def pos(i,t,A,B,L):
    k=s5(t,A[i],B[i]);e=1-k;l,r=L.get(i,(0,.1));X=(i-4.5)*.44;x=B0[i]+(X-B0[i])*k;z=-.60+((.16 if i%2 else -.60)+.60)*k+l*ss(e,0,r)*(1-ss(e,.86,1));return x,z
def raak(A,B,L,toon=False):
    s=0;W={}
    for n in range(0,60):
        t=661.9+n/24*1.0
        P=[pos(i,t,A,B,L) for i in range(10)]
        for a,b in itertools.combinations(range(10),2):
            dx=.61-abs(P[a][0]-P[b][0]);dz=.73-abs(P[a][1]-P[b][1])
            if dx>0 and dz>0:s+=min(dx,dz);W.setdefault((a,b),[]).append((round(t,2),round(min(dx,dz),2)))
    if toon:
        for k,v in W.items():print(k,len(v),v[0],max(v,key=lambda q:q[1]))
    return s
A=[661.95,662.0,662.0,662.05,662.05,662.05,662.0,661.95,662.0,662.20];B=[663.5,663.4,663.6,663.4,663.5,663.75,663.4,663.15,663.4,663.95];L={2:(-.80,.14),5:(.80,.09),9:(.80,.07),7:(.34,.10)}
print('nu',round(raak(A,B,L,True),2))
random.seed(3);best=(raak(A,B,L),A,B,L)
for n in range(6000):
    a,b,l=list(best[1]),list(best[2]),dict(best[3])
    for _ in range(random.choice((1,1,2,3))):
        q=random.random();i=random.randrange(10)
        if q<.35:a[i]=round(min(662.7,max(661.9,a[i]+random.uniform(-.25,.25))),2)
        elif q<.7:b[i]=round(min(664.35,max(a[i]+1.05,b[i]+random.uniform(-.3,.3))),2)
        else:
            x,r=l.get(i,(0,.1));l[i]=(round(max(-.95,min(1.6,x+random.uniform(-.4,.4))),2),round(max(.05,min(.45,r+random.uniform(-.08,.08))),2))
    if any(b[i]-a[i]<1.05 for i in range(10)):continue
    s=raak(a,b,l)+.02*sum(abs(l.get(i,(0,0))[0]) for i in l)*.05
    if s<best[0]:best=(s,a,b,l)
print(best);raak(*best[1:],True)
