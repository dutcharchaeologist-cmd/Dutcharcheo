// node vraagt.js MODULE extra "js-uitdrukking" : laadt een scene en geeft het antwoord op een vraag aan de camera
const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),path=require('path');const [,,mod,extra,js]=process.argv;
const M={'.js':'text/javascript','.html':'text/html','.jpg':'image/jpeg','.png':'image/png','.glb':'model/gltf-binary','.json':'application/json'};
const s=http.createServer((q,r)=>{const p=path.join(__dirname,decodeURIComponent(q.url.split('?')[0]));if(!p.startsWith(__dirname)||!fs.existsSync(p)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':M[path.extname(p)]||'application/octet-stream'});fs.createReadStream(p).pipe(r)}).listen(0,'127.0.0.1',async()=>{
 const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}),g=await b.newPage({viewport:{width:320,height:180}});await g.addInitScript('window.BR=320;window.DBG=0');await g.goto(`http://127.0.0.1:${s.address().port}/index.html?m=${mod}&${extra}`);await g.waitForFunction('window.klaar',null,{timeout:240000});
 console.log(JSON.stringify(await g.evaluate(js)));await b.close();s.close()});
