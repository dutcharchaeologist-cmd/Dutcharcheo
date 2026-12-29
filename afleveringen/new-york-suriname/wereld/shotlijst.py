# shotlijst.py : Shotlist.csv met vaste nummers, uit de echte camerasleutels, de stemtijden, de bronregels en het rechtenregister. telt ook de beeldsoorten
import json,csv,re
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');Z=json.load(open(D+'zinnen.json'));S=json.load(open(D+'stukken.json'));TX=json.load(open(D+'teksten.json'));RG={r['asset']:r for r in csv.DictReader(open(D+'rechtenregister.csv'))}
def kort(s):
    # korte rechtenstatus
    s=s.lower()
    for k,v in (('cc by 2.0','CC BY 2.0, credit given'),('cc by 4.0','CC BY 4.0, credit given'),('cc0','CC0 / public domain'),('no known','no known copyright restrictions'),('free of known','no known copyright restrictions'),('public domain','public domain'),('publiek domein','public domain'),('pd','public domain (age)')):
        if k in s:return v
    return s[:60]
SO={'schilderij':'archival','papier':'archival','film':'archival','stuk':'object'}
KAART=('k_','n_','leeg','foto1667','foto1672')
def plek(k):
    r=k['x']*.4566+k['z']*.8897;f=k['x']*.8897-k['z']*.4566
    if k['a']<15 and abs(r)<9 and abs(f)<9:return ('New Amsterdam in miniature','miniature') if k['a']<13.5 else ('Manhattan on the sea chart','geography')
    L=[('Manhattan on the sea chart',0,2),('Suriname on the sea chart',63,4),('Europe on the sea chart',37,105),('Both forts on the sea chart',32,4),('West Africa and the Atlantic on the sea chart',97,-45)]
    n=min(L,key=lambda q:(q[1]-r)**2+(q[2]-f)**2);return (n[0] if (n[1]-r)**2+(n[2]-f)**2<900 else 'The Atlantic on the sea chart','geography')
