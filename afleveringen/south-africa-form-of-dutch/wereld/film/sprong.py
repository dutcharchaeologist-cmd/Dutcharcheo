# sprong.py VIDEO eerste_beeld : zoekt flitsen (1-3 beelden), stilstaande dubbele beelden en harde sprongen in een klaar stuk
import sys,subprocess,numpy as np
V,A=sys.argv[1],int(sys.argv[2]);w,h=192,108
p=subprocess.run(['ffmpeg','-v','error','-i',V,'-vf',f'scale={w}:{h}:flags=area,format=gray','-f','rawvideo','-'],capture_output=True).stdout
F=np.frombuffer(p,np.uint8).reshape(-1,h,w).astype(np.float32);n=len(F);d=np.abs(F[1:]-F[:-1]).mean((1,2));print(V,n,'beelden, verschil midden %.2f, hoogste %.2f'%(np.median(d),d.max()))
t=lambda i:'%d:%05.2f (beeld %d)'%((A+i)/24//60,(A+i)/24%60,A+i)
# flits: k beelden wijken af terwijl ervoor en erna op elkaar lijken
for k in (1,2,3):
    for i in range(2,n-k-2):
        a=np.abs(F[i+k]-F[i-1]).mean();b=np.abs(F[i]-F[i-1]).mean();c=np.abs(F[i+k]-F[i+k-1]).mean()
        if min(b,c)>4 and a<.45*min(b,c):print('FLITS',k,t(i),'%.1f %.1f %.1f'%(b,c,a))
# sprong: verschil veel groter dan de omgeving
for i in range(4,n-5):
    o=np.concatenate([d[i-4:i],d[i+1:i+5]])
    if d[i]>9 and d[i]>2.6*(np.sort(o)[-2]+.6):print('SPRONG',t(i+1),'%.1f tegen %.1f'%(d[i],np.sort(o)[-2]))
# stil: exact gelijke beelden na elkaar (korrel hoort altijd te bewegen)
s=np.where(d<.02)[0]
if len(s):print('STIL',len(s),[t(i+1) for i in s[:6]])
z=np.where(F.mean((1,2))<3)[0]
if len(z):print('BIJNA ZWART',len(z),t(z[0]),t(z[-1]))
