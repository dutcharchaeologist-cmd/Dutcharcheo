# clipvel.py UIT.jpg clip.mp4 tijden... : beelden uit een clip met hun tijd op een vel
import cv2,numpy as np,sys
c=cv2.VideoCapture(sys.argv[2]);fps=c.get(5);n=int(c.get(7));T=[float(x) for x in sys.argv[3:]] or [i/7*(n-1)/fps for i in range(8)];R=[]
for t in T:
    c.set(1,min(n-1,round(t*fps)));ok,i=c.read()
    if ok:i=cv2.resize(i,(960,540),interpolation=cv2.INTER_AREA);cv2.putText(i,'%.2f s'%t,(8,28),0,.8,(0,255,255),2);R.append(i)
if len(R)%2:R.append(np.zeros_like(R[0]))
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[j:j+2]) for j in range(0,len(R),2)]),[1,90]);print('%dx%d %.2f fps %d beelden'%(c.get(3),c.get(4),fps,n))
