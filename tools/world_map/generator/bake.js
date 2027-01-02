const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),path=require('path');
(async()=>{const S=http.createServer((q,r)=>{const f=path.join('/tmp/h/site',decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{r.writeHead(e?404:200,{'content-type':f.endsWith('.html')?'text/html':f.endsWith('.js')?'text/javascript':'application/octet-stream'});r.end(d)})}).listen(8123);
fs.rmSync('/tmp/h/site/tiles',{recursive:true,force:true});fs.mkdirSync('/tmp/h/site/tiles');
const b=await chromium.launch(),p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message));await p.addInitScript('window.__bake=1');await p.goto('http://localhost:8123/index.html');await p.waitForFunction('window.__view');let n=0,sz=0;
for(let z=-5;z<=-2;z++){const s=512/2**z;for(let i=0;i*s<28008;i++)for(let j=0;j*s<17604;j++){const u=await p.evaluate(([z,i,j])=>window.__tile(z,i,j).toDataURL('image/webp',.86),[z,i,j]);const d=Buffer.from(u.split(',')[1],'base64');fs.writeFileSync(`/tmp/h/site/tiles/${z}_${i}_${j}.webp`,d);n++;sz+=d.length}}
console.log(n,sz);await b.close();S.close()})();
