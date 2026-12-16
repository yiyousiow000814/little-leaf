const {chromium}=require(process.env.RUNNER_TEMP+'/browser/node_modules/playwright');
const fs=require('node:fs');
(async()=>{
 const mesa=!!process.env.MESA_TEST;
 const cpu=process.env.MESA_TEST==='cpu';
 const browser=await chromium.launch({channel:'chrome',headless:!mesa,args:mesa?[...(cpu?['--disable-gpu-compositing']:[]),'--use-gl=angle','--use-angle=gl','--ignore-gpu-blocklist','--enable-webgl']: ['--enable-unsafe-swiftshader','--use-angle=swiftshader']});
 const results={chrome:browser.version()};
 for(const mode of (mesa?(cpu?['cpu','cpuPixels']:['mesa','pixels','capture']):['normal','repeat','softwarePixels','diagnose','control'])){
 const p=await browser.newPage({viewport:{width:1360,height:880}});
 const errors=[];
 p.on('pageerror',e=>errors.push(e.message));
 p.on('console',e=>{if(e.type()==='error'||/SCRIPT ERROR|ERROR:/.test(e.text()))errors.push(e.text().slice(0,200))});
 await p.addInitScript(()=>{
   let raf=[],gl=[],start;
   const events=window.openingEvents=[], frames=window.renderBudget=[];
   let gpu=0,elements=0,canvas=0;
   window.blendFrames=[];window.onBlendFrame=(i,t)=>window.blendFrames.push([i,t-start]);
   window.onReviewFrame=(i,t,now)=>{
     events.push([i,t,now-start]);
     if(window.trackOpening && i>=493 && !window.before)window.before=document.getElementById('opening-world').toDataURL();
   };
   const proto=WebGL2RenderingContext.prototype;
   for(const k of ['drawArrays','drawElements','drawArraysInstanced','drawElementsInstanced']){
     const fn=proto[k];proto[k]=function(...a){
       gpu++;elements+=a[k.includes('Arrays')?2:1]*(k.includes('Instanced')?a.at(-1):1);
       return fn.apply(this,a);
     };
   }
   for(const k of ['clearRect','drawImage','fill','stroke','fillRect','putImageData']){
     const fn=CanvasRenderingContext2D.prototype[k];CanvasRenderingContext2D.prototype[k]=function(...a){
       canvas++;return fn.apply(this,a);
     };
   }
   const now=()=>performance.now();
   const present=WebGL2RenderingContext.prototype.blitFramebuffer;
   WebGL2RenderingContext.prototype.blitFramebuffer=function(...a){
    if(start && !this.__count){gl.push(now()-start);this.__count=true}
    return present.apply(this,a);
   };
   const frame=t=>{
     if(!start && !document.getElementById('status') && document.querySelector('#canvas[aria-busy=false]')){
       gpu=elements=canvas=0;start=now();window.measures={pack:window.leafReviewRuns?.byteLength,overlay:!!window.LittleLeafMotion,raf,gl,epoch:performance.timeOrigin+start}
     }
     if(start){
       frames.push([now()-start,gpu,elements,canvas]);gpu=elements=canvas=0;
       raf.push(now()-start);
       const ctx=document.querySelector('#canvas')?.getContext('webgl2');
       if(ctx)ctx.__count=false;
     }
     requestAnimationFrame(frame);
   };requestAnimationFrame(frame);
 });
 if(mode==='capture')await p.addInitScript(()=>{
   const connect=AudioNode.prototype.connect;
   AudioNode.prototype.connect=function(dest,...rest){
     const result=connect.call(this,dest,...rest);
     if(dest instanceof AudioDestinationNode){
       const ctx=this.context;
       if(!window.recordBus){
         const bus=window.recordBus=ctx.createMediaStreamDestination();
         const rec=new MediaRecorder(bus.stream);
         const chunks=[];
         rec.ondataavailable=e=>chunks.push(e.data);
         window.finishRecording=()=>new Promise(resolve=>{
           rec.onstop=()=>{
             const reader=new FileReader();
             reader.onload=()=>resolve([window.audioEpoch,reader.result.split(',')[1]]);
             reader.readAsDataURL(new Blob(chunks));
           };
           rec.stop();
         });
         const go=()=>{
           if(!window.measures || ctx.state!=='running')return requestAnimationFrame(go);
           window.audioEpoch=(performance.timeOrigin+performance.now())/1000;
           rec.start();
         };requestAnimationFrame(go);
       }
       connect.call(this,window.recordBus);
     }
     return result;
   };
 });
 if(mode==='diagnose'||mode==='control')await p.addInitScript(()=>{
   window.trackOpening={sample:(...row)=>(window.paths??=[]).push(row)};
   const proto=WebGL2RenderingContext.prototype;
   const samples=window.drawSamples=[];
   let calls=0,vertices=0,cpu=0;
   for(const k of ['drawArrays','drawElements','drawArraysInstanced','drawElementsInstanced']){
     const fn=proto[k];
     proto[k]=function(...args){
       const begin=performance.now();
       const output=fn.apply(this,args);
       cpu+=performance.now()-begin;
       calls++;vertices+=args[k.includes('Arrays')?2:1]*(k.includes('Instanced')?args.at(-1):1);
       return output;
     }
   }
   const blit=proto.blitFramebuffer;
   proto.blitFramebuffer=function(...args){
     if(window.measures)samples.push([performance.timeOrigin+performance.now()-measures.epoch,calls,vertices,cpu]);
     calls=vertices=cpu=0;
     const out=blit.apply(this,args);
     if(!window.reference && this.canvas===document.getElementById('canvas') &&
        document.querySelector('[aria-hidden=true][style*="visibility: visible"]') && window.LittleLeafMotion){
       window.reference=this.canvas.toDataURL();
     }
     // Read back only in the two diagnostic runs. The uninstrumented
     // benchmark and capture never copy the game framebuffer here.
     if(!window.after && window.openingEvents?.length && !window.LittleLeafMotion){
       window.after=this.canvas.toDataURL();
     }
     if(!window.landed && window.paths?.at(-1)?.[0]>=5.85 && this.canvas===document.getElementById('canvas')){
       window.landed=this.canvas.toDataURL();
     }
     return out;
   };
 });
 const frames=[];
 const c=await p.context().newCDPSession(p);
 c.on('Page.screencastFrame',f=>{
  c.send('Page.screencastFrameAck',{sessionId:f.sessionId}).catch(()=>{});
  const path=process.env.HOME+'/'+frames.length+'.jpg';
  fs.writeFileSync(path,Buffer.from(f.data,'base64'));frames.push({path,t:f.metadata.timestamp});
 });
 if(mode==='capture')await c.send('Page.startScreencast',{format:'jpeg',quality:95,maxWidth:1360,maxHeight:880});
 if(mode==='control')await p.route('http://127.0.0.1:8971/',async route=>{
   const response=await route.fetch();
   await route.fulfill({response,body:(await response.text()).replace('engine.startGame({','engine.startGame({args:["--","--fresh-review","--skip-tutorial","--live-ground-review"],')});
 });
 await p.goto('http://127.0.0.1:8971/'+(mode==='control'?'':'trial.html'+(/pixels/i.test(mode)?'?pixels':'')),{waitUntil:'domcontentloaded'});
 await p.mouse.click(100,100);
 await p.waitForFunction(()=>window.measures,null,{timeout:90000});
 if(mode==='capture')await p.mouse.click(100,100);
 await p.waitForTimeout(9550);
 results[mode]=await p.evaluate(()=>({...window.measures,blend:window.blendFrames,events:window.openingEvents,budget:window.renderBudget,paths:window.paths,draws:window.drawSamples,renderer:(gl=>gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL))(canvas.getContext('webgl2')),size:[canvas.width,canvas.height]}));
 if(mode==='diagnose'||mode==='control'){
   const before=await p.evaluate(()=>window.before);
   if(before)fs.writeFileSync('review/'+mode+'-before.png',Buffer.from(before.split(',')[1],'base64'));
   const after=await p.evaluate(()=>window.after);
   if(after)fs.writeFileSync('review/'+mode+'-handoff.png',Buffer.from(after.split(',')[1],'base64'));
   const landed=await p.evaluate(()=>window.landed);
   if(landed)fs.writeFileSync('review/'+mode+'-landed.png',Buffer.from(landed.split(',')[1],'base64'));
   const ref=await p.evaluate(()=>window.reference);
   if(ref)fs.writeFileSync('review/'+mode+'-initial.png',Buffer.from(ref.split(',')[1],'base64'));
 }
 results[mode].errors=errors.slice(0,12);
 console.log(mode,results[mode].events.length,results[mode].pack,results[mode].raf.length,results[mode].gl.length,errors.slice(0,3));
 fs.writeFileSync(cpu?'review/cpu.json':mesa?'review/mesa.json':'review/timing.json',JSON.stringify(results));
 await p.screenshot({path:'review/'+mode+'.png'});
 if(mode==='capture'){
  await c.send('Page.stopScreencast');
  const origin=results[mode].epoch/1000;
  const clip=frames.filter(f=>f.t>=origin-.4&&f.t<origin+9.2);
  const recording=await p.evaluate(()=>window.audioEpoch?window.finishRecording():null);
  if(recording){
    fs.writeFileSync('take.webm',Buffer.from(recording[1],'base64'));
    fs.writeFileSync('offset.txt',String(recording[0]-clip[0].t));
  }
  fs.writeFileSync('review/video-times.json',JSON.stringify(clip.map(f=>f.t-origin)));
  console.log('frames',frames.length,clip.length);
  fs.writeFileSync('frames.txt',clip.map((f,i)=>'file '+f.path+'\noption framerate 1000\nduration '+Math.max(.001,(clip[i+1]?.t||f.t+.12)-f.t)).join('\n'));
 }
 await p.close();
 }
 await browser.close();
})().catch(e=>{console.error(e);process.exit(1)});
