# bekijk3d.py : overzicht van de overgehaalde stad in getallen (meters, noord = +y)
import json,numpy as np,glob
D=((__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')+'../blender/stad3d/');L=json.load(open(D+'lijst.json'));B=np.concatenate([np.fromfile(f,np.uint8) for f in sorted(glob.glob(D+'deel*.bin'))])
def pak(r,k,t=np.float32):p,n=r['pl'][k];return np.frombuffer(B[p:p+4*n].tobytes(),t)
def wereld(r):
    P=pak(r,'position').reshape(-1,3);M=np.array(r['mw']).reshape(4,4).T;P=P@M[:3,:3].T+M[:3,3];return np.stack([P[:,0],-P[:,2],P[:,1]],1)*100
for r in L:
    if r['i']<60 or r['i'] in range(676,712):
        P=wereld(r);s=''
        if r.get('inst'):I=pak(r,'im').reshape(-1,4,4);s=' exemplaren x %.0f..%.0f y %.0f..%.0f schaal %.4f'%(I[:,3,0].min()*100,I[:,3,0].max()*100,-I[:,3,2].max()*100,-I[:,3,2].min()*100,np.linalg.norm(I[0,0,:3]))
        t=''
        if 'aS' in r['pl']:q,c=np.unique(pak(r,'aS'),return_counts=True);t=' soorten '+str(dict(zip(q.astype(int).tolist(),c.tolist())))
        print(r['i'],r['n'],'van',P.min(0).round(1).tolist(),'tot',P.max(0).round(1).tolist(),s,t)
