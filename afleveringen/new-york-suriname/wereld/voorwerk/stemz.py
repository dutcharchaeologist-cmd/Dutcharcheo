# hele voice-over uit twaalf delen, met extra stilte op gekozen plekken -> film/vo.wav, film/woorden.json, film/delen.json, film/zinnen.json
import os as _os;WERK=_os.environ.get('NY_WERK',_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'..','..','..','werkmap',''))
import json,subprocess,re,difflib,numpy as np
from scipy.io import wavfile
SR=48000;V0=.45;OUT=WERK+'ny/film/'
# deel: (stilte na het deel, [(laatste woorden voor de stilte, extra seconden)])
P={1:(1.3,[('All of it.',2.3),('For Suriname.',.7),('of South America.',1.5),('about that trade.',.5),('sixteen seventy-three.',.7),('Dutch held both.',1.2),('trade at all?',1.7),('change three times.',.4)]),
2:(1.0,[('Dutch ship arrived.',.5),('Dutch, a canal.',1.6),('New Amsterdam.',1.0),('clear the land.',.9),('want this place?',.4),('with a hat.',.9),('became felt hats.',.7)]),
3:(1.9,[('a superb harbor.',.5),('asked for it?',.5),('Forty beaver skins.',1.0),('Or the Lenape.',.5),('armed ships anyway.',.6),('to install bishops.',.9),('in New Amsterdam.',.7)]),
4:(2.4,[('any good gunpowder.',.4),('keep your house.',.5),('put back together.',.7),('of your window.',1.4),('him to fight?',1.3),('was Balthazar Stuyvesant.',.7),('His own son.',1.2),("the duke's name.",.6)]),
5:(1.3,[('it held both.',.6),('Kali\'na and Lokono.',.4),('boiled into sugar.',.4),('through the night.',.3),('profit was not.',1.3),('about fifty refineries.',.3)]),
6:(1.6,[('went to war.',.6),('Cornelis Evertsen.',.3),('his head instead.',.8),('fifty gold pieces.',.9),('under Abraham Crijnssen.',.4),('it surrendered.',.3),('called it rebellion.',.8)]),
7:(1.8,[('signed anything yet.',.7),('trade should be.',.5),('never names Suriname.',.8),('What it has is a rule.',.3),('in the picture.',.8),('nearly three years.',.4),('than three months.',.7)]),
8:(2.2,[('the fort back.',.5),('soldiers held both.',.9),('picture from May.',.4),('The Dutch.',.8),('sixty-eight enslaved people.',.5),('and twenty-six cattle.',1.0)]),
9:(2.4,[('to stop them.',1.0),('in New York.',.7),('flags are Dutch.',.6),('in his hat.',1.0),('garrison is small.',.4),('of his cannon.',.8),('city is Dutch.',1.1),('name you know.',.7)]),
10:(1.6,[('two Dutch flags.',1.0),('give that back?',.7),('captured at sea.',.3),('France for survival.',.6),('exchange for it."',.8)]),
11:(2.2,[('sixteen seventy-two.',.8),('held New York?',.6),('England.',.6),('held Suriname?',.6),('The Dutch.',1.0),('New York again.',.7),('he was sorry.',.8),('Duke of York.',1.1),('One rewound it.',1.0),('you have done?',2.4),('a bad exchange.',1.0)]),
12:(8.0,[('New York. Suriname.',.7),('was a city.',.6),('goods and slaves."',1.4),('escaped after them.',.7),('in nineteen seventy-five.',1.5),('third of Suriname?',1.0),('Amsterdam.',1.6),('the Dutch lost.',1.2)])}
n=lambda t:re.sub(r"[^a-z0-9]","",t.lower());X=[np.zeros(int(V0*SR),np.float32)];T=V0;W=[];ST=[]
for i in range(1,13):
    r=subprocess.run(['ffmpeg','-v','error','-i',f'deel-{i}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],stdout=subprocess.PIPE,check=True).stdout;x=np.frombuffer(r,np.float32)
    tekst=[q for q in open(f'deel-{i}.txt').read().split() if n(q)];H=[(n(p),w[1],w[2]) for w in json.load(open(f'deel-{i}.json')) for p in w[0].replace('-',' ').split() if n(p)]
    tw=[(k,p) for k,q in enumerate(tekst) for p in q.replace('-',' ').split() if n(p)];tijd=[None]*len(tekst)
    for a,b,c in difflib.SequenceMatcher(None,[n(p) for _,p in tw],[h[0] for h in H],autojunk=False).get_matching_blocks():
        for d in range(c):
            k=tw[a+d][0];s,e=H[b+d][1:];tijd[k]=(min(s,tijd[k][0]),max(e,tijd[k][1])) if tijd[k] else (s,e)
    k=0
    while k<len(tekst):
        if tijd[k] is None:
            j1=k
            while j1+1<len(tekst) and tijd[j1+1] is None:j1+=1
            a=tijd[k-1][1] if k else 0.;b=tijd[j1+1][0] if j1+1<len(tekst) else len(x)/SR;g=np.cumsum([0]+[len(q)+1 for q in tekst[k:j1+1]],dtype=float);g/=g[-1]
            for j in range(k,j1+1):tijd[j]=(a+(b-a)*g[j-k],a+(b-a)*g[j-k+1])
            k=j1
        k+=1
    na,extra=P[i];snij=[]
    for zin,sec in extra:
        q=zin.split()
        for k in range(len(tekst)-len(q)+1):
            if tekst[k:k+len(q)]==q and not(len(q)==1 and k and tekst[k-1][-1] not in '.?!"'):
                k2=k+len(q)-1;e=tijd[k2][1];s=tijd[k2+1][0] if k2+1<len(tekst) else len(x)/SR
                a,b=int(max(0,e-.05)*SR),int(min(len(x)/SR,max(s,e+.12)+.02)*SR);z=np.abs(x[a:b]);kk=np.convolve(z,np.ones(960)/960,'same');p=a+int(kk.argmin());snij.append((p,sec));break
        else:raise SystemExit('niet gevonden: %d %s'%(i,zin))
    snij.sort();ST.append(round(T,3));u=0;stuk=[]
    for p,sec in snij:stuk+=[x[u:p],np.zeros(int(sec*SR),np.float32)];u=p
    stuk.append(x[u:]);off=lambda t:sum(sec for p,sec in snij if p/SR<=t+.02)
    for k,q in enumerate(tekst):W.append([q,round(T+tijd[k][0]+off((tijd[k][0]+tijd[k][1])/2),2),round(T+tijd[k][1]+off((tijd[k][0]+tijd[k][1])/2),2),i])
    y=np.concatenate(stuk);X+=[y,np.zeros(int(na*SR),np.float32)];T+=len(y)/SR+na
x=np.concatenate(X);wavfile.write(OUT+'ruw.wav',SR,(np.clip(x,-1,1)*32767).astype(np.int16))
subprocess.run(['ffmpeg','-v','error','-y','-i',OUT+'ruw.wav','-af','highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=140:makeup=1.5,loudnorm=I=-17:TP=-2:LRA=8','-ar',str(SR),'-ac','1',OUT+'vo.wav'],check=True)
json.dump(W,open(OUT+'woorden.json','w'),ensure_ascii=False);json.dump(ST,open(OUT+'delen.json','w'));print('delen',ST,'einde stem %.1f'%W[-1][2],'totaal %.1f s = %.2f min'%(len(x)/SR,len(x)/SR/60),len(W),'woorden')
print('volgorde fout:',[(a,b) for a,b in zip(W,W[1:]) if b[1]<a[1]-.01][:4])
# zinnen met echte tijden
t=open('/home/user/Dutcharcheo/afleveringen/new-york-suriname/script-en.txt').read().strip();Z=[];k=0
for ai,p in enumerate(p.strip() for p in t.split('\n\n')):
    for s in re.findall(r'[^.?!]+[.?!]+["”]?',p):
        s=s.strip();m=len(s.split());w=W[k:k+m];assert [q[0] for q in w]==s.split(),(s,[q[0] for q in w]);Z.append(dict(id='z%03d'%len(Z),al=ai,deel=w[0][3],van=w[0][1],tot=w[-1][2],tekst=s));k+=m
assert k==len(W);json.dump(Z,open(OUT+'zinnen.json','w'),ensure_ascii=False,indent=0);print(len(Z),'zinnen')
for z in Z:print(z['id'],z['deel'],'%6.2f %6.2f'%(z['van'],z['tot']),z['tekst'][:110])
