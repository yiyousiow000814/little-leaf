const {chromium}=require(process.env.RUNNER_TEMP+'/browser/node_modules/playwright');
const fs=require('node:fs');
(async()=>{
 const b=await chromium.launch({channel:'chrome',headless:false,args:['--use-gl=angle','--use-angle=gl','--ignore-gpu-blocklist','--enable-webgl']});
 for(const [name,extra] of Object.entries({base:['--live-plants'],strips:['--live-plants','--strip-ellipses'],plants:[],both:['--strip-ellipses'],repeat:['--live-plants']})){
  const p=await b.newPage({viewport:{width:1360,height:880}});
  const errors=[];
  p.on('pageerror',e=>{errors.push(e.message);console.log(e.message)});
  p.on('console',m=>{if(m.type()==='error'||m.text().includes('SCRIPT ERROR')){console.log(m.text().slice(0,180));errors.push(m.text().slice(0,180))}});
  await p.addInitScript(()=>{
    let frame=0,draws=0,elements=0,groups=[],start=0;
    window.bakeClock={step(i){frame=i}};
    window.result={frames:[],shots:{},groups:{}};
    const proto=WebGL2RenderingContext.prototype;
    for(const k of ['drawArrays','drawElements','drawArraysInstanced','drawElementsInstanced']){
      const f=proto[k];proto[k]=function(...a){
        const n=a[k.includes('Arrays')?2:1]*(k.includes('Instanced')?a.at(-1):1);
        draws++;elements+=n;
        if(frame===420||frame===502)groups.push([a[0],n]);
        return f.apply(this,a);
      };
    }
    const blit=proto.blitFramebuffer;
    proto.blitFramebuffer=function(...a){
      const out=blit.apply(this,a);
      if(this.canvas.id!=='canvas')return out;
      if([230,320,390,420,480,502].includes(frame)&&!result.shots[frame]){
        result.shots[frame]=this.canvas.toDataURL();
        result.groups[frame]=groups;
      }
      if(frame>=503){
        const t=performance.now();start||=t;
        result.frames.push([t-start,draws,elements]);
      }
      draws=elements=0;groups=[];return out;
    };
  });
  await p.route('http://127.0.0.1:8971/',async route=>{
    const response=await route.fetch();
    const args=['--','--fresh-review','--skip-tutorial','--bake-opening',...extra];
    await route.fulfill({response,body:(await response.text()).replace('engine.startGame({','engine.startGame({args:'+JSON.stringify(args)+',')});
  });
  await p.goto('http://127.0.0.1:8971/');
  await p.waitForFunction(()=>window.result.frames.at(-1)?.[0]>=12000,null,{timeout:90000});
  const data=await p.evaluate(()=>window.result);
  for(const [i,png] of Object.entries(data.shots))fs.writeFileSync('review/'+name+i+'.png',Buffer.from(png.split(',')[1],'base64'));
  delete data.shots;
  fs.writeFileSync('review/'+name+'.json',JSON.stringify({...data,errors}));
  console.log(name,data.frames.length,data.frames.slice(0,2),errors.length);
  await p.close();
 }
 await b.close();
})().catch(e=>{console.error(e);process.exit(1)});
