import sys;sys.path.insert(0,'/tmp/claude-0/s/482401277063/scratchpad/kaap/mens')
from kijkdier import *
v,q=rund_vorm(.012);V,T=v.net();J=dict(RJ,snuit=(1.50,1.12,0));W=gewichten(V,T,J);s=Image.new('L',(1920,1440));S=1.24
for i in range(8):
    M=gang(J,i/8,S);o=vervorm(M,V,W);n=np.cross(o[T[:,1]]-o[T[:,0]],o[T[:,2]]-o[T[:,0]]);N=np.zeros_like(o);[np.add.at(N,T[:,k],n) for k in range(3)];N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9;s.paste(plaat(o,T,N,0,6,480,720 if 0 else 480,190,(.25,.72,0)),((i%4)*480,(i//4)*480))
    if i%4==0:s.paste(plaat(o,T,N,40,10,960,480,260,(.25,.72,0)),(0 if i==0 else 960,960))
    for z in 'LR':
        a=o[(W[:,BOT.index('koot'+z)]>.8)][:,1].min();b=o[(W[:,BOT.index('koota'+z)]>.8)][:,1].min();print(i,z,round(a,3),round(b,3),end=' | ')
print();s.save('/tmp/claude-0/s/482401277063/scratchpad/kaap/film/volkvel.jpg',quality=90)
