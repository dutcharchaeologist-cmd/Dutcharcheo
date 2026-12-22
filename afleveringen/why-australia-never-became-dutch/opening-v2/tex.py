# papieren en brief als losse texturen, via dezelfde tekenklasse
import sys,json,os
sys.argv=['x','/tmp/claude-0/s/482401277063/scratchpad/tafel/leeg.json','/tmp/claude-0/s/482401277063/scratchpad/tafel/x','--beelden','0']
json.dump(dict(maat=[1920,1080],fps=24,seconden=1,letter='../verf/EBGaramond-Italic.ttf',lagen=[]),open(sys.argv[1],'w'))
exec(open('/tmp/claude-0/s/482401277063/scratchpad/verf/waterverf.py').read())
L=[dict(tekst=j,x=.5,y=.5,hoogte=.9,draai=0,van=0,regels=9) for j in('1622','1623','1645','1718','1756')]+[dict(tekst='1697',dicht=True,x=.5,y=.5,hoogte=.75,verhouding=1.35,draai=0,van=0)]
for v,im in Vellen(dict(vellen=L)).v:im.convert('RGB').save('/tmp/claude-0/s/482401277063/scratchpad/tafel/v'+v['tekst']+'.png');print(v['tekst'],im.size)
