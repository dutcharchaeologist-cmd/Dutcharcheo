# welke beelden zijn er nog niet? per scène
import re,os
T=((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'../film/tex/');D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')
for n in range(1,13):
    s=open(D+f'p{n}.js').read();M=[]
    for m in re.finditer(r"s:'(schilderij|papier|stuk|film)',n:'(\w+)'",s):
        k,t=m.groups();ok={'schilderij':os.path.exists(T+'r_'+t+'.json'),'papier':os.path.exists(T+t+'.jpg') and os.path.exists(T+t+'.json'),'stuk':any(os.path.exists(T+p+t+x) for p in('','v_') for x in('.json','.jpg')),'film':os.path.isdir(T+t) or os.path.exists(T+t+'.json') or os.path.isdir(T+'film_'+t) or os.path.isdir(T+'f_'+t)}[k]
        if not ok:M.append(k[:2]+':'+t)
    print('p%d'%n,'alles klaar' if not M else 'mist '+' '.join(M))
