# prep_gordon.py : de kust gezien vanaf Robbeneiland (R.J. Gordon, 1777, Rijksmuseum RP-T-1914-17-56, onderste strook)
# horizon recht, lucht doorzichtig, losse letters boven de toppen weg -> tex/gordonk.png ; en de hele strook als vel papier -> tex/gordonv.jpg
from PIL import Image
import numpy as np,os
from scipy import ndimage as nd
from scipy.interpolate import PchipInterpolator as P
D=os.path.dirname(os.path.abspath(__file__))+'/'
im=Image.open(D+'../bronbeeld/moskee/rm_gordon.jpg').convert('RGB');a=np.asarray(im).astype(np.float32)
q=[(0,215),(300,219),(600,225),(900,231),(1200,235),(1500,237),(1780,240),(2180,243),(2580,241),(2780,240),(3180,245),(3560,248),(3860,250),(4050,246),(4260,236),(4428,233),(4660,228),(4860,226),(5060,222),(5340,221)]
x0=2100;f=P([p[0] for p in q],[1100+p[1] for p in q]);n=5340;UP,DN=176,10
V=np.zeros((UP+DN,n,3),np.float32);yy=np.arange(UP+DN)[:,None]+f(np.arange(n))[None]-UP;xx=np.broadcast_to(np.arange(n)[None]+x0,yy.shape)
for c in range(3):V[...,c]=nd.map_coordinates(a[...,c],[yy,xx],order=1)
s=nd.gaussian_filter(V,(1.1,1.1,0));pap=np.median(V[:46],0);pap=nd.gaussian_filter1d(nd.median_filter(pap,(41,1)),12,axis=0)
rb=(pap[:,0]-pap[:,2])[None]-(s[...,0]-s[...,2]);lum=(pap.mean(1))[None]-s.mean(-1);m=(rb*.8+lum*.55)>9.5
m[-DN-8:]=True;m=nd.binary_closing(m,np.ones((3,3)),iterations=4,border_value=0);m[-DN-8:]=True
L,k=nd.label(m);m=L==L[-3,n//2];m=nd.binary_fill_holes(m);m=nd.binary_opening(m,np.ones((5,3)));top=np.argmax(m,0).astype(np.float32);top=nd.median_filter(top,7)
g=nd.minimum_filter1d(nd.maximum_filter1d(top,31),31)
for x in(1780+168,1780+970,1780+1400,2*1780+216,2*1780+215):t=slice(x-14,x+15);top[t]=np.where(g[t]-top[t]>4,g[t],top[t])
top=nd.gaussian_filter1d(top,.8);r=np.arange(UP+DN)[:,None];A=np.clip((r-top[None]+.6)/1.8,0,1)
Image.fromarray(np.dstack([V,A*255]).clip(0,255).astype(np.uint8),'RGBA').save(D+'tex/gordonk.png')
# vel papier: rechter helft van de onderste strook met het zwarte kader (tafelberg en de branding van het eiland)
v=im.crop((4560,690,7524,1798));v.save(D+'tex/gordonv.jpg',quality=93);print(v.size)
