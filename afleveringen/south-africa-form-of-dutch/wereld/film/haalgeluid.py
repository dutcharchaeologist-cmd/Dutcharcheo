# haalgeluid.py : haalt de geluiden op waarvan de download-adressen in deze sessie zijn uitgegeven, elk een keer, voor versie 4 (hele film)
import re,os,sys,json,subprocess
N={'bb05a542':'kamer','d8443e7e':'blok','b4487c26':'buis_aan','4fb3584a':'buis_zoem','8fadc016':'romp','daca59ee':'zee','cf197c0d':'duik','872507d8':'pen','96b397b6':'metaal','13858c5d':'lijst','6343510c':'zucht_diep','1737950d':'druppel','473264f2':'zeil','03636a45':'klas','3e3e1af7':'blad','b4ef65b4':'stof','9e6adac5':'rimpel','9a144ea1':'laag','2c28094e':'metaal_laag','64813f2e':'boven','aa865231':'meeuwen','c14a5b47':'touw','7990111f':'tik','fa45e86e':'golf','37d06e70':'gras','6f7b73e3':'kudde','7140b0ea':'vuur','9db7dde3':'steiger','7e7b94f5':'groep','ff94345b':'wagen','77dbc799':'ketting','358dff2a':'celdeur','ff68e1d9':'pers','2eb266cf':'lood','71e0d2bd':'papieren','d7122fbb':'klok','40a061e7':'krijt','70222fb1':'schakel','53b6ad64':'rail','ddf67d7f':'schot','587917fd':'speaker','88c560e2':'vogels','07d2c42a':'leegwind','cf056827':'zaaltoon','57f92db0':'lade','bcb540f2':'kaarten','504dc3a5':'graveer','6319d4d7':'surf','07dbb740':'raam','26779d7f':'poort','a3055c65':'glas','600cb418':'hamer','ec73b485':'boekdicht','a4f698a5':'vlag'}
s=open('/root/.claude/projects/-home-user-Dutcharcheo/b2300da6-395c-515e-9ab1-1469cbc03f38.jsonl',errors='ignore').read()[-6000000:]
s=s.replace('\\\\\\"','"').replace('\\"','"').replace('\\u0026','&')
os.makedirs('geluid4',exist_ok=True);U={}
for m in re.finditer(r'"id":"epidemic_sound:([0-9a-f]{8})[0-9a-f-]+","provider":"epidemic_sound","url":"(https://pdn[^"\\]+)"',s):U[m.group(1)]=m.group(2)
n=0
for k,u in U.items():
    p='geluid4/%s.mp3'%N.get(k,k)
    if os.path.exists(p) and os.path.getsize(p)>3000:continue
    r=subprocess.run(['curl','-s','-m','40','-A','Mozilla/5.0','-o',p,'-w','%{http_code}',u],capture_output=True,text=True);n+=1
    if r.stdout!='200':print(k,N.get(k),r.stdout);os.path.exists(p) and os.remove(p)
print('opgehaald',n,'aanwezig',len(os.listdir('geluid4')),'ontbreekt',[v for k,v in N.items() if not os.path.exists('geluid4/%s.mp3'%v)])
