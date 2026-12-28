# haalt de geluiden op waarvan de adressen in deze sessie voor DEZE film zijn uitgegeven, elk een keer
import re,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+(sys.argv[1] if len(sys.argv)>1 else 'geluid1')+'/'
N={'3d2ae108':'stad','67be070b':'hoorn','1114a802':'rommel','a8a87562':'stroom','2f9071a5':'haven','a3038c99':'dorp','da197fbf':'papier2','a8acd251':'papier1','e50a997c':'woud','565dbbcf':'riet','384e162f':'molen','29492a66':'pen','03b89e0d':'stempel','5e3d7e79':'bons','3760f75e':'vlag','5ed52dc2':'touw','978fc7fe':'kamer','9e682f3c':'wind','655588c6':'roei','a6d45872':'lijst','4102f252':'blok','d5fa8ed8':'papval','71f73aef':'aap'}
f_=open('/root/.claude/projects/-home-user-Dutcharcheo/b2300da6-395c-515e-9ab1-1469cbc03f38.jsonl','rb');f_.seek(0,2);f_.seek(max(0,f_.tell()-2500000));s=f_.read().decode('utf8','ignore').replace('\\\\\\"','"').replace('\\"','"').replace('\\u0026','&')
U={}
for m in re.finditer(r'"id":"epidemic_sound:([0-9a-f]{8})[0-9a-f-]+","provider":"epidemic_sound","url":"(https://pdn[^"\\]+)"',s):
    if m.group(1) in N:U[m.group(1)]=m.group(2)
def haal(q):
    k,u=q;p=D+N[k]+'.mp3'
    if os.path.exists(p) and os.path.getsize(p)>3000:return
    r=subprocess.run(['curl','-s','-m','50','-A','HistoryDocumentaryResearch/1.0','-o',p,'-w','%{http_code}',u],capture_output=True,text=True)
    if r.stdout!='200':print(k,N[k],r.stdout);os.path.exists(p) and os.remove(p)
with ThreadPoolExecutor(6) as e:list(e.map(haal,U.items()))
print('aanwezig',len(os.listdir(D)),'mist',[v for v in N.values() if not os.path.exists(D+v+'.mp3')])
