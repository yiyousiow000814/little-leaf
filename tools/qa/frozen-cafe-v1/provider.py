"""Read-only, fixed endpoint vocabulary. The transport is injected for local tests."""
import base64,json,math,re,time,urllib.request
from gate726 import REPO,blob,need,nat,sha,tree,uniq
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*a):return None
def live_reader(token):
 # A fixed api.github.com origin. No cross-origin redirect, shell, user-supplied URL or Git fetch.
 need(type(token) is str and token and '\n' not in token and '\r' not in token)
 op=urllib.request.build_opener(NoRedirect(),urllib.request.ProxyHandler({}))
 def read(path,cap,limit):
  allowed=bool(path in ('','branches/main','actions/workflows/frozen-cafe-lifecycle-v1-once.yml') or re.fullmatch(r'actions/runs/[1-9][0-9]{0,15}|actions/workflows/[1-9][0-9]{0,15}/runs[?]per_page=1|git/(commits|trees|blobs)/[a-f0-9]{40}|commits[?]sha=[a-f0-9]{40}&per_page=24&page=[123]',path))
  need(allowed and type(cap) is int and 0<cap<=262144 and 0<limit<=8)
  req=urllib.request.Request('https://api.github.com/repos/'+REPO+('/'+path if path else ''),headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'little-leaf-frozen-qualification'})
  with op.open(req,timeout=limit) as f:
   need(f.status==200 and f.geturl()==req.full_url)
   data=f.read(cap+1);need(len(data)<=cap);return data
 return read
class Reader:
 def __init__(self,read,now=time.monotonic):
  self.read=read;self.now=now;self.end=now()+30;self.calls=0;self.nbytes=0;self.treer={};self.blobs={}
 def get(self,path,cap=262144):
  self.calls+=1;need(self.calls<=55);limit=min(8.,self.end-self.now());need(limit>0)
  data=self.read(path,cap,limit);need(type(data) is bytes and 0<len(data)<=cap and self.now()<self.end);self.nbytes+=len(data);need(self.nbytes<=4194304)
  return json.loads(data,object_pairs_hook=uniq,parse_constant=lambda _:need(False))
 def repository(self):return self.get('')
 def branch(self):return self.get('branches/main')
 def run(self,i):need(nat(i));return self.get('actions/runs/'+str(i))
 def workflow(self,path):
  need(path=='.github/workflows/frozen-cafe-lifecycle-v1-once.yml');return self.get('actions/workflows/'+path.split('/')[-1])
 def unused(self,i):
  need(nat(i));r=self.get('actions/workflows/'+str(i)+'/runs?per_page=1')
  return type(r['total_count']) is int and r['total_count']==0 and r['workflow_runs']==[]
 def commit(self,i):
  need(sha(i));x=self.get('git/commits/'+i);need(x['sha']==i);return shape(x['sha'],x['tree'],x['parents'])
 def batch(self,c,p):
  need(sha(c) and type(p) is int and 1<=p<=3);xs=self.get('commits?sha='+c+'&per_page=24&page='+str(p))
  need(type(xs) is list and len(xs)<=24);return [shape(v['sha'],v['commit']['tree'],v['parents']) for v in xs]
 def t(self,k):
  need(sha(k))
  if k not in self.treer:
   need(len(self.treer)<48);z=self.get('git/trees/'+k);need(z['sha']==k and z['truncated'] is False and type(z['tree']) is list and len(z['tree'])<20000)
   oid,idx=tree(z['tree']);need(oid==k);self.treer[k]=(z,idx)
  return self.treer[k]
 def raw(self,k):
  need(sha(k))
  if k not in self.blobs:
   need(len(self.blobs)<2)
   z=self.get('git/blobs/'+k,8192);need(z['sha']==k and z['encoding']=='base64' and type(z['size']) is int and 0<z['size']<=4096)
   b=base64.b64decode(''.join(z['content'].splitlines()),validate=True);need(len(b)==z['size'] and blob(b)==k);self.blobs[k]=b
  return self.blobs[k]
def shape(k,t,p):
 need(sha(k) and sha(t['sha']) and type(p) is list and len(p)<=2 and all(sha(x['sha']) for x in p))
 return dict(sha=k,tree={'sha':t['sha']},parents=[{'sha':x['sha']} for x in p])
class Graph:
 def __init__(self,rd,c):
  self.rd=rd;self.head=c;self.cs={};self.pages=0
 def c(self,k):
  need(sha(k))
  while k not in self.cs:
   self.pages+=1;need(self.pages<=3);rows=self.rd.batch(self.head,self.pages)
   need(rows and (self.pages!=1 or rows[0]['sha']==self.head));old=len(self.cs)
   for x in rows:
    h=x['sha'];need(h not in self.cs or x==self.cs[h]);self.cs[h]=x
   need(len(self.cs)>old)
  return self.cs[k]
 def field(self,t,path):
  parts=path.split('/')
  for i,n in enumerate(parts):
   a=self.rd.t(t)[1].get(n)
   if a is None:return None
   m,typ,t=a
   if i!=len(parts)-1:need((m,typ)==('040000','tree'))
   else:need((m,typ)==('100644','blob'));return t
 def projection(self,c,paths):return tuple(self.field(self.c(c)['tree']['sha'],k) for k in paths)
 def parent(self,c):
  v=self.c(c)['parents'];need(len(v)==1);return v[0]['sha']
 def equal_history(self,lo,hi,paths,want):
  seen=set()
  while True:
   need(len(seen)<48 and hi not in seen and self.projection(hi,paths)==want);seen.add(hi)
   if hi==lo:return
   parents=self.c(hi)['parents'];need(parents);hi=parents[0]['sha']
