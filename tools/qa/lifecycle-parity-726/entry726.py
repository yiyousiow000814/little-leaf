"""Trusted, separate QA controller. Will refuse even metadata access while a workload is unsealed."""
import base64,datetime,hashlib,importlib,json,os,re,signal,subprocess as sp,sys,tempfile,time
from contextlib import contextmanager
from pathlib import Path
from gate726 import REPO,W,M,D,S,BIND,INERT,sha,blob,bind,gate,need as require,tree
from envelope import input_descriptor,finalize
from validate_candidate import h as sha256
from assets import Window,OUTER_LEN,ranged,transfer,expand,site_inputs
Q=Path(__file__).resolve().parent;BASE=Q.parent/'isolated-713'
# git-blob hashes of the immutable #715 source, verified before executing helper imports.
BASEFILES={'blank.cjs':'c4973e9aaef1b3e923867d5cc016fdabd3b43198','host.py':'640e22341c721bde58a8600c0edec6cb3bddabe8','stock_identity.py':'e523dd8bb973dc3b69b4a64a29cadb543cc68453','gate.py':'b3a8654e86a02d31c76f6866bf951d63a2ccc490'}
OCI_LIMIT=2147483648;DEB_LIMIT=250000000
# Fixed, non-sensitive labels only. No URLs, credentials, commands, raw exceptions or payloads.
B_STAGES=frozenset(('B_ENTRY','B_LOOP','B_SPAWN','B_ID','B_SESSION','B_CAP','B_PROCS','B_NAV','B_WAIT','B_FINAL'))
H_STAGES=frozenset(('H_ENTRY','H_SEAL','H_SOURCE','H_TEMP','H_INPUTS','H_ADMIT','H_TEMPLATE','H_IMAGE','H_CHROME','H_CREATE','H_ISOLATE','H_EXEC','H_RECEIPT','H_RESULT'))
class Diagnostic:
 def __init__(self):self.at='H_ENTRY';self.primary='NONE';self.failed=False;self.browser_cleanup=0;self.host_cleanup=0
 def capture(self,error):
  if self.failed:return
  self.failed=True;self.primary=self.at if self.at in H_STAGES else 'H_ENTRY'
  # The pinned docker helper suppresses stderr but retains stdout on CalledProcessError.
  # A browser diagnosis is NEVER a success result and does not consume the validator.
  if self.at!='H_EXEC' or not isinstance(error,sp.CalledProcessError) or error.returncode!=2:return
  b=error.stdout
  if type(b) is not bytes or len(b)>64:return
  m=re.fullmatch(rb'LLC1HOLD1:(NONE|B_[A-Z]+):([0-7])\n',b)
  if not m:return
  tag=m[1].decode('ascii');mask=int(m[2])
  if tag not in B_STAGES and not (tag=='NONE' and mask):return
  self.primary=tag;self.browser_cleanup=mask
 @contextmanager
 def owned(self,bit,release):
  try:yield
  except BaseException as primary:
   self.capture(primary)
   try:release()
   except Exception:self.host_cleanup|=bit
   raise
  else:
   try:release()
   except Exception:
    self.failed=True;self.host_cleanup|=bit
    raise
 def line(self):
  return ('HOLD primary='+self.primary+' browser_cleanup='+str(self.browser_cleanup)+
          ' host_cleanup='+str(self.host_cleanup)+'; no retry.')
