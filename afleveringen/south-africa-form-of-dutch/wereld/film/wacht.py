# meldt elke scene die helemaal klaar is; stopt als alles klaar is; waarschuwt als er 12 minuten niets bijkomt
import os,time,sys
D='/tmp/claude-0/s/482401277063/scratchpad/kaap/film/'
R=[('e3',1950,2718),('e4',2714,3336),('e5',3332,6182),('e6',6162,8592),('e7',8592,10840),('e8',10840,13589),('pls2',15716,15888),('e9',13589,15886),('e10',15886,18984)]
def mis():
    r={}
    for m,a,b in R:
        h=set(os.listdir(D+m));r[m]=sum(f'{f:05d}.jpg' not in h for f in range(a,b))
    return r
oud=mis();klaar={m for m in oud if oud[m]==0};laat=time.time();min_=sum(oud.values())
while True:
    time.sleep(20);n=mis();s=sum(n.values())
    if s<min_:min_=s;laat=time.time()
    for m in n:
        if n[m]==0 and m not in klaar:klaar.add(m);print(time.strftime('%T'),m,'helemaal klaar, nog',s,'beelden in de film',flush=True)
    if s==0:print('ALLES KLAAR',flush=True);break
    if time.time()-laat>720:print('LET OP: 12 minuten geen nieuw beeld, nog',s,n,flush=True);laat=time.time()
