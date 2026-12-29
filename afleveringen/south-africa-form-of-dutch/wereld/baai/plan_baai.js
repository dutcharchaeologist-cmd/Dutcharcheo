function X0(x){return (x-1226)/100}function Z0(y){return (y-2000)/100}
const sm=(x,a,b)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*x*(x*(6*x-15)+10)};
// camerapad: [tijd, x,hoogte,y (kaartpunten), kijkpunt x,hoogte,y, beeldhoek]
const K=[[0,555,3.1,640,505,0,1110,30],[3.2,500,2.7,520,520,0,1230,31],[7.2,395,1.45,470,1010,.62,3050,30],[11.0,800,.62,1780,1190,.66,3420,29],[14.0,1270,.62,2700,1160,.54,3560,27],[17.0,1560,.80,2900,1130,.44,3620,26]];
function pad(t){let i=0;while(i<K.length-2&&t>K[i+1][0])i++;const h=(j,k)=>{const a=K[Math.max(0,j-1)],b=K[Math.min(K.length-1,j+1)];return (b[k]-a[k])/(b[0]-a[0]||1)},p=K[i],q=K[i+1],d=q[0]-p[0],u=Math.min(1,Math.max(0,(t-p[0])/d)),u2=u*u,u3=u2*u;return p.map((_,k)=>k?((2*u3-3*u2+1)*p[k]+(u3-2*u2+u)*d*(i?h(i,k):0)+(-2*u3+3*u2)*q[k]+(u3-u2)*d*(i==K.length-2?0:h(i+1,k))):t)}
window.PLAN={stadmax:.95,tuin:20,ovr:1.7,lens:.0085,deel:window.DEEL||8,zon:[-.58,.36,-.48],zonkleur:[1,.82,.58],zonkracht:3.5,hemel:.60,kaars:[[-13.9,6.5,2.2],[14.0,1.0,1.9],[-14.3,17,2.6],[13.6,-15,2.3]],kaarslicht:34,
schepen:[[1240,2330,.60,.55],[1461,3248,.50,.7],[1371,3322,.30,1.2]],
vaart:(i,t)=>{const q=[[1195,1980,1330,2300,.52],[1500,3170,1466,3240,.95],[1362,3300,1371,3318,1.5]][i],u=Math.min(1,t/17);return [q[0]+(q[2]-q[0])*u,q[1]+(q[3]-q[1])*u,q[4],sm(t,3.6+i*.25,6.2+i*.25)]},
staat:t=>({op:sm(t,3.4,7.6),leven:.88*sm(t,4.2,8.4),water:sm(t,1.4,4.6),fort:sm(t,8.0,9.6),tuin:sm(t,9.0,11.4),stad:.93*sm(t,11.2,16.4)}),
cam:t=>{const p=pad(t),s=.006;return [[X0(p[1])+s*Math.sin(t*1.7),p[2]+s*.7*Math.sin(t*2.3+1),Z0(p[3])],[X0(p[4])+s*Math.sin(t*1.3+2),p[5]+s*.6*Math.sin(t*1.9),Z0(p[6])],p[7]]}};
