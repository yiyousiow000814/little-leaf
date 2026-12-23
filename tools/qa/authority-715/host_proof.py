"""Trusted, separate QA controller. Will refuse even metadata access while a workload is unsealed."""
import base64,datetime,hashlib,importlib,json,os,re,subprocess as sp,sys,tempfile,time
from pathlib import Path
from once import R,S,W,M,D,FILES,require,sha40,marker,parents,slot,check_delta,sha256
from validate import oracle,validate
from assets import Window,OUTER_LEN,ranged,transfer,expand,pinned_files
Q=Path(__file__).resolve().parent;BASE=Q.parent/'isolated-713'
# git-blob hashes of the immutable #715 source, verified before executing helper imports.
BASEFILES={'blank.cjs':'c4973e9aaef1b3e923867d5cc016fdabd3b43198','host.py':'640e22341c721bde58a8600c0edec6cb3bddabe8','stock_identity.py':'e523dd8bb973dc3b69b4a64a29cadb543cc68453','gate.py':'b3a8654e86a02d31c76f6866bf951d63a2ccc490'}
OCI_LIMIT=2147483648;DEB_LIMIT=250000000
def stock():
 for name,pin in BASEFILES.items():
  p=BASE/name;require(p.is_file() and not p.is_symlink());b=p.read_bytes()
  require(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\x00'+b).hexdigest()==pin)
 sys.path.insert(0,str(BASE));return importlib.import_module('host')
def admit(h,lock):
 env=os.environ;e=json.loads(Path(env['GITHUB_EVENT_PATH']).read_bytes());a=e['before'];b=e['after'];require(sha40(a) and sha40(b))
 require(env['GITHUB_REPOSITORY']==R and env['GITHUB_EVENT_NAME']=='push' and env['GITHUB_REF']=='refs/heads/main' and env['GITHUB_REF_PROTECTED']=='true' and env['GITHUB_SHA']==b and env['RUNNER_ENVIRONMENT']=='github-hosted' and env['RUNNER_ARCH']=='X64' and env['RUNNER_OS']=='Linux')
 require(h.cmd('git','rev-parse','HEAD').decode().strip()==a and int(env['GITHUB_RUN_ATTEMPT'])==1 and env['GITHUB_RUN_NUMBER']=='1')
 run_id=int(env['GITHUB_RUN_ID']);require(run_id>0)
 r=h.meta('actions/runs/'+str(run_id));w=h.meta('actions/workflows/'+W.split('/')[-1]);require(r['id']==run_id)
 expiry=slot(e,r,w,a,b,time.time());docs=[h.meta('git/commits/'+s) for s in (S,a,b)];require([d['sha'] for d in docs]==[S,a,b]);o,x,y=parents(*docs)
 rd=lambda k:h.meta('git/trees/'+k)
 check_delta(o,x,FILES,rd);obj=check_delta(x,y,[M],rd)[M];target=marker(a,lock['pack']['sha256']);doc=h.meta('git/blobs/'+obj)
 require(doc['encoding']=='base64' and doc['size']==len(target) and doc['sha']==obj and base64.b64decode(doc['content'])==target)
 return {'run':run_id,'a':a,'b':b,'expires':expiry,'workflow':w['id']}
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
 d=tmp/'chrome.deb';h.cmd('curl','--proto','=https','--fail','--silent','--show-error','--max-time','120','--max-filesize',str(DEB_LIMIT),'-o',str(d),h.CD,env=h.setupenv(),limit=125)
 require(0<d.stat().st_size<=DEB_LIMIT and sha256(d.read_bytes())==h.DEB);path=tmp/'deb';path.mkdir();h.cmd('dpkg-deb','-x',str(d),str(path));return (path/'opt/google/chrome').resolve(strict=True)
def run(h,tmp,grant,config,chrome,site,ref):
 uid=str(os.getuid())+':'+str(os.getgid());require(os.getuid()>0 and time.time()<grant['expires'])
 mounts={'/opt/google/chrome':chrome,'/qa/site':site,'/qa/blank.cjs':BASE/'blank.cjs','/qa/browser.cjs':Q/'browser.cjs','/qa/loopback.cjs':Q/'loopback.cjs'}
 src={k:v.resolve(strict=True) for k,v in mounts.items()};flags=[q for k,v in src.items() for q in ('--mount',f'type=bind,src={v},dst={k},readonly')]
 name='ll715-a2-'+str(grant['run']);created=False
 try:
  cid=h.docker('create','--name',name,'--platform=linux/amd64','--pull=never','--network=none','--ipc=private','--cgroupns=private','--user',uid,'--read-only','--cap-drop=ALL','--security-opt=no-new-privileges','--pids-limit=128','--memory=1g','--memory-swap=1g','--cpus=2','--shm-size=192m','--tmpfs','/tmp:rw,nosuid,nodev,noexec,size=160m,mode=1777',*flags,'--entrypoint=/bin/sleep',config,'44').decode().strip();created=True;require(re.fullmatch('[0-9a-f]{64}',cid))
  def inspect():
   v=json.loads(h.docker('inspect',cid,limit=3))[0];h.inspect_caps(v,config,src,uid);c=v['HostConfig']
   require(c['Memory']==c['MemorySwap']==1073741824 and c['NanoCpus']==2000000000 and c['ShmSize']==201326592)
   return v
  inspect();until=time.monotonic()+45;h.docker('start',cid,limit=5);v=inspect();pid=v['State']['Pid'];require(type(pid) is int and pid>1)
  for ns in ('mnt','pid','ipc','net'):require(os.readlink('/proc/self/ns/'+ns)!=os.readlink(f'/proc/{pid}/ns/{ns}'))
  status=dict(x.split(':',1) for x in Path(f'/proc/{pid}/status').read_text().splitlines() if ':' in x)
  require(int(status['CapEff'].strip(),16)==0 and status['NoNewPrivs'].strip()=='1' and status['Seccomp'].strip()=='2')
  shell='''set -eu; mkdir -m700 /tmp/home; exec xvfb-run -n 98 -s "-screen 0 320x200x24 -nolisten tcp" sh -c 'exec env -i PATH=/usr/local/bin:/usr/bin:/bin HOME=/tmp/home TMPDIR=/tmp LANG=C DISPLAY="$DISPLAY" XAUTHORITY="$XAUTHORITY" node /qa/browser.cjs' '''
  duration=min(until-time.monotonic()-1,grant['expires']-time.time());require(duration>0)
  out=h.docker('exec',cid,'/usr/bin/env','-i','PATH=/usr/local/bin:/usr/bin:/bin','HOME=/tmp','TMPDIR=/tmp','LANG=C','/bin/sh','-c',shell,limit=duration)
  require(len(out)<=10000 and time.monotonic()<until and time.time()<grant['expires'])
  j=json.loads(out);require(set(j)=={'schema','browser','software','capability','receipt','gameplayFPS'} and j['schema']=='LL715A2-container' and j['browser']=='Chrome/'+h.CHROME and j['capability'] is True and j['gameplayFPS'] is None)
  require(type(j['software']) is str and re.fullmatch('[ -~]{1,256}',j['software']) and re.search('swiftshader|llvmpipe|softpipe|software rasterizer',j['software'],re.I));validate(j['receipt'],ref);return j
 finally:
  if created:h.docker('rm','--force','--volumes',name,limit=15)
def main():
 require(os.environ.get('GITHUB_EVENT_NAME')=='push' and os.environ.get('GITHUB_REPOSITORY')==R and os.environ.get('GITHUB_REF')=='refs/heads/main' and os.environ.get('GITHUB_REF_PROTECTED')=='true' and os.environ.get('GITHUB_RUN_NUMBER')=='1' and os.environ.get('GITHUB_RUN_ATTEMPT')=='1' and os.environ.get('RUNNER_ENVIRONMENT')=='github-hosted')
 lock=json.loads((Q/'seal.json').read_text());ref=oracle(lock);h=stock()
 with tempfile.TemporaryDirectory(prefix='ll715-a2-') as name:
  root=Path(name);site=root/'site';site.mkdir();pinned_files(Q,site,lock)
  g=admit(h,lock);os.environ.pop('GH_TOKEN',None)
  f=Window(OUTER_LEN,ranged);expand(transfer(f),site);child,config,n=image(h);chrome=stage_chrome(h,root)
  j=run(h,root,g,config,chrome,site,ref)
  print(json.dumps({'grant':g,'result':j,'templateRangeBytes':f.total,'immutableOCIBytes':n,'image':child,'pck':lock['pack']['sha256'],'gameplayTested':False,'fps':None}))
if __name__=='__main__':
 try:main()
 except Exception:sys.exit('HOLD; missing sealed inputs, protected admission, or qualified isolated proof. No retry.')
