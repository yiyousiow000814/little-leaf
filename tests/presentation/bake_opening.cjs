// Private export build step. Never runs in a player's tab or reads a save.
const { chromium }=require(process.env.RUNNER_TEMP+'/browser/node_modules/playwright');
const fs=require('node:fs'),zlib=require('node:zlib');
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:false,args:['--use-gl=angle','--use-angle=gl','--ignore-gpu-blocklist','--enable-webgl']});
 const page=await browser.newPage({viewport:{width:1360,height:880}});
 page.on('pageerror',e=>console.log('bake',e.message));
 page.on('console',m=>{if(m.type()==='error'||m.text().startsWith('BAKE'))console.log(m.text().slice(0,200))});
 await page.addInitScript(()=>{
   // Encode runs of changed opaque RGBA pixels in world coordinates. Keep
   // row motion independent from local animation. All comparisons are exact.
   const w=1360,h=880,n=w*h;
   let previous=new Uint32Array(n),lastShift=0;
   const rgba=new Uint8Array(n*4),bottomUp=new Uint32Array(rgba.buffer),current=new Uint32Array(n);
   const packets=window.packets=[];
   let frame=-1;
   window.bakeClock={step(i){frame=i;if(i===1||i===165)console.log('BAKE step',i)}};
   const blit=WebGL2RenderingContext.prototype.blitFramebuffer;
   WebGL2RenderingContext.prototype.blitFramebuffer=function(...args){
     const out=blit.apply(this,args);
     if(frame<165 || frame>502 || this.canvas.id!=='canvas')return out;
     if(packets.length && packets.at(-1)[0]===frame)return out;
     const source=this.getParameter(this.READ_FRAMEBUFFER_BINDING);this.bindFramebuffer(this.READ_FRAMEBUFFER,null);
     this.readPixels(0,0,w,h,this.RGBA,this.UNSIGNED_BYTE,rgba);
     this.bindFramebuffer(this.READ_FRAMEBUFFER,source);
     for(let row=0;row<h;row++)current.set(bottomUp.subarray((h-1-row)*w,(h-row)*w),row*w);
     const x=Math.max(0,Math.min(1,(frame/60-2.82)/3));
     const shift=Math.round(h*1.16*(1-x*x*(3-2*x)));
     const rows=packets.length?lastShift-shift:0;
     const skip=rows*w;
     const buf=new Uint32Array(n*2+6);
     let j=4;
     for(let i=0;i<n;){
       if(i<n-skip && current[i]===previous[i+skip]){i++;continue}
       const start=i;
       let end=i+1;
       while(++i<n && i-end<3){
         if(i>=n-skip || current[i]!==previous[i+skip])end=i+1;
       }
       i=end;
       buf[j++]=start;buf[j++]=end-start;
       buf.set(current.subarray(start,end),j);j+=end-start;
     }
     buf[0]=frame;buf[1]=rows;buf[2]=j;buf[3]=current[12345];
     packets.push(buf.slice(0,j));previous.set(current);lastShift=shift;
     if(frame%60===0)console.log('BAKE',frame,j);
     return out;
   };
 });
 await page.route('http://127.0.0.1:8971/',async r=>{
   const response=await r.fetch();
   await r.fulfill({response,body:(await response.text()).replace('engine.startGame({','engine.startGame({args:["--","--fresh-review","--skip-tutorial","--bake-opening"],')});
 });
 await page.goto('http://127.0.0.1:8971/');
 await page.mouse.click(100,100);
 await page.waitForFunction(()=>window.packets.at(-1)?.[0]===502,null,{timeout:180000});
 const count=await page.evaluate(()=>packets.length);
 if(count!==338)throw Error('incomplete coverage '+count);
 const encoded=await page.evaluate(async()=>{
   const bytes=new Uint8Array(await new Response(new Blob(packets).stream().pipeThrough(new CompressionStream('gzip'))).arrayBuffer());
   window.packed=bytes;return bytes.length;
 });
 const data=[];
 for(let i=0;i<encoded;i+=524288)data.push(Buffer.from(await page.evaluate(k=>{
   const a=packed.subarray(k,k+524288);let s='';
   for(let j=0;j<a.length;j+=8192)s+=String.fromCharCode(...a.subarray(j,j+8192));
   return btoa(s);
 },i),'base64'));
 const blob=Buffer.concat(data);
 console.log('BAKE',count,blob.length,zlib.gunzipSync(blob).length);
 fs.writeFileSync(process.env.RUNNER_TEMP+'/web/opening.bin',blob);
 const dir=process.env.RUNNER_TEMP+'/web/';
 // Reuse the exact CSS compositor at native scale without the foreground
 // leaf or logo. Save lossless frames just through the perspective descent.
 await page.close();
 const shot=await browser.newPage({viewport:{width:1360,height:880}});
 await shot.route('**/compose.html',r=>r.fulfill({contentType:'text/html',body:'<!doctype html>'}));
 await shot.goto('http://127.0.0.1:8971/compose.html');
 await shot.setContent('<body style="margin:0"><div id="status"></div><canvas id="canvas" width="1360" height="880"></canvas></body>');
 await shot.evaluate(async()=>{
   const r=await fetch('http://127.0.0.1:8971/opening.bin');
   window.leafReviewRuns=new Uint32Array(await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
 });
 const shell=fs.readFileSync(dir+'index.html','utf8');
 await shot.addScriptTag({content:shell.split('<script id="leaf-sky">')[1].split('</script>')[0]});
 const script=fs.readFileSync('platform/web/leaf/entry.js','utf8');
 await shot.addScriptTag({content:script.replace('  window.LittleLeafMotion={',`
   takeSky();windOffset=0;size();root.style.visibility='visible';welcome.remove();title.remove();leaf.remove();badge.remove();
   if(!createScene())throw Error('missing bake surface');
   window.compose=i=>{scenery(i/60);renderer(Math.max(165,i)/60);};
   window.LittleLeafMotion={`)});
 const stills=[];
 for(let i=126;i<=290;i++){
   await shot.evaluate(i=>window.compose(i),i);
   const png=await shot.screenshot({type:'png'});
   const size=Buffer.alloc(4);size.writeUInt32LE(png.length);
   stills.push(size,png);
 }
 fs.writeFileSync(dir+'blend.bin',Buffer.concat(stills));
 console.log('BAKE perspective',fs.statSync(dir+'blend.bin').size);
 // Explicit opt-in installation, with no production startup or save writes.
 const source=fs.readFileSync(dir+'index.html','utf8');
 fs.writeFileSync(dir+'trial.html',source.replace('engine.startGame({','engine.startGame({args:["--","--fresh-review","--skip-tutorial","--review-pack"],')
   .replace('window.__littleLeafVault.boot().then(',`fetch('opening.bin').then(async response=>{
     if(!response.ok)return;
     const data=await new Response(response.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
     if(data.byteLength<=384*1024*1024)window.leafReviewRuns=new Uint32Array(data);
     if(!window.leafReviewRuns||innerWidth!==1360||innerHeight!==880)return;
     const bytes=await (await fetch('blend.bin')).arrayBuffer(),view=new DataView(bytes),images=[];
     let p=0;
     for(let i=126;i<=290;i++){
       const n=view.getUint32(p,true);p+=4;
       images[i]=new Blob([new Uint8Array(bytes,p,n)],{type:'image/png'});p+=n;
     }
     window.leafBlend=images;
   }).catch(()=>{}).then(()=>window.__littleLeafVault.boot()).then(`));
 await browser.close();
})().catch(e=>{console.error(e);process.exit(1)});
