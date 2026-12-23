const {chromium,devices}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
(async()=>{const S=http.createServer((q,r)=>{const f=path.join('/tmp/h/site',decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{r.writeHead(e?404:200,{'content-type':f.endsWith('.html')?'text/html':f.endsWith('.js')?'text/javascript':f.endsWith('.css')?'text/css':'application/octet-stream'});r.end(d)})}).listen(0);
const b=await chromium.launch(),err=[];const mk=async o=>{const c=await b.newContext(o),p=await c.newPage();p.on('pageerror',e=>err.push(e.message.slice(0,300)));p.on('console',m=>m.type()==='error'&&err.push(m.text().slice(0,200)));await p.goto('http://localhost:'+S.address().port+'/index.html');await p.waitForFunction('window.__view');return p};
let p=await mk({viewport:{width:1440,height:900}});const s=async n=>{await p.waitForTimeout(250);await p.screenshot({path:'/tmp/tu_'+n+'.png'})};
await p.click('#transit');await s('go');await p.click('[data-t=rail]');await s('rail');await p.click('[data-t=bus]');await s('bus0');
const n=await p.locator('.chips button').count();for(let i=1;i<n;i++){await p.locator('.chips button').nth(i).click();await s('bus'+i)}
await p.click('[data-t=all]');await s('all');await p.locator('#tr-all .lk').nth(4).click();await s('line');await p.locator('#trSide .act .lk').first().click();await p.waitForTimeout(2500);await s('hl');
p=await mk({...devices['iPhone 13']});await p.tap('#transit');await s('m_go');await p.tap('[data-t=rail]');await s('m_rail');await p.tap('[data-t=bus]');await s('m_bus');await p.evaluate(()=>Transit.stopAt(Transit.find('小叶车站')));await s('m_stop');
console.log('ERR',err);await b.close();S.close()})()
