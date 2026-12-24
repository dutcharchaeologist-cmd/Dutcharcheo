# Geluiden per moment (tijden in de film). Wordt ingelezen door mixj.py. Geen muziek: die kiest de maker zelf.
import re
bed(dr[int(8*SR):],0,E,[(0,-40),(2,-25),(13,-24),(20,-25),(60,-24),(66,-22),(76,-24),(9999,-24)])
def zeebed(a,b,g=-24,i=[0]):
    i[0]+=1;bed(zee[int((5+7*(i[0]%6))*SR):],a,b,[(a,-60),(a+1.6,g),(b-1.4,g),(b,-60)])
bed(zee[int(5*SR):],12.6,28.5,[(12.6,-60),(14.6,-19),(18.6,-19),(19.6,-25),(27.0,-26),(28.5,-60)])
bed(zee[int(30*SR):],54.6,58.6,[(54.6,-60),(55.6,-26),(57.8,-26),(58.6,-60)])
bed(zee[int(40*SR):],71.6,80.6,[(71.6,-60),(73.4,-23),(79.2,-23),(80.6,-60)])
for a,b,g in [(133.4,143.8,-25),(153.2,162.6,-24),(195.6,202.4,-27),(213.4,220.6,-23),(320.0,334.6,-28),(424.6,433.8,-25),(442.6,465.2,-25),(480.6,491.6,-22),(531.6,540.2,-25),
              (547.6,561.2,-24),(620.4,637.2,-25),(654.4,661.4,-26),(665.6,674.2,-24),(675.8,682.8,-25),(739.4,E,-23)]:zeebed(a,b,g)
zet(bo,.05,-12,0,1.6,fo=1.2)
for t,x,p,g in((13.6,w2,1.19,-12),(19.2,w1,.78,-13),(29.2,w2,1.19,-17),(34.0,w1,.78,-17),(39.6,w2,1.19,-17),(46.8,w1,.78,-12),(53.0,w2,1.19,-16),(58.8,w1,.78,-18),(61.3,w2,1.19,-19),(66.0,w2,1.19,-14),(72.2,w1,.78,-12)):zet(x,t-p,g,fo=.3)
# de camera reist: zachte zucht
for i,t in enumerate((80.4,86.2,95.2,102.8,115.8,125.2,133.0,144.8,149.8,187.2,213.8,229.6,236.0,247.8,256.0,270.6,293.6,319.4,365.4,411.2,421.4,435.0,442.4,465.8,492.6,506.4,531.2,541.8,566.4,600.0,604.8,620.2,638.8,654.0,662.8,675.6,683.4,708.8,721.6,725.4,736.6)):
    x,p=((w2,1.19),(w1,.78))[i%2];zet(x,t-p,-17 if i%3 else -15,fo=.3)
def neer(t,groot=0,i=[0]):
    j=i[0]%3;i[0]+=1;zet(v[j],t-pk[j],-9 if groot else -8,fo=.2);zet(bo,t,-17 if groot else -22,0,.6 if groot else .35,fo=.3)
for t,g in((30.6,1),(33.5,1),(48.1,1),(48.9,0),(49.7,0),(48.5,0),(49.3,0),(50.1,0),(58.0,1),(60.8,1)):neer(t,g)
# alles wat na de opening op tafel valt (uit het draaiboek)
for s_,t in re.findall(r"\{s:'(\w+)',n:'\w+'[^\n]*?,t:([\d.]+)",open(D+'wereld/film/plan.js').read()):
    if float(t)>79:neer(float(t),s_ in('prent','doek','rol','blad'))
for t in(6.5,8.7,11.0):zet(P_,t-.05,-17,2.2,2.75,fi=.02,fo=.2)     # doorhalen
for t,g in((177.2,-15),(338.8,-15),(404.3,-16),(670.2,-16)):zet(bo,t,g,0,1.4,fo=1.0)    # zware momenten

# nieuwe onderdelen: pionnen, kanon, pakhuis, poort
import random as _r
_r.seed(7);hm=norm(S('hamer'),-6)
def tik(t,g,lang=.09):zet(hm,t,g,0,lang,fi=.002,fo=.05)
for i in range(74):tik(162.4+_r.random()*1.25,-27-_r.random()*5,.06)
for i in range(61):tik(173.9+_r.random()*3.5,-24-_r.random()*5)
zet(P_,182.4,-24,0,2.6,fi=.3,fo=.8)
for t in(315.5,316.7,317.8):zet(bo,t,-9,0,1.7,fo=1.1);zet(hm,t,-15,0,.25,fo=.15)
for i in range(60):tik(364.7+_r.random()*4.2,-27-_r.random()*5,.07)
tik(370.9,-18,.2)
for i in range(70):tik(403.9+_r.random()*5.3,-25-_r.random()*6)
zet(bo,405.2,-19,0,2.4,fo=1.6);tik(680.5,-20,.2);tik(681.9,-19,.25)
