import json,re
T=json.load(open('timings.json')); L=T['lines']; W=T['words']
n=lambda w:re.sub(r'[^a-z0-9]','',w.lower())
raw=[x.rstrip('\n') for x in open('src/beats_src.txt') if x.strip()]
B=[];c=0
for x in raw:
    if x[0]=='#': c=int(x[1:]); continue
    p=x.split('|'); assert len(p)==4,x; B.append((c,*p))
for k in range(1,10):
    a=sum(b[0]==k for b in B); z=sum(l['chapter']==k for l in L)
    if a!=z: print('AANTAL',k,a,z)
assert len(B)==len(L)
tx=[b[3] for b in B if b[3]]; assert len(tx)==len(set(tx)),'dubbel'
f=lambda s:f'{int(s//60)}:{s%60:04.1f}'
titles=['Hook','Het schip','Het complot','Het rif','Het eiland','De soldaat','De race','De afrekening','De botten']
out=[];o=''
for i,(b,l) in enumerate(zip(B,L),1):
    cue=l['start']
    if b[4]:
        m=[w for w in W if l['start']-.03<=w[1]<=l['end']+.03 and b[4] in [n(q) for q in re.split('-',w[0])]]
        if m: cue=m[0][1]
        else: print('CUE?',i,b[4],l['text'],[w[0] for w in W if l['start']-.03<=w[1]<=l['end']+.03])
    if b[0]!=(B[i-2][0] if i>1 else 0):
        o+=f'\n## {b[0]}. {titles[b[0]-1]} ({f(l["start"])})\n\n| # | Start | Voice-over | Hero in beeld | Tekst in beeld | Landt op | Plek |\n|---|---|---|---|---|---|---|\n'
    o+=f'| {i} | {f(l["start"])} | {l["text"]} | {b[2]} | {"**"+b[3]+"**" if b[3] else "–"} | {f(cue)} | {b[1]} |\n'
    out.append(dict(n=i,start=l['start'],end=l['end'],cue=cue,place=b[1],hero=b[2],text=b[3]))
json.dump(out,open('beats.json','w'),ensure_ascii=False,indent=0)
open('beat_table.md','w').write(open('src/beat_intro.md').read()+o)
print(len(B),len(tx),max(map(len,tx)))
d=[(out[i+1]['cue']-out[i]['cue'],i+1) for i in range(164)]; print(sorted(d)[:8])
