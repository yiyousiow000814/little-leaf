"""Strict pure gate for a NEW lifecycle proof. No I/O, network, subprocess or launcher."""
import base64,datetime,hashlib,json,math,re
REPO='yiyousiow000814/little-leaf'
S='28e2fbd55c4dc1388797289b95734ab0e8115e69'
ST='f9ce53dd1958070401d3a3ca975dd03d5de0c18a'
SP='e9dfac1c2d75ddc9480f85a5e18ced0375dbb83c'
W='.github/workflows/lifecycle-parity-726-once.yml'
D='tools/qa/lifecycle-parity-726'
M='.qualification/lifecycle-parity-726/explicit-one-time-approval'
BIND=D+'/registration.json'
PACK='2b4045e4c2425dca5c631e733055bf3c683716cdb6b81413292957810200b25c'
SEAL='7a6b8f30db1cb758979e9ff68d382d9d377b4b7f44bccb926d943290830f479e'
DESC='a9b366227c2c152bbe5a22967fa17c9482885eea41c3adc9c98b41affc9ad40d'
INERT=b'{"schema":"LL726-registration-v1","state":"UNREGISTERED"}\n'
OLD_ID=464992886
def need(x):
 if not x:raise ValueError('HOLD')
def uniq(pairs):
 d={}
 for k,v in pairs:need(k not in d);d[k]=v
 return d
def readobj(s):
 need(type(s) is bytes and len(s)<=4096)
 return json.loads(s,object_pairs_hook=uniq,parse_constant=lambda _:need(False))
def canon(z):return (json.dumps(z,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False)+'\n').encode('ascii')
def nat(i):return type(i) is int and 0<i<2**53
def sha(s):return type(s) is str and re.fullmatch('[a-f0-9]{40}',s) and s!='0'*40
def obj(t,d):return hashlib.sha1(t+b' '+str(len(d)).encode()+b'\0'+d).hexdigest()
def blob(d):return obj(b'blob',d)
def bind(data):
 j=readobj(data);need(set(j)=={'schema','state','repository_id','workflow_id','registration_sha','registration_tree','source','path'})
 need(j['schema']=='LL726-registration-v1' and j['state']=='BOUND' and j['source']==S and j['path']==W and j['workflow_id']!=OLD_ID and nat(j['workflow_id']) and nat(j['repository_id']))
 need(sha(j['registration_sha']) and sha(j['registration_tree']) and j['registration_sha']!=S and j['registration_tree']!=ST and canon(j)==data)
 return j
def tree(rows):
 # Git ordering compares directory components as though followed by '/'. Only unsorted API listing is accepted, not duplicate names/modes.
 modes={'040000':'tree','100644':'blob','100755':'blob','120000':'blob','160000':'commit'}
 d={};raw=b''
 for r in rows:
  n,mode,typ,x=(r[k] for k in ('path','mode','type','sha'))
  need(isinstance(n,str) and n not in ('','.','..') and '/' not in n and '\x00' not in n and n not in d and modes.get(mode)==typ and sha(x))
  d[n]=(mode,typ,x)
 for n,(m,t,x) in sorted(d.items(),key=lambda i:i[0].encode()+ (b'/' if i[1][1]=='tree' else b'')):
  raw+=m.lstrip('0').encode()+b' '+n.encode()+b'\0'+bytes.fromhex(x)
 return obj(b'tree',raw),d
def delta(old,new,expected,rd):
 # Walk ONLY the reviewed changed paths, hash every visited raw tree and insist on equality of every unvisited sibling.
 need(sha(old) and sha(new) and old!=new and expected and len(expected)<=48)
 todo=0
 def members(i):
  if i is None:return {}
  z=rd(i);need(z['truncated'] is False and z['sha']==i and type(z['tree']) is list and len(z['tree'])<20000)
  x,d=tree(z['tree']);need(x==i);return d
 def step(x,y,paths):
  nonlocal todo
  todo+=1;need(todo<=24)
  o,n=members(x),members(y)
  for k in sorted({i.split('/',1)[0] for i in paths}):
   a,b=o.pop(k,None),n.pop(k,None);need(b)
   if k in paths:
    prev,after=paths[k]
    need((a is None if prev is None else a==('100644','blob',prev)) and b==('100644','blob',after) and a!=b)
   else:
    need(b[:2]==('040000','tree') and (a is None or a[:2]==('040000','tree')))
    step(a[2] if a else None,b[2],{p[len(k)+1:]:v for p,v in paths.items() if p.startswith(k+'/')})
  need(o==n)
 step(old,new,expected)
