"""Offline admission logic; no network, subprocess or browser."""
import base64, datetime as dt, hashlib, re
from pathlib import Path
R='yiyousiow000814/little-leaf'
S='1dc7a21290179a1eed394612de920cb069d3940a'
SOURCE=S
S_PARENT='ce0a626ef139501811b9f9d943c5b3a6590514a5'
S_TREE='d2bf22437d01eff547c51962352568a1c7ec5df1'
WORKFLOW_ID=464992886
W='.github/workflows/authority-715-once.yml'
M='.qualification/authority-715/direct.once'
D='tools/qa/authority-715'
BEFORE={'tools/qa/authority-715/README.md': 'e8799d753f3edfd2530ba68fd9c4694bdfb070e6', 'tools/qa/authority-715/game.html.gz': '9892cd385a592f6519d08e81948b814cc6576df1', 'tools/qa/authority-715/game.pck.gz': 'b74899ed2c6de9a100b5f1e48dabff49fa3f0f71', 'tools/qa/authority-715/once.py': 'cba2e8eb62190efd408b171cbd110e0af1bc929b', 'tools/qa/authority-715/seal.json': '6ed5f2c7bdd70e76f39c2d94058ec5a90218afe5', 'tools/qa/authority-715/test_offline.py': 'c9f25095259880bdbde5b6932771cabe12e4b9b9', 'tools/qa/authority-715/validate.py': 'b807e3438e608297d0432ad73688b2e1b26f2ceb'}
AFTER={'tools/qa/authority-715/README.md': 'da74404c0f96c4e46ce43cf1e44068c7241fd7c2', 'tools/qa/authority-715/game.html.gz': 'e8f6a87135d6e80933b1e4269e29220fbecbb56a', 'tools/qa/authority-715/game.pck.gz': 'fb1f217cd7214bb871011e00c4740e94c1e594d6', 'tools/qa/authority-715/seal.json': 'f40e39e41d43210ea3a1a55412ee60e9179d149c', 'tools/qa/authority-715/test_offline.py': '68565279f4d4200b79b82fa2e13dd94675f21fea', 'tools/qa/authority-715/validate.py': 'cfe5142c2892c6db4055e0554f1d4b4a50a2319f'}
FILES=tuple(sorted(BEFORE))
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
 require(r['path']==w['path']==W and w['state']=='active' and r['workflow_id']==w['id'] and type(w['id']) is int and w['id']==WORKFLOW_ID)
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
 replacement=tuple(paths)==FILES
 require(replacement or list(paths)==[M], 'unexpected delta type')
 after=dict(AFTER)
 if replacement:
  myself=Path(__file__)
  require(myself.is_file() and not myself.is_symlink())
  data=myself.read_bytes()
  after[D+'/once.py']=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\x00'+data).hexdigest()
  require(set(BEFORE)==set(after)==set(FILES))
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
    full=prefix+leaf
    if replacement:
     require(ox==('100644','blob',BEFORE[full]) and ny==('100644','blob',after[full]) and ox!=ny, 'not the reviewed replacement')
    else:
     require(ox is None and ny[:2]==('100644','blob'))
    additions[full]=ny[2]
   else:
    require(ny[:2]==('040000','tree') and (ox is None or ox[:2]==('040000','tree')))
    walk(ox[2] if ox else None,ny[2],[q[len(leaf)+1:] for q in allowed if q.startswith(leaf+'/')],prefix+leaf+'/')
  require(o==n,'unexpected sibling')
 walk(old,new,paths);require(set(additions)==set(paths));return additions
def parents(s,a,b):
 require(s['sha']==S and s['tree']['sha']==S_TREE and [p['sha'] for p in s['parents']]==[S_PARENT] and sha40(a['sha']) and sha40(b['sha']))
 require([p['sha'] for p in a['parents']]==[S] and [p['sha'] for p in b['parents']]==[a['sha']])
 return s['tree']['sha'],a['tree']['sha'],b['tree']['sha']
