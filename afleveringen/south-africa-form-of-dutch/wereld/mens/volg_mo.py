from boek_mo import *
for nm,p,sc in(('k1','af3/k1.mens',.78),('k2','af3/k2.mens',.78),('lo3','afv/lo3sc.mens',.98)):
    Q=deel(A3+p,('broek','huid','hemd','vest','jas','gordel'));fig=.72 if nm!='lo3' else 1.
    T=Q[(abs(Q[:,2])<.05)&(Q[:,1]>.10)&(Q[:,1]<.22)]
    print(nm,'buik x per hoogte',[(round(h,2),round(float(T[abs(T[:,1]-h)<.01][:,0].max()),3)) for h in np.arange(.12,.21,.02)])
    for th in(.2,.28,.36,.44):
        for xc in(.13,.145,.16):
            s=sc*(.74/.72 if nm!='lo3' else 1.)*(1 if nm=='lo3' else 1.28) if 0 else (1.0 if nm!='lo3' else .97)
            b=Boek((xc,0,0),th,s);d=b.onder(Q);
            # laagste C.y waarbij hoogstens een paar punten 3 mm in het boek steken
            lo=np.sort(-d[d<5]);y=-lo;need=np.percentile(lo,99.0);k=np.argmax(np.where(d<5,-d,-9));print('  th',th,'xc',xc,'nodig y',round(need/math.cos(th),4),'max',round(lo[-1]/math.cos(th),4),'bij',Q[k].round(3))
