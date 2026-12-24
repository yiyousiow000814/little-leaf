'use strict';
// Private offline design: the caller must already have the exact approved
// browser, local server and isolated stage. This module never launches one.
const fs=require('node:fs'),path=require('node:path');
const SOCKET_SUFFIX='.com.google.Chrome.XXXXXX/SingletonSocket';
const socketBytes=root=>Buffer.byteLength(path.join(root,SOCKET_SUFFIX),'utf8');
const ownDir=p=>{try{const s=fs.lstatSync(p);return path.isAbsolute(p)&&fs.realpathSync(p)===p&&s.isDirectory()&&s.uid===process.getuid()&&(s.mode&0o777)===0o700;}catch(_){return false;}};
function allocate(stage,capture){
 if(!ownDir(stage)||!ownDir(capture.dir)||path.dirname(capture.dir)!==stage||path.dirname(capture.file)!==capture.dir)throw Error('invalid_private_stage');
 // t- + six mkdtemp bytes keeps the exact hosted path <= 107 bytes.
 // Scratch and final output are separate siblings, both inside the outer
 // owned stage and hence never published with browser evidence.
 if(socketBytes(path.join(stage,'t-XXXXXX'))>=108)throw Error('socket_path_budget');
 const root=fs.mkdtempSync(path.join(stage,'t-'));
 fs.chmodSync(root,0o700);
 if(!ownDir(root)||socketBytes(root)>=108)throw Error('invalid_private_scratch');
 return Object.freeze({root,stage,socketBytes:socketBytes(root)});
}
function childEnv(scratch,env){
 if(!scratch||!ownDir(scratch.root)||path.dirname(scratch.root)!==scratch.stage||socketBytes(scratch.root)>=108)throw Error('invalid_private_scratch');
 return {...env,TMPDIR:scratch.root};
}
function remove(scratch,closed){
 // A rejected launch has no positively closed browser handle. It must not
 // claim cleanup or destroy possibly live files; outer process cleanup owns
 // this fresh stage. No raw data is included in the result.
 if(closed!==true||!scratch||!ownDir(scratch.root)||path.dirname(scratch.root)!==scratch.stage||!/^t-[A-Za-z0-9]{6}$/.test(path.basename(scratch.root)))return false;
 try{fs.rmdirSync(scratch.root);return true;}catch(_){return false;}
}
function diagnose(error,phase){
 // Never retain exception strings, stack traces, arguments, URLs or paths.
 // Examine only bounded internal text and emit a fixed vocabulary.
 if(phase==='browser_version')return 'browser_identity_mismatch';
 if(phase==='scratch_allocate')return error?.message==='socket_path_budget'?'socket_path_budget':'private_scratch_unavailable';
 if(phase!=='browser_launch')return 'runtime_other';
 const m=typeof error?.message==='string'?error.message.slice(-32768):'';
 if(/Socket path too long:/i.test(m))return 'socket_path_too_long';
 if(/No usable sandbox|SUID sandbox helper|sandbox\s+initialization failed/i.test(m))return 'sandbox_startup_failed';
 if(/Missing X server|Missing X11|\$DISPLAY/i.test(m))return 'display_unavailable';
 if(error?.name==='TimeoutError')return 'launch_timeout';
 if(/executable doesn't exist|Failed to launch.*ENOENT/i.test(m))return 'executable_unavailable';
 if(/Target page, context or browser has been closed|Browser closed/i.test(m))return 'browser_closed_before_ready';
 return 'launch_unclassified';
}
module.exports={allocate,childEnv,remove,diagnose,socketBytes};
