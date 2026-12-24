'use strict';const A=require('node:assert/strict'),http=require('node:http'),S=require('./server.cjs'),R=require('./receipt.cjs');
let checks=0;const eq=(a,b)=>{A.deepEqual(a,b);checks++;};
function get(url,method='GET'){return new Promise((resolve,reject)=>{const r=http.request(url,{method},res=>{let b=[];res.on('data',x=>b.push(x));res.on('end',()=>resolve({status:res.statusCode,headers:res.headers,body:Buffer.concat(b)}));});r.on('error',reject);r.end();});}
(async()=>{
 for(const bad of [null,'/foreign','/launch-canary?query','method','duplicate']){
  const s=S.create();const origin=await s.start();
  try{
   if(bad&&bad!=='duplicate'){const x=await get(origin+(bad==='method'?R.ROUTE:bad),bad==='method'?'HEAD':'GET');eq(x.status,404);}
   const good=await get(origin+R.ROUTE);eq(good.status,200);eq(good.body,R.BODY);for(const [k,v] of Object.entries(R.REQUIRED))eq(good.headers[k],v);
   if(bad==='duplicate')eq((await get(origin+R.ROUTE)).status,404);
   await s.close();const obs=s.observations();eq(obs.closed,true);eq(obs.rejected,bad?1:0);eq(obs.rows.length,1);eq(obs.rows[0].finished,true);eq(obs.rows[0].nonce,good.headers[R.HEADER]);
  }catch(e){await s.close().catch(()=>{});throw e;}
 }
 console.log(JSON.stringify({checks,scope:'actual local HTTP response, no browser'}));
})().catch(e=>{console.error(e);process.exitCode=1;});
