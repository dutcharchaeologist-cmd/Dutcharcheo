// een doorgaande duik: van het woord op papier, door de inkt, naar de zee van 1652. zelfde baan voor beide scenes.
// maten in zee-eenheden (1 = ongeveer 125 meter). M = een zee-eenheid in de maat van de klas
export const M=.0005,DT0=52.9,DT1=57.65,AZ=22*Math.PI/180;const rd=Math.PI/180;
export const OZ=[1.955,10.12],Fz=[-Math.sin(AZ),Math.cos(AZ)],Rz=[-Math.cos(AZ),-Math.sin(AZ)];           // plek van de inktdruppel in zee, vooruit, rechts
export const naarZee=(X,Z)=>[OZ[0]+X*Rz[0]-Z*Fz[0],OZ[1]+X*Rz[1]-Z*Fz[1]],vanZee=(x,z)=>{const a=x-OZ[0],b=z-OZ[1];return [a*Rz[0]+b*Rz[1],-(a*Fz[0]+b*Fz[1])]};
const Q=(t,X,h,Z,az,k,fov)=>{const [x,z]=naarZee(X,Z);return [t,x,Math.log(h),z,22-az,k,fov]};
//          tijd    X     hoogte   Z     az    kijkhoek  beeldhoek
const K=[Q(53.10, -7.0,  149,   155.7, -4,  -40,  31),
 Q(53.68, -.6,   46,    40,    -1.5,-49,  30.5),
 Q(54.22, 0,    11.5,   8.6,   0,   -53,  31),
 Q(54.72, 0,     1.95,  1.42,  0,   -52,  32),
 Q(55.15, 0,     .300,  .240,  0,   -42,  33),
 Q(55.60, 0,     .056,  .020,  -1,  -27,  35),
 Q(56.10, .002,  .0205,-.060,  -3,  -11,  37),
 Q(56.75, .008,  .0330,-.170,  -5,  -1.5, 38),
 [57.65,1.88,Math.log(.082),10.50,29.5,3.2,38],[58.6,1.858,Math.log(.0868),10.565,28.6,3.75,37.6]];
const n=K.length,F=[];for(let c=1;c<7;c++){const t=K.map(k=>k[0]),y=K.map(k=>k[c]),d=[],m=[];for(let i=0;i<n-1;i++)d.push((y[i+1]-y[i])/(t[i+1]-t[i]));for(let i=0;i<n;i++){if(i==0)m.push(d[0]);else if(i==n-1)m.push(d[n-2]);else if(d[i-1]*d[i]>0){const h0=t[i]-t[i-1],h1=t[i+1]-t[i],w1=2*h1+h0,w2=h1+2*h0;m.push((w1+w2)/(w1/d[i-1]+w2/d[i]))}else m.push(0)}F.push(q=>{let k=0;while(k<n-2&&q>=t[k+1])k++;const h=t[k+1]-t[k],s=Math.min(1,Math.max(0,(q-t[k])/h));return y[k]*(1+2*s)*(1-s)**2+m[k]*h*s*(1-s)**2+y[k+1]*s*s*(3-2*s)+m[k+1]*h*s*s*(s-1)})}
const glad=(f,t)=>{let a=0,w=0;for(let k=-3;k<=3;k++){const g=Math.exp(-k*k/4);a+=g*f(t+k*.055);w+=g}return a/w};
// geeft plaats, kijkrichting en beeldhoek in zeematen op filmtijd t
export function duik(t){const [x,lh,z,a,k,fov]=F.map(f=>glad(f,t)),h=Math.exp(lh),s=.0011*Math.min(1,h/.08)+(h>.3?.0016*h:0),A=a*rd,E=k*rd;return {x:x+s*Math.sin(t*1.7),y:h+s*.7*Math.sin(t*2.3+1)*Math.min(1,.5),z,a:A,k:E,fov,h,D:[-Math.sin(A)*Math.cos(E),Math.sin(E),Math.cos(A)*Math.cos(E)]}}
