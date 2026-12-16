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
 // Explicit opt-in installation, with no production startup or save writes.
 const source=fs.readFileSync(dir+'index.html','utf8');
 fs.writeFileSync(dir+'trial.html',source.replace('engine.startGame({','engine.startGame({args:["--","--fresh-review","--skip-tutorial","--review-pack"],')
   .replace('window.__littleLeafVault.boot().then(',`fetch('opening.bin').then(async response=>{
     if(!response.ok)return;
     const data=await new Response(response.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
     if(data.byteLength<=384*1024*1024)window.leafReviewRuns=new Uint32Array(data);
   }).catch(()=>{}).then(()=>window.__littleLeafVault.boot()).then(`));
 await browser.close();
})().catch(e=>{console.error(e);process.exit(1)});
