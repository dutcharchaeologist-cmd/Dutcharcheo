"""Stem en geluiden voor de hele Indonesie-film.  python mixfilm.py  ->  mix.wav, los-stem.wav, los-geluiden.wav (48 kHz, stereo, 790 s)
Geen muziek: die kiest de maker zelf. De geluiden komen uit de bibliotheek van Epidemic Sound (via Higgsfield) en worden per versie opnieuw opgehaald in snd/."""
import subprocess,numpy as np,wave
B='/tmp/claude-0/s/482401277063/scratchpad/indonesie/werk/';SR=48000;T=790
def laad(p):
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout;return np.frombuffer(r,np.float32).reshape(-1,2).copy()
G={n:laad(B+'tafel/snd/'+n+'.mp3') for n in ('boem','schuif','pionop','pionneer','papier','deur','slot','klok','zucht','kamer','kaart')}
for a in G.values():a/=max(1e-6,np.abs(a).max())
N=T*SR;fx=np.zeros((N,2),np.float32);vo=np.zeros((N,2),np.float32);v=laad(B+'voice/vo.wav');vo[:len(v)]=v[:N]
def zet(n,t,db,c0=0,cd=None,fi=.02,fo=.3):
    a=G[n][int(c0*SR):int((c0+(cd or 99))*SR)].copy();k=len(a);e=np.ones(k,np.float32);ni,no=min(k,int(fi*SR)),min(k,int(fo*SR))
    if ni:e[:ni]=np.linspace(0,1,ni)
    if no:e[-no:]*=np.linspace(1,0,no)
    a*=e[:,None]*10**(db/20);i=int(t*SR)
    if i<0:a=a[-i:];i=0
    a=a[:max(0,N-i)];fx[i:i+len(a)]+=a
# kamertoon onder de hele film (stukken van 50 s die in elkaar overlopen)
t=0
while t<T:zet('kamer',t,-28,2,50,3,3);t+=47
exec(open(B+'tafel/geluidi.py').read())
f=int(1.5*SR);fx[-f:]*=np.linspace(1,0,f)[:,None]
def schrijf(n,m):
    m=np.tanh(m*1.05)/np.tanh(1.05)*.97;w=wave.open(B+'tafel/'+n,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(m,-1,1)*32767).astype(np.int16).tobytes());w.close();print(n,'piek',round(float(np.abs(m).max()),2))
schrijf('mix.wav',vo+fx);schrijf('los-stem.wav',vo);schrijf('los-geluiden.wav',fx)
