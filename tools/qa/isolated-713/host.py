"""Trusted A broker. Never run on a PR, manually, on a laptop, or to start a game."""
import hashlib,json,os,re,subprocess as S,sys,tempfile,time
from pathlib import Path
from base64 import b64decode
from gate import slot,marker_delta,R,W,M,BYTES
from stock_identity import bound,digest,RUN,ART,COMMIT,SHA,BYTES as SIZE
IMAGE='mcr.microsoft.com/playwright'
INDEX='sha256:eff16c30e6f3f4af0a03fa4b706120d5e9b0891c344a27d64559aff5900a4a27'
CHROME='154.0.8037.97'
DEB='a4edbe95e9b01db6c9b97d7a1323121eda18362b5620df06abac1b59bee80053'
CD='https://dl.google.com/linux/chrome/deb/pool/main/g/google-chrome-stable/google-chrome-stable_'+CHROME+'-1_amd64.deb'
CAP='tools/qa/isolated-713'
def must(x,msg='qualification refused'):
 if not x: raise ValueError(msg)
def cmd(*a,limit=45,env=None,stdout=S.PIPE):
 v=S.run(a,stdin=S.DEVNULL,stdout=stdout,stderr=S.DEVNULL,timeout=limit,env=env,check=True);return v.stdout
def setupenv():
 return {k:os.environ[k] for k in ('HOME','PATH','LANG','TMPDIR') if k in os.environ}
def gh(endpoint,out=S.PIPE,limit=30):
 assert endpoint.startswith('repos/'+R+'/')
 return cmd('gh','api','--hostname','github.com',endpoint,env={**setupenv(),'GH_TOKEN':os.environ['GH_TOKEN']},stdout=out,limit=limit)
def meta(q):return json.loads(gh('repos/'+R+'/'+q))
def docker(*a,limit=45):
 return cmd('docker',*a,env=setupenv(),limit=limit)
def admit():
 now=int(time.time());p=json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_bytes());a=os.environ['APPROVED_A'];b=p['after']
 must(os.environ['GITHUB_REPOSITORY']==R and os.environ['RUNNER_ENVIRONMENT']=='github-hosted' and os.environ['RUNNER_OS']=='Linux' and os.environ['RUNNER_ARCH']=='X64' and os.environ['GITHUB_EVENT_NAME']=='push' and os.environ['GITHUB_REF_PROTECTED']=='true')
 must(re.fullmatch('[0-9a-f]{40}',a) and re.fullmatch('[0-9a-f]{40}',b) and os.environ['GITHUB_SHA']==b and cmd('git','rev-parse','HEAD').decode().strip()==a)
 rid=int(os.environ['GITHUB_RUN_ID']);r=meta('actions/runs/'+str(rid));commit=meta('git/commits/'+b);base=meta('git/commits/'+a)
 must(r['head_sha']==b and r['id']==rid and r['repository']['full_name']==p['repository']['full_name']==R and base['sha']==a and commit['sha']==b)
 grant={'purpose':'provider-preflight-only-713-v1','a':a,'wid':int(os.environ['APPROVED_WORKFLOW']),'issued':int(os.environ['ISSUED_EPOCH']),'expires':int(os.environ['EXPIRES_EPOCH']),'merge_parent':os.environ.get('APPROVED_MERGE_PARENT','')}
 event={**{k:p[k] for k in ('ref','before','after','forced','deleted','created')},'parents':[x['sha'] for x in commit['parents']],'ref':p['ref'],'repository':R,'run_id':rid,'attempt':int(os.environ['GITHUB_RUN_ATTEMPT']),'protected':True,'type':'push'}
 slot(grant,{**r,'repository':R},event,now)
 class Trees(dict):
  def __missing__(self,key):
   must(re.fullmatch('[0-9a-f]{40}',key));return meta('git/trees/'+key)
 class Blobs(dict):
  def __missing__(self,key):
   must(re.fullmatch('[0-9a-f]{40}',key));z=meta('git/blobs/'+key);must(z['sha']==key and z['encoding']=='base64' and z['size']==len(BYTES));return b64decode(z['content'])
 marker_delta(base['tree']['sha'],commit['tree']['sha'],Trees(),Blobs())
 return {'workflowID':r['workflow_id'],'run':rid,'attempt':1,'a':a,'b':b,'expires':grant['expires']}
