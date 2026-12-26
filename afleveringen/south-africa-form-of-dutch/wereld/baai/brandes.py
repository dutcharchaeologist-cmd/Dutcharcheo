# legt de tekening van Jan Brandes (1787) als gebogen vel om de plek waar hij gezeten moet hebben, in de maat van onze wereld
import re,json,math,numpy as np
src=open('hoogte.py').read();src=src[:src.index("# raster in kaartpunten")]
exec(src)
def wereld(lat,lon):
    u,v=px(lat,lon);m=s[0]*u-s[1]*v+s[2];q=s[1]*u+s[0]*v+s[3];return (m-1226)/100,(q-2000)/100
F=[(-33.9547,18.4403,565),(-33.9590,18.4262,715),(-33.9573,18.4031,1030),(-33.9480,18.3905,1320),(-33.9350,18.3890,1500),(-33.9268,18.3950,1605),(-33.9175,18.4025,1722),(-33.9259,18.4277,890)]
PL=(-33.9054,18.4352);W0=np.array(wereld(*PL));K=np.array([wereld(a,b) for a,b,_ in F])-W0;th=np.degrees(np.arctan2(-K[:,0],K[:,1]));p=np.array([f[2] for f in F],float)
# vloeiende kromme van tekenpunt naar hoek (de tekenaar mat met het oog)
c=np.polyfit(p,th,3);print('afwijking in graden',np.round(np.polyval(c,p)-th,1));b=(p.max()-p.min())/(th.max()-th.min());print('punten per graad',b)
R=1.55;NU,NV=160,24;pos=[];uv=[];W3,H3=3000,1553;y0=.36*H3
for j in range(NV+1):
    for i in range(NU+1):
        u=20+ (1960-20)*i/NU;v=-150+(330+150)*j/NV   # punten in de uitsnede van 2000 breed
        a=math.radians(np.polyval(c,min(max(u,60),1940))+(0 if 60<=u<=1940 else (u-min(max(u,60),1940))/b));e=math.radians((257-v)/b)
        pos+= [W0[0]-R*math.sin(a),R*math.tan(e),W0[1]+R*math.cos(a)];uv+=[u*1.5/W3,1-(y0+v*1.5)/H3]
ix=[]
for j in range(NV):
    for i in range(NU): k=j*(NU+1)+i;ix+=[k,k+NU+1,k+1,k+1,k+NU+1,k+NU+2]
mid=math.radians(np.polyval(c,1000));json.dump(dict(pos=pos,uv=uv,ix=ix,oog=[float(W0[0]),float(W0[1])],mid=mid,R=R),open('brandes.json','w'));print('oog',W0,'midden',math.degrees(mid))
