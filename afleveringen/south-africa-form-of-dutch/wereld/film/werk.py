# werk.py N "module map van tot" ["module map van tot" ...] : rekent stukken na elkaar met N rekenaars; elke rekenaar begint na 40 beelden met een schone lei (geheugen)
import sys,os,subprocess,time
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)));N=int(sys.argv[1]);env=dict(os.environ,NODE_PATH=subprocess.run(['npm','root','-g'],capture_output=True,text=True).stdout.strip());LOG=open('werk.log','a')
def zwart(u,a,b):
    # beelden die zwart zijn weggeschreven omdat het geheugen vol liep, weer weghalen
    r=subprocess.run(['/tmp/claude-0/s/482401277063/scratchpad/map3d/v/bin/python','-c',f'''
import os
from PIL import Image,ImageStat
for f in range({a},{b}):
    p="{u}/%05d.jpg"%f
    if os.path.exists(p):
        try:
            im=Image.open(p);im.draft("L",(240,135));m=ImageStat.Stat(im.convert("L").resize((96,54))).mean[0]
        except Exception:m=0
        if m<2.5:os.remove(p);print(f,end=" ")
'''],capture_output=True,text=True);return r.stdout.strip()
def log(*a):print(time.strftime('%T'),*a,file=LOG,flush=True)
while subprocess.run(['pgrep','-f','node render.js'],capture_output=True).stdout.strip():time.sleep(3)
for s in sys.argv[2:]:
    m,u,a,b=s.split()[:4];extra=s.split()[4:];a,b=int(a),int(b);os.makedirs(u,exist_ok=True)
    for ronde in range(6):
        z=zwart(u,a,b)
        if z:log('zwart, opnieuw:',z)
        mis=[f for f in range(a,b) if not(os.path.exists(f'{u}/{f:05d}.jpg') and os.path.getsize(f'{u}/{f:05d}.jpg')>9000)]
        if not mis:break
        C=28 if ronde<3 else 10;D=[mis[i:i+C] for i in range(0,len(mis),C)];log(s,'ronde',ronde,'nog',len(mis))
        def doe(L):
            try:subprocess.run(['node','render.js',m,u,','.join(map(str,L)),'1920',*extra],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=60+len(L)*40)
            except subprocess.TimeoutExpired:log('te traag',L[0])
        with ThreadPoolExecutor(N) as ex:
            for i,d in enumerate(D):ex.submit(doe,d);time.sleep(.2 if i>=N else 3)
    log(s,'AF')
log('ALLES KLAAR')