# met de hand benoemd: stukken waar de camera door gebouwde ruimtes gaat
H=[(0,4.4,'Lower Manhattan from the air','archival','luchtfoto 2014'),(4.4,10.2,'Modern Manhattan becomes New Amsterdam','miniature','castello, tuin'),(10.2,12.8,'Crossing the sea chart to Suriname','geography','kaart (Doncker)'),(12.8,18.9,'The Suriname River in a painting','archival','waterlant'),(18.9,26.3,'The story of the trade, and the year 1673','geography','vingboons, waterlant'),(26.3,31.4,'The sealed document and two Dutch flags','geography','kaart (Doncker), breda'),(31.4,42.5,'Two forts on the sea chart','geography','kaart (Doncker)'),
 (162.46,166.0,'Flight over New Amsterdam to the harbor','miniature','castello, tuin'),(166.0,168.8,'Pulling back through the window into the room','reconstruction',''),(168.8,172.6,'Portrait of Peter Stuyvesant on the wall','archival','stuyvesant'),(172.6,175.2,'Powder flask and musket on the table','object','kruithoorn, musket'),(175.2,176.5,'The window and the empty harbor','reconstruction',''),(176.5,179.9,'The Little Street on the wall','archival','straatje'),(179.9,184.0,"Stuyvesant's own report about the torn letter",'archival','scheur'),(184.0,189.9,'The letter torn up and put back together','reconstruction',''),(189.9,200.7,'Two English ships in front of the window','reconstruction',''),(200.7,212.2,'The petition and the name Stuyvesant','archival','petitie'),(212.2,215.0,'Through the window over the harbor','reconstruction',''),(215.0,220.2,'The fort changes flag','miniature','castello, tuin'),(220.2,225.2,'Brass plate: New York','graphics',''),
 (236.06,239.5,"Carib camp diorama with the names Kali'na and Lokono",'archival','caribkamp'),(267.97,270.36,'Fifty sugar loaves, one for each refinery','reconstruction',''),(300.09,305.06,'Fifty gold coins of King Charles II','object','munt'),
 (430.57,435.0,'Tally marks: people, kettles and cattle on one list','graphics',''),(439.39,443.72,'Battle of Solebay, King Charles II and King Louis XIV','archival','solebay, charles2, louis'),
 (449.7,453.2,'Back across the ocean to New York','geography',''),(453.2,455.6,'Flight over New York to the harbor','miniature','castello, tuin'),(455.6,461.4,'Dutch warships in front of the same window','reconstruction',''),(461.4,465.9,'The hat with a hole','object','hoed'),(465.9,469.3,'Portrait of Cornelis Evertsen','archival','evertsen'),(469.3,472.4,'Portrait of Jacob Benckes','archival','binkes'),(472.4,479.3,"Map with Evertsen's fleet off Long Island",'archival','vlootevertsen'),(479.3,481.2,'Out through the window past a Dutch warship','reconstruction',''),(481.2,484.0,'The fort of New York from above','miniature','castello, tuin'),(484.0,486.4,'The English boat rows to the fleet','reconstruction',''),(486.4,491.1,'The papers in the barrel of a real cannon','object','kanon'),(491.1,494.2,'Half-hour glass on the rail','reconstruction',''),(494.2,498.0,'Ships and fort exchange fire','reconstruction',''),(498.0,501.0,'Six hundred men in front of the fort','reconstruction',''),(501.0,504.0,'The Dutch flag goes up in evening light','miniature','castello, tuin'),(504.0,508.7,'Brass plate: New York becomes New Orange','graphics',''),(508.7,514.6,'The ship called Suriname','miniature',''),
 (528.37,531.82,'Gold coins: what a captured ship brings and a city costs','object','munt'),(531.82,536.62,'Musket, powder barrels and powder flask','object','musket, kruithoorn'),(536.62,540.92,'The letter captured at sea','reconstruction',''),(544.96,548.18,'Brass plates: England and France against the Netherlands','graphics',''),(560.83,565.12,'Forty gold coins: the price of peace','object','munt'),
 (597.8,600.2,'The fort of New Orange changes flag','miniature','castello, tuin'),(600.2,602.14,'Brass plate: New Orange becomes New York','graphics',''),(629.33,631.47,'Treaties of Westminster, 1674, and Breda, 1667, side by side','archival','west, breda_zegels'),(638.4,648.3,'The harbor you would have to defend','miniature','castello, tuin'),(656.91,660.0,'Card: the rest of the same sentence','graphics','1757'),(676.02,680.35,'Three partners: the company, a nobleman and a city','archival','westindie, vanaerssen'),(682.06,684.08,'A painting with its back to us','object',''),(684.08,686.64,"Land deed of 1657 with the signers' marks, and the name Lenape",'archival','akte57'),(686.64,689.55,"The names Kali'na and Lokono beside the fort",'graphics',''),(702.0,709.45,'Ship model and 213 marks of 1,000 people each','graphics','witteolifant'),
 (743.9,748.7,'A painting with its back to us','object',''),(748.7,751.4,'The painting turns: Amsterdam','archival','dam'),(751.4,753.3,'Back over the sea chart to Manhattan','geography',''),(753.3,756.2,'Along the canal of New Amsterdam','miniature','castello, tuin'),(756.2,768.0,'The canal continues in Amsterdam','archival','herengracht')]
SH=[(a,b,t,m,s) for a,b,t,m,s in H]
bezet=lambda t:any(a<=t<b for a,b,*_ in H)
NAAM={}
for m,a,b in S:
    if m=='opening':continue
    J=json.load(open(D+'sleutels_%s.json'%m));ids={q['id']:(re.sub(r'^[prvf]_','',q['n']),q['s']) for q in J['s']};K=[k for k in J['k'] if a/24-3<=k['t']<=b/24+3];G=[]
    for k in K:
        if k['doel'] in ids:n,s=ids[k['doel']];key=(n,'graphics' if n.startswith(KAART) else SO[s])
        elif k['doel']=='V':key=('ruimte','reconstruction')
        else:key=plek(k)
        if G and G[-1][0]==key:G[-1][2]=k['t']
        else:G.append([key,k['t'],k['t']])
    for i,(key,t0,t1) in enumerate(G):
        s=(G[i-1][2]+t0)/2 if i else a/24;e=(t1+G[i+1][1])/2 if i+1<len(G) else b/24;s,e=max(s,a/24),min(e,b/24)
        # knippen rond de met de hand benoemde stukken
        for ha,hb,*_ in sorted(H):
            if s<ha<e<=hb:e=ha
            if ha<=s<hb<e:s=hb
        if e-s<.35 or bezet((s+e)/2):continue
        n,mo=key;as_='' if ' ' in n or n=='ruimte' else n;t=RG[n]['title'] if n in RG else {'foto1667':'The map as it stood in May 1667','foto1672':'The map as it stood in early 1672','k_brief74':'Card: the offer in English','k_art6':'Card: article 6 in English','k_1757':'Card: the bad exchange','k_260':'Card: the price of Suriname','k_1757b':'Card: the rest of the same sentence','k_teneat':'Card: the rule of Breda in English','k_vrij':'Card: recognized as free people','k_over':'Card: to bring and hand over','k_200':'Card: each mark is 1,000 people','n_kalina':'Name card: Kali\'na','n_lokono':'Name card: Lokono','n_lenape':'Name card: Lenape','leeg':'Sheet with tally marks'}.get(n,n);SH.append((s,e,t,mo,as_))
