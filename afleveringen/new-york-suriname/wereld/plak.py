# plak.py UIT.mp4 MIX.wav [map] [stukken] : plakt de afgewerkte stukken zonder opnieuw in te pakken, met de mix eronder
import sys,json,subprocess,os
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');U,MIX=sys.argv[1],sys.argv[2];MAP=sys.argv[3] if len(sys.argv)>3 else 'klaar';S=json.load(open(D+'stukken.json'));W=sys.argv[4].split(',') if len(sys.argv)>4 else [m for m,*_ in S]
open(D+'plak.txt','w').write(''.join("file '%s%s/%s.mp4'\n"%(D,MAP,m) for m in W));a0=next(a for m,a,b in S if m==W[0]);n=sum(b-a for m,a,b in S if m in W)
subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',D+'plak.txt','-ss',str(a0/24),'-t',str(n/24),'-i',D+MIX,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','320k','-ar','48000','-t',str(n/24),'-movflags','+faststart',D+U],check=True)
q=subprocess.run(['ffprobe','-v','error','-count_packets','-show_entries','stream=codec_name,width,height,r_frame_rate,sample_rate,nb_read_packets','-show_entries','format=duration,size','-of','json',D+U],capture_output=True,text=True).stdout;J=json.loads(q);print(U,[ {k:v for k,v in s.items()} for s in J['streams']],J['format'],'verwacht',n,'beelden')