def stock():
 for name,pin in BASEFILES.items():
  p=BASE/name;require(p.is_file() and not p.is_symlink());b=p.read_bytes()
  require(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\x00'+b).hexdigest()==pin)
 sys.path.insert(0,str(BASE));return importlib.import_module('host')
NAMES=('assets.py','browser.cjs','capture.cjs','entry726.py','envelope.py','fixed-inputs.json','game.html.gz','game.pck.gz','game.png.gz','gate726.py','loopback.cjs','registration.json','seal.json','validate_candidate.py','source-rebind.json')
def entry_files():
 def bounded(p):
  require(p.is_file() and not p.is_symlink() and p.stat().st_size<2097152);return p.read_bytes()
 o={D+'/'+n:blob(INERT if n=='registration.json' else bounded(Q/n)) for n in NAMES}
 o[W]=blob(bounded(Q.parents[2]/W));return o
def admit(h,reg,b):
 env=dict(os.environ);e=json.loads(Path(env['GITHUB_EVENT_PATH']).read_bytes())
 a=e['before'];c=e['after'];require(sha(a) and sha(c) and re.fullmatch(r'[1-9][0-9]{0,15}',env['GITHUB_RUN_ID']))
 env['CHECKED_OUT_SHA']=h.cmd('git','rev-parse','HEAD').decode().strip()
 require(env['CHECKED_OUT_SHA']==a and env['GITHUB_SHA']==c)
 rid=int(env['GITHUB_RUN_ID']);r=h.meta('actions/runs/'+str(rid));w=h.meta('actions/workflows/'+W.split('/')[-1]);require(r['id']==rid)
 ids={'source':S,'registration':b['registration_sha'],'binding':a,'marker':c}
 commits={k:h.meta('git/commits/'+v) for k,v in ids.items()};require(all(commits[k]['sha']==v for k,v in ids.items()))
 memo={}
 def rd(k):
  require(sha(k))
  if k not in memo:
   require(len(memo)<48);memo[k]=h.meta('git/trees/'+k)
  return memo[k]
 # Validate the real #726 source closure from immutable tree objects independently of the five-fixture pack origin.
 from gate726 import source_at
 provenance=json.loads((Q/'source-rebind.json').read_bytes());sealed=json.loads((Q/'seal.json').read_bytes())
 source_at(provenance,sealed,rd)
 k=commits['marker']['tree']['sha']
 for i,n in enumerate(M.split('/')):
  z=rd(k);require(z['truncated'] is False and z['sha']==k and len(z['tree'])<20000)
  ident,items=tree(z['tree']);require(ident==k)
  mode,typ,k=items[n];require((mode,typ)==(('100644','blob') if i==2 else ('040000','tree')))
 o=h.meta('git/blobs/'+k);require(o['sha']==k and o['encoding']=='base64' and type(o['size']) is int and 0<o['size']<=4096)
 contents=base64.b64decode(''.join(o['content'].splitlines()),validate=True);require(len(contents)==o['size'] and blob(contents)==k)
 return gate(reg=reg,now=time.time(),event=e,run=r,wf=w,env=env,commits=commits,raw_marker=contents,entry=entry_files(),tree_reader=rd)
class GrantBudget:
 # A setup grant never extends on wall-clock rollback. Linux hosted-main-thread only.
 def __init__(self,expires):
  self.expires=expires;self.end=time.monotonic()+max(0,expires-time.time());self.cap(600)
 def cap(self,normal):
  remain=min(normal,self.expires-time.time(),self.end-time.monotonic());require(remain>0);return remain
 @contextmanager
 def watchdog(self):
  # Socket timeouts alone are per blocking operation, not a bound on the whole redirect/read/expansion.
  require(signal.getitimer(signal.ITIMER_REAL)==(0.,0.))
  def expired(*_):raise TimeoutError('expired preparation grant')
  old=signal.signal(signal.SIGALRM,expired)
  try:
   signal.setitimer(signal.ITIMER_REAL,self.cap(600));yield
   self.cap(600)
  finally:
   signal.setitimer(signal.ITIMER_REAL,0);signal.signal(signal.SIGALRM,old)
class LimitedProvider:
 def __init__(self,h,budget):self.h=h;self.budget=budget
 def __getattr__(self,k):return getattr(self.h,k)
 def cmd(self,*a,limit=45,**kw):return self.h.cmd(*a,limit=self.budget.cap(limit),**kw)
 def docker(self,*a,limit=45):return self.h.docker(*a,limit=self.budget.cap(limit))
def sizes(man):
 ds=[man['config']]+man['layers'];require(1<len(ds)<=128)
 require(all(type(d.get('size')) is int and d['size']>0 and re.fullmatch(r'sha256:[0-9a-f]{64}',d['digest']) for d in ds))
 n=sum(x['size'] for x in ds);require(n<=OCI_LIMIT);return n
def image(h):
 def raw(pin):return h.desc(h.docker('buildx','imagetools','inspect','--raw',h.IMAGE+'@'+pin),pin)
 child=h.select(raw(h.INDEX));man=raw(child);n=sizes(man);config=man['config']['digest'];h.docker('pull','--platform=linux/amd64',h.IMAGE+'@'+child,limit=360)
 im=json.loads(h.docker('image','inspect',h.IMAGE+'@'+child))[0]
 require(im['Id']==config and im['Os']=='linux' and im['Architecture']=='amd64' and h.IMAGE+'@'+child in im['RepoDigests'] and not im['Config'].get('Volumes'))
 return child,config,n
def stage_chrome(h,tmp):
 d=tmp/'chrome.deb';h.cmd('curl','--proto','=https','--fail','--silent','--show-error','--max-time',str(h.budget.cap(120)),'--max-filesize',str(DEB_LIMIT),'-o',str(d),h.CD,env=h.setupenv(),limit=125)
 require(0<d.stat().st_size<=DEB_LIMIT and sha256(d.read_bytes())==h.DEB);path=tmp/'deb';path.mkdir();h.cmd('dpkg-deb','-x',str(d),str(path));return (path/'opt/google/chrome').resolve(strict=True)
def run(h,tmp,grant,config,chrome,site,budget,diag):
 diag.at='H_CREATE'
 uid=str(os.getuid())+':'+str(os.getgid());require(os.getuid()>0 and time.time()<grant['expires'])
 mounts={'/opt/google/chrome':chrome,'/qa/site':site,'/qa/blank.cjs':BASE/'blank.cjs','/qa/browser.cjs':Q/'browser.cjs','/qa/loopback.cjs':Q/'loopback.cjs'}
 src={k:v.resolve(strict=True) for k,v in mounts.items()};flags=[q for k,v in src.items() for q in ('--mount',f'type=bind,src={v},dst={k},readonly')]
 name='ll726-c1-'+str(grant['run']);created=False;limited=LimitedProvider(h,budget)
 with diag.owned(1,lambda:h.docker('rm','--force','--volumes',name,limit=15) if created else None):
  cid=limited.docker('create','--name',name,'--platform=linux/amd64','--pull=never','--network=none','--ipc=private','--cgroupns=private','--user',uid,'--read-only','--cap-drop=ALL','--security-opt=no-new-privileges','--pids-limit=128','--memory=1g','--memory-swap=1g','--cpus=2','--shm-size=192m','--tmpfs','/tmp:rw,nosuid,nodev,noexec,size=160m,mode=1777',*flags,'--entrypoint=/bin/sleep',config,'44').decode().strip();created=True;require(re.fullmatch('[0-9a-f]{64}',cid))
  diag.at='H_ISOLATE'
  def inspect():
   v=json.loads(limited.docker('inspect',cid,limit=3))[0];h.inspect_caps(v,config,src,uid);c=v['HostConfig']
   require(c['Memory']==c['MemorySwap']==1073741824 and c['NanoCpus']==2000000000 and c['ShmSize']==201326592)
   return v
  inspect();measured=time.monotonic();until=measured+45;limited.docker('start',cid,limit=5);v=inspect();pid=v['State']['Pid'];require(type(pid) is int and pid>1)
  for ns in ('mnt','pid','ipc','net'):require(os.readlink('/proc/self/ns/'+ns)!=os.readlink(f'/proc/{pid}/ns/{ns}'))
  status=dict(x.split(':',1) for x in Path(f'/proc/{pid}/status').read_text().splitlines() if ':' in x)
  require(int(status['CapEff'].strip(),16)==0 and status['NoNewPrivs'].strip()=='1' and status['Seccomp'].strip()=='2')
  shell='''set -eu; mkdir -m700 /tmp/home; exec xvfb-run -n 98 -s "-screen 0 320x200x24 -nolisten tcp" sh -c 'exec env -i PATH=/usr/local/bin:/usr/bin:/bin HOME=/tmp/home TMPDIR=/tmp LANG=C DISPLAY="$DISPLAY" XAUTHORITY="$XAUTHORITY" node /qa/browser.cjs' '''
  duration=min(until-time.monotonic()-1,grant['expires']-time.time());require(duration>0)
  diag.at='H_EXEC'
  exec_t=time.monotonic();out=limited.docker('exec',cid,'/usr/bin/env','-i','PATH=/usr/local/bin:/usr/bin:/bin','HOME=/tmp','TMPDIR=/tmp','LANG=C','/bin/sh','-c',shell,limit=duration)
  diag.at='H_RECEIPT'
  require(len(out)<=10000 and time.monotonic()<until and time.time()<grant['expires'])
  returned=time.monotonic();return (out,exec_t,returned,measured)
def main(diag):
 require(os.environ.get('GITHUB_EVENT_NAME')=='push' and os.environ.get('GITHUB_REPOSITORY')==REPO and os.environ.get('GITHUB_REF')=='refs/heads/main' and os.environ.get('GITHUB_REF_PROTECTED')=='true' and os.environ.get('GITHUB_RUN_NUMBER')=='1' and os.environ.get('GITHUB_RUN_ATTEMPT')=='1' and os.environ.get('RUNNER_ENVIRONMENT')=='github-hosted')
 diag.at='H_ADMIT';reg=(Q/'registration.json').read_bytes();b=bind(reg) # must reject before any provider or network setup
 diag.at='H_SEAL';descb=(Q/'fixed-inputs.json').read_bytes();cfg=input_descriptor(descb);seal=(Q/'seal.json').read_bytes();require(sha256(seal)==cfg['receipt']['seal_sha256'])
 diag.at='H_SOURCE';h=stock();diag.at='H_ADMIT';g=admit(h,reg,b);os.environ.pop('GH_TOKEN',None)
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
 diag.at='H_RESULT';print(json.dumps({'qualification':'selected-synthetic-lifecycle-and-ordering-correctness-only','run':g['run'],'workflow':g['workflow'],'marker':g['c'],'pck':cfg['receipt']['pck_sha256'],'checked_bytes':1744384,'observed':json.loads(out)},sort_keys=True))
if __name__=='__main__':
 diag=Diagnostic()
 try:main(diag)
 except Exception as error:
  diag.capture(error);sys.exit(diag.line())
