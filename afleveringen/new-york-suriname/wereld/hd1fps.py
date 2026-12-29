# hd1fps.py UITMAP STUK... : als pak1fps, maar uit de losse volle beelden (voordat ze zijn ingepakt)
import sys,json,os,cv2
D=os.path.dirname(os.path.abspath(__file__))+'/';U=D+sys.argv[1]+'/';os.makedirs(U,exist_ok=True);S={m:(a,b) for m,a,b in json.load(open(D+'stukken.json'))}
for m in sys.argv[2:]:
    a,b=S[m];n=0;w=[]
    for f in range(a+(-a)%24,b,24):
        i=cv2.imread(D+'hd_%s/%05d.jpg'%(m,f))
        if i is None:w.append(f);continue
        cv2.imwrite(U+'%05d.jpg'%f,cv2.resize(i,(960,540),interpolation=cv2.INTER_AREA),[1,90]);n+=1
    print(m,n,'beelden; ontbreekt',w)
