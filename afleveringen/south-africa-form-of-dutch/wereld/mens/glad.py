# glad.py : nabewerking van gevallen stof: gladde zomen, geen papieren kreukels, en nergens huid door de stof heen
import numpy as np
from scipy.sparse import coo_matrix
class Weefsel:
    """buren en randen van een stuk stof, een keer uitgerekend"""
    def __init__(s,t,n):
        M=10**7;e=np.sort(np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1).astype(np.int64);u,c=np.unique(e[:,0]*M+e[:,1],return_counts=True);a,b=u//M,u%M;mk=lambda a,b:coo_matrix((np.ones(2*len(a)),(np.r_[a,b],np.r_[b,a])),shape=(n,n)).tocsr()
        s.A=mk(a,b);s.d=np.maximum(np.asarray(s.A.sum(1)).ravel(),1);k=c==1;s.R=mk(a[k],b[k]);s.rd=np.asarray(s.R.sum(1)).ravel();s.rand=s.rd>=2;s.ring=np.where(s.rd>0,0,99)
        for i in range(1,6):nb=np.asarray(s.A@(s.ring<i).astype(float)).ravel()>0;s.ring=np.where((s.ring==99)&nb,i,s.ring)
    def midden(s,X):return (s.A@X)/s.d[:,None]
def glad(v,W,zoom=14,vlak=3):
    v=v.copy();r=W.rand;rd=np.maximum(W.rd,1)[:,None]
    for _ in range(zoom):
        for l in(.5,-.52):m=(W.R@v)/rd;v[r]+=l*(m-v)[r]
    k=(W.ring>0)&(W.ring<4)
    for _ in range(5):m=W.midden(v);v[k]+=.5*(m-v)[k]
    b=W.ring>0
    for _ in range(vlak):
        for l in(.5,-.52):m=W.midden(v);v[b]+=l*(m-v)[b]
    return v
def buiten(v,T,P,N,marge=.045,W=None,ver=.7):
    """schuif stof die in het lichaam zit net naar buiten; de buren gaan zacht mee"""
    v=v.copy()
    for _ in range(3):
        d,i=T.query(v,k=4);w=1/(d+.03)**2;w/=w.sum(1,keepdims=True);n=(N[i]*w[:,:,None]).sum(1);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9;s=(((v[:,None]-P[i])*N[i]).sum(-1)*w).sum(1);h=np.where((d[:,0]<ver)&(s<marge),marge-s,0.)
        if W is not None:
            g=h.copy()
            for _ in range(2):g=np.maximum(h,.85*np.asarray(W.A@g).ravel()/W.d)
            h=g
        v+=n*h[:,None]
    return v
def sluit(v,W,T,P,N,sel,los=.055,ringen=6):
    """een halszoom rust zacht op de huid: de rand en de ringen daarachter schuiven naar het lichaam toe"""
    d,i=T.query(v,k=4);w=1/(d+.03)**2;w/=w.sum(1,keepdims=True);n=(N[i]*w[:,:,None]).sum(1);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9;s=(((v[:,None]-P[i])*N[i]).sum(-1)*w).sum(1)
    # afstand tot de rand in ringen, verder dan de vijf die er al zijn
    R=np.where(W.ring<99,W.ring,6).astype(float);k=np.clip(1-R/ringen,0,1)**1.2*sel;h=np.clip(s-los,0,.45)*k
    for _ in range(4):h=.5*h+.5*np.asarray(W.A@h).ravel()/W.d
    return v-n*h[:,None]