def official(tmp):
 r=meta('actions/runs/'+str(RUN));a=meta('actions/artifacts/'+str(ART));c=meta('git/commits/'+COMMIT)
 must(a['size_in_bytes']==SIZE and a['digest']=='sha256:'+SHA and not a['expired'])
 z=tmp/'stock.zip'
 with z.open('xb') as out:gh('repos/'+R+'/actions/artifacts/'+str(ART)+'/zip',out,240)
 return bound(r,a,c,z.stat().st_size,digest(z))
def desc(raw,pin):
 for v in (raw,raw.removesuffix(b'\n')):
  if 'sha256:'+hashlib.sha256(v).hexdigest()==pin:return json.loads(v)
 raise ValueError('registry manifest identity')
def select(doc):
 choices=[m for m in doc['manifests'] if m.get('platform',{}).get('os')=='linux' and m['platform'].get('architecture')=='amd64' and m['platform'].get('variant','') in ('','v1')]
 must(len(choices)==1 and re.fullmatch(r'sha256:[0-9a-f]{64}',choices[0]['digest']));return choices[0]['digest']
def stage_image():
 def raw(pin):return desc(docker('buildx','imagetools','inspect','--raw',IMAGE+'@'+pin),pin)
 child=select(raw(INDEX));config=raw(child)['config']['digest'];must(re.fullmatch(r'sha256:[0-9a-f]{64}',config))
 docker('pull','--platform=linux/amd64',IMAGE+'@'+child,limit=420)
 im=json.loads(docker('image','inspect',IMAGE+'@'+child))[0]
 must(im['Id']==config and im['Os']=='linux' and im['Architecture']=='amd64' and IMAGE+'@'+child in im['RepoDigests'] and not im['Config'].get('Volumes'));return child,config
def inspect_caps(ent,config,src,uid):
 h=ent['HostConfig'];m=ent['Mounts'];must(ent['Image']==config and ent['Config']['User']==uid and h['NetworkMode']=='none' and h['IpcMode']=='private' and h.get('PidMode','')=='' and h['CgroupnsMode']=='private' and h['ReadonlyRootfs'] and not h['Privileged'])
 must(not h.get('CapAdd') and h.get('CapDrop')==['ALL'] and not any(h.get(k) for k in ['Devices','DeviceRequests','VolumesFrom','Links','GroupAdd','PortBindings','PublishAllPorts']))
 must(h['SecurityOpt'] in (['no-new-privileges=true'],['no-new-privileges:true'],['no-new-privileges']) and h['RestartPolicy']['Name']=='no' and h['PidsLimit']==128)
 binds=[x for x in m if x['Type']=='bind'];must(len(binds)==len(src) and {x['Destination'] for x in binds}==set(src) and all(not x['RW'] and x['Source']==str(src[x['Destination']]) for x in binds))
 must(all(x['Type']=='bind' or (x['Type']=='tmpfs' and x['Destination']=='/tmp') for x in m) and set(h['Tmpfs'])=={'/tmp'})
