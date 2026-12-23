const {chromium}=require(process.env.RUNNER_TEMP+'/browser/node_modules/playwright');
const fs=require('node:fs');
async function serveOpening(page,control=false){
 const url='http://127.0.0.1:8971/';
 const args=['--','--fresh-review','--skip-tutorial'];
 if(control)args.push('--live-ground-review');
 await page.route(url,async route=>{
   const response=await route.fetch(),original=await response.text();
   const body=original.replace('engine.startGame({','engine.startGame({args:'+JSON.stringify(args)+',');
   if(body===original)throw Error('missing startup arguments');
   await route.fulfill({response,body});
 });
 await page.goto(url,{waitUntil:'domcontentloaded'});
}
(async()=>{
 const mesa=!!process.env.MESA_TEST;
 const cpu=process.env.MESA_TEST==='cpu';
 const browser=await chromium.launch({channel:'chrome',headless:!mesa,args:mesa?[...(cpu?['--disable-gpu-compositing']:[]),'--use-gl=angle','--use-angle=gl','--window-position=0,0','--window-size=1378,1030','--ignore-gpu-blocklist','--enable-webgl']: ['--enable-unsafe-swiftshader','--use-angle=swiftshader']});
 const results={chrome:browser.version()};
 for(const mode of (mesa?(cpu?['cpu','cpuRepeat']:['mesa','steady','capture']):['normal','repeat','diagnose','control'])){
 const p=await browser.newPage({viewport:{width:1360,height:880}});
 const errors=[];
 p.on('pageerror',e=>{console.error(mode,e.message);errors.push(e.message)});
 p.on('console',e=>{if(e.type()==='error'||/SCRIPT ERROR|ERROR:/.test(e.text()))errors.push(e.text().slice(0,200))});
 await p.addInitScript(()=>{
   let raf=[],gl=[],start;
   const events=window.openingEvents=[], frames=window.renderBudget=[];
   let gpu=0,elements=0,canvas=0;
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
   let sky;
   const frame=t=>{
     sky??=document.getElementById('status')?.openingSky?.sky;

     if(!start && !document.getElementById('status') && document.querySelector('#canvas[aria-busy=false]')){
       gpu=elements=canvas=0;start=now();window.measures={sameSky:!!sky&&sky.isConnected,overlay:!!window.LittleLeafMotion,raf,gl,epoch:performance.timeOrigin+start}
     }
     if(start){
       frames.push([now()-start,gpu,elements,canvas]);gpu=elements=canvas=0;
       raf.push(now()-start);
       if(window.LittleLeafMotion){
         const t=window.LittleLeafMotion.time();
         events.push([Math.round(t*60),t,now()-start]);
       }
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
   let groups=[];
   window.callGroups=[];
   let calls=0,vertices=0,cpu=0;
   for(const k of ['drawArrays','drawElements','drawArraysInstanced','drawElementsInstanced']){
     const fn=proto[k];
     proto[k]=function(...args){
       const begin=performance.now();
       const output=fn.apply(this,args);
       cpu+=performance.now()-begin;
       groups.push([k,args[k.includes('Arrays')?2:1],k.includes('Instanced')?args.at(-1):1]);
       calls++;vertices+=args[k.includes('Arrays')?2:1]*(k.includes('Instanced')?args.at(-1):1);
       return output;
     }
   }
   const blit=proto.blitFramebuffer;
   proto.blitFramebuffer=function(...args){
     if(window.measures)samples.push([performance.timeOrigin+performance.now()-measures.epoch,calls,vertices,cpu]);
     if(window.measures && !window.LittleLeafMotion && window.callGroups.length<6)window.callGroups.push(groups);
     groups=[];
     calls=vertices=cpu=0;
     const out=blit.apply(this,args);
     if(!window.reference && this.canvas===document.getElementById('canvas') &&
        document.querySelector('[aria-hidden=true][style*="visibility: visible"]') && window.LittleLeafMotion){
       window.reference=this.canvas.toDataURL();
     }
     // Read back only in the two diagnostic runs. The uninstrumented
     // benchmark and capture never copy the game framebuffer here.
     if(!window.before && window.paths?.at(-1)?.[0]>=8.22 && window.LittleLeafMotion &&
        this.canvas===document.getElementById('canvas'))window.before=this.canvas.toDataURL();
     if(!window.after && window.openingEvents?.length && !window.LittleLeafMotion){
       window.after=this.canvas.toDataURL();
     }
     if(!window.landed && window.paths?.at(-1)?.[0]>=5.85 && this.canvas===document.getElementById('canvas')){
       window.landed=this.canvas.toDataURL();
     }
     return out;
   };
 });
 const stopCapture=mode==='capture'?await require('./desktop_capture.cjs').start(p):null;
 await serveOpening(p,mode==='control');
 await p.mouse.click(100,100);
 await p.waitForFunction(()=>window.measures,null,{timeout:90000});
 if(mode==='capture')await p.mouse.click(100,100);
 await p.waitForTimeout(mode==="steady"?19000:9550);
 results[mode]=await p.evaluate(()=>({...window.measures,callGroups:window.callGroups,events:window.openingEvents,budget:window.renderBudget,paths:window.paths,draws:window.drawSamples,renderer:(gl=>gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL))(canvas.getContext('webgl2')),size:[canvas.width,canvas.height]}));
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
 console.log(mode,results[mode].events.length,results[mode].raf.length,results[mode].gl.length,errors.slice(0,3));
 fs.writeFileSync(cpu?'review/cpu.json':mesa?'review/mesa.json':'review/timing.json',JSON.stringify(results));
 await p.screenshot({path:'review/'+mode+'.png'});
 if(mode==='capture'){
  const audio=await p.evaluate(()=>window.audioEpoch?window.finishRecording():null);
  await stopCapture(results[mode].epoch,audio);
 }
 await p.close();
 }
 // Separate fixed-clock visual reference. No timing samples from this pass.
 if(cpu){
   const p=await browser.newPage({viewport:{width:1360,height:880}});
   await p.addInitScript(()=>{
     const schedule=requestAnimationFrame.bind(window);
     let origin,step=0,render;
     window.requestAnimationFrame=function(fn){
       if(fn.name==='tick' && window.LittleLeafMotion){
         render=fn;
         if(origin===undefined)schedule(function arm(t){
           if(document.getElementById('status'))return schedule(arm);
           origin=t;
           render(origin);
           window.canStep=true;
         });
         return 0;
       }
       return schedule(fn);
     };
     window.advanceOpening=i=>{
       step=i;
       render(origin+1000*i/60);
     };
     let motion;
     Object.defineProperty(window,'LittleLeafMotion',{configurable:true,get:()=>motion,set(value){
       motion=value;
       value.time=()=>step/60;
     }});
   });
   await serveOpening(p);
   await p.waitForFunction(()=>window.canStep,null,{timeout:90000});
   const {spawn}=require('node:child_process');
   const encoder=spawn('ffmpeg',['-v','error','-f','image2pipe','-framerate','60','-i','-','-pix_fmt','yuv420p','-c:v','libx264','-preset','veryfast','-crf','14','-movflags','+faststart','review/Opening-FixedClock.mp4'],{stdio:['pipe','ignore','inherit']});
   const done=new Promise(resolve=>encoder.on('exit',resolve));
   for(let i=0;i<=501;i++){
     await p.evaluate(i=>advanceOpening(i),i);
     const png=await p.screenshot({type:'png',timeout:10000});
     if(!encoder.stdin.write(png))await new Promise(resolve=>encoder.stdin.once('drain',resolve));
   }
   encoder.stdin.end();
   if(await done)throw Error('reference encode failed');
   await p.close();
 }
 await browser.close();
})().catch(e=>{console.error(e);process.exit(1)});
