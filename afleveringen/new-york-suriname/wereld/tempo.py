import json,numpy as np
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');S=json.load(open(D+'stukken.json'))
for m,a,b in S:
    if m=='opening':continue
    try:J=json.load(open(D+'tempo_%s.json'%m))
    except Exception:print(m,'ontbreekt');continue
    r=np.array(J['r']);s=np.convolve(r,np.ones(12)/12,'same');T=lambda i:'%d:%04.1f'%((a+i)//24//60,(a+i)/24%60)
    # stilstand: gemiddeld minder dan 0.22 beeldpunt per beeld, langer dan 1 s
    L=[];i=0
    while i<len(s):
        if s[i]<.22:
            j=i
            while j<len(s) and s[j]<.22:j+=1
            if j-i>24:L.append((T(i),round((j-i)/24,1),round(float(r[i:j].mean()),2)))
            i=j
        i+=1
    H=[];i=0
    while i<len(s):
        if s[i]>75:
            j=i
            while j<len(s) and s[j]>75:j+=1
            H.append((T(i),round((j-i)/24,1),int(r[i:j].max())))
            i=j
        i+=1
    # plotselinge versnelling
    dv=np.abs(np.diff(r));k=[ (T(int(q)),round(float(dv[q]),1)) for q in np.argsort(-dv)[:2]]
    print(m,'mediaan',round(float(np.median(r)),2),'hoogste',int(r.max()),'| stil:',L[:8],'| snel:',H[:12],'| schok',k)
