# landmasker van nu: gebouwen en straten, opgeblazen en gesloten (10 m per punt), voor plekken die de foto niet zag
import os as _os;WERK=_os.environ.get('NY_WERK',_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'..','..','..','werkmap',''))
import pickle,numpy as np,cv2,json,sys
sys.path.insert(0,WERK+'nyc');from geo import S
N=WERK+'nyc/';U=WERK+'ny/film/';x0,y0,st,n=-700,-2600,8.,640
M=np.zeros((n,n),np.uint8);P=lambda q:np.round(((np.asarray(q,float)[:,:2]-[x0,y0])/st*[1,-1]+[0,n])*16).astype(np.int32)
for f in('man.pkl','bkl.pkl'):
    for b,g in pickle.load(open(N+'data/'+f,'rb'))['geb']:
        for a in g['Ground'][:3]:cv2.fillPoly(M,[P(a[0])],255,cv2.LINE_8,4)
for k,l in S.items():
    if 'FERRY' in k or 'TUN' in k:continue
    for s in l:cv2.polylines(M,[P(s)],False,255,4,cv2.LINE_8,4)
M=cv2.morphologyEx(cv2.dilate(M,np.ones((3,3),np.uint8)),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17)));M=cv2.GaussianBlur(M,(0,0),1);cv2.imwrite(U+'tex/nuland.png',M);json.dump([x0,y0,st*n],open(U+'tex/nuland.json','w'));print(M.mean()/255)
