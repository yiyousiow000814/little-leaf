'use strict';
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path'),assert=require('node:assert/strict');
const lp=require('./loopback.cjs'),base=process.env.LL715_REVIEW_BASE||path.join(__dirname,'../isolated-713');
let src=fs.readFileSync(path.join(__dirname,'browser.cjs'),'utf8'),box={module:{exports:{}},require:k=>k==='./blank.cjs'?require(path.join(base,'blank.cjs')):require(k),__dirname};
vm.runInNewContext(src,box);let msg=box.module.exports.message;
const H='127.0.0.1:9271';assert.equal(lp.route('GET',H,'/cap',false),'cap');
for(const f of Object.keys(lp.files)){assert.equal(lp.route('GET',H,f,false),null);assert.equal(lp.route('GET',H,f,true),f);assert(lp.goodURL(lp.ORIGIN+f))}
for(const s of ['../foo','/game.pck?other','//google.com','/%2e%2e/a','/game.pck#x','/credentials'])assert.equal(lp.route('GET',H,s,true),null);
for(const h of [{authorization:'a'},{cookie:'a'},{range:'bytes=0-'}])assert.equal(lp.route('GET',H,'/game.pck',true,h),null);
assert.equal(lp.route('POST',H,'/cap',true),null);assert.equal(lp.route('GET','example.com','/cap',true),null);
for(const url of ['file:///tmp/a','http://localhost:9271/game.pck','https://example.net/','http://127.0.0.1:9271.evil/game.js'])assert(!lp.goodURL(url));
assert.equal(msg([{type:'string',value:'unrelated'}]),null);assert.equal(msg([{type:'string',value:'LL715A2:{"x":1}'}]).x,1);
assert.throws(()=>msg([{type:'string',value:'LL715A2:{}'},{type:'string',value:'LL715A2:{}'}]));
console.log('offline route, no-network boundaries and bounded receipt fixtures: PASS');
