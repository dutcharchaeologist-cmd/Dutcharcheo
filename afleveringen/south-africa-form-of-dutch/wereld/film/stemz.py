# hele voice-over uit negen delen, met extra stilte op gekozen plekken -> film/vo.wav, film/woorden.json, film/delen.json
import json,subprocess,re,numpy as np
from scipy.io import wavfile
SR=48000;V0=.5;OUT='/tmp/claude-0/s/482401277063/scratchpad/kaap/film/'
# deel: (stilte na het deel, [(laatste woorden voor de stilte, extra seconden)])
P={1:(2.6,[('R. Water.',.7),('is Dutch.',.4),('whose is it now?',.3)]),
2:(1.2,[('the fresh river.',.6),('Water, water.',.8),('van Riebeeck. Remember',.4)]),
3:(2.6,[('inches of tobacco.',.7),('India and Indonesia.',1.3)]),
4:(1.3,[('to overcome later.',.4),('was never overcome.',.9)]),
5:(1.8,[('in the kitchen. In',.4),('and peel potatoes.',.8),('for her. Memme. Memme.',2.2),('as she did.',.8)]),
6:(1.6,[('Guru. Mister Teacher.',.4),('What angels are.',.7),('We need a teacher.',.7),('That became this book.',.6)]),
7:(1.4,[('it was theirs.',.5),("of Effendi's book.",.7),('I spoke Dutch.',1.1),('to include Afrikaans.',.5)]),
8:(1.9,[('got a government.',.7),('vote it out.',.7),('was twelve years old.',2.6),('and seventy-five dead.',1.0)]),
9:(9.0,[('The language did not.',.7),('and the enslaved.',.7),('not laughing now.',.6),('Dutch woman. Almost.',1.6),('on it later.',.6),('ever owned it.',.9),('in their notebooks.',.8),('The word stayed.',3.2)])}
n=lambda t:re.sub(r"[^a-z0-9]","",t.lower());X=[np.zeros(int(V0*SR),np.float32)];T=V0;W=[];ST=[]
import difflib
for i in range(1,10):
    r=subprocess.run(['ffmpeg','-v','error','-i',f'deel-{i}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],stdout=subprocess.PIPE,check=True).stdout;x=np.frombuffer(r,np.float32)
    tekst=[q for q in open(f'deel-{i}.txt').read().split() if n(q)];H=[(n(p),w[1],w[2]) for w in json.load(open(f'deel-{i}.json')) for p in w[0].replace('-',' ').split() if n(p)]
    # tijden op de scripttekst leggen
    tw=[(k,p) for k,q in enumerate(tekst) for p in q.replace('-',' ').split() if n(p)];tijd=[None]*len(tekst)
    for a,b,c in difflib.SequenceMatcher(None,[n(p) for _,p in tw],[h[0] for h in H],autojunk=False).get_matching_blocks():
        for d in range(c):
            k=tw[a+d][0];s,e=H[b+d][1:];tijd[k]=(min(s,tijd[k][0]),max(e,tijd[k][1])) if tijd[k] else (s,e)
    for k in range(len(tekst)):
        if tijd[k] is None:
            a=next((tijd[j][1] for j in range(k-1,-1,-1) if tijd[j]),0.);b=next((tijd[j][0] for j in range(k+1,len(tekst)) if tijd[j]),len(x)/SR);g=[j for j in range(len(tekst)) if tijd[j] is None and (j<=k or True)];m=k
            j0=k
            while j0>0 and tijd[j0-1] is None:j0-=1
            j1=k
            while j1+1<len(tekst) and tijd[j1+1] is None:j1+=1
            c=j1-j0+1;tijd[k]=(a+(b-a)*(k-j0)/c,a+(b-a)*(k-j0+1)/c)
            tijd[k]=tuple(tijd[k])
    na,extra=P[i];snij=[]
    for zin,sec in extra:
        q=zin.split();vol=0
        if zin in('van Riebeeck. Remember','in the kitchen. In'):q=q[:-1];vol=1
        for k in range(len(tekst)-len(q)+1):
            if tekst[k:k+len(q)]==q and (not vol or tekst[k+len(q)]==zin.split()[-1]):
                k2=k+len(q)-1;e=tijd[k2][1];s=tijd[k2+1][0] if k2+1<len(tekst) else len(x)/SR
                # stilste punt tussen twee woorden
                a,b=int(max(0,e-.05)*SR),int(min(len(x)/SR,max(s,e+.12)+.02)*SR);z=np.abs(x[a:b]);kk=np.convolve(z,np.ones(960)/960,'same');p=a+int(kk.argmin());snij.append((p,sec));break
        else:raise SystemExit('niet gevonden: %d %s'%(i,zin))
    snij.sort();ST.append(round(T,3));u=0;stuk=[]
    for p,sec in snij:stuk+=[x[u:p],np.zeros(int(sec*SR),np.float32)];u=p
    stuk.append(x[u:]);off=lambda t:sum(sec for p,sec in snij if p/SR<=t+.02)
    for k,q in enumerate(tekst):W.append([q,round(T+tijd[k][0]+off(tijd[k][0]),2),round(T+tijd[k][1]+off(tijd[k][0]),2),i])
    y=np.concatenate(stuk);X+=[y,np.zeros(int(na*SR),np.float32)];T+=len(y)/SR+na
x=np.concatenate(X);wavfile.write(OUT+'ruw.wav',SR,(np.clip(x,-1,1)*32767).astype(np.int16))
subprocess.run(['ffmpeg','-v','error','-y','-i',OUT+'ruw.wav','-af','highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=140:makeup=1.5,loudnorm=I=-17:TP=-2:LRA=8','-ar',str(SR),'-ac','1',OUT+'vo.wav'],check=True)
json.dump(W,open(OUT+'woorden.json','w'),ensure_ascii=False);json.dump(ST,open(OUT+'delen.json','w'));print('delen',ST,'einde stem %.1f'%W[-1][2],'totaal %.1f s = %.2f min'%(len(x)/SR,len(x)/SR/60),len(W),'woorden')
bad=[(a,b) for a,b in zip(W,W[1:]) if b[1]<a[1]-.01];print('volgorde fout:',bad[:4])
