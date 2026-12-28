# lapauto.py STUK MAP : zoekt bij de nieuwe beelden in MAP de kleinste stukken tussen sleutelbeelden, en laat lap.sh ze invoegen
import sys,os,json,subprocess,re
D=os.path.dirname(os.path.abspath(__file__))+'/';M,H=sys.argv[1],sys.argv[2];A,B=next((a,b) for m,a,b in json.load(open(D+'stukken.json')) if m==M)
F=sorted(int(f[:5]) for f in os.listdir(D+H) if re.match(r'\d{5}\.jpg$',f));p=subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','packet=pts_time,flags','-of','csv=p=0',D+'seg/%s.mp4'%M],capture_output=True,text=True).stdout
K=[A+int(float(l.split(',')[0])*24+.5) for l in p.split() if 'K' in l.split(',')[1]]+[B];R=[]
for f in F:
    if not A<=f<B:continue
    a=max(k for k in K if k<=f);b=min(k for k in K if k>f)
    if R and R[-1][1]>=a:R[-1][1]=max(R[-1][1],b)
    else:R.append([a,b])
print(M,len(F),'nieuwe beelden in',R,flush=True);r=subprocess.run(['./lap.sh',M,H]+[str(x) for q in R for x in q],cwd=D,capture_output=True,text=True);print(r.stdout[-600:],r.stderr[-400:])
h=D+'seg/lap_%s/heel.mp4'%M;n=lambda q:int(subprocess.run(['ffprobe','-v','error','-count_packets','-select_streams','v','-show_entries','stream=nb_read_packets','-of','csv=p=0',q],capture_output=True,text=True).stdout.strip().strip(',') or 0)
if n(h)==B-A and r.returncode==0:os.replace(h,D+'seg/%s.mp4'%M);subprocess.run(['rm','-r',D+'seg/lap_%s'%M]);print(M,'ingevoegd en op zijn plek')
else:print('LET OP',M,'niet geplaatst')
