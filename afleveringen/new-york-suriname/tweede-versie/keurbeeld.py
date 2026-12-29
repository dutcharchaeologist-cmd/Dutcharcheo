# keurbeeld.py : kleine proefversie met bronregels en geluid, en vellen met een beeld per seconde voor de keuring
import cv2,os,subprocess,sys,glob
from concurrent.futures import ThreadPoolExecutor
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');PY=sys.executable
def k(n):
    p=D+'vp/%05d.jpg'%n
    if not os.path.exists(p):i=cv2.imread(D+'hd/%05d.jpg'%n,cv2.IMREAD_REDUCED_COLOR_2);cv2.imwrite(p,cv2.resize(i,(640,360),interpolation=cv2.INTER_AREA),[1,92])
with ThreadPoolExecutor(4) as e:list(e.map(k,range(0,1558,4)))
if 'film' in sys.argv:print(subprocess.run([PY,D+'maak.py','vp','voorproef.mp4','0','18960','mix_film.wav','640','24','bronregels_film.csv'],capture_output=True,text=True).stdout)
if 'vel' in sys.argv:
    os.makedirs(D+'keur/f',exist_ok=True)
    for f in glob.glob(D+'keur/f/*.jpg'):os.remove(f)
    subprocess.run(['ffmpeg','-v','error','-y','-i',D+'voorproef.mp4','-vf',"select='not(mod(n-12,24))'",'-vsync','0','-q:v','2',D+'keur/f/t%05d.jpg'],check=True)
    for i,f in enumerate(sorted(glob.glob(D+'keur/f/t*.jpg'))):os.rename(f,D+'keur/f/%05d.jpg'%(12+24*i))
    import json;S=json.load(open(D+'shotlijst.json'))
    def vel(m):
        q=[r for r in S if r['m']==m];a,b=min(r['t0'] for r in q)*24,max(r['t1'] for r in q)*24;L=[n for n in range(12,18960,24) if a<=n<b]
        for j in range(0,len(L),24):subprocess.run([PY,D+'vel.py',D+'keur/f',D+'keur/scene_%02d_sheet_%d.jpg'%(m,j//24+1),'4','500',','.join(map(str,L[j:j+24]))],capture_output=True)
        return m,-(-len(L)//24)
    with ThreadPoolExecutor(3) as e:print(list(e.map(vel,range(1,13))))
