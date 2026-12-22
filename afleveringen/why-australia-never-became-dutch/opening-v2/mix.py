import subprocess,numpy as np
from scipy.io import wavfile
SR=48000;D='/tmp/claude-0/s/482401277063/scratchpad/';N=int(56.9*SR);O=3.4
def ld(f,af='anull'):
    r=subprocess.run(['ffmpeg','-v','error','-i',f,'-af',af,'-ac','2','-ar',str(SR),'-f','f32le','-'],stdout=subprocess.PIPE,check=True).stdout;return np.frombuffer(r,np.float32).reshape(-1,2).copy()
S=lambda n,af='anull':ld(D+'tafel/snd/'+n+'.mp3',af)
db=lambda x:10**(x/20);M=np.zeros((N,2),np.float32);VO=ld(D+'tafel/stem.wav')
def norm(x,p):return x/np.abs(x).max()*db(p)
def zet(x,t,g=0,a=0,b=None,fi=.004,fo=.03):
    x=x[int(a*SR):None if b is None else int(b*SR)].copy();n=len(x);f=np.ones(n,np.float32);k=int(fi*SR);f[:k]=np.linspace(0,1,k);k=min(n,int(fo*SR));f[-k:]*=np.linspace(1,0,k);x*=f[:,None]*db(g);i=int(t*SR);j=min(N,i+n)
    if i<0:x=x[-i:];i=0
    M[i:j]+=x[:j-i]
def bed(x,t0,t1,pts):
    n=int((t1-t0)*SR);y=np.tile(x,(n//len(x)+1,1))[:n];tt=t0+np.arange(n)/SR;M[int(t0*SR):int(t0*SR)+n]+=y*db(np.interp(tt,[p[0] for p in pts],[p[1] for p in pts]))[:,None]
NO=40.39809523809523
zee=norm(S('zee'),-6);dr=norm(S('drone','highpass=f=45'),-6);ht=norm(S('hart','lowpass=f=900'),-6)
bed(zee,0,NO+.03,[(0,-60),(.35,-13),(2.9,-13),(3.6,-25),(34.8,-26),(35.8,-17),(39.2,-16),(NO,-16),(NO+.03,-60)])
bed(dr[int(8*SR):],2.2,NO+.03,[(2.2,-60),(4.5,-22),(13,-18),(22,-20),(33,-16),(39.5,-13),(NO,-11),(NO+.03,-60)])
bed(ht,21.9,NO+.02,[(21.9,-30),(27,-18),(36,-13),(NO,-10),(NO+.02,-60)])
bed(dr[int(38*SR):],45.2,56.12,[(45.2,-50),(47,-22),(53,-16),(56,-11),(56.12,-60)])
h=norm(S('hamer'),-3);hits=(10.39,10.92,11.45)
for t,a,g in((.5,hits[0],-5),(1.15,hits[1],-3),(1.8,hits[2],-1)):zet(h,t,g,a-.004,a+.46,fo=.25)
bo=norm(S('boem'),-3);zet(bo,1.8,-7,fo=1.5);zet(bo,56.12,-2,0,.75,fo=.4);zet(h,56.12,-3,hits[2]-.004,hits[2]+.46,fo=.2)
w1,w2,ri=[norm(S(x),-6) for x in('w1','w2','riser')]
for x,pk,t,g in((w1,.78,8.75,-9),(ri,.92,13.2,-6),(w2,1.19,13.5,-9),(w1,.78,21.95,-7),(w2,1.19,26.75,-10),(w1,.78,30.6,-10),(w2,1.19,35.25,-10),(w2,1.19,45.5,-13),(w1,.78,54.3,-8)):zet(x,t-pk,g,fo=.3)
v=[norm(S(x),-6) for x in('vel1','vel2','vel3')];pk=(.367,.23,.32)
for i,t in enumerate((42.55,42.85,43.15,43.45,43.75)):zet(v[i%3],t-pk[i%3],-6+(i%2)*-2,fo=.2);zet(bo,t,-20,0,.35,fo=.3)
zet(norm(S('papier'),-6),45.25-.5,-8,1.84,3.7,fo=.4);zet(bo,45.27,-13,0,.9,fo=.7)
zet(norm(S('blaas'),-4),NO-.16,-3);zet(norm(S('lucifer'),-4),41.12,-5)
M=M+VO[:N];pk_=np.abs(M).max();M=np.tanh(M*1.02)
wavfile.write(D+'tafel/mix_r.wav',SR,(np.clip(M,-1,1)*32767).astype(np.int16));print('piek',pk_)
