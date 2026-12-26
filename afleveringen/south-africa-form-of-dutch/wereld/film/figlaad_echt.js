// zelfde aanroep als figlaad.js, maar met echte mensen. dieren en de houten telpoppen blijven zoals ze waren
import * as O from './figlaad.js';import {mens} from './menslaad3.js';
export const RUIS3=O.RUIS3,HOUT=O.HOUT,figmat=O.figmat,figdata=O.figdata,ECHT=[];
const HOUTEN=/\/(pop|rund|kalf|schaap)/;
export const figuur=async(u,m,o={})=>{if(HOUTEN.test(u))return O.figuur(u,m);const n=u.split('/').pop().replace('.fig',''),f=await mens('mensv/'+n+'.mens',o);f.naam=n;ECHT.push(f);return f};
// ademen en knipperen voor iedereen; per persoon mag een scene iets extra's meegeven (dicht, mond, adem)
export const leven=(t,extra={})=>ECHT.forEach(f=>f.leef(t,{adem:1.1,...(extra[f.naam]||{})}));