SH.sort();UIT=[];
for i,(s,e,t,mo,as_) in enumerate(SH):
    if i+1<len(SH):e=SH[i+1][0]
    if i and UIT and UIT[-1][2]==t:UIT[-1][1]=e;continue
    UIT.append([s,e,t,mo,as_])
UIT[0][0]=0;UIT[-1][1]=768.
HO=[('c01',0,51.0),('c02',51.0,104.9),('c03',104.9,164.0),('c04',164.0,224.3),('c05',224.3,275.3),('c06',275.3,342.0),('c07',342.0,390.4),('c08',390.4,435.3),('c09',435.3,516.7),('c10',516.7,570.6),('c11',570.6,661.0),('c12',661.0,999)]
tel={};tc=lambda t:'%d:%05.2f'%(t//60,t%60);W=[];U={}
for s,e,t,mo,as_ in UIT:
    c=next(h for h,a,b in HO if a<=(s+e)/2<b);tel[c]=tel.get(c,0)+1;zi=[z for z in Z if z['van']<e-.2 and z['tot']>s+.2];lb=[r for a,b,_,r in TX if a<e-.3 and b>s+.3];rec=[x for r in lb for x in r if 'reconstruction' in x.lower()];U[mo]=U.get(mo,0)+e-s
    # elk shot krijgt een herkomst: een echt beeld uit het register, de zeekaart, of eigen werk
    if not as_.strip():as_={'geography':'kaart (Doncker)','miniature':'castello, tuin'}.get(mo,'own work')
    # beelden die tijdens dit shot ook duidelijk in beeld zijn
    for bij_t,bij in ((93.0,'bever'),(141.8,'beverprent'),(337.8,'fortbaksteen'),(678.5,'munt')):
        if s<=bij_t<e and bij not in as_:as_+=', '+bij
    namen=[a.strip() for a in as_.split(',') if a.strip()];w=[RG[a] for a in namen if a in RG]
    her=[('%s, %s'%(x['maker'],x['institution'])).strip(', ') for x in w];lic=[kort(x['licence as stated']) for x in w]
    if mo in('miniature','reconstruction','graphics') or 'own work' in namen or not w:her.append('3D scene made for this film' if mo in('miniature','reconstruction') else 'made for this film');lic.append('own work')
    # label: tijdens dit shot, of anders waar hetzelfde soort nagebouwd beeld al is uitgelegd
    lab=[('%s (%s)'%(x,tc(a))) for a,b,_,r in TX if a<e-.2 and b>s+.2 for x in r if re.search(r'reconstruction|made for this film|drawn for this film|route approximate',x,re.I)]
    if not lab and mo in('miniature','reconstruction'):
        v=[(a,x) for a,b,_,r in TX if a<s for x in r if 'reconstruction' in x.lower()];lab=['labeled earlier: %s (%s)'%(v[-1][1],tc(v[-1][0]))] if v else ['none']
    W.append(['%s-s%02d'%(c,tel[c]),round(s*24),round(e*24)-1,tc(s),tc(e),round(e-s,2),mo,t,' '.join(z['id'] for z in zi),(zi[0]['tekst'] if zi else '(no narration)'),', '.join(namen),' | '.join(dict.fromkeys(her)),' | '.join(dict.fromkeys(lic)),' / '.join(dict.fromkeys(lab))])
with open(D+'Shotlist.csv','w',newline='') as f:
    q=csv.writer(f);q.writerow(['shot_id','start_frame','end_frame','start','end','seconds','visual_mode','subject','sentence_ids','spoken cue','asset','origin and credit','licence','reconstruction label']);q.writerows(W)
tot=sum(U.values());print(len(W),'shots, samen',round(tot,1),'s');print({k:'%d%%'%round(100*v/tot) for k,v in sorted(U.items(),key=lambda x:-x[1])});L=[(w[5],w[0],w[7][:40]) for w in W];print('langste',sorted(L)[-6:]);print('kortste',sorted(L)[:5])
gat=[(W[i][0],W[i+1][1]-W[i][2]) for i in range(len(W)-1) if W[i+1][1]-W[i][2]!=1];print('gaten',gat[:5])
