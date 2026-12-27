# naadmeet.py A.jpg B.jpg : beste schaal en verschuiving van B op A (maten bij 1920 breed)
import sys,numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.optimize import minimize
g=lambda p:np.asarray(Image.open(p).convert('L').resize((960,540),Image.LANCZOS)).astype(np.float32)
a,b=g(sys.argv[1]),g(sys.argv[2]);h,w=a.shape;yy,xx=np.mgrid[0:h,0:w].astype(np.float32);y,x=yy-h/2,xx-w/2
W=lambda p:nd.map_coordinates(b,[y/(1+p[0]/100)+h/2-p[2],x/(1+p[0]/100)+w/2-p[1]],order=1,mode='nearest')
f=lambda p:np.abs(a-W(p))[20:-20,40:-40].mean()
s=min(((f((s,dx,dy)),s,dx,dy) for s in (-1,0,1) for dx in (-6,-3,0,3,6) for dy in (-6,-3,0,3,6)))
r=minimize(f,s[1:],method='Nelder-Mead',options=dict(xatol=.005,fatol=.0005,maxiter=300))
print('nu verschil %.2f | nog te verbeteren: schaal %.3f%%, dx %.2f, dy %.2f beeldpunten (1920) | rest %.2f'%(np.abs(a-b).mean(),r.x[0],2*r.x[1],2*r.x[2],r.fun))
