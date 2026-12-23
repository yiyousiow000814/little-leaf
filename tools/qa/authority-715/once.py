"""Offline admission logic; no network, subprocess or browser."""
import base64, datetime as dt, hashlib, re
R='yiyousiow000814/little-leaf'
S='e391420b078f8b8b2c96c89af76f72a26ed5c34a'
SOURCE='ea1a9167f3bbde885f43808870b6bfc7a437172c'
S_TREE='6f5633d732e814d8ad4f8e3d92e3e0537fa77f54'
W='.github/workflows/authority-715-once.yml'
M='.qualification/authority-715/direct.once'
D='tools/qa/authority-715'
FILES=tuple(sorted([W]+[D+'/'+x for x in ('README.md','assets.py','browser.cjs','game.html.gz','game.pck.gz','game.png.gz','host_proof.py','loopback.cjs','once.py','seal.json','test_offline.py','test_browser.cjs','validate.py')]))
def require(x,why='refused'):
 if not x:raise ValueError(why)
def sha40(x):return type(x) is str and bool(re.fullmatch(r'[a-f0-9]{40}',x))
def sha256(x):return hashlib.sha256(x).hexdigest()
def is64(x):return type(x) is str and bool(re.fullmatch(r'[a-f0-9]{64}',x))
def marker(a,pack):
 require(sha40(a) and is64(pack))
 return ('Little Leaf | direct isolated synthetic 52-authority proof | one attempt, no FPS or deploy\nreviewed-A='+a+'\nPCK-SHA256='+pack+'\n').encode('ascii')
def unix_utc(value):
 return int(dt.datetime.strptime(value,'%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=dt.timezone.utc).timestamp())
def slot(e,r,w,a,b,now):
 require(sha40(a) and sha40(b) and a!=b and type(now) in (int,float))
 require(e['repository']['full_name']==r['repository']['full_name']==R and e['ref']=='refs/heads/main')
 require(e['before']==a and e['after']==r['head_sha']==b and all(e[x] is False for x in ('forced','deleted','created')))
 require(r['path']==w['path']==W and w['state']=='active' and r['workflow_id']==w['id'] and type(w['id']) is int and w['id']>0)
 require(type(r['id']) is int and r['id']>0 and r['event']=='push' and r['head_branch']=='main' and r['run_number']==r['run_attempt']==1)
 # Approval is a separate explicit user instruction before creating the marker, not inferred from these checks.
 issued=unix_utc(r['created_at']);require(issued<=now<issued+600)
 return issued+600
def members(obj):
 require(obj['truncated'] is False and sha40(obj['sha']))
 rows=obj['tree'];require(type(rows) is list and len(rows)<=20000)
 out={}
 for q in rows:
  n=q['path'];require(type(n) is str and n not in ('','.','..') and '/' not in n and n not in out and sha40(q['sha']))
  out[n]=(q['mode'],q['type'],q['sha'])
 return out
def check_delta(old,new,paths,read):
 require(sha40(old) and sha40(new) and old!=new)
 additions={};visits=0
 def walk(x,y,allowed,prefix=''):
  nonlocal visits
  visits+=1;require(visits<25)
  def at(k):
   if k is None:return {}
   z=read(k);require(z['sha']==k);return members(z)
  o,n=at(x),at(y)
  for leaf in {p.split('/',1)[0] for p in allowed}:
   ox=o.pop(leaf,None);ny=n.pop(leaf,None);require(ny is not None)
   if leaf in allowed:
    require(ox is None and ny[:2]==('100644','blob'));additions[prefix+leaf]=ny[2]
   else:
    require(ny[:2]==('040000','tree') and (ox is None or ox[:2]==('040000','tree')))
    walk(ox[2] if ox else None,ny[2],[q[len(leaf)+1:] for q in allowed if q.startswith(leaf+'/')],prefix+leaf+'/')
  require(o==n,'unexpected sibling')
 walk(old,new,paths);require(set(additions)==set(paths));return additions
def parents(s,a,b):
 require(s['sha']==S and s['tree']['sha']==S_TREE and [p['sha'] for p in s['parents']]==[SOURCE] and sha40(a['sha']) and sha40(b['sha']))
 require([p['sha'] for p in a['parents']]==[S] and [p['sha'] for p in b['parents']]==[a['sha']])
 return s['tree']['sha'],a['tree']['sha'],b['tree']['sha']
