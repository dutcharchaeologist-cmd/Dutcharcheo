"""Stem en geluiden voor de proef van de Indonesie-film.  python mixi.py  ->  proef-opening.wav, proef-slot.wav (48 kHz, stereo)
Geen muziek: die kiest de maker zelf. De geluiden komen uit de bibliotheek van Epidemic Sound en zijn voor deze versie opnieuw opgehaald."""
import subprocess,numpy as np,wave,os
B='/tmp/claude-0/s/482401277063/scratchpad/indonesie/werk/';SR=48000
def laad(p,mono=False):
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout
    a=np.frombuffer(r,np.float32).reshape(-1,2).copy();return a
G={n:laad(B+'tafel/snd/'+n+'.mp3') for n in ('boem','schuif','pionop','pionneer','papier','deur','slot','klok','zucht','kamer','kaart')}
for n,a in G.items():a/=max(1e-6,np.abs(a).max())          # elk geluid eerst op volle sterkte, daarna per plek geregeld
VO=laad(B+'voice/vo.wav')
def maak(t0,dur,cues,uit):
    N=int(dur*SR);m=np.zeros((N,2),np.float32);v=VO[int(t0*SR):int(t0*SR)+N];m[:len(v)]+=v
    for n,t,db,c0,cd,fi,fo in cues:
        a=G[n][int(c0*SR):int((c0+cd)*SR)].copy();k=len(a);e=np.ones(k,np.float32);ni,no=int(fi*SR),int(fo*SR)
        if ni:e[:ni]=np.linspace(0,1,ni)
        if no:e[-no:]*=np.linspace(1,0,no)
        a*=e[:,None]*10**(db/20);i=int((t-t0)*SR)
        if i<0:a=a[-i:];i=0
        a=a[:max(0,N-i)];m[i:i+len(a)]+=a
    f=int(.6*SR);m[-f:]*=np.linspace(1,0,f)[:,None];m=np.tanh(m*1.05)/np.tanh(1.05)*.97
    w=wave.open(uit,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(m,-1,1)*32767).astype(np.int16).tobytes());w.close()
    print(uit,round(dur,1),'s  piek',round(float(np.abs(m).max()),2))
O=[('kamer',0,-27,2,48,1.5,1),('boem',.15,-9,0,4.2,0,1.2),('zucht',2.5,-15,0,3.4,.1,.8),
 ('pionop',9.5,-13,0,3.5,.2,.7),('pionneer',14.3,-14,0,2.9,.1,.7),('zucht',19.5,-20,0,3.2,.1,.8),
 ('papier',22.0,-12,.24,1.1,0,.5),('papier',23.0,-13,.24,1.1,0,.5),('papier',23.9,-13,.24,1.1,0,.5),('zucht',25.2,-21,0,3,.1,.8),
 ('deur',26.3,-9,0,3,.05,.3),('slot',28.8,-8,0,1.9,0,.2),('zucht',31.5,-20,0,3.2,.1,.8),('schuif',33.7,-17,0,1.2,.05,.3),
 ('schuif',38.0,-11,0,1.2,.05,.2),('schuif',38.75,-13,0,1.2,.05,.3),('klok',39.5,-19,5,4.3,.5,.9),('zucht',43.2,-18,0,3.2,.1,.8),('boem',44.0,-15,0,4.2,0,1.5)]
S=[('kamer',764,-27,10,26,1,2.5),('zucht',766.5,-18,0,3.4,.1,.8)]+[('kaart',t-.05,g,0,1.3,0,.4) for t,g in ((777.3,-11),(778.3,-13),(779.4,-14),(780.6,-15),(781.8,-16),(783.0,-17))]+[('boem',784.3,-17,0,4.2,0,1.5)]
maak(0,48,O,B+'tafel/proef-opening.wav');maak(764,26,S,B+'tafel/proef-slot.wav')
