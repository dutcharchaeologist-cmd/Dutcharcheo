# menselijk lichaam uit het vrije MakeHuman-basismodel (CC0): vorm, gezicht, skelet, houding.   eenheid: decimeter, y omhoog, kijkt naar +z
import numpy as np,json,os,glob,math
D='/tmp/claude-0/s/482401277063/scratchpad/kaap/mens/mh/makehuman/data/';F=np.float64
def _obj(p):
    V=[];VT=[];FV=[];FT=[];G=[];g=''
    for l in open(p,errors='ignore'):
        if l.startswith('v '):V.append([float(q) for q in l.split()[1:4]])
        elif l.startswith('vt '):VT.append([float(q) for q in l.split()[1:3]])
        elif l.startswith('g '):g=l.split()[1] if len(l.split())>1 else ''
        elif l.startswith('f '):
            a=[q.split('/') for q in l.split()[1:]];FV.append([int(q[0])-1 for q in a]);FT.append([int(q[1])-1 if len(q)>1 and q[1] else 0 for q in a]);G.append(g)
    return np.array(V,F),np.array(VT,F),FV,FT,np.array(G)
C=D+'../../../cache_basis.npz'
if os.path.exists(C):
    z=np.load(C,allow_pickle=True);BV,BT,BF,BFT,BG=z['BV'],z['BT'],z['BF'],z['BFT'],z['BG']
else:
    BV,BT,a,b,BG=_obj(D+'3dobjs/base.obj');BF=np.array([q if len(q)==4 else q+[q[-1]] for q in a]);BFT=np.array([q if len(q)==4 else q+[q[-1]] for q in b]);np.savez(C,BV=BV,BT=BT,BF=BF,BFT=BFT,BG=BG)
_T={}
def doel(naam):
    if naam not in _T:
        p=D+'targets/'+naam+'.target';I=[];X=[]
        if not os.path.exists(p):raise Exception('geen vorm '+naam)
        for l in open(p):
            if l[:1]=='#' or not l.strip():continue
            q=l.split();I.append(int(q[0]));X.append([float(v) for v in q[1:4]])
        _T[naam]=(np.array(I,int),np.array(X,F).reshape(-1,3))
    return _T[naam]
def vorm(ras=(0,0,1),man=1.,leeftijd=30,spier=.5,gewicht=.5,lengte=.5,prop=.6,details={},mimiek={}):
    """ras = (afrikaans, aziatisch, kaukasisch) aandelen; leeftijd in jaren; details en mimiek: {'nose/nose-hump':.4} waarde -1..1"""
    V=BV.copy();s=sum(ras);R=dict(zip(('african','asian','caucasian'),(r/s for r in ras)))
    a=(leeftijd-1)/9*.1875 if leeftijd<10 else .1875+(leeftijd-10)/15*.3125 if leeftijd<25 else .5+(leeftijd-25)/65*.5
    if a<.5:A=dict(baby=max(0,1-a*5.3333),young=max(0,(a-.1875)*3.2),old=0);A['child']=max(0,min(1,5.3333*a)-A['young'])
    else:A=dict(baby=0,child=0,old=a*2-1);A['young']=1-A['old']
    G=dict(male=man,female=1-man);dr=lambda v,n:{('max'+n):max(0,2*v-1),('min'+n):max(0,1-2*v),('average'+n):1-abs(2*v-1)}
    M=dr(spier,'muscle');Wt=dr(gewicht,'weight');H={'maxheight':max(0,2*lengte-1),'minheight':max(0,1-2*lengte)};P={'idealproportions':max(0,2*prop-1),'uncommonproportions':max(0,1-2*prop)}
    def bij(n,w):
        if w>1e-4:
            i,x=doel(n);np.add.at(V,i,x*w)
    for g,gw in G.items():
        for l,lw in A.items():
            for r,rw in R.items():bij(f'macrodetails/{r}-{g}-{l}',gw*lw*rw)
            for m,mw in M.items():
                for q,qw in Wt.items():
                    k=gw*lw*mw*qw
                    if k<1e-4:continue
                    bij(f'macrodetails/universal-{g}-{l}-{m}-{q}',k)
                    for h,hw in H.items():bij(f'macrodetails/height/{g}-{l}-{m}-{q}-{h}',k*hw)
                    for p,pw in P.items():bij(f'macrodetails/proportions/{g}-{l}-{m}-{q}-{p}',k*pw)
    PAR=[('incr','decr'),('up','down'),('out','in'),('forward','backward'),('convex','concave'),('uncompress','compress')]
    def det(n,v):
        for q in ([n] if not n.startswith('*') else [n[1:].replace('/','/l-',1),n[1:].replace('/','/r-',1)]):
            if os.path.exists(D+'targets/'+q+'.target'):bij(q,v);continue
            for a_,b_ in PAR:
                w=q+'-'+(a_ if v>=0 else b_)
                if os.path.exists(D+'targets/'+w+'.target'):bij(w,abs(v));break
            else:raise Exception('onbekend detail '+n)
    for n,v in details.items():det(n,v)
    for n,v in mimiek.items():
        for r,rw in R.items():bij(f'expression/units/{r}/{n}',v*rw)
    return V
