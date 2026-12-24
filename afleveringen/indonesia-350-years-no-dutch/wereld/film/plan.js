// Indonesie-film. Tijden in seconden. x,y in punten van de kaart van Blaeu (4930 x 4726); 1 wereldmaat = 80 punten.
// Eerste proef: de opening (0 tot 47 s) en het slot (765 tot 790 s).
export const TIJD=790, V0=.6;
const ss=(x,a,b)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)};
const K=(nl,id,x,y,om,b=2.2,d=0)=>({s:'ding',m:'kaartje',n:'k_'+nl.replace(/\W/g,''),w:1,x,y,d,t:-99,nl,id,om,b});
export const DR=[
// --- voorwerpen die de hele film blijven
{s:'ding',m:'pionnen',n:'pion',w:1,x:2465,y:2363,t:-99,op:[[9.4,12.3]],neer:[[14.3,16.9]],bij:[-1.30,10.38],stap:33.0},
{s:'ding',m:'hoed',n:'hoed',w:.9,x:2125,y:3070,t:-99},
{s:'ding',m:'lat',n:'lat',w:1,x:2800,y:3478,t:-99,van:1596,tot:1946,len:20},
{s:'ding',m:'deur',n:'deur',w:1.1,x:1760,y:3600,d:.12,t:-99,hoek:[[0,0]]},
// --- naamkaartjes: Nederlandse naam, klapt in het slot om naar de Indonesische
K('Batavia','Jakarta',2292,3052,777.3,2.0,.03),K('Buitenzorg','Bogor',2180,3318,778.3,2.2,-.03),K('Fort de Kock','Bukittinggi',1545,2835,779.4,2.8,.04),
K('Borneo','Kalimantan',2560,2850,780.6,2.8,-.02),K('Celebes','Sulawesi',3110,3060,781.8,2.6,.03),K('Hollandia','Jayapura',4150,2850,783.0,2.8,-.03),
// --- opening: hun eigen papierwerk
{s:'prent',n:'plak',f:'plak459.jpg',a:.8454,w:2.4,x:2010,y:3700,d:.04,t:22.9,ver:1},
{s:'prent',n:'telling',f:'telling.jpg',a:.7592,w:2.5,x:2232,y:3692,d:-.03,t:23.9,ver:1},
{s:'prent',n:'krant57',f:'krant57.jpg',a:.7435,w:2.6,x:2462,y:3712,d:.03,t:24.9,ver:1},
];
export const LJ=[];
export const RISE=t=>ss(t,.9,4.6);
export const SCHIP=[[0,700,3700],[790,700,3700]];
export const SMAAT=[[0,.5],[790,.5]];
// [t, x, y, hoogte doel, afstand, azimut, elevatie, rol]
export const CAM=[[0,2900,2950,0,46,-6,62,-1],[4.8,2700,3050,0,27,-3,55,0],[8.2,2330,3215,0,9.5,2,50,0],[12.3,2335,3212,0,7.2,4,47,0],[15.5,2350,3205,0,5.0,5,44,0],
[18.2,2361,3197,.05,1.7,7,30,0],[19.2,2356,3205,.05,2.2,6,32,0],[22.2,2180,3650,0,7.6,0,52,0],[25.2,2200,3680,0,7.2,-2,50,0],[26.6,1770,3625,.72,4.4,-10,16,0],[28.8,1788,3625,.72,4.0,-7,16,0],
[30.6,2250,3690,0,6.4,2,48,0],[33.0,2361,3203,.05,1.5,-6,26,0],[36.9,2362,3207,.06,1.25,-9,22,0],[39.6,2070,3478,.05,2.8,-38,22,0],[42.8,2230,3478,.05,2.6,-34,22,0],[45.4,2125,3072,.35,2.3,6,20,0],[47.5,2127,3072,.35,2.0,10,21,0],
// (het midden van de film volgt)
[760,2600,3000,0,20,0,55,0],[766.8,2300,3150,0,10,3,48,0],[769.6,2140,3078,.35,2.3,14,22,0],[773.5,2150,3076,.36,2.1,0,20,0],[776.6,2190,3072,.3,2.5,-12,22,0],[778.6,2215,3080,.2,3.6,-8,30,0],[781.2,2500,3020,0,13,-4,46,0],[784.0,2800,2960,0,27,-3,56,0],[786.8,2900,2950,0,36,-4,60,0],[790,2900,2950,0,37,-4,61,0]];
export const FOC=[];
export const KAARS=[[1960,3020,1.25],[1560,3480,1.3],[2700,3560,1.2],[3900,3900,1.2,.8],[700,2400,1.2,.8],[4700,2300,1.2,.8],[3300,2500,1.1,.8]];
