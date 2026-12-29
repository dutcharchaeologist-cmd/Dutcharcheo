# zeg.py a b [a b ...] : gesproken woorden met begintijd (seconden in de film)
import json,sys
L=json.load(open(((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'../langston/woorden_video.json')));A=list(map(float,sys.argv[1:]))
for a,b in zip(A[::2],A[1::2]):print('%.1f-%.1f:'%(a,b),' '.join('%s·%.2f'%(w[0],w[1]) for w in L if a<=w[1]<b),'\n')
