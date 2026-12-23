'use strict';
// Pure event-boundary adapter. No CDP client, browser control, clocks, server, I/O, grant, or success verdict.
// Only the independently trusted caller can supply the actual current session/document events.
// Fails closed on ambiguous ordering rather than reusing a previous document.
const PREFIX='LL723C1:',ORIGIN='http://127.0.0.1:9271',GAME=ORIGIN+'/game.html';
const relevant=s=>typeof s==='string'&&/^LL(?:715A2|723C1)(?:_|:)/.test(s);
class Capture{
 constructor(){this.phase='NEW';this.first=null;this.seen=0;this.line=null;this.frame=null;this.loader=null;this.context=null}
 bad(where){if(this.first===null)this.first=where;this.phase='HOLD';throw Error(this.first)}
 need(x,where){if(!x||this.phase==='HOLD')this.bad(where)}
 start(session,mainFrame,ms){
  this.need(this.phase==='NEW'&&typeof session==='string'&&session.length>0&&typeof mainFrame==='string'&&mainFrame.length>0&&Number.isFinite(ms),'B_ENTRY');
  this.session=session;this.frame=mainFrame;this.begin=ms;this.phase='CAP'
 }
 // Called only AFTER original isolated capability, pixel, process and route gates have passed.
 arm(){this.need(this.phase==='CAP','B_NAV');this.phase='NAV'}
 committed(session,frame,loader,url,isTop){
  if(session!==this.session||!isTop)return;
  this.need(this.phase==='NAV'&&frame===this.frame&&url===GAME&&typeof loader==='string'&&loader.length>0,'B_NAV');
  this.loader=loader;this.phase='DOCUMENT'
 }
 // Bind the Page.navigate result to the main-frame/loader which actually committed.
 navigateResult(session,frame,loader){this.need(session===this.session&&!this.navigation&&frame===this.frame&&typeof loader==='string'&&loader.length>0&&['NAV','DOCUMENT','CONTEXT'].includes(this.phase),'B_NAV');this.navigation=loader}
 contextCreated(session,id,unique,origin,defaultWorld,frame){
  if(session!==this.session||frame!==this.frame||!defaultWorld)return;
  // Old/capability contexts never arm this capture. Ignore pre-commit contexts, not their receipts.
  if(!['DOCUMENT','CONTEXT','SEEN'].includes(this.phase))return;
  this.need(this.phase==='DOCUMENT'&&origin===ORIGIN&&Number.isSafeInteger(id)&&id>0&&typeof unique==='string'&&unique.length>0,'B_WAIT');
  this.context=id;this.unique=unique;this.phase='CONTEXT'
 }
 contextLost(session,id){if(session===this.session&&this.context!==null&&(id===null||id===this.context))this.bad('B_WAIT')}
 event(session,id,type,args,ms){
  if(session!==this.session)return; // Existing CDP consumer only observes its own attached target.
  if(!Array.isArray(args))return;
  const hits=args.filter(a=>a&&a.type==='string'&&relevant(a.value));if(!hits.length)return;
  this.need(this.phase==='CONTEXT'&&id===this.context&&this.loader===this.navigation&&type==='log'&&args.length===1&&hits.length===1,'B_WAIT');
  const line=hits[0].value;
  this.need(line.startsWith(PREFIX)&&Buffer.byteLength(line,'utf8')<=8192&&line.length>PREFIX.length&&/^[\x20-\x7e]+$/.test(line)&&Number.isFinite(ms)&&ms>=this.begin&&ms-this.begin<36500,'B_WAIT');
  this.seen++;this.need(this.seen===1,'B_WAIT');this.line=line;this.phase='SEEN'
 }
 // Actual controller must repeat original process/asset/route/time checks BEFORE invoking.
 // Returns unparsed text, not a trusted receipt or an assertion of Web execution.
 finish(ms){this.need(this.phase==='SEEN'&&this.first===null&&this.seen===1&&this.loader===this.navigation&&Number.isFinite(ms)&&ms>=this.begin&&ms-this.begin<36500,'B_FINAL');this.phase='CLOSED';return this.line}
}
module.exports={Capture};
