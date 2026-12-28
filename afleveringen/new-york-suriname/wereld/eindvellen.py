# eindvellen.py FILM.mp4 MAP : contactvellen uit de uiteindelijke film zelf. opening per seconde, elk hoofdstuk om de 3 s, de vijf grote overgangen, alle vlagwissels (voor, tijdens, na) en een vel op telefoonmaat
import sys,json,os,subprocess,re,numpy as np,cv2
D=os.path.dirname(os.path.abspath(__file__))+'/';F,U=sys.argv[1],sys.argv[2];os.makedirs(U,exist_ok=True);Z=json.load(open(D+'zinnen.json'));z=lambda i:Z[i]['van'];e=lambda i:Z[i]['tot'];tc=lambda t:'%d:%05.2f'%(t//60,t%60)
import csv
H=[('01-who-traded-what',0,41),('02-where-was-new-amsterdam',41,103.2),('03-why-england-wanted-the-harbor',103.2,162.5),('04-would-you-fight',162.5,222.9),('05-why-suriname',222.9,273.9),('06-how-zeeland-got-involved',273.9,341.9),('07-what-breda-settled',341.9,388.7),('08-the-fort-changes-hands-again',388.7,433.5),('09-the-dutch-hold-both',433.5,517.3),('10-why-give-it-back',517.3,568.7),('11-the-other-rule',568.7,660.2),('12-what-amsterdam-bought',660.2,768)]
V={}
for n,a,b in H:V['hoofdstuk-'+n]=[(t,'') for t in np.arange(a+.5,b,3.0)]
V['opening-per-seconde']=[(float(t),'') for t in range(0,41)]
V['overgang-A-manhattan-toen-en-nu']=[(t,'') for t in np.arange(3.6,10.2,.45)]
V['overgang-B-kaart-krijgt-diepte']=[(t,'') for t in np.concatenate([np.arange(z(16)+.6,z(17)+3.0,.55),np.arange(z(76)-.2,z(77)+1.5,.8)])]
V['overgang-C-suiker']=[(t,'') for t in np.arange(z(61)-.6,z(64)+1,1.35)]
V['overgang-D-zelfde-raam-1673']=[(t,'') for t in np.concatenate([np.arange(z(119)-.5,z(121)+2,1.1),np.arange(z(130)+.5,z(135),.95)])]
V['overgang-E-nieuw-en-oud-amsterdam']=[(t,'') for t in np.arange(z(200)-1.2,z(202)+3.6,.8)]
W=[(28.9,'both Dutch, 1673'),(z(16)-.3,'back to the 1660s'),(z(19),'Suriname English'),(218.2,'New Amsterdam surrenders, 1664'),(e(79)-1.4,'English flag down, Feb 1667'),(z(82)+.4,'Dutch flag up, 1667'),(z(104)-.2,'English again, Oct 1667'),(e(109)-1.6,'Dutch again, spring 1668'),(z(134)+1.3,'New York taken, Aug 1673'),(z(163)+1.9,'New York English, Nov 1674')]
V['vlagwissels']=[(t+d,'%s %s'%(s,l)) for t,s in W for d,l in((-1.3,'before'),(-.45,'during'),(.35,'during'),(1.35,'after'))]
T360=[2.0,6.5,14.5,21.8,24.5,30,32.5,38.8,z(15)+2,z(17)+3,z(36)+1,z(47)+2,z(56)+1,z(59)+1,z(60)+5.5,z(73)+2.5,z(82)+1.8,z(83)+1,z(87)+1.4,z(93)+1,z(97)+2,z(105)+2,z(111)+4,z(135)+2.2,z(137)+.6,z(149)+4.4,z(158)+3,z(162)+.4,z(178)+6,z(183)+7,z(185)+1,z(190)+5.8,z(193)+1,z(196)+2.3,z(199)+2]
V['telefoon-360px']=[(t,'') for t in T360]
nodig=sorted({int(round(t*24)) for L in V.values() for t,_ in L if t<768});B={}
sel='+'.join('eq(n\\,%d)'%n for n in nodig)
open(U+'/_sel.txt','w').write("select='%s',scale=960:540:flags=area"%sel)
p=subprocess.Popen(['ffmpeg','-v','error','-i',F,'-an','-filter_script:v',U+'/_sel.txt','-fps_mode','passthrough','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE);k=960*540*3
for n in nodig:
    b=p.stdout.read(k)
    if len(b)<k:print('beeld ontbreekt',n);break
    B[n]=np.frombuffer(b,np.uint8).reshape(540,960,3)
os.remove(U+'/_sel.txt')
for naam,L in V.items():
    w=360 if '360' in naam else 480;h=w*540//960;kol=4 if 'vlag' in naam else 5;R=[]
    for t,s in L:
        n=int(round(t*24))
        if n not in B:continue
        i=cv2.resize(B[n],(w,h),interpolation=cv2.INTER_AREA)
        if '360' not in naam:
            q='%s %s'%(tc(n/24),s);cv2.rectangle(i,(0,0),(8+int(7.6*len(q)),17),(0,0,0),-1);cv2.putText(i,q,(4,13),0,.42,(110,235,255),1,cv2.LINE_AA)
        R.append(cv2.copyMakeBorder(i,2,2,2,2,cv2.BORDER_CONSTANT))
    while len(R)%kol:R.append(np.zeros_like(R[0]))
    cv2.imwrite('%s/%s.jpg'%(U,naam),np.vstack([np.hstack(R[j:j+kol]) for j in range(0,len(R),kol)]),[1,88]);print(naam,len(L),'beelden')
