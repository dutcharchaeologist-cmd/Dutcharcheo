# proefrij.py UIT BREEDTE : kleine proefbeelden van de rest van de film, vier rekenaars tegelijk
import subprocess,os,time,sys
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)));U,W=sys.argv[1],sys.argv[2];env=dict(os.environ,NODE_PATH=subprocess.run(['npm','root','-g'],capture_output=True,text=True).stdout.strip());os.makedirs(U,exist_ok=True)
S=lambda a,b:[t*24 for t in range(a,b)]
J=[('staat','ab',S(567,607)),('staat','cd',S(607,661)+list(range(15876,15886))),('slot','ab',[15886,15888,15890]+S(663,714)+list(range(16440,16450))),('slot','bcd',S(714,791)),
   ('keuken2','',S(258,308)),('keuken2','',S(308,358)+list(range(8584,8592))),('moskee','',list(range(8592,8598))+S(359,406)+list(range(9462,9471))),('moskee','',S(406,452)+list(range(10832,10840))),
   ('paarl','',list(range(10840,10848))+S(452,509)),('paarl','',S(509,567)+list(range(13574,13589)))]
Q=[]
for m,d,F in J:
    F=sorted(set(F))
    for i in range(0,len(F),30):Q.append((m,d,F[i:i+30]))
def doe(q):
    m,d,F=q
    for _ in range(3):
        F=[f for f in F if not os.path.exists('%s/%05d.jpg'%(U,f))]
        if not F:return
        t=time.time()
        try:subprocess.run(['nice','-n','4','node','render.js',m,U,','.join(map(str,F)),W]+(['deel='+d] if d else []),env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=600)
        except subprocess.TimeoutExpired:pass
        print(time.strftime('%T'),m,d,F[0],len(F),'in %.0f s'%(time.time()-t),flush=True)
with ThreadPoolExecutor(4) as ex:list(ex.map(doe,Q))
print('KLAAR',len(os.listdir(U)),flush=True)
