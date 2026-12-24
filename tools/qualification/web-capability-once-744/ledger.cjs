'use strict';
// Private loopback response ledger; no standalone network execution.
// Only the server response callback can issue a nonce. Context-side code never
// sees a mutable ledger; it receives a deep value snapshot after final closure.
const {token,HEADER}=require('./receipt.cjs');
const ROUTES=['normal','threaded','fallback','reject','fault'];
const AUDIO=/^\/(?:threaded-)?index\.audio(?:\.position)?\.worklet\.js$/;
const names=route=>ROUTES.slice(0,3).includes(route)?['.audio.worklet.js','.audio.position.worklet.js'].map(n=>(route==='threaded'?'/threaded-index':'/index')+n):[];
function createLedger(){
 let epoch=null,index=0,closed=false,invalid=false,events=[],rows=[],outstanding=new Set();
 const bad=()=>{invalid=true;};
 function begin(route){
  if(closed||epoch!==null||outstanding.size||ROUTES[index]!==route){bad();return false;}
  epoch={route,ordinal:index++};return true;
 }
 function end(route,{contextClosed,drained}={}){
  if(closed||epoch?.route!==route||!contextClosed||!drained||outstanding.size){bad();return false;}
  if(names(route).some(n=>rows.filter(r=>r.route===route&&r.resource===n&&r.finished).length!==1)){bad();return false;}
  epoch=null;return true;
 }
 function issue(resource,method,status,bytes){
  if(!AUDIO.test(resource))return null;
  if(closed||epoch===null||!names(epoch.route).includes(resource)||method!=='GET'||status!==200||
      bytes!==(resource.includes('position')?2973:7298)||rows.some(r=>r.route===epoch.route&&r.resource===resource)||rows.length>=6){
   bad();return null;
  }
  const row={route:epoch.route,resource,receipt:token(),method,status,bytes,finished:false};
  if(rows.some(r=>r.receipt===row.receipt)){bad();return null;}
  rows.push(row);outstanding.add(row.receipt);
  let terminal=false;
  return Object.freeze({header:HEADER,value:row.receipt,
    finish(){
     if(terminal||closed||epoch?.route!==row.route||!outstanding.delete(row.receipt)){bad();return false;}
     terminal=true;row.finished=true;return true;
    },
    abort(){if(!terminal){terminal=true;outstanding.delete(row.receipt);bad();}}
  });
 }
 function record(e){
  if(closed||epoch===null||!e||typeof e.resource!=='string'||events.length>=200){bad();return false;}
  events.push({route:epoch.route,resource:e.resource,method:e.method,status:e.status});return true;
 }
 function close(){
  if(epoch!==null||outstanding.size||index!==ROUTES.length)bad();
  closed=true;
  return snapshot();
 }
 function snapshot(){return {ok:closed&&!invalid&&index===ROUTES.length&&rows.length===6,invalid,closed,
  attempted:ROUTES.slice(0,index),rows:rows.map(x=>({...x})),events:events.map(x=>({...x}))};}
 return Object.freeze({begin,end,issue,record,close,snapshot});
}
module.exports={createLedger,names,ROUTES,AUDIO};