# ---------- skelet
SK=json.load(open(D+'rigs/default.mhskel'));WG=json.load(open(D+'rigs/default_weights.mhw'))['weights'];BONES=[]
def _vol(b):
    if b in BONES:return
    p=SK['bones'][b]['parent']
    if p:_vol(p)
    BONES.append(b)
for b in SK['bones']:_vol(b)
OUD={b:SK['bones'][b]['parent'] for b in BONES};NRB={b:i for i,b in enumerate(BONES)}
WM=np.zeros((len(BV),len(BONES)));
for b,L in WG.items():
    if b in NRB:
        for i,w in L:WM[int(i),NRB[b]]=w
_s=WM.sum(1);WM[_s<=0,NRB['root']]=1;WM/=WM.sum(1,keepdims=True)
def gewr(V,n):return V[np.array(SK['joints'][n],int)].mean(0)
def joints(V):return {b:(gewr(V,SK['bones'][b]['head']),gewr(V,SK['bones'][b]['tail'])) for b in BONES}
def rot(as_,h):
    a=np.array(as_,F);a/=np.linalg.norm(a)+1e-12;c,s=math.cos(h),math.sin(h);x,y,z=a;K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]);return np.eye(3)+s*K+(1-c)*K@K
def van_naar(a,b):
    a=np.array(a,F);b=np.array(b,F);a/=np.linalg.norm(a);b/=np.linalg.norm(b);v=np.cross(a,b);c=a@b
    if c<-.9999:
        p=np.cross(a,[1,0,0]);p=p if np.linalg.norm(p)>.1 else np.cross(a,[0,1,0]);return rot(p,math.pi)
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+K+K@K/(1+c)
class Pose:
    """draai botten; R[b] = draaiing van bot b ten opzichte van de ruststand in wereldassen (of None: volgt de ouder)"""
    def __init__(s,V):s.V=V;s.J=joints(V);s.R={};s.T=np.zeros(3)
    def reken(s):
        s.M={}
        for b in BONES:
            p=OUD[b];h=s.J[b][0]
            if p is None:
                R=s.R.get(b,np.eye(3));s.M[b]=(R,h+s.T-R@h)
            else:
                Rp,tp=s.M[p];hn=Rp@h+tp;R=s.R[b] if b in s.R else (s.L[b]@Rp if hasattr(s,'L') and b in s.L else Rp);s.M[b]=(R,hn-R@h)
        return s
    def punt(s,b,eind=0):R,t=s.M[b];return R@s.J[b][eind]+t
    def huid(s,V=None,W=None):
        V=s.V if V is None else V;W=WM if W is None else W;o=np.zeros_like(V)
        for i,b in enumerate(BONES):
            w=W[:,i]
            m=w>1e-5
            if m.any():
                R,t=s.M[b];o[m]+=w[m,None]*(V[m]@R.T+t)
        return o
