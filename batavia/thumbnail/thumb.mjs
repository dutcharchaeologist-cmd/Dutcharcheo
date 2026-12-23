// node thumb.mjs <uitmap> [a b c]   maakt de thumbnails (2560x1440 png)
import http from 'http';import fs from 'fs';import path from 'path';import {createRequire} from 'module';
const require=createRequire(import.meta.url);const{chromium}=require('playwright');const here=path.dirname(new URL(import.meta.url).pathname),proof=path.join(here,'../proof');
const[out,...ks]=process.argv.slice(2);fs.mkdirSync(out,{recursive:true});
const srv=http.createServer((q,r)=>{const n=decodeURIComponent(q.url.split('?')[0]);if(n==='/t.html'){r.setHeader('Content-Type','text/html');return r.end('<!doctype html><meta charset=utf-8><canvas id=c width=2560 height=1440></canvas><script src=acts.js></script><script src=scene.js></script><script src=thumb.js></script>')}
 const f=/^\/(thumb\.js|batavia_schip\.png)$/.test(n)?path.join(here,n):path.join(proof,n);if(!fs.existsSync(f)){r.statusCode=404;return r.end()}r.setHeader('Content-Type',f.endsWith('.js')?'text/javascript':'application/octet-stream');fs.createReadStream(f).pipe(r)}).listen(0);
const b=await chromium.launch({args:['--disable-gpu']});const p=await b.newPage();p.on('pageerror',e=>console.log('FOUT',e.message));await p.goto(`http://localhost:${srv.address().port}/t.html`);await p.evaluate(()=>init());
for(const k of ks.length?ks:['a','b','c']){const d=await p.evaluate(async k=>{const c=document.getElementById('c');c.getContext('2d').clearRect(0,0,2560,1440);await thumb(k,c);return c.toDataURL('image/png').split(',')[1]},k);fs.writeFileSync(path.join(out,k+'.png'),Buffer.from(d,'base64'))}
await b.close();srv.close();
