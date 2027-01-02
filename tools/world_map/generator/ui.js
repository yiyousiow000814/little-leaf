const {chromium,devices}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
(async()=>{const miss=[];const S=http.createServer((q,r)=>{const f=path.join('/tmp/h/site',decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{if(e)miss.push(q.url);r.writeHead(e?404:200,{'content-type':f.endsWith('.html')?'text/html':f.endsWith('.js')?'text/javascript':f.endsWith('.css')?'text/css':'application/octet-stream'});r.end(d)})}).listen(8124);
const b=await chromium.launch();const settle=async p=>{for(let i=0,ok=0;i<120&&ok<3;i++){await p.waitForTimeout(80);ok=await p.evaluate('window.__pending===0')?ok+1:0}};
const err=[];const mk=async o=>{const c=await b.newContext(o),p=await c.newPage();p.on('pageerror',e=>err.push(e.message));p.on('console',m=>m.type()==='error'&&err.push(m.text()));const t=Date.now();await p.goto('http://localhost:8124/index.html');await p.waitForFunction('window.__view');await settle(p);console.log('load',Date.now()-t);return p};
let p=await mk({viewport:{width:1440,height:900}});await p.screenshot({path:'u_desk.png'});
p=await mk({...devices['iPhone 13']});await p.screenshot({path:'u_m1.png'});
await p.fill('#q','松饼');await p.waitForTimeout(200);await p.screenshot({path:'u_m2.png'});await p.locator('#list button').first().tap();await p.waitForTimeout(2500);await settle(p);await p.screenshot({path:'u_m3.png'});
await p.fill('#q','');await p.locator('#menu').tap();await p.waitForTimeout(300);await p.screenshot({path:'u_m4.png'});await p.locator('#list button',{hasText:'樱花小镇'}).first().tap();await p.waitForTimeout(2500);await settle(p);await p.screenshot({path:'u_m5.png'});
for(let i=0;i<3;i++){await p.locator('#zin').tap();await p.waitForTimeout(350)}await settle(p);await p.touchscreen.tap(190,400);await p.waitForTimeout(300);await p.screenshot({path:'u_m6.png'});
p=await mk({...devices['iPhone 13'],colorScheme:'dark'});await p.locator('#menu').tap();await p.waitForTimeout(300);await p.screenshot({path:'u_m7.png'});
p=await mk({viewport:{width:360,height:640},deviceScaleFactor:3,hasTouch:true,isMobile:true});await p.evaluate('__view(8955,7110,1.2)');const t=Date.now();await settle(p);console.log('draw',Date.now()-t);await p.screenshot({path:'u_m8.png'});
// drag + wheel frame times
p=await mk({viewport:{width:1440,height:900}});await p.evaluate('__view(8955,7110,2)');await settle(p);await p.evaluate(()=>{window.F=[];let l=performance.now();const f=n=>{F.push(n-l);l=n;requestAnimationFrame(f)};requestAnimationFrame(f)});
await p.mouse.move(700,500);await p.mouse.down();for(let i=0;i<40;i++)await p.mouse.move(700-i*12,500-i*5);await p.mouse.up();await p.waitForTimeout(600);console.log('drag',await p.evaluate(()=>{const s=F.slice(1).sort((a,b)=>a-b);return [s[s.length>>1],s[Math.floor(s.length*.9)],s.at(-1)].map(Math.round)}));
console.log('errors',err,'missing',miss);await b.close();S.close()})();
