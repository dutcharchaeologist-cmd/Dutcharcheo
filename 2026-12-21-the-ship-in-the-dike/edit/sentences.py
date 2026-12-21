import json,re
w=json.load(open('audio/words_master.json'))
out=[];cur=[];
for s,e,t in w:
    cur.append((s,e,t))
    if re.search(r'[.?!]["”]?$',t):
        out.append([cur[0][0],cur[-1][1],' '.join(x[2] for x in cur)]);cur=[]
if cur: out.append([cur[0][0],cur[-1][1],' '.join(x[2] for x in cur)])
json.dump(out,open('edit/sentences.json','w'),indent=0)
for i,(s,e,t) in enumerate(out): print(f"{i:03d} {s:7.2f}-{e:7.2f} {t}")