def ik(a,l1,l2,doelp,hint):
    """twee botten: geeft gewricht en eindpunt"""
    a=np.array(a,F);d=np.array(doelp,F)-a;L=np.linalg.norm(d);L2=min(L,(l1+l2)*.9995);L2=max(L2,abs(l1-l2)*1.02);u=d/L;x=(l1*l1-l2*l2+L2*L2)/(2*L2);h=math.sqrt(max(0,l1*l1-x*x));n=np.array(hint,F)-a;n=n-u*(n@u);n/=np.linalg.norm(n)+1e-9;return a+u*x+n*h,a+u*L2
# ---------- voorwerpen die op het lichaam passen (ogen, wenkbrauwen, baard, kleding)
def mhclo(p):
    d=dict(verts=[],del_=[]);m=None
    for l in open(p,errors='ignore'):
        q=l.split()
        if not q or q[0][0]=='#':continue
        if q[0] in('x_scale','y_scale','z_scale'):d[q[0]]=(int(q[1]),int(q[2]),float(q[3]))
        elif q[0]=='obj_file':d['obj']=q[1]
        elif q[0]=='material':d['mat']=' '.join(q[1:])
        elif q[0]=='verts':m='v'
        elif q[0]=='delete_verts':m='d'
        elif m=='v' and (q[0].lstrip('-').isdigit()):
            if len(q)==1:d['verts'].append((int(q[0]),0,1,1.,0.,0.,0.,0.,0.))
            elif len(q)>=9:d['verts'].append(tuple([int(v) for v in q[:3]]+[float(v) for v in q[3:9]]))
            elif len(q)>=6:d['verts'].append(tuple([int(v) for v in q[:3]]+[float(v) for v in q[3:6]]+[0.,0.,0.]))
        elif m=='v':pass
        elif m=='d':
            t=l.replace('-',' - ').split();i=0
            while i<len(t):
                if i+2<len(t) and t[i+1]=='-':d['del_']+=list(range(int(t[i]),int(t[i+2])+1));i+=3
                else:d['del_'].append(int(t[i]));i+=1
    a=np.array(d['verts'],F);d['i']=a[:,:3].astype(int);d['w']=a[:,3:6];d['o']=a[:,6:9];return d
def pas(c,V):
    """zet het voorwerp op vorm V (ruststand); geeft punten en gewichten"""
    s=[1.,1.,1.]
    for k,n in enumerate(('x_scale','y_scale','z_scale')):
        if n in c:a,b,q=c[n];s[k]=abs(V[a][k]-V[b][k])/q
    P=(V[c['i']]*c['w'][:,:,None]).sum(1)+c['o']*np.array(s);W=(WM[c['i']]*np.abs(c['w'])[:,:,None]).sum(1);W/=np.maximum(W.sum(1,keepdims=True),1e-9);return P,W
def driehoek(f):f=np.asarray(f);t=np.concatenate([f[:,[0,1,2]],f[:,[0,2,3]]]);return t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]
def normaal(P,t):
    n=np.cross(P[t[:,1]]-P[t[:,0]],P[t[:,2]]-P[t[:,0]]);N=np.zeros_like(P)
    for k in range(3):np.add.at(N,t[:,k],n)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
if __name__=='__main__':
    V=vorm((.5,.4,.1),1,50);B=V[np.unique(BF[BG=='body'])];print('lichaam',len(B),B.min(0),B.max(0));print(sorted(set(BG))[:0],[g for g in sorted(set(BG)) if not g.startswith('joint')]);P=Pose(V).reken();print({b:P.punt(b).round(2).tolist() for b in ('root','spine01','neck01','head','upperarm01.L','lowerarm01.L','wrist.L','upperleg01.L','lowerleg01.L','foot.L','eye.L')});print('fout',np.abs(P.huid()-V).max())
