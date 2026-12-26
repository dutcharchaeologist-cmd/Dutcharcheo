# geluidslijst.py cues.py UIT.html : maakt van de geluidsaanwijzingen een leesbare lijst
import sys
N={'kamer':('Stille kamer, kaarslicht','bb05a542'),'pen':('Stok of pen schuift over papier','872507d8'),'tik':('Zachte tik op papier','7990111f'),'blok':('Klein houten blokje landt','d8443e7e'),'druppel':('Eén waterdruppel','1737950d'),'rimpel':('Kabbelend water, dichtbij','9e6adac5'),'zucht_diep':('Lage luchtbeweging bij een camerabeweging','6343510c'),'klas':('Zacht gemurmel van een klas','03636a45'),'stof':('Kleding beweegt','b4ef65b4'),'blad':('Dik blad papier wordt omgeslagen','3e3e1af7'),'laag':('Lage, donkere toon','9a144ea1'),'romp':('Houten scheepsromp kraakt','8fadc016'),'touw':('Touw onder spanning','c14a5b47'),'zee':('Golven tegen een schip','daca59ee'),'zeil':('Zeilen in de wind','473264f2'),'meeuwen':('Meeuwen in de verte','aa865231'),'metaal':('Metalen plaat','96b397b6'),'metaal_laag':('Zware metalen klank die lang uitsterft','2c28094e'),'buis_aan':('Tl-buis springt aan','b4487c26'),'buis_zoem':('Tl-buis zoemt','4fb3584a'),'lijst':('Houten lijst landt','13858c5d'),'duik':('Onderdompelen in water','cf197c0d'),'boven':('Van onder water naar boven','64813f2e')}
exec(open(sys.argv[1]).read())
def tc(t):return '%d:%04.1f'%(int(t//60),t%60)
R=[];G={}
for c in sorted(CUES,key=lambda c:c[1]):
    n,t,o,d=c[:4]
    if n in ('blok','tik') and G.get(n) and t-G[n][1]<2.2:G[n][1]=t+0;G[n][2]+=1;continue
    r=[n,t,1,t,d];G[n]=r;R.append(r)
h='<table><tr><th>Van</th><th>Tot</th><th>Geluid</th><th>Bron (Epidemic Sound)</th></tr>'
for n,t1,k,t0,d in R:h+='<tr><td class="t">%s</td><td>%s</td><td>%s%s</td><td class="klein">%s</td></tr>'%(tc(t0),tc((t1 if k>1 else t0)+d),N[n][0],f' ({k}×)' if k>1 else '',N[n][1])
open(sys.argv[2],'w').write(h+'</table>');print(len(R),'regels')
