# eindcontrole.py FILM.mp4 [deel] : meet de uiteindelijke film. deel = vorm | beeld | geluid | tekst (los te draaien, zodat ze naast elkaar kunnen)
import sys,subprocess,re,json,numpy as np
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');F=sys.argv[1];W=sys.argv[2] if len(sys.argv)>2 else 'vorm'
r=lambda *a,**k:subprocess.run(a,capture_output=True,text=True,**k);tc=lambda t:'%d:%05.2f'%(t//60,t%60)
def bewaar(**k):json.dump(k,open(D+'meting_%s.json'%W,'w'),ensure_ascii=False,indent=1)   # maak_qa.py leest dit
if W=='vorm':
    J=json.loads(r('ffprobe','-v','error','-count_packets','-show_entries','stream=codec_name,profile,width,height,pix_fmt,r_frame_rate,sample_rate,channels,nb_read_packets,bit_rate,duration','-show_entries','format=duration,size,bit_rate','-of','json',F).stdout)
    for s in J['streams']:print({k:v for k,v in s.items() if v not in('unknown',)})
    print(J['format']);b=open(F,'rb').read(200);print('faststart (moov voor mdat):',b.find(b'moov')>=0 or 'moov' in r('ffprobe','-v','trace','-i',F).stderr.split('mdat')[0]);bewaar(stromen=J['streams'],vorm=J['format'],faststart=b.find(b'moov')>=0 or 'moov' in r('ffprobe','-v','trace','-i',F).stderr.split('mdat')[0])
if W=='beeld':
    # elk beeld op 96x54: zwart, stilstaand, dubbel, en sprongen
    p=subprocess.Popen(['ffmpeg','-v','error','-i',F,'-vf','scale=96:54:flags=area','-f','rawvideo','-pix_fmt','gray','-'],stdout=subprocess.PIPE);n=96*54;V=[];
    while True:
        b=p.stdout.read(n)
        if len(b)<n:break
        V.append(np.frombuffer(b,np.uint8))
    V=np.array(V).astype(np.float32).reshape(-1,54,96);m=V.mean((1,2));d=np.abs(np.diff(V,axis=0)).mean((1,2));print(len(V),'beelden; donkerste gemiddelde %.1f bij %s; lichtste %.1f'%(m.min(),tc(m.argmin()/24),m.max()));print('zwarte beelden (gemiddeld onder 6):',[int(i) for i in np.where(m<6)[0]][:20]);z=np.where(d<.02)[0];print('precies gelijke opvolgende beelden:',len(z),[tc(i/24) for i in z[:10]])
    # stilstand: langer dan 1 s nagenoeg geen verandering
    c=np.convolve(d,np.ones(24)/24,'valid');print('rustigste seconde: verandering %.3f bij %s'%(c.min(),tc(c.argmin()/24)))
    # losse flits: beeld wijkt sterk af terwijl buren op elkaar lijken
    a,b_,c_=V[:-2],V[1:-1],V[2:];x=np.abs(b_-(a+c_)/2).reshape(len(b_),6,9,16,6).mean((2,4)) if False else np.abs(b_-(a+c_)/2);y=np.abs(a-c_);X=x.reshape(-1,6,9,8,12).mean((2,4));Y=y.reshape(-1,6,9,8,12).mean((2,4));q=(X-.75*Y).max((1,2));k=np.argsort(-q)[:12];print('sterkste losse uitschieters:',[(int(i)+1,tc((i+1)/24),round(float(q[i]),1)) for i in k])
    s=np.argsort(-d)[:10];print('grootste stappen tussen twee beelden:',[(int(i)+1,tc((i+1)/24),round(float(d[i]),1)) for i in s]);bewaar(n=len(V),zwart=int((m<6).sum()),donkerst=[round(float(m.min()),1),tc(m.argmin()/24)],gelijk=len(z),rust=[round(float(c.min()),3),tc(c.argmin()/24)],los=[[int(i)+1,tc((i+1)/24),round(float(q[i]),1)] for i in k],stap=[[int(i)+1,tc((i+1)/24),round(float(d[i]),1)] for i in s])
if W=='geluid':
    o=r('ffmpeg','-hide_banner','-nostats','-i',F,'-vn','-af','ebur128=peak=true,silencedetect=n=-55dB:d=0.7','-f','null','-').stderr;q=o[o.rfind('Summary'):];print(re.search(r'I:\s*(-?[\d.]+) LUFS',q)[0],'|',re.search(r'LRA:\s*(-?[\d.]+)',q)[0],'|',re.search(r'Peak:\s*(-?[\d.]+)',q)[0]);print('stiltes onder -55 dB langer dan 0,7 s:',re.findall(r'silence_start: ([\d.]+)',o)[:20],re.findall(r'silence_duration: ([\d.]+)',o)[:20]);g=lambda p:float(re.search(p,q)[1]);bewaar(lufs=g(r'I:\s*(-?[\d.]+) LUFS'),lra=g(r'LRA:\s*(-?[\d.]+)'),piek=g(r'Peak:\s*(-?[\d.]+)'),stil=[[tc(float(a)),float(b)] for a,b in zip(re.findall(r'silence_start: ([\d.]+)',o),re.findall(r'silence_duration: ([\d.]+)',o))])
if W=='tekst':
    T=json.load(open(D+'teksten.json'));L=[(a,b,x) for a,b,_,x in T];print(len(L),'bronregels; kortste',sorted(round(b-a,1) for a,b,_ in L)[:4]);ov=[(tc(L[i][0]),tc(L[i+1][0])) for i in range(len(L)-1) if L[i][1]>L[i+1][0]];print('overlap bronregels:',ov)
    S=open(D+'ondertitels-en.srt').read().strip().split('\n\n');h=lambda s:sum(float(x.replace(',','.'))*k for x,k in zip(s.split(':'),(3600,60,1)));R=[]
    for s in S:
        q=s.split('\n');a,b=map(h,q[1].split(' --> '));R.append((a,b,' '.join(q[2:]),max(map(len,q[2:])),len(q)-2))
    print(len(R),'ondertitels; overlap',sum(R[i][1]>R[i+1][0] for i in range(len(R)-1)),'; langste regel',max(x[3] for x in R),'; meer dan twee regels',sum(x[4]>2 for x in R));cps=[(len(x[2])/(x[1]-x[0]),tc(x[0]),x[2]) for x in R];cps.sort(reverse=True);print('snelste leestempo (tekens per seconde):',[(round(a,1),b,c[:40]) for a,b,c in cps[:4]]);print('laatste ondertitel eindigt op',tc(R[-1][1]));bewaar(bron=len(L),bronoverlap=len(ov),kort=min(round(b-a,1) for a,b,_ in L),srt=len(R),srtoverlap=sum(R[i][1]>R[i+1][0] for i in range(len(R)-1)),lang=max(x[3] for x in R),drie=sum(x[4]>2 for x in R),snel=[round(cps[0][0],1),cps[0][1]])
