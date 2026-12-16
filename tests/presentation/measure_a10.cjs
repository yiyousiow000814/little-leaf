const {chromium}=require(process.env.RUNNER_TEMP+'/browser/node_modules/playwright');
const fs=require('node:fs');
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});
 const results={chrome:browser.version()};
 for(const mode of ['normal','repeat','capture']){
 const p=await browser.newPage({viewport:{width:1360,height:880}});
 const errors=[];
 p.on('pageerror',e=>errors.push(e.message));
 p.on('console',e=>{if(e.type()==='error'||/SCRIPT ERROR|ERROR:/.test(e.text()))errors.push(e.text().slice(0,200))});
 await p.addInitScript(()=>{
   let raf=[],gl=[],start;
   const now=()=>performance.now();
   const present=WebGL2RenderingContext.prototype.blitFramebuffer;
   WebGL2RenderingContext.prototype.blitFramebuffer=function(...a){
    if(start && !this.__count){gl.push(now()-start);this.__count=true}
    return present.apply(this,a);
   };
   const frame=t=>{
     if(!start && !document.getElementById('status') && document.querySelector('#canvas[aria-busy=false]')){
       start=now();window.measures={overlay:!!window.LittleLeafMotion,raf,gl,epoch:performance.timeOrigin+start}
     }
     if(start){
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
 const frames=[];
 const c=await p.context().newCDPSession(p);
 c.on('Page.screencastFrame',f=>{
  c.send('Page.screencastFrameAck',{sessionId:f.sessionId}).catch(()=>{});
  const path=process.env.HOME+'/'+frames.length+'.jpg';
  fs.writeFileSync(path,Buffer.from(f.data,'base64'));frames.push({path,t:f.metadata.timestamp});
 });
 if(mode==='capture')await c.send('Page.startScreencast',{format:'jpeg',quality:95,maxWidth:1360,maxHeight:880});
 if(mode==="capture")await p.route("http://127.0.0.1:8971/",async route=>{const response=await route.fetch();await route.fulfill({response,body:(await response.text()).replace("engine.startGame({","engine.startGame({args:[\"--\",\"--fresh-review\",\"--skip-tutorial\"],")});});
 await p.goto('http://127.0.0.1:8971/',{waitUntil:'domcontentloaded'});
 await p.mouse.click(100,100);
 await p.waitForFunction(()=>window.measures,null,{timeout:90000});
 if(mode==='capture')await p.mouse.click(100,100);
 await p.waitForTimeout(9550);
 results[mode]=await p.evaluate(()=>({...window.measures,meta:window.LittleLeafMotion?.report?.(),size:[canvas.width,canvas.height]}));
 results[mode].errors=errors.slice(0,12);
 console.log(mode,results[mode].raf.length,results[mode].gl.length,errors.slice(0,3));
 fs.writeFileSync('review/timing.json',JSON.stringify(results));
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
  console.log('frames',frames.length,clip.length);
  fs.writeFileSync('frames.txt',clip.map((f,i)=>'file '+f.path+'\noption framerate 1000\nduration '+Math.max(.001,(clip[i+1]?.t||f.t+.12)-f.t)).join('\n'));
 }
 await p.close();
 }
 await browser.close();
})().catch(e=>{console.error(e);process.exit(1)});