def nowsec(t):return int(datetime.datetime.strptime(t,'%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=datetime.timezone.utc).timestamp())
def gate(*,reg,now,event,run,wf,env,commits,raw_marker,entry,tree_reader):
 b=bind(reg)
 need(type(now) in (int,float) and math.isfinite(now))
 need(set(commits)=={'source','registration','binding','marker'})
 s,r,h,m=(commits[k] for k in ('source','registration','binding','marker'))
 def ck(c,id,parent,tr=None):
  need(sha(c['sha']) and c['sha']==id and [p['sha'] for p in c['parents']]==[parent] and sha(c['tree']['sha']) and (tr is None or c['tree']['sha']==tr))
 ck(s,S,SP,ST);ck(r,b['registration_sha'],S,b['registration_tree']);ck(h,event['before'],r['sha']);ck(m,event['after'],h['sha'])
 need(len({s['sha'],r['sha'],h['sha'],m['sha']})==4)
 need(env['GITHUB_EVENT_NAME']=='push' and env['GITHUB_REPOSITORY']==REPO and env['GITHUB_REF']=='refs/heads/main' and env['GITHUB_REF_PROTECTED']=='true' and env['GITHUB_SHA']==m['sha'])
 need(env['RUNNER_ENVIRONMENT']=='github-hosted' and env['RUNNER_ARCH']=='X64' and env['RUNNER_OS']=='Linux' and env['GITHUB_RUN_ATTEMPT']==env['GITHUB_RUN_NUMBER']=='1')
 need(env['GITHUB_WORKFLOW_REF']==REPO+'/'+W+'@refs/heads/main' and env['GITHUB_WORKFLOW_SHA']==m['sha'] and env['CHECKED_OUT_SHA']==h['sha'] and env['GITHUB_REPOSITORY_ID']==str(b['repository_id']))
 need(event['repository']['full_name']==run['repository']['full_name']==REPO and event['repository']['id']==run['repository']['id']==b['repository_id'] and nat(event['repository']['id']) and nat(run['repository']['id']))
 need(event['ref']=='refs/heads/main' and all(event[x] is False for x in ('forced','deleted','created')))
 need(run['head_sha']==m['sha'] and run['event']=='push' and run['head_branch']=='main' and type(run['run_number']) is type(run['run_attempt']) is int and run['run_number']==run['run_attempt']==1)
 need(run['path']==wf['path']==W and wf['state']=='active' and type(wf['id']) is type(run['workflow_id']) is int and run['workflow_id']==wf['id']==b['workflow_id'])
 need(nat(run['id']) and env['GITHUB_RUN_ID']==str(run['id']))
 need(W in entry and BIND in entry and entry[BIND]==blob(INERT) and M not in entry and all(k==W or (k.startswith(D+'/') and '/' not in k[len(D)+1:]) for k in entry) and all(sha(v) for v in entry.values()))
 delta(ST,r['tree']['sha'],{k:(None,v) for k,v in entry.items()},tree_reader)
 delta(r['tree']['sha'],h['tree']['sha'],{BIND:(blob(INERT),blob(reg))},tree_reader)
 j=readobj(raw_marker);need(type(j) is dict and set(j)=={'schema','scope','repository_id','workflow_id','binding','tree','pck','seal','input_descriptor','issued_epoch','expires_epoch'})
 need(j['schema']=='LL726-once-v1' and j['scope']=='one isolated synthetic lifecycle and ordering correctness run; no fps or deploy')
 for name in ('workflow_id','repository_id'):need(nat(j[name]) and j[name]==b[name])
 need(j['binding']==h['sha'] and j['tree']==h['tree']['sha'] and j['pck']==PACK and j['seal']==SEAL and j['input_descriptor']==DESC and canon(j)==raw_marker)
 issued=j['issued_epoch'];expires=j['expires_epoch'];created=nowsec(run['created_at'])
 need(nat(issued) and nat(expires) and expires==issued+600 and issued<=created<=now<min(expires,created+600))
 delta(h['tree']['sha'],m['tree']['sha'],{M:(None,blob(raw_marker))},tree_reader)
 return {'run':run['id'],'workflow':b['workflow_id'],'b':h['sha'],'c':m['sha'],'issued':issued,'expires':expires}
def source_at(provenance,sealed,rd):
 # Do not confuse production loading shell with the separately sealed synthetic shell.
 need(provenance['source_commit']==S and provenance['source_tree']==ST and provenance['sole_parent_and_seal_source']==sealed['origin']==SP)
 sources={'game/'+k:v['blob'] for k,v in sealed['members'].items() if v['kind']=='unchanged-production-gd'}
 anchors=provenance['other_source_anchors']
 need(len(sources)==37 and sources==provenance['immutable_production_blobs'] and anchors=={'game/scripts/main.gd':sealed['source_main_blob'],'game/project.godot':'c61bc243e26f651a7e36b0fed9d22f2ccebd1de7'} and set(sources|anchors).isdisjoint(provenance['parent_to_source_complete_delta']))
 cached={}
 def get(k):
  if not k in cached:
   z=rd(k);need(z['sha']==k and z['truncated'] is False and type(z['tree']) is list and len(z['tree'])<20000)
   calc,d=tree(z['tree']);need(calc==k);cached[k]=d
  return cached[k]
 for p,oid in (sources|anchors).items():
  parts=p.split('/');k=ST
  for n in parts[:-1]:
   m,t,k=get(k)[n];need((m,t)==('040000','tree'))
  need(get(k)[parts[-1]]==('100644','blob',oid))
 return (len(sources),len(anchors))
