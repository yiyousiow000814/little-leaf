'use strict';
const fs=require('node:fs'),{spawn}=require('node:child_process');
const BIN='/opt/google/chrome/chrome', VER='Chrome/154.0.8037.97';
const flags=['--remote-debugging-pipe','--enable-automation','--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-component-update','--disable-sync','--user-data-dir=/tmp/profile','about:blank'];
const need=x=>{if(!x)throw Error('not qualified')};
// Two distinct witnesses. Chrome 154 appends exactly the empty chrome://flags sentinels
// immediately before the positional URL in its in-memory CommandLine; never pass them at exec.
const execArgs=Object.freeze([BIN,...flags]);
const effectiveArgs=Object.freeze([...execArgs.slice(0,-1),'--flag-switches-begin','--flag-switches-end','about:blank']);
const rawBytes=Buffer.from([...execArgs,''].join('\0'));
function execOK(bytes){return Buffer.isBuffer(bytes)&&bytes.equals(rawBytes);}
function effectiveOK(v){return Array.isArray(v)&&v.length===effectiveArgs.length&&effectiveArgs.every((x,i)=>v[i]===x);}
function confinement(pid){
 const s=fs.readFileSync('/proc/'+pid+'/status','utf8'),f=k=>s.match(new RegExp('^'+k+':\\s*(.*)$','m'))?.[1]?.trim();
 return /^0+$/.test(f('CapEff'))&&f('NoNewPrivs')==='1'&&f('Seccomp')==='2'&&f('Uid').split(/\s+/).slice(0,2).every(q=>Number(q)>0);
}
function glOK(g){return g&&g.active&&g.v.startsWith('WebGL 2.0')&&typeof g.r==='string'&&g.r.length<=256&&/^[\x20-\x7e]+$/.test(g.r)&&/swiftshader|llvmpipe|softpipe|software rasterizer/i.test(g.r)&&g.err===0&&JSON.stringify(g.p)==='[255,0,255,255]';}
async function one(){
 need(confinement('self')&&process.getuid()>0&&fs.readdirSync('/sys/class/net').join()==='lo'&&!fs.existsSync('/tmp/profile'));
 const envkeys=Object.keys(process.env); need(envkeys.every(k=>['HOME','PATH','DISPLAY','XAUTHORITY','LANG','TMPDIR'].includes(k))&&process.env.DISPLAY===':98');
 const c=spawn(BIN,flags,{env:process.env,stdio:['ignore','ignore','ignore','pipe','pipe']});let id=0,buf=Buffer.alloc(0);const queue=new Map();
 const fail=()=>{for(const e of queue.values())e.no(Error('CDP closed'));queue.clear()};
 c.on('error',fail);c.on('exit',fail);
 c.stdio[4].on('data',s=>{buf=Buffer.concat([buf,s]);if(buf.length>1024*1024){c.kill('SIGKILL');fail();return}let i;while((i=buf.indexOf(0))>=0){const m=JSON.parse(buf.subarray(0,i));buf=buf.subarray(i+1);const q=queue.get(m.id);if(q){queue.delete(m.id);m.error?q.no(Error('CDP refused')):q.ok(m.result)}}});
 const call=(method,params={},sessionId)=>new Promise((ok,no)=>{const n=++id;queue.set(n,{ok,no});c.stdio[3].write(JSON.stringify({id:n,method,params,sessionId})+'\0')});
 try{
   await require('node:events').once(c,'spawn');
   need(Number.isSafeInteger(c.pid)&&c.pid>0&&fs.readlinkSync('/proc/'+c.pid+'/exe')===BIN&&execOK(fs.readFileSync('/proc/'+c.pid+'/cmdline')));
   need((await call('Browser.getVersion')).product===VER);need(effectiveOK((await call('Browser.getBrowserCommandLine')).arguments));
   const t=await call('Target.createTarget',{url:'about:blank'}),s=(await call('Target.attachToTarget',{targetId:t.targetId,flatten:true})).sessionId;
   need((await call('SystemInfo.getInfo')).gpu?.auxAttributes?.sandboxed===true);
   const {result,exceptionDetails}=await call('Runtime.evaluate',{returnByValue:true,expression:"(()=>{if(location.href!=='about:blank')return null;const c=document.createElement('canvas');c.width=c.height=1;const g=c.getContext('webgl2');if(!g)return null;const x=g.getExtension('WEBGL_debug_renderer_info');g.clearColor(1,0,1,1);g.clear(g.COLOR_BUFFER_BIT);const b=new Uint8Array(4);g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,b);return {v:g.getParameter(g.VERSION),r:x&&g.getParameter(x.UNMASKED_RENDERER_WEBGL),p:[...b],active:!g.isContextLost(),err:g.getError()}})()"},s);
   need(!exceptionDetails&&glOK(result.value));const procs=(await call('SystemInfo.getProcessInfo')).processInfo;
   for(const role of ['renderer','gpu']){const rows=procs.filter(x=>x.type.toLowerCase()===role);need(rows.length&&rows.every(x=>Number.isSafeInteger(x.id)&&x.id>0&&confinement(x.id)))}
   need((await call('SystemInfo.getInfo')).gpu?.auxAttributes?.sandboxed===true);
   return {canary:'one_blank_pixel',browser:VER,software:result.value.r,pixel:[255,0,255,255],game:false,fps:null};
 }finally{c.kill('SIGKILL')}
}
module.exports={flags,execOK,effectiveOK,glOK};
if(require.main===module)one().then(x=>process.stdout.write(JSON.stringify(x))).catch(()=>{console.error('Chrome sandbox, exact version/argv, or safe WebGL2 unavailable');process.exit(2)});
