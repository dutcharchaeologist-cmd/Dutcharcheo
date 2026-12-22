// node render.mjs still <breedte> <uitmap> t1 t2 ...   |   node render.mjs video <breedte> <uitmap> [van tot]
import http from 'http';import fs from 'fs';import path from 'path';import {createRequire} from 'module';
const require=createRequire(import.meta.url);const{chromium}=require('playwright');
const[mode,wS,out,...rest]=process.argv.slice(2);const w=+wS,h=Math.round(w*9/16);const root=path.dirname(new URL(import.meta.url).pathname);fs.mkdirSync(out,{recursive:true});
const srv=http.createServer((q,r)=>{if(q.method==='POST'){const f=path.join(out,path.basename(q.url));const s=fs.createWriteStream(f);q.pipe(s);s.on('finish',()=>r.end('ok'));return}
 const f=path.join(root,decodeURIComponent(q.url.split('?')[0]));if(!fs.existsSync(f)){r.statusCode=404;return r.end()}r.setHeader('Content-Type',f.endsWith('.js')?'text/javascript':f.endsWith('.html')?'text/html':'application/octet-stream');fs.createReadStream(f).pipe(r)}).listen(0);
const port=srv.address().port;let jobs;
if(mode==='still')jobs=rest.map(t=>[+t,`s${(+t).toFixed(2).padStart(6,'0')}.jpg`]);else{const a=+(rest[0]||0),b=+(rest[1]||Math.round(63.5*30));jobs=[];for(let i=a;i<b;i++){const n=`f${String(i).padStart(5,'0')}.jpg`;if(!fs.existsSync(path.join(out,n)))jobs.push([i/30,n])}}
const N=Math.min(+(process.env.N||4),jobs.length);let k=0,done=0;const T0=Date.now();
await Promise.all([...Array(N)].map(async()=>{const br=await chromium.launch({args:['--disable-gpu']});const p=await br.newPage();p.on('pageerror',e=>console.log('FOUT',e.message));await p.goto(`http://localhost:${port}/index.html`);
 await p.evaluate(async([w,h])=>{const c=document.getElementById('c');c.width=w;c.height=h;await init()},[w,h]);
 while(k<jobs.length){const[t,n]=jobs[k++];await p.evaluate(async([t,n])=>{const c=document.getElementById('c');renderAt(t,c);const b=await new Promise(r=>c.toBlob(r,'image/jpeg',.95));await fetch('/'+n,{method:'POST',body:b})},[t,n]);done++;if(done%100===0)console.log(done,'/',jobs.length,((Date.now()-T0)/1000|0)+'s')}
 await br.close()}));console.log('klaar',done,((Date.now()-T0)/1000).toFixed(1)+'s');srv.close();
