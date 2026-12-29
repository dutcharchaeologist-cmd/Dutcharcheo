# diep.py IN UIT_PNG [korte zijde] : schat de diepte van een echte foto of schilderij (0 ver, 255 dichtbij), model Depth Anything V2 small (Apache 2.0)
import os as _os;WERK=_os.environ.get('NY_WERK',_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'..','..','..','werkmap',''))
import sys,cv2,numpy as np,onnxruntime as o
def diepte(im,k=686):
    h,w=im.shape[:2];s=k/min(h,w);H,W=int(round(h*s/14))*14,int(round(w*s/14))*14
    x=cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA)[...,::-1].astype(np.float32)/255;x=(x-[.485,.456,.406])/[.229,.224,.225]
    so=o.SessionOptions();so.intra_op_num_threads=2;S=o.InferenceSession(WERK+'ny/echt/diepte.onnx',so,providers=['CPUExecutionProvider'])
    d=S.run(None,{'pixel_values':x.transpose(2,0,1)[None].astype(np.float32)})[0][0];return d
if __name__=='__main__':
    im=cv2.imread(sys.argv[1]);d=diepte(im,int(sys.argv[3]) if len(sys.argv)>3 else 686);np.save(sys.argv[2].replace('.png','.npy'),d);n=(d-d.min())/(d.max()-d.min());cv2.imwrite(sys.argv[2],(n*255).astype(np.uint8));print(im.shape,d.shape,d.min(),d.max())
