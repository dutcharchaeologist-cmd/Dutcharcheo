# naden_film.py FILM.mp4 : meet in de film zelf of je een aansluiting tussen hoofdstukken kunt zien. verschil tussen opeenvolgende beelden op de naad, naast de beelden ervoor en erna
import sys,os,json,subprocess,numpy as np
D=os.path.dirname(os.path.abspath(__file__))+'/';F=sys.argv[1];S=json.load(open(D+'stukken.json'));R=[];goed=True
for m,a,b in S[1:]:
    n=a-7;p=subprocess.run(['ffmpeg','-v','error','-ss','%.4f'%((n+.02)/24),'-i',F,'-frames:v','14','-vf','scale=480:270:flags=area','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout;V=np.frombuffer(p,np.uint8).reshape(-1,270,480).astype(np.float32);d=np.abs(np.diff(V,axis=0)).mean((1,2));naad=d[6];r=np.r_[d[3:6],d[7:10]];x=float(naad/max(r.max(),.3));ok=x<1.25;goed&=ok;R.append(dict(naar=m,tijd='%d:%05.2f'%(a//24//60,a/24%60),naad=round(float(naad),2),ernaast=[round(float(q),2) for q in r],verhouding=round(x,2)));print(R[-1],'goed' if ok else 'NAKIJKEN')
json.dump(R,open(D+'meting_naden.json','w'),indent=1);print(len(R),'aansluitingen;','alle goed' if goed else 'NIET ALLES GOED')
