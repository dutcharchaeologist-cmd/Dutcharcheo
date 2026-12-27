import sys
N=sys.argv[1:]
exec(open('volkmens_kua.py').read().split("if __name__=='__main__'")[0])
from PIL import Image,ImageDraw
class Stop(Exception):pass
def kl(s):raise Stop
Figuur.klaar=kl
im=Image.new('RGB',(16*150,300*len(N)),'white');dr=ImageDraw.Draw(im)
for r,n in enumerate(N):
    mens.naam=n;mens.lus=True;mens.fase=0
    try:KL[n]()
    except Stop:pass
    c=KLAD[('L'+n,'pas')];M=c['M'];J=None
    soort=KSO[n];sp=KM_.SPOOR.get(soort,{});k=KM_.K.get(soort)
    # rustgewrichten
    print(n,{i:[round(float(x),4) for x in v] for i,v in sorted(sp.items())})
    P0=c['P0'];Q=[M[(j-1)%16] for j in range(16)]
    KK=(lambda b:b)(P0)
    HH=(P0.V[:,1].max()-P0.V[:,1].min())/.935 if hasattr(P0,'V') else None
    b_=P0.V[np.unique(BF[BG=='body'])];y0=b_[:,1].min();q=(b_[:,1].max()-y0)/.935
    for j in range(16):
        rx,rz=sp.get(j,(0,0));ox=j*150+35;oy=r*300+250;S=190
        pt=lambda b,e=0:(lambda R,t:R@P0.J[b][e]+t)(*Q[j][b])
        def L(a,b,col):
            f=lambda v:(ox+(v[2]/q+rx)*S,oy-((v[1]-y0)/q+rz)*S);dr.line([f(a),f(b)],fill=col,width=3)
        for z,col in(('.R','red'),('.L','blue')):
            for a,b in(('upperleg01','lowerleg01'),('lowerleg01','foot')):L(pt(a+z),pt(b+z),col)
            L(pt('foot'+z),pt('foot'+z)+(pt('toe1-1'+z)-pt('foot'+z))*1.35,col)
            for a,b in(('upperarm01','lowerarm01'),('lowerarm01','wrist')):L(pt(a+z),pt(b+z),'orange' if z=='.R' else 'cyan')
        L(pt('spine05'),pt('neck01'),'black');L(pt('neck01'),pt('head',1),'black')
        if soort=='op':
            e=.2;dr.line([(ox-20,oy),(ox+e*S,oy),(ox+e*S,oy-k['H']*S),(ox+110,oy-k['H']*S)],fill='green')
        elif soort=='ov':dr.line([(ox-20,oy),(ox+.296*S,oy),(ox+.296*S,oy-.219*S),(ox+.329*S,oy-.219*S),(ox+.329*S,oy),(ox+110,oy)],fill='green')
        else:dr.line([(ox-30,oy),(ox+110,oy)],fill='green')
im.save('/tmp/claude-0/s/482401277063/scratchpad/kaap/film/kua_bot.png')
