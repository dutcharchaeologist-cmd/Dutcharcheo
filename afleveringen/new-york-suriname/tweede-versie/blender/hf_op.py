# hf_op.py naam=bestand ... : zet lokale beelden op de klaargezette plek (het adres komt uit het laatste antwoord in het gespreksbestand; nooit afgedrukt)
import sys,json,re,subprocess,os
T='(sessiebestand)';U={};h=open(T,'rb');h.seek(0,2);n_=h.tell();h.seek(max(0,n_-int(os.environ.get('TERUG','40'))*1000000));s=h.read().decode('utf8','ignore');h.close()
for l in s.split('\n'):
    if 'X-Amz-Signature' not in l:continue
    try:j=json.loads(l)
    except Exception:continue
    def loop(o):
        if isinstance(o,str) and len(o)<400000 and '"uploads"' in o:
            i=o.find('{"uploads"')
            try:d=json.JSONDecoder().raw_decode(o[i:])[0]
            except Exception:return
            for u in d['uploads']:
                m=re.search(r"--data-binary '@([^']+)'",u['instructions']);U[m[1]]=(u['upload_url'],u['media_id'],u['content_type'])
        elif isinstance(o,dict):[loop(v) for v in o.values()]
        elif isinstance(o,list):[loop(v) for v in o]
    loop(j)
for a in sys.argv[1:]:
    n,b=a.split('=',1)
    if n not in U:print(n,'geen plek klaargezet');continue
    url,mid,ct=U[n]
    for kop in ([],['-H','If-None-Match: *']):
        r=subprocess.run(['curl','-s','-o','/dev/null','-m','100','-w','%{http_code}','-X','PUT','-H','Content-Type: '+ct,*kop,'--data-binary','@'+b,url],capture_output=True,text=True).stdout
        if r=='200':break
    print(n,mid,r,os.path.getsize(b))
