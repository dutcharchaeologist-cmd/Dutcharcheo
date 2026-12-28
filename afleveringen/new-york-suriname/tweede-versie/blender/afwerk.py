# afwerk.py IN.exr UIT.png [heiig=afstand] [kleur r g b] : heiigheid uit de diepte, zachte gloed, hoekverdonkering en een spoor korrel
import sys,numpy as np,cv2,OpenEXR
def lees(p):
    f=OpenEXR.File(p);h=f.parts if hasattr(f,'parts') else [f];R={}
    for q in h:
        for n,c in q.channels.items():R[n]=np.asarray(c.pixels)
    return R
