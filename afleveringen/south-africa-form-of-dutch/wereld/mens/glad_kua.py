# kreukels uit de broek van de klimmende jongen strijken (alleen eigen bestanden *kua)
import sys,json,os,numpy as np,scipy.sparse as sp
for n in sys.argv[1:]:
    p=f'afv/{n}.mens';o=f'glad_kua_{n}.bron'
    if not os.path.exists(o):open(o,'wb').write(open(p,'rb').read())
    b=bytearray(open(o,'rb').read());k=np.frombuffer(b[:4],'<i4')[0];J=json.loads(b[4:4+k]);B=4+k
    d=[x for x in J['delen'] if x['naam']=='broek'][0];N,F=d['n'],J['lus']['F'];rd=lambda q,t,c:np.frombuffer(bytes(b[B+q:B+q+c*np.dtype(t).itemsize]),t)
    lo,ls=np.array(d['lo']),np.array(d['ls']);P=rd(d['lp'],'<i2',N*3*F).reshape(F,N,3)*ls+lo;T=rd(d['idx'],'<u4',d['m']).reshape(-1,3).astype(int)
    _,w=np.unique(np.round(P.transpose(1,0,2).reshape(N,-1),5),axis=0,return_inverse=True);w=w.ravel();M=w.max()+1;Tw=w[T];cnt=np.bincount(w);W=np.stack([np.stack([np.bincount(w,P[f][:,c])/cnt for c in range(3)],1) for f in range(F)])
    e=np.concatenate([Tw[:,[0,1]],Tw[:,[1,2]],Tw[:,[2,0]]]);e=np.r_[e,e[:,::-1]];u=np.unique(e[e[:,0]!=e[:,1]],axis=0);A=sp.csr_matrix((np.ones(len(u)),(u[:,0],u[:,1])),(M,M));dg=np.asarray(A.sum(1)).ravel();A=sp.diags(1/np.maximum(dg,1))@A
    q=np.sort(np.concatenate([Tw[:,[0,1]],Tw[:,[1,2]],Tw[:,[2,0]]]),1);uq,c=np.unique(q,axis=0,return_counts=True);rand=np.zeros(M,bool);rand[np.unique(uq[c==1])]=True;vrij=(~rand)[:,None].astype(float)
    print(n,'punten',N,'gelast',M,'rand',rand.sum())
    q=np.unique(uq[c==1])
    X=W.copy()
    for f in range(F):
        x=X[f]
        for i in range(60):
            x=x+.55*(A@x-x)*vrij;x=x-.565*(A@x-x)*vrij
        x=x+.5*(A@x-x)*vrij;X[f]=x
    Q=X[:,w];v=np.clip(np.round((Q-lo)/ls),-32767,32767).astype('<i2');b[B+d['lp']:B+d['lp']+v.nbytes]=v.tobytes()
    NN=[]
    for f in range(F):
        a=X[f][Tw];m=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);nn=np.zeros((M,3))
        for i in range(3):np.add.at(nn,Tw[:,i],m)
        nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-12;NN.append(nn[w])
    oud=rd(d['ln'],'i1',N*3*F).reshape(F,N,3)/127.;NN=np.array(NN);s=np.sign((NN*oud).sum());NN*=s;v=(NN*127).astype('i1');b[B+d['ln']:B+d['ln']+v.nbytes]=v.tobytes()
    v=Q[0].astype('<f4');b[B+d['pos']:B+d['pos']+v.nbytes]=v.tobytes()
    v=np.zeros((N,4),'i1');v[:,:3]=(NN[0]*127).astype('i1');b[B+d['nor']:B+d['nor']+v.nbytes]=v.tobytes()
    x=rd(d['ex'],'u1',N*4).reshape(N,4).copy();a=np.bincount(w,x[:,0])/cnt
    for i in range(25):a=.4*a+.6*(A@a)
    a=np.maximum(a,np.percentile(a,25));x[:,0]=np.clip(a[w],0,255);b[B+d['ex']:B+d['ex']+x.nbytes]=x.tobytes()
    open(p+'.deel','wb').write(b);os.replace(p+'.deel',p);print('verschil',np.abs(X-W).max(),np.abs(X-W).mean())
