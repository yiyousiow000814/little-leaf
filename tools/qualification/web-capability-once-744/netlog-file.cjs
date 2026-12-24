'use strict';
// Private, bounded post-browser-close reader. Raw file never returned or uploaded.
const fs=require('node:fs'),path=require('node:path');
const MAX=16*1024*1024;
function allocate(stage){
 if(!path.isAbsolute(stage)||fs.realpathSync(stage)!==stage||!fs.lstatSync(stage).isDirectory())throw Error('invalid stage');
 const dir=fs.mkdtempSync(path.join(stage,'private-netlog-'));
 fs.chmodSync(dir,0o700);
 const file=path.join(dir,'browser.json');
 // O_EXCL: only the owned fresh path, no preexisting log.
 const fd=fs.openSync(file,'wx',0o600);fs.closeSync(fd);
 return {dir,file,args:['--log-net-log='+file,'--net-log-capture-mode=Default','--net-log-max-size-mb=16']};
}
function readAndRemove(capture,browserClosed){
 if(browserClosed!==true)return {ok:false,reason:'browser_not_closed'};
 let fd=null,log=null,reason=null;
 try{
  if(path.dirname(capture.file)!==capture.dir||fs.realpathSync(capture.dir)!==capture.dir||!fs.lstatSync(capture.dir).isDirectory())throw Error();
  fd=fs.openSync(capture.file,fs.constants.O_RDONLY|fs.constants.O_NOFOLLOW);
  const s=fs.fstatSync(fd);
  if(!s.isFile()||s.size<=0||s.size>=MAX||s.nlink!==1||(s.mode&0o077)!==0||s.uid!==process.getuid())throw Error();
  const b=fs.readFileSync(fd);
  if(b.length!==s.size||fs.fstatSync(fd).size!==s.size)throw Error();
  log=JSON.parse(b.toString('utf8'));
  if(!log||typeof log!=='object'||!Array.isArray(log.events))throw Error();
 }catch(_){reason='missing_or_invalid_bounded_netlog';}
 finally{if(fd!==null)fs.closeSync(fd);}
 // Never remove directories recursively; a Chromium fragment directory or
 // unexpected file is a qualification failure and remains in private staging.
 try{fs.unlinkSync(capture.file);fs.rmdirSync(capture.dir);}
 catch(_){reason='netlog_cleanup_not_qualified';}
 return reason?{ok:false,reason}:{ok:true,log};
}
module.exports={allocate,readAndRemove};
