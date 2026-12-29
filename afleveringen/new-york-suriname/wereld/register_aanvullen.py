# register_aanvullen.py : vult het rechtenregister aan met de nagelopen objectpagina's, voegt luchtfoto, stadsmodel, letters en geluiden toe, en zet echte tijden neer
import csv,json,os,re
D=os.path.dirname(os.path.abspath(__file__))+'/';J=json.load(open(D+'bronnenonderzoek.json'));N={r['asset']:r for r in J['recht']['rows']};L=list(csv.DictReader(open(D+'rechtenregister.csv')));kop=[k for k in L[0]]
TIJD={'bever':'1:31 tot 1:34','caribkamp':'3:53 tot 4:03','fortbaksteen':'5:38 tot 5:43','kaart (Doncker)':'bijna de hele film','vanaerssen':'11:17 tot 11:23','west':'10:30 tot 10:31','beverprent':'2:10, alleen een randje','grachten':'4:24 tot 4:28, alleen een hoekje','lavaux':'4:00 tot 4:03, alleen een hoekje'}
C={'free to use':'vrij te gebruiken','free with credit':'vrij met naamsvermelding (staat in beeld en in de beschrijving)','probably free, no explicit statement':'vrij door ouderdom; de pagina zegt het niet met zoveel woorden','problem':'NAGAAN'}
for r in L:
    q=N.get(r['asset'])
    if q:
        r['title']=r['title'] or q['title'];r['maker']=r['maker'] or q['maker']
        if not r['date'] or r['date'].startswith('not'):r['date']=q['date']
        r['institution']=r['institution'] if r['institution'] and len(r['institution'])>6 else q['institution'];r['link']=r['link'] or q['link'];r['licence as stated']=q['licence'];r['independent rights check']=C[q['conclusion']]+('' if q['opened'] else ' (objectpagina zelf ging niet open)')
    if 'omgeving' in r['on screen around'] or not r['on screen around']:r['on screen around']=TIJD.get(r['asset'],r['on screen around'])
    if r['independent rights check'] in('ja','yes'):r['independent rights check']='nagelopen: vrij te gebruiken'
    if r['independent rights check'] in('','onzeker'):r['independent rights check']='licentie van de instelling overgenomen'
if not any(r['asset']=='luchtfoto 2014' for r in L):
    L+=[dict(zip(kop,v)) for v in (
     ('luchtfoto 2014','Cityscape view (Lower Manhattan from the air)','Jon Flobrant','2014','Wikimedia Commons / Unsplash','https://commons.wikimedia.org/wiki/File:Cityscape_view_(Unsplash).jpg','CC0 1.0','Photo: Jon Flobrant','vrij te gebruiken','0:00 tot 0:06'),
     ('stadsmodel New York','NYC 3D Building Model (CityGML), delen DA12 en DA19','City of New York','2014','NYC Open Data','https://maps.nyc.gov/download/3dmodel/DA_WISE_GML.zip','NYC Open Data, vrij te gebruiken','City of New York, NYC Open Data','vrij te gebruiken','0:00 tot 0:07 (vorm van de gebouwen onder de foto)'),
     ('letters','IM Fell (kaarten en borden) en Libre Caslon (bronregels)','Igino Marini; Impallari Type','','Google Fonts','https://fonts.google.com/specimen/Libre+Caslon+Text','SIL Open Font License','','vrij te gebruiken','hele film'),
     ('geluiden','Alle geluidseffecten, titels staan in Geluidslijst.csv','Epidemic Sound','','Epidemic Sound','https://www.epidemicsound.com','abonnement van de maker','Sound effects: Epidemic Sound','NOG DOEN: controleer of je abonnement dit YouTube-kanaal dekt','hele film'),
     ('stem','Voice-over in de eigen stem van de maker (Higgsfield)','eigen werk','2026','','','eigen werk','','eigen werk','hele film'))]
# tijden: elk shot uit de shotlijst waarin het beeld voorkomt
SL={}
for s in csv.DictReader(open(D+'Shotlist.csv')):
    for a in s['asset'].split(','):SL.setdefault(a.strip(),[]).append(s['start'][:-3]+' tot '+s['end'][:-3])
for r in L:
    if r['asset'] in SL and r['asset']!='kaart (Doncker)':r['on screen around']=', '.join(SL[r['asset']])
    if r['asset']=='beverprent':r['on screen around']='2:21 tot 2:24'
    if r['asset']=='pepys':r['date']='Diary 1665, printed 1894 (volume IV)';r['credit']='The Diary of Samuel Pepys, ed. H.B. Wheatley, vol. IV, 1894, via Internet Archive'
    if r['asset']=='james':r['maker']='Theodor van Merlen (II), after Charles Wautier'
    if r['asset']=='stuyvesant':r['institution']='The New York Historical (until 2024: New-York Historical Society)'
    if r['asset']=='munt':r['on screen around']='5:00 tot 5:05, 8:48 tot 8:51, 9:20 tot 9:25, 11:16 tot 11:23'
    if r['asset']=='kwakoe':r['independent rights check']='foto vrij (CC0); op het beeld zelf rust nog auteursrecht, zie het controlerapport'
L.sort(key=lambda r:r['asset'])
with open(D+'rechtenregister.csv','w',newline='') as f:w=csv.DictWriter(f,kop);w.writeheader();w.writerows(L)
print(len(L),'rijen; leeg:',{k:[r['asset'] for r in L if not r[k]][:8] for k in ('title','maker','date','link','licence as stated','on screen around')})
