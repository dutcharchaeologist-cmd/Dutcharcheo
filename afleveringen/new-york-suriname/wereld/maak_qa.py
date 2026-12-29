# maak_qa.py FILM.mp4 UIT.md : vult het controlerapport met de metingen van de film zelf (eerst eindcontrole.py draaien voor vorm, beeld, geluid en tekst)
import sys,os,json,csv,datetime,subprocess,re
D=os.path.dirname(os.path.abspath(__file__))+'/';FILM,UIT=sys.argv[1],sys.argv[2];M={w:json.load(open(D+'meting_%s.json'%w)) for w in('vorm','beeld','geluid','tekst')}
nl=lambda x,d=1:('%.*f'%(d,x)).replace('.',',');duiz=lambda n:'{:,}'.format(n).replace(',','.');V,A=M['vorm']['stromen'][:2];b=M['beeld'];g=M['geluid'];t=M['tekst'];n=int(V['nb_read_packets']);s=n/24;mb=int(M['vorm']['vorm']['size'])/1e6
lees=lambda p:open(D+p,encoding='utf8').read().strip() if os.path.exists(D+p) else 'ONTBREEKT: '+p
# negen momenten: vlag in de code naast forten.json (vlagtoets.py), met de regel die in beeld staat
F={m['id']:m for m in json.load(open(next(p for p in(D+'forten.json',D+'../forten.json') if os.path.exists(p))))['momenten']}
TX=json.load(open(D+'teksten.json'))
def regel(m):
    r=m.get('regel_in_beeld')
    if not r:return 'geen tekstregel, wel naambord en stem'
    a=[x[0] for x in TX if r in x[3]];return r+(' (%d:%02d)'%(a[0]//60,a[0]%60) if a else 'geen tekstregel')
o=subprocess.run([sys.executable,D+'vlagtoets.py'],capture_output=True,text=True).stdout.strip().split('\n');W={'NL':'Nederlands','EN':'Engels','WIC':'Nederlands'};VL='| Moment | Tijd | Manhattan | Suriname | Tekst in beeld | Test |\n|---|---|---|---|---|---|\n'
for r in o[:-1]:
    i=r.split()[0];m=F[i];tijd=re.search(r'\d+:\d\d\.\d',r)[0].replace('.',',');VL+='| %s | %s | %s | %s | %s | %s |\n'%(m['label'],tijd,W.get(m['manhattan'],m['manhattan']),W.get(m['suriname'],m['suriname']),regel(m),r.split()[-1])
VL+='\nUitkomst van de test: %s.'%o[-1]
# beeldsoorten uit de shotlijst, elke seconde een keer
S={};
for r in csv.DictReader(open(D+'Shotlist.csv')):S[r['visual_mode']]=S.get(r['visual_mode'],0)+float(r['seconds'])
tot=sum(S.values());rij=[('Echt archief: schilderijen, prenten, kaarten, documenten, foto en film','25%',S.get('archival',0)),('Bewegende landkaart','20%',S.get('geography',0)),('Miniatuurwereld','15%',S.get('miniature',0)),('Nagebouwde ruimtes en scènes (altijd met label)','30%',S.get('reconstruction',0)),('Voorwerpen en uitleg','10%',S.get('object',0)+S.get('graphics',0))]
SO='| Soort | Streven | In de film |\n|---|---|---|\n'+'\n'.join('| %s | %s | %s%% (%d s) |'%(a,w,nl(100*x/tot),round(x)) for a,w,x in rij)
X=json.load(open(D+'qa_extra.json')) if os.path.exists(D+'qa_extra.json') else {}
d=datetime.date.today();mnd='januari februari maart april mei juni juli augustus september oktober november december'.split()[d.month-1]
W=dict(DATUM='%d %s %d'%(d.day,mnd,d.year),FILM=os.path.basename(FILM),LENGTE='%d:%02d (%s beelden, %s per seconde)'%(s//60,round(s%60),duiz(n),V['r_frame_rate'].split('/')[0]),BEELD='%s x %s, H.264 %s, gemiddeld %s Mbit/s, bestand %s MB'%(V['width'],V['height'],V['profile'],nl(int(V['bit_rate'])/1e6,0),duiz(round(mb))),GELUIDVORM='AAC, %s kHz, %s, %d kbit/s'%(nl(int(A['sample_rate'])/1000,0),'stereo' if A['channels']==2 else '%d kanalen'%A['channels'],round(int(A['bit_rate'])/1000)),FASTSTART='ja' if M['vorm']['faststart'] else 'NEE',LUFS=nl(g['lufs'])+' LUFS (streven -14)',PIEK=nl(g['piek'])+' dBTP (streven onder -1)',LRA=nl(g['lra'])+' LU',STEM=X.get('stem','ONTBREEKT'),STILTES='geen' if not g['stil'] else ', '.join('%s (%s s)'%(a.replace('.',','),nl(x)) for a,x in g['stil']),ZWART='geen' if not b['zwart'] else str(b['zwart']),GELIJK='geen' if not b['gelijk'] else str(b['gelijk']),RUST='rond %s; ook daar beweegt het beeld nog (%s van 255 per beeld)'%(b['rust'][1].replace('.',','),nl(b['rust'][0],2)),FLITS=X.get('flits','ONTBREEKT'),LEESTIJD=X.get('leestijd','ONTBREEKT'),NADEN=X.get('naden','ONTBREEKT'),SPRAAK=X.get('spraak','ONTBREEKT'),SRT='%d stuks, geen overlap, hooguit twee regels, langste regel %d tekens, snelste %s tekens per seconde'%(t['srt'],t['lang'],nl(t['snel'][0])) if not t['srtoverlap'] and not t['drie'] else 'NAKIJKEN',BRON='%d stuks, geen overlap, kortste %s s in beeld'%(t['bron'],nl(t['kort'])) if not t['bronoverlap'] else 'NAKIJKEN',VLAGGEN=VL,SOORTEN=SO,VERVANGINGEN=lees('qa_vervangingen.md').split('\n',1)[-1].strip() if lees('qa_vervangingen.md').startswith('#') else lees('qa_vervangingen.md'),ARCHIEF=X.get('archief','ONTBREEKT'),VERPLAATST=X.get('verplaatst',''),RISICO=lees('qa_risico.md'),PDFBRONNEN=lees('qa_pdfbronnen.md'))
q=lees('qa_sjabloon.md')
for k,v in W.items():
    if '{%s}'%k not in q:print('let op: %s staat niet in het sjabloon'%k)
    q=q.replace('{%s}'%k,v)
open(UIT,'w',encoding='utf8').write(q+'\n');print('geschreven',UIT,len(q),'tekens; open plekken:',re.findall(r'\{[A-Z]+\}',q),'ontbreekt:',q.count('ONTBREEKT'))
