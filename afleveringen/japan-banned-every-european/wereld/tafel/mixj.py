# Geluid: stem + geluiden, zonder muziek. python mixj.py [eind in s]  ->  tafel/mix.wav, tafel/los-stem.wav, tafel/los-geluiden.wav
import sys,subprocess,numpy as np
from scipy.io import wavfile
SR=48000;D='/tmp/claude-0/s/482401277063/scratchpad/japan/werk/';E=float(sys.argv[1]) if len(sys.argv)>1 else 79.0;N=int(E*SR)
def ld(f,af='anull'):
    r=subprocess.run(['ffmpeg','-v','error','-i',f,'-af',af,'-ac','2','-ar',str(SR),'-f','f32le','-'],stdout=subprocess.PIPE,check=True).stdout;return np.frombuffer(r,np.float32).reshape(-1,2).copy()
S=lambda n,af='anull':ld(D+'tafel/snd/'+n+'.mp3',af);db=lambda x:10**(x/20);M=np.zeros((N,2),np.float32)
def norm(x,p):return x/np.abs(x).max()*db(p)
def zet(x,t,g=0,a=0,b=None,fi=.004,fo=.03):
    x=x[int(a*SR):None if b is None else int(b*SR)].copy();n=len(x);f=np.ones(n,np.float32);k=max(1,int(fi*SR));f[:k]=np.linspace(0,1,k);k=max(1,min(n,int(fo*SR)));f[-k:]*=np.linspace(1,0,k);x*=f[:,None]*db(g);i=int(t*SR);j=min(N,i+n)
    if i<0:x=x[-i:];i=0
    if j>i:M[i:j]+=x[:j-i]
def bed(x,t0,t1,pts):
    t1=min(t1,E);n=int((t1-t0)*SR)
    if n<=0:return
    y=np.tile(x,(n//len(x)+1,1))[:n];tt=t0+np.arange(n)/SR;M[int(t0*SR):int(t0*SR)+n]+=y*db(np.interp(tt,[p[0] for p in pts],[p[1] for p in pts]))[:,None]
zee=norm(S('zee'),-6);dr=norm(S('drone','highpass=f=45'),-6);bo=norm(S('boem'),-3);w1,w2=[norm(S(x),-6) for x in('w1','w2')];v=[norm(S(x),-6) for x in('vel1','vel2','vel3')];pk=(.367,.23,.32);P_=norm(S('papier'),-6)
exec(open(D+'tafel/geluidj.py').read())
G=M.copy();V=ld(D+'voice/vo.wav')[:N];V=np.pad(V,((0,N-len(V)),(0,0)));f=np.ones(N,np.float32);k=int(1.2*SR);k=int((1.2 if E<400 else 2.6)*SR);f[-k:]=np.linspace(1,0,k)
for n_,x in(('mix',G+V),('los-stem',V),('los-geluiden',G)):
    y=np.tanh(x*1.02)*f[:,None];wavfile.write(D+f'tafel/{n_}.wav',SR,(np.clip(y,-1,1)*32767).astype(np.int16))
print('piek',round(float(np.abs(G+V).max()),2),'geluiden',round(float(np.abs(G).max()),2))
