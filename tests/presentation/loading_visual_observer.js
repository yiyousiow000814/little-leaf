'use strict';
// Diagnostic only. No game hooks, storage reads, network interception, inputs, waits in the gameplay flow, or assumed phase durations.
const fs=require('node:fs'), path=require('node:path'), crypto=require('node:crypto');
const stages=['opening','files','transfer','artwork','scene','welcome','fade','flight'];
// Evaluated only in the real localhost document. Return public Loading text and coarse visual state; never arbitrary issuer text, DOM, URLs, or save data.
function observe() {
  if (window!==top || location.hostname!=='127.0.0.1' || location.pathname!=='/index.html' || location.search || location.hash) return null;
  const status=document.getElementById('status'), label=document.getElementById('status-label');
  if (status && status.dataset.mode!=='notice' && label) {
    const titles={'Opening Little Leaf…':'opening','Opening your café…':'opening','Loading game files…':'files','Preparing café artwork…':'artwork','Opening the café scene…':'scene'};
    const title=label.textContent, stage=titles[title]; if (!stage) return null;
    const p=document.getElementById('status-progress'), info=document.getElementById('status-detail'); if (!p || !info || p.hidden) return null;
    const detail=info.textContent;
    const amt='[0-9]{1,12}(?:\\.[0-9])? (?:B|KiB|MiB)';
    const allowed=['','Next: game files and artwork.','Next: prepare artwork.','Next: open the café scene.','Waiting for the first scene to draw.','Fallback artwork in use · Waiting for the first scene to draw.','Waiting for game files · Next: prepare artwork.','Game file bytes received · Starting the game engine.'];
    if (!allowed.includes(detail) && !new RegExp('^'+amt+'(?: received| of '+amt+') · Next: prepare artwork\\.$').test(detail)
         && !/^(?:Rechecking artwork: )?\d{1,4} of \d{1,4} groups ready · (?:Fallback artwork in use\.|Next: open the café scene\.)$/.test(detail)) return null;
    const determinate=p.hasAttribute('value');
    const measured=stage==='files' && /(?: B| KiB| MiB)(?: received| of )/.test(detail);
    return {stage:measured?'transfer':stage,title,detail,progress:determinate?[p.value,p.max]:null};
  }
  if (status) return null;
  const leaf=document.querySelector('body > div[aria-hidden="true"] > canvas[width="116"][height="116"]'), root=leaf?.parentElement;
  if (!root || root.style.visibility!=='visible' || leaf.style.display==='none' || !leaf.style.transform) return null;
  const track=root.querySelector('.leaf-loading-fade-track'), welcome=[...root.children].find(e=>e.tagName==='DIV' && e.childElementCount===0 && e.textContent==='Welcome to');
  if (!welcome) return null;
  if (track && track.getAttribute('aria-hidden')==='true' && !track.childElementCount && !track.textContent) {
    const a=Number(track.style.opacity); if (a>.14 && a<.86) return {stage:'fade'};
    if (a>=.86 && welcome.style.display!=='none') return {stage:'welcome'};
  }
  if (welcome.style.display==='none' && Number(leaf.style.opacity)>.15) return {stage:'flight'};
  return null;
}
function match(before,after) {
  return !!before && !!after && stages.includes(before.stage) && (JSON.stringify(before)===JSON.stringify(after) || (before.stage==='transfer' && after.stage==='transfer' && before.title===after.title));
}
function validFrame(b) {
  return Buffer.isBuffer(b) && b.length>=45 && b.length<=8*1024*1024 && b.subarray(0,8).equals(Buffer.from('89504e470d0a1a0a','hex')) &&
    b.subarray(-12).equals(Buffer.from('0000000049454e44ae426082','hex')) && b.toString('ascii',12,16)==='IHDR' && b.readUInt32BE(16)===1360 && b.readUInt32BE(20)===880;
}
// All callbacks are best-effort: existing UI and save acknowledgements always have priority.
// One in-flight observation, at most one screenshot attempt per allowed phase and 8 per navigation.
function watch({page,origin,output,route,now=Date.now}) {
  if (!['fresh','restored-save'].includes(route)) throw Error('Unknown capture route');
  const allowed=route==='fresh'?stages:stages.slice(0,5);
  const report={route,seen:[],frames:{},not_captured:[...allowed],diagnostic_only:true}, tried=new Set();
  let began=false,ended=false,cdp=null,timer=null,deadlineTimer=null,t0=0;
  const finish=()=>{
    if (ended) return;ended=true; clearTimeout(timer);clearTimeout(deadlineTimer);
    page.off('framenavigated',onNav);page.off('close',finish);
    if (cdp) cdp.detach().catch(()=>{});report.not_captured=allowed.filter(k=>!report.frames[k]); 
  };
  const read=()=>page.evaluate(observe);
  const step=async()=>{
    if (ended || now()-t0>=70000 || page.isClosed()) {finish();return;}
    try {
      const a=await read(); if (ended) return;
      if (a && allowed.includes(a.stage) && !tried.has(a.stage)) {
        tried.add(a.stage);report.seen.push(a.stage);
        const {data}=await cdp.send('Page.captureScreenshot',{format:'png',fromSurface:true,captureBeyondViewport:false});
        if (ended) return;
        if (typeof data !== 'string' || data.length > Math.ceil(8*1024*1024/3)*4) {finish();return;}
        const b=Buffer.from(data,'base64'), after=await read(); if (ended) return;
        if (match(a,after) && validFrame(b)) {
          const name='loading-'+route+'-'+a.stage+'.png', sha=crypto.createHash('sha256').update(b).digest('hex');
          fs.writeFileSync(path.join(output,name),b,{flag:'wx'});
          if (!ended) {report.frames[a.stage]={file:name,sha256:sha,wall_ms:now()-t0,before:a,after};report.not_captured=allowed.filter(k=>!report.frames[k]);}
        }
      }
    } catch (_) {if (!ended) report.unavailable=true;finish();return;}
    if (!ended && tried.size===allowed.length) {finish();return;}
    if (!ended) {timer=setTimeout(step,350);timer.unref?.();}
  };
  async function onNav(frame) {
    if (frame!==page.mainFrame()) return;
    if (began) {finish();return;}
    if (frame.url()!==origin+'/index.html') return;
    began=true;t0=now(); deadlineTimer=setTimeout(finish,70000);deadlineTimer.unref?.();
    try {const own=await page.context().newCDPSession(page);if (ended){await own.detach();return;}cdp=own;await step();}
    catch (_) {if (!ended) report.unavailable=true;finish();}
  }
  page.on('framenavigated',onNav);page.once('close',finish);return {report,finish};
}
module.exports={watch,observe,match,validFrame};