def run(tmp,grant,child,config):
 deb=tmp/'chrome.deb'
 cmd('curl','--proto','=https','--fail','--silent','--show-error','--max-time','180','-o',str(deb),CD,env=setupenv(),limit=185);must(digest(deb)==DEB)
 d=tmp/'package';d.mkdir();cmd('dpkg-deb','-x',str(deb),str(d))
 src={'/opt/google/chrome':(d/'opt/google/chrome').resolve(strict=True),'/qa/blank.cjs':(Path(__file__).parent/'blank.cjs').resolve(strict=True)};u=str(os.getuid())+':'+str(os.getgid());must(os.getuid()!=0)
 mounts=[v for dst,path in src.items() for v in ('--mount','type=bind,src='+str(path)+',dst='+dst+',readonly')]
 must(int(time.time())<grant['expires']);name='ll713-preflight-'+str(grant['run']);created=False
 try:
  cid=docker('create','--name',name,'--platform=linux/amd64','--pull=never','--network=none','--ipc=private','--cgroupns=private','--user',u,'--read-only','--cap-drop=ALL','--security-opt=no-new-privileges','--pids-limit=128','--memory=1g','--memory-swap=1g','--cpus=2','--shm-size=192m','--tmpfs','/tmp:rw,nosuid,nodev,noexec,size=160m,mode=1777',*mounts,'--entrypoint=/bin/sleep',config,'44').decode().strip();created=True;must(re.fullmatch('[a-f0-9]{64}',cid))
  def inspect():return json.loads(docker('inspect',cid,limit=3))[0]
  inspect_caps(inspect(),config,src,u)
  # Independent PID-namespace init has its own absolute lifetime even if the external broker is stopped.
  until=time.monotonic()+45;docker('start',cid,limit=5);ent=inspect();inspect_caps(ent,config,src,u);pid=ent['State']['Pid'];must(type(pid) is int and pid>1)
  for k in ('mnt','pid','ipc','net'):must(os.readlink('/proc/self/ns/'+k)!=os.readlink(f'/proc/{pid}/ns/{k}'))
  status=dict(x.split(':',1) for x in Path(f'/proc/{pid}/status').read_text().splitlines() if ':' in x)
  must(int(status['CapEff'].strip(),16)==0 and status['NoNewPrivs'].strip()=='1' and status['Seccomp'].strip()=='2')
  # Private Xvfb and Chrome share only the container's IPC, PID and network namespaces.
  shell='set -eu; mkdir -m700 /tmp/home; exec xvfb-run -n 98 -s "-screen 0 320x200x24 -nolisten tcp" sh -c \'exec env -i PATH=/usr/local/bin:/usr/bin:/bin HOME=/tmp/home TMPDIR=/tmp LANG=C DISPLAY="$DISPLAY" XAUTHORITY="$XAUTHORITY" node /qa/blank.cjs\''
  seconds=min(until-time.monotonic()-1,grant['expires']-time.time());must(seconds>0)
  out=docker('exec',cid,'/usr/bin/env','-i','PATH=/usr/local/bin:/usr/bin:/bin','HOME=/tmp','TMPDIR=/tmp','LANG=C','/bin/sh','-c',shell,limit=seconds)
  must(time.monotonic()<until and time.time()<grant['expires'] and len(out)<=1024)
  v=json.loads(out);must(set(v)=={'canary','browser','software','pixel','game','fps'} and v['canary']=='one_blank_pixel' and v['browser']=='Chrome/'+CHROME and v['pixel']==[255,0,255,255] and v['game'] is False and v['fps'] is None and isinstance(v['software'],str) and re.fullmatch('[ -~]{1,256}',v['software']) and re.search('swiftshader|llvmpipe|softpipe|software rasterizer',v['software'],re.I))
  return v
 finally:
  if created:docker('rm','--force','--volumes',name,limit=15)
if __name__=='__main__':
 stage='admission'
 try:
  with tempfile.TemporaryDirectory(prefix='ll713-canary-') as td:
   g=admit();stage='stock archive';s=official(Path(td));os.environ.pop('GH_TOKEN',None);stage='OCI identity';child,image=stage_image();stage='exact Chrome, isolation or sandboxed pixel';v=run(Path(td),g,child,image)
   print(json.dumps({'preflight':'completed','source':s,'grant':g,'index':INDEX,'amd64Manifest':child,'imageConfig':image,'observation':v,'benchmarkApproved':False},ensure_ascii=True))
 except Exception:
  sys.exit('HOLD at '+stage+'; no retry, no benchmark.')
