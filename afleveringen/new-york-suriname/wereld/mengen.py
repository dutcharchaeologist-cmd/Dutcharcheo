# mengt de geluiden van de opening (zonder stem) op 48 kHz stereo; tijden komen uit dezelfde lijst als het beeld
import numpy as np,subprocess,sys,json,re
from scipy.signal import butter,sosfilt
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');SR=48000;T=re.search(r'TIJD=window\.TIJD\|\|\{([^}]*)\}',open(D+'opening.js').read())[1];Z={k:float(v) for k,v in re.findall(r'(\w+):([\d.]+)',T)};DUUR=float(sys.argv[2]) if len(sys.argv)>2 else 40.
def lees(n):
    r=subprocess.run(['ffmpeg','-v','error','-i',D+'geluid1/%s.mp3'%n,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout;return np.frombuffer(r,np.float32).reshape(-1,2).copy()
C={};LOG=[]
def luid(x):
    s=butter(2,[60,12000],'band',fs=SR,output='sos');y=sosfilt(s,x.mean(1));b=int(.2*SR);e=[np.sqrt((y[i:i+b]**2).mean()) for i in range(0,max(1,len(y)-b),b)] or [np.sqrt((y**2).mean())];return 20*np.log10(np.percentile(e,70)+1e-9)
M=np.zeros((int(DUUR*SR)+SR*3,2),np.float32)
def zet(n,t,dur,db,fi=.05,fo=.4,van=0,lp=0,hp=0,pan=0,snel=1.,piek=False):
    LOG.append((round(t,2),n,round(dur,2),round(db,1)))
    if n not in C:C[n]=lees(n)
    x=C[n][int(van*SR):int((van+dur*snel)*SR)].copy()
    if len(x)<200:return
    if snel!=1:i=np.arange(0,len(x)-1,snel);x=np.stack([np.interp(i,np.arange(len(x)),x[:,k]) for k in(0,1)],1).astype(np.float32)
    if lp:x=sosfilt(butter(2,lp,'low',fs=SR,output='sos'),x,axis=0).astype(np.float32)
    if hp:x=sosfilt(butter(2,hp,'high',fs=SR,output='sos'),x,axis=0).astype(np.float32)
    g=10**((db-(20*np.log10(np.abs(x).max()+1e-9) if piek else luid(x)))/20);e=np.ones(len(x),np.float32);a,b=int(fi*SR),int(fo*SR);e[:a]=np.sin(np.linspace(0,np.pi/2,max(a,1)))[:len(e[:a])];b=min(b,len(e));e[len(e)-b:]*=np.cos(np.linspace(0,np.pi/2,b))
    if not piek:
        c=10**((db+12)/20)/g;x=c*np.tanh(x/c)
    x=x*(g*e)[:,None]*np.array([np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4)],np.float32)*1.414;i=int(t*SR);j=min(len(M),i+len(x));M[i:j]+=x[:j-i]
h,s,v,j,b,q,o=Z['horizon'],Z['suriname'],Z['verhaal'],Z['jaar'],Z['beide'],Z['vraag'],Z['ogen']
zet('stad',0,5.6,-27,.03,2.2,van=20);zet('hoorn',.9,5.5,-33,.1,2.5,lp=1100,pan=.35)
zet('rommel',h-.45,4.6,-17,.9,2.0,van=4,lp=260,piek=True);zet('papier1',h+.25,3.5,-16,.1,.8,pan=-.25,piek=True);zet('papier2',h+1.0,4.3,-17,.2,1.2,pan=.25,piek=True)
rg=np.random.default_rng(1660)
for i in range(34):zet('blok',h+1.35+2.1*(i/34)**.8+rg.uniform(0,.05),.45,rg.uniform(-35,-25),.002,.12,snel=rg.uniform(.85,1.7),hp=220,pan=rg.uniform(-.7,.7),piek=True)
zet('haven',h+1.9,s-h-.9,-29,1.4,1.2,van=31);zet('dorp',h+2.5,s-h-1.3,-29,1.0,1.2,van=44)
zet('wind',s+.1,3.6,-32,.8,1.2,van=30);zet('papier2',s+.8,3.6,-24,.3,1.2,pan=.2,piek=True)
zet('lijst',s+2.45,1.2,-17,.01,.3,pan=.3,piek=True);zet('bons',s+2.82,.5,-19,.003,.25,lp=1400,pan=.3,piek=True)
zet('woud',s+3.0,v-s-.6,-24,1.3,1.7,van=62);zet('roei',s+3.4,v-s-1.6,-27,1.2,1.5,van=22);zet('haven',s+3.6,v-s-2.0,-36,1.2,1.4,van=80,lp=2600)
zet('papier1',v+2.1,3.4,-26,.3,1.,pan=-.3,piek=True);zet('kamer',v+1.6,DUUR-v-1.6+2,-47,1.5,2)
zet('lijst',v+2.95,1.2,-19,.01,.3,pan=-.5,piek=True);zet('bons',v+3.32,.5,-21,.003,.25,lp=1400,pan=-.5,piek=True)
zet('pen',v+3.1,1.7,-22,.08,.3,van=2.2,piek=True);zet('bons',v+3.55,.5,-27,.004,.2,lp=900,pan=.5,piek=True);zet('bons',v+3.75,.5,-27,.004,.2,lp=900,pan=-.5,piek=True)
zet('bons',j+.40,.55,-13,.002,.25,lp=2600,piek=True);zet('stempel',j+.40,1.0,-17,.002,.4,piek=True);zet('rommel',j+.41,1.1,-20,.004,.9,van=12,lp=130,piek=True);zet('papier1',j+.86,1.2,-38,.05,.5,van=.6)
zet('touw',b-1.25,1.5,-20,.1,.4,pan=-.45,van=.5,piek=True);zet('touw',b-.80,1.6,-20,.1,.5,pan=.45,van=2.2,piek=True)
zet('vlag',b-.7,2.4,-29,.3,1.6,pan=-.35,van=3);zet('vlag',b-.3,2.2,-29,.3,1.6,pan=.35,van=9);zet('vlag',b+1.6,DUUR-b,-41,1.2,2,van=1,lp=2600)
x=Z['stuk'];zet('papier1',x+.05,1.0,-24,.1,.3,van=1.2,piek=True);zet('papval',x+.45,1.3,-17,.01,.4,piek=True);zet('bons',x+.64,.55,-19,.002,.3,lp=1100,pan=-.12,piek=True);zet('papier1',x+.80,2.0,-27,.05,.9,van=.5,piek=True);zet('pen',q+.35,1.7,-23,.08,.3,van=6.2,piek=True)
zet('wind',o,DUUR-o+1,-43,1.5,1.5,van=80)
n=int(DUUR*SR);M=M[:n];f=int(.6*SR);M[-f:]*=np.linspace(1,0,f)[:,None];p=np.abs(M).max();print('piek',round(20*np.log10(p),1),'dB');M*=min(1,10**(-2/20)/p)
subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_s16le',D+sys.argv[1]],input=M.astype(np.float32).tobytes())
TI={'stad':'Ambience, Air, City, Skyline, Distant Traffic, Hum','hoorn':'Boats, Horn, Ship, Ferry, Medium Close','rommel':'Designed, Rumble, Low, Sub, Slight Air','stroom':'Water, Turbulent, River, Large, Heavy Flow','haven':'Ambience, Historical, Busy Harbor, Nature Layer 01','dorp':'Medieval Village, Voices, Farm Animals, Workers Hammering, Calm 02','papier1':'Paper, Handle, Large, Old, Crispy, Movement 01','papier2':'Paper, Handle, Large, Old, Crispy, Movement 02','woud':'Ambience, Tropical, Dawn, Amazonian Rainforest 01','riet':'Vegetation, Grass, Wheat In Wind 04','molen':'Machines, Antique, Designed Machinery, Wood, Rotation, Gear Combination 04','pen':'Objects, Writing, Writing Letters, Pen 02','stempel':'Tools, Hand, Stamp, Grab, Handle, Seal, Impact','bons':'Wood, Impact, Wooden Object, Heavy, Drop On Floor 02','vlag':'Cloth, Flap, Flag, Strong Wind, Medium','touw':'Boats, Mechanism, Sailboat, Rope, Pull, Squeaks','kamer':'Ambience, Room Tone, Library 03','wind':'Ambience, Alpine, High Mountain Silence, Calm Wind, Deep','roei':'Boats, Rowboat, Rowing, Wooden Oars, Water Splashing, Wood Creak','lijst':'Objects, Household, Picture Frame, Large, Hang On Wall 02','blok':'Toys, Toy Train, Wooden Track Piece, Place Down 02','papval':'Paper, Flutter, Laminated, Large Sheet, Drop 02','aap':'Animals, Primate, Howler Monkeys, Tikal'}
import csv
with open(D+'geluidslijst.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['start (s)','duur (s)','geluid','titel in Epidemic Sound','niveau (dB)']);w.writerows([(a,c,b,TI.get(b,''),d) for a,b,c,d in sorted(LOG)])
