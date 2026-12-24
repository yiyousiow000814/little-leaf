'use strict';
const http=require('node:http'),crypto=require('node:crypto'),R=require('./receipt.cjs');
function create(){
 let origin=null,rows=[],rejected=0,closed=false;
 const server=http.createServer((req,res)=>{
  if(!origin||req.headers.host!==new URL(origin).host||req.method!=='GET'||req.url!==R.ROUTE||rows.length!==0){
   rejected++;res.writeHead(404,{'cache-control':'no-store','connection':'close'});res.end();return;
  }
  const row={route:R.ROUTE,method:'GET',status:200,finished:false,bytes:R.BODY.length,nonce:crypto.randomBytes(16).toString('hex')};rows.push(row);
  res.once('finish',()=>{row.finished=true;});
  res.writeHead(200,{...R.REQUIRED,[R.HEADER]:row.nonce,'connection':'close'});res.end(R.BODY);
 });
 server.requestTimeout=2000;server.headersTimeout=2000;server.keepAliveTimeout=1;
 const clients=new Set();server.on('connection',s=>{clients.add(s);s.once('close',()=>clients.delete(s));});
 return {
  start(){return new Promise((resolve,reject)=>{server.once('error',reject);server.listen(0,'127.0.0.1',()=>{origin='http://127.0.0.1:'+server.address().port;resolve(origin);});});},
  async close(){await new Promise((resolve,reject)=>{server.close(error=>error?reject(error):resolve());for(const s of clients)s.destroy();});closed=true;},
  observations(){return {rows:rows.map(r=>({...r})),rejected,closed};}
 };
}
module.exports={create};
