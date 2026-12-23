'use strict';
const fs=require('node:fs'),http=require('node:http'),path=require('node:path');
const ROOT='/qa/site', ORIGIN='http://127.0.0.1:9271';
const files=Object.freeze({'/game.html':'text/html','/game.js':'application/javascript','/game.wasm':'application/wasm','/game.pck':'application/octet-stream','/game.png':'image/png','/game.audio.worklet.js':'application/javascript','/game.audio.position.worklet.js':'application/javascript'});
function route(method,host,url,unlocked,headers={}){
 if(method!=='GET'||host!=='127.0.0.1:9271'||headers.range||headers.authorization||headers.cookie)return null;
 if(url==='/cap')return 'cap';
 if(url==='/favicon.ico')return 'empty'; // Chrome's default empty icon, no file read.
 return unlocked&&Object.hasOwn(files,url)?url:null;
}
function goodURL(u){return u==='about:blank'||u.startsWith('blob:'+ORIGIN+'/')||u===ORIGIN+'/cap'||u===ORIGIN+'/favicon.ico'||Object.keys(files).some(p=>u===ORIGIN+p)}
function start(){
 let unlocked=false,bad=false;const seen=new Set();
 const server=http.createServer((req,res)=>{
  const v=route(req.method,req.headers.host,req.url,unlocked,req.headers);
  res.setHeader('Cross-Origin-Opener-Policy','same-origin');res.setHeader('Cross-Origin-Embedder-Policy','require-corp');res.setHeader('Cross-Origin-Resource-Policy','same-origin');res.setHeader('Cache-Control','no-store');res.setHeader('X-Content-Type-Options','nosniff');
  res.setHeader('Content-Security-Policy',"default-src 'none'; script-src 'self' 'unsafe-inline' 'wasm-unsafe-eval' blob:; worker-src 'self' blob:; connect-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; frame-ancestors 'none'; base-uri 'none'; object-src 'none'");
  if(!v){bad=true;res.writeHead(403);res.end();return}
  seen.add(v);if(v==='cap'){res.setHeader('Content-Type','text/html');res.end('<!doctype html><title>LL715</title>');return}
  if(v==='empty'){res.writeHead(204);res.end();return}
  res.setHeader('Content-Type',files[v]);const p=path.join(ROOT,v.slice(1));if(!fs.lstatSync(p).isFile()){bad=true;res.destroy();return}
  res.setHeader('Content-Length',fs.statSync(p).size);fs.createReadStream(p).on('error',()=>{bad=true;res.destroy()}).pipe(res);
 });server.requestTimeout=6000;server.headersTimeout=5000;server.maxHeadersCount=48;
 return new Promise((ok,no)=>{server.once('error',no);server.listen(9271,'127.0.0.1',()=>ok({server,bad:()=>bad,seen,unlock:()=>{if(unlocked)throw Error('repeated');unlocked=true}}))})
}
module.exports={files,route,goodURL,start,ORIGIN};
