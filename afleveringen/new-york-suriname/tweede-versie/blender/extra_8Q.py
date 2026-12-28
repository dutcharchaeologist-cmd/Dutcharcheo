# landing van 600 man: de soldaten uit de film op hun plek (600 stuks) en de landingsboten op het strand
A_=lijst();r_=next(q for q in A_ if q.get('inst')==600);print('soldaten',figuren(r_,'soldaat',(0,-2.2*(1-K),0)),flush=True)
for q in [q for q in A_ if q['i']>778 and q['n']==297]:
    P_=punten(q);c_=P_.mean(0);u_=np.linalg.svd(P_[:,:2]-c_[:2],full_matrices=False)[2][0];sloep((c_[0],c_[1],max(.05,float(G.hoogte(c_[0],c_[1]))+.05)),degrees(atan2(u_[1],u_[0])),8.6)
