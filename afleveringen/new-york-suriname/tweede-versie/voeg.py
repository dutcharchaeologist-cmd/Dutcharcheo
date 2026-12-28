# voeg.py UIT.mp4 [mix.wav] : alle stukjes film achter elkaar zonder opnieuw te coderen, met het geluid erbij; telt en controleert alles
import json,os,subprocess,sys,re
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');U=sys.argv[1];MIX=sys.argv[2] if len(sys.argv)>2 else 'mix_film.wav'
S=sorted(json.load(open(D+'shotlijst.json')),key=lambda r:r['t0']);F=os.listdir(D+'seg');L=[];mist=[];n=0
for r in S:
    a,b=round(r['t0']*24),round(r['t1']*24);q=[f for f in F if f=='%05d_p%d_%s.mp4'%(a,r['m'],r['id'])];assert a==n,(r,n);n=b
    if q:L.append((q[0],b-a))
    else:mist.append('p%d %s'%(r['m'],r['id']))
if mist:print('nog niet klaar:',len(mist),mist[:20]);sys.exit(1)
open(D+'seg/lijst.txt','w').write(''.join("file '%s'\n"%(D+'seg/'+f) for f,_ in L))
r=subprocess.run(['ffmpeg','-y','-v','warning','-f','concat','-safe','0','-i',D+'seg/lijst.txt','-i',D+MIX,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','320k','-ar','48000','-movflags','+faststart','-t','%.4f'%(n/24),U],capture_output=True,text=True);print(r.stderr[-800:])
p=subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','packet=pts_time','-of','csv=p=0',U],capture_output=True,text=True).stdout.split();t=sorted(float(x.strip(',')) for x in p if x.strip(','));d=[round((t[i+1]-t[i])*24,2) for i in range(len(t)-1)]
print('beelden',len(t),'verwacht',n,'| afwijkende stappen:',[(i,x) for i,x in enumerate(d) if abs(x-1)>.05][:8],'| begin %.3f eind %.3f'%(t[0],t[-1]))
print(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration,size,bit_rate:stream=codec_name,width,height,r_frame_rate,duration,color_space','-of','compact',U],capture_output=True,text=True).stdout)
q=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',U,'-vn','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr;q=q[q.rfind('Summary'):];print('geluid',re.search(r'I:\s*(-?[\d.]+ LUFS)',q)[1],'ware piek',re.search(r'Peak:\s*(-?[\d.]+)',q)[1])
