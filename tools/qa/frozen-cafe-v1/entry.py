"""Separate frozen-first controller. No registration / grant writer, dispatch or fallback."""
import hashlib,json,os,signal,sys,subprocess,time
from pathlib import Path
from contextlib import contextmanager
HERE=Path(__file__).resolve().parent
def insist(x):
 if not x:raise ValueError('HOLD')
def regular(p,base,size):
 p.relative_to(base);insist(p.is_file() and not p.is_symlink() and p.stat().st_size==size and 0<size<=2097152)
 d=p.parent
 while d!=base:insist(not d.is_symlink() and d.is_dir());d=d.parent
 return p.read_bytes()
INPUTS_SHA256='bad66bcfed766d10dbd42d9586466998c56fefa49c26958e54a9ca41a289e87a'
def frozen():
 root=HERE.parents[2];data=(HERE/'frozen-inputs.json').read_bytes()
 insist(hashlib.sha256(data).hexdigest()==INPUTS_SHA256)
 pins=json.loads(data);insist(len(pins)==18)
 for name,(n,digest) in pins.items():insist(hashlib.sha256(regular(HERE.parent/name,root,n)).hexdigest()==digest)
 sys.path.insert(0,str(HERE.parent/'lifecycle-parity-726'))
 import entry726 as frozen
 return frozen
@contextmanager
def admission_clock():
 insist(signal.getitimer(signal.ITIMER_REAL)==(0.,0.))
 def expired(*args):raise TimeoutError()
 old=signal.signal(signal.SIGALRM,expired)
 try:signal.setitimer(signal.ITIMER_REAL,30.);yield
 finally:signal.setitimer(signal.ITIMER_REAL,0);signal.signal(signal.SIGALRM,old)
def event_doc(env):
 from gate726 import uniq
 p=Path(env['GITHUB_EVENT_PATH']);n=p.stat().st_size;insist(p.is_file() and not p.is_symlink() and 0<n<=1048576)
 return json.loads(p.read_bytes(),object_pairs_hook=uniq)
def verify_context(env,e,k,reader,when,template,src,seal):
 from frozen_gate import observed
 return observed(reader,e,env,k,when,template,src,seal)
def sealed_phase(g,e,cfg):
 from pathlib import Path
 import tempfile
 f=e['f'];diag=e['d'];h=e['h'];require=f.require
 descb=e['descriptor'];seal=e['seal'];Q=f.Q
 GrantBudget=f.GrantBudget;LimitedProvider=f.LimitedProvider;site_inputs=f.site_inputs
 Window=f.Window;OUTER_LEN=f.OUTER_LEN;ranged=f.ranged;transfer=f.transfer;expand=f.expand;image=f.image;stage_chrome=f.stage_chrome;run=f.run
 finalize=f.finalize
 # BEGIN audited resource+receipt tail copied from the frozen controller.
 diag.at='H_TEMP';tmp=tempfile.TemporaryDirectory(prefix='ll726-c1-')
 with diag.owned(2,tmp.cleanup):
  budget=GrantBudget(g['expires']);limited=LimitedProvider(h,budget)
  with budget.watchdog():
   root=Path(tmp.name);site=root/'site';site.mkdir();diag.at='H_INPUTS';site_inputs(Q,site,cfg);pack=(site/'game.pck').read_bytes()
   diag.at='H_TEMPLATE';budget.cap(600);f=Window(OUTER_LEN,lambda a,b,n:ranged(a,b,n,budget));expand(transfer(f),site)
   diag.at='H_IMAGE';budget.cap(600);child,config,n=image(limited)
   diag.at='H_CHROME';budget.cap(600);chrome=stage_chrome(limited,root)
  out,x,y,start=run(h,root,g,config,chrome,site,budget,diag)
 diag.at='H_RECEIPT';clocks={'provider_issued':g['issued'],'provider_expires':g['expires'],'now_epoch':time.time(),'elapsed_browser_ms':(y-x)*1000,'elapsed_container_ms':(y-start)*1000,'elapsed_host_ms':(time.monotonic()-start)*1000}
 # Trusted host uses conservative subprocess wall bounds; text from the child cannot grant extra milliseconds.
 require(not diag.failed and finalize(out,pack,seal,descb,clock=clocks,child_exit=0,clean=True))
 # END audited resource+receipt tail (only the success report below is new).
 diag.at='H_RESULT';print(json.dumps({'qualification':'isolated-frozen-synthetic-correctness-only','subject':g['source'],'bootstrap':g['bootstrap'],'compared_parent':g['compared_parent'],'closure':g['claim'],'changed_anchor_paths':g['drift'],'run':g['run'],'workflow':g['workflow'],'marker':g['c'],'pck':cfg['receipt']['pck_sha256'],'checked_bytes':1744384,'observed':json.loads(out)},sort_keys=True))
def main():
 f=frozen();diag=f.Diagnostic()
 try:
  from provider import Reader,live_reader
  from frozen_gate import envcheck
  env={k:v for k,v in os.environ.items() if k.startswith(('GITHUB_','RUNNER_')) and k not in ('GITHUB_TOKEN','RUNNER_TRACKING_ID')};e=event_doc(env);diag.at='H_ADMIT'
  # rev-parse only; never check out or execute a marker/parent blob.
  k=subprocess.check_output(['git','rev-parse','--verify','HEAD'],timeout=3,env={k:v for k,v in env.items() if k in ('PATH','HOME','LANG')}).decode('ascii').strip()
  envcheck(env,e,k)
  diag.at='H_SEAL';descb=(f.Q/'fixed-inputs.json').read_bytes();cfg=f.input_descriptor(descb);seal=(f.Q/'seal.json').read_bytes();f.require(f.sha256(seal)==cfg['receipt']['seal_sha256']);src=json.loads((f.Q/'source-rebind.json').read_bytes())
  diag.at='H_ADMIT'
  try:
   with admission_clock():g=verify_context(env,e,k,Reader(live_reader(os.environ['GH_TOKEN'])),time.time,(HERE/'reviewed.workflow.template').read_bytes(),src,json.loads(seal))
  finally:os.environ.pop('GH_TOKEN',None)
  # Existing isolated runtime and diagnostic, unchanged: the only admission above is this new authenticated grant.
  h=f.stock();sealed_phase(g,{'f':f,'d':diag,'h':h,'descriptor':descb,'seal':seal},cfg)
 except Exception as error:diag.capture(error);sys.exit(diag.line())
if __name__=='__main__':
 try:main()
 except Exception:sys.exit('HOLD primary=H_ENTRY browser_cleanup=0 host_cleanup=0; no retry.')
