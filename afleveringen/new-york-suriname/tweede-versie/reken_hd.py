# reken_hd.py scènes... : berekent hele scènes in volle kwaliteit; alleen shots waarvan nog geen stukje film klaar is. herhaalt bij een afgebroken rekenaar
import sys,os,json,subprocess,time,shutil
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');L=json.load(open(D+'shotlijst.json'))
def open_(m):
    S=json.load(open(D+'shotlijst.json'));F=os.listdir(D+'seg') if os.path.isdir(D+'seg') else [];return [(round(r['t0']*24),round(r['t1']*24),r['id']) for r in S if r['m']==m and not any(x.startswith('%05d_'%round(r['t0']*24)) and x.endswith('.mp4') and '.deel' not in x for x in F)]
def compleet(q):return all(os.path.exists(D+'hdf/%05d.jpg'%n) for n in range(q[0],q[1]))
for m in map(int,sys.argv[1:]):
    for poging in range(5):
        q=[x for x in open_(m) if not compleet(x)]
        if not q:break
        while shutil.disk_usage('/tmp').free<450e6:print('weinig ruimte, even wachten',flush=True);time.sleep(60)
        a,b=min(x[0] for x in q),max(x[1] for x in q);t=time.time();print(time.strftime('%H:%M:%S'),'scene',m,'poging',poging+1,'shots',[x[2] for x in q],flush=True)
        subprocess.run([D+'voorbeeld.sh','p%d'%m,'hdf',str(a),str(b),'1920',''],env={**os.environ,'SEG':D+'seg'},stdout=subprocess.DEVNULL);print(time.strftime('%H:%M:%S'),'scene',m,'klaar in %.0f min'%((time.time()-t)/60),flush=True);time.sleep(20)
    else:print('LET OP: scene',m,'nog niet compleet',flush=True)
print('alles berekend',time.strftime('%H:%M:%S'),flush=True)
