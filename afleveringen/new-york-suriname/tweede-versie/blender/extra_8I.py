# een sloep met mannen uit de stad roeit naar het schip
x,y,k,s=min([q for q in schepen if q[3]>12.5],key=lambda q:hypot(q[0]-64,q[1]+338));P0_=co.matrix_world.translation;n_=V((P0_.x-x,P0_.y-y,0)).normalized();d_=50-16*K;p_=V((x,y,0))+n_*d_+V((-n_.y,n_.x,0))*(-7+2*K);sloep((p_.x,p_.y,.03),degrees(atan2(-n_.y,-n_.x))+8,8.4)
