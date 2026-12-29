import cv2,numpy as np,json,os
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');S=json.load(open(D+'stukken.json'));R=[]
for a,b in zip(S,S[1:]):
    f=b[1];A=[cv2.imread(D+'naden/%d_a/%05d.jpg'%(f,q)) for q in(f-1,f)];B=[cv2.imread(D+'naden/%d_b/%05d.jpg'%(f,q)) for q in(f,f+1)]
    if any(x is None for x in A+B):print(f,a[0],b[0],'mist beelden');continue
    g=lambda x:cv2.GaussianBlur(x.astype(np.float32),(0,0),1.2);v=lambda x,y:float(np.abs(g(x)-g(y)).mean());d=np.abs(g(A[1])-g(B[0]));print(f,a[0],'->',b[0],'gelijk beeld verschil %.2f'%v(A[1],B[0]),'| gewone stap ervoor %.2f erna %.2f'%(v(A[0],A[1]),v(B[0],B[1])),'| ergste plek %.0f'%d.max())
    dd=np.clip(d*4,0,255).astype(np.uint8);q=np.hstack([A[1],B[0],dd]);cv2.putText(q,'%d %s | %s | verschil x4'%(f,a[0],b[0]),(8,24),0,.7,(90,230,255),2);R.append(q)
cv2.imwrite(D+'zie_a.jpg',cv2.resize(np.vstack(R),None,fx=.8,fy=.8,interpolation=cv2.INTER_AREA),[1,85])
