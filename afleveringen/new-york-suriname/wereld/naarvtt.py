# naarvtt.py : zelfde ondertitels als het srt-bestand, maar bovenin beeld, zodat ze de bronregels linksonder niet bedekken
import os
D=os.path.dirname(os.path.abspath(__file__))+'/';S=open(D+'ondertitels-en.srt',encoding='utf8').read().strip().split('\n\n');U=['WEBVTT','']
for s in S:
    q=s.split('\n');a,b=q[1].replace(',','.').split(' --> ');U+=['%s --> %s line:6%% position:50%% align:center'%(a,b)]+q[2:]+['']
open(D+'ondertitels-en-bovenin.vtt','w',encoding='utf8').write('\n'.join(U));print(len(S),'ondertitels')
