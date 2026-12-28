# kleuring.py : zelfde afwerking voor alle Blender-beelden: meer diepte, warm licht en koele schaduw, zachte gloed, hoekverdonkering, spoor korrel
import cv2,numpy as np
def kleur(i,diep=1.,verz=1.22,warm=1.,gloed=.10,hoek=.20,korrel=.006,licht=1.,zaad=0,laag=.02,hoog=.965):
    """i: 8 of 16 bits BGR; geeft 8 bits BGR"""
    a=i.astype(np.float32)/(65535. if i.dtype==np.uint16 else 255.);h,w=a.shape[:2];s=w/1920.
    a=np.clip((a-laag)/(hoog-laag),0,1)*licht;L=(a@np.array([.114,.587,.299],np.float32))[...,None];S=L*L*(3-2*L);k=.42*diep;L2=L*(1-k)+S*k;a=a*(L2/np.maximum(L,1e-3));L=(a@np.array([.114,.587,.299],np.float32))[...,None]
    a=L+(a-L)*(verz-.18*np.clip(np.abs(a-L)*3,0,1));t=np.clip((L-.35)/.5,0,1);a*=(1+warm*(t*np.array([-.055,.004,.040],np.float32)+(1-t)*np.array([.030,-.004,-.018],np.float32)))
    if gloed:g=cv2.GaussianBlur(np.clip(a-.62,0,1),(0,0),26*s);a=a+gloed*2.2*g*(1-np.clip(a,0,1)*.6)
    if hoek:y,x=np.mgrid[0:h,0:w].astype(np.float32);r=np.hypot((x/w-.5)*1.15,(y/h-.5));a*=(1-hoek*np.clip((r-.32)/.38,0,1)**1.8)[...,None]
    if korrel:r=np.random.default_rng(zaad);n=cv2.GaussianBlur(r.standard_normal((h,w)).astype(np.float32),(0,0),.75)*1.7;a+=korrel*n[...,None]*(1.1-.6*np.clip(a,0,1))
    return (np.clip(a,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    import sys;cv2.imwrite(sys.argv[2],kleur(cv2.imread(sys.argv[1],-1)[...,:3]),[1,95])
