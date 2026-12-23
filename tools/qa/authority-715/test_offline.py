"""Offline only. All positive fixtures are invented harness witnesses, never measurement evidence."""
import copy,datetime,hashlib,io,json,os,subprocess,tempfile,unittest,zipfile
from pathlib import Path
import assets,once as g,validate as val
from host_proof import BASEFILES,OCI_LIMIT,sizes
DATA=Path(__file__).parent
def h(s):return hashlib.sha1(s.encode()).hexdigest()
def rows():
 return [[t,i*19,100+i,hashlib.sha256(str(i).encode()).hexdigest()] for i,t in enumerate(val.TICKS)]
def lock():
 result={'status':'REVIEWED_INPUTS','version':'4.6.3.stable','base':g.S,'fixture_source':g.SOURCE,'seed':'2'*64,'core':'4'*64,'world':'5'*64,'reference':rows(),'native_qualified':True,**{k:{'bytes':9,'sha256':'6'*64} for k in ['pack','html','png']}}
 result.update(core=val.NAV_CORE,pack=dict(val.NAV_PACK));return result
def witness():
 return {'schema':'LL715A2','origin':'godot-authority','engine_web':True,'chunks':val.CHUNKS,'customers':41,'staff':11,'ticks':100,'main_id':1,'worker_ids':[22],'max_inflight':1,'frame_joins':0,'epoch':1,'polls':20,'packets':rows(),'byte_equal':True,'fps':None}
def graph(paths):
 db={};root={}
 for path in paths:
  cur=root;ls=path.split('/')
  for n in ls[:-1]:cur=cur.setdefault(n,{})
  cur[ls[-1]]=h(path)
 def rec(cur):
  items=[{'path':n,'sha':rec(v) if type(v) is dict else v,'type':'tree' if type(v) is dict else 'blob','mode':'040000' if type(v) is dict else '100644'} for n,v in sorted(cur.items())]
  k=h(str(items));db[k]={'sha':k,'truncated':False,'tree':items};return k
 k=rec(root);return db,k
class Tests(unittest.TestCase):
 def test_marker(self):
  A='c'*40;p='1'*64;self.assertTrue(g.marker(A,p).endswith(b'\n'));self.assertIn(A.encode(),g.marker(A,p));self.assertNotEqual(g.marker(A,p),g.marker('d'*40,p))
  for a,b in ((A,'bad'),('foo',p)):
   with self.assertRaises(ValueError):g.marker(a,b)
 def test_gate(self):
  a,b='a'*40,'b'*40;e=dict(before=a,after=b,repository={'full_name':g.R},ref='refs/heads/main',forced=False,created=False,deleted=False)
  r=dict(head_sha=b,repository={'full_name':g.R},workflow_id=g.WORKFLOW_ID,id=22,path=g.W,event='push',head_branch='main',run_number=1,run_attempt=1,created_at='2026-12-22T00:00:00Z');w=dict(id=g.WORKFLOW_ID,path=g.W,state='active');now=g.unix_utc(r['created_at'])
  self.assertEqual(g.slot(e,r,w,a,b,now),now+600)
  for target,field,value in [('r','run_number',2),('r','run_attempt',2),('r','head_sha',a),('r','event','pull_request'),('r','head_branch','topic'),('r','path','other'),('r','repository',{'full_name':'untrusted/other'}),('e','forced',True),('e','deleted',True),('e','created',True),('e','ref','refs/tags/main'),('e','before',b),('w','state','disabled'),('w','id',2)]:
   d={'r':dict(r),'e':dict(e),'w':dict(w)};d[target][field]=value
   with self.assertRaises(ValueError):g.slot(d['e'],d['r'],d['w'],a,b,now)
  for t in (now-1,now+600):
   with self.assertRaises(ValueError):g.slot(e,r,w,a,b,t)
 def test_graph(self):
  ordinary=['.github/workflows/current.yml','game/model.gd','tools/old/keep']
  # Reproduce the authenticated tree API's structure, using real approved blob IDs for every replaced leaf.
  old=dict(g.BEFORE);new=dict(g.AFTER)
  src=(DATA/'once.py').read_bytes();new[g.D+'/once.py']=hashlib.sha1(b'blob '+str(len(src)).encode()+b'\0'+src).hexdigest()
  def set_tree(blobs,add=(),mode='100644'):
   db,root=graph(ordinary+list(blobs)+list(add))
   def update(k,prefix=''):
    node=db[k];items=[]
    for v in node['tree']:
     q=dict(v);p=prefix+q['path']
     if q['type']=='tree':q['sha']=update(q['sha'],p+'/')
     if p in blobs:q['sha']=blobs[p];q['mode']=mode
     items.append(q)
    key=h(str(items));db[key]={'sha':key,'tree':items,'truncated':False};return key
   return db,update(root)
  db,o=set_tree(old);d,a=set_tree(new);db.update(d)
  self.assertEqual(g.check_delta(o,a,g.FILES,db.get),new)
  e,b=set_tree(new,[g.M]);db.update(e);self.assertEqual(g.check_delta(a,b,[g.M],db.get),{g.M:h(g.M)})
  sample=next(iter(g.AFTER));bad={**new,sample:old[sample]}
  for badblobs,extras,mode in [(bad,[],'100644'),({**new,sample:'f'*40},[],'100644'),(new,['game/unrelated'], '100644'),(new,[g.M], '100644'),(new,[],'120000'),(new,[],'100755'),({k:v for k,v in new.items() if k!=sample},[],'100644')]:
   d,z=set_tree(badblobs,extras,mode);db.update(d)
   with self.assertRaises(ValueError):g.check_delta(o,z,g.FILES,db.get)
  d,z=set_tree({**old,sample:'e'*40});db.update(d)
  with self.assertRaises(ValueError):g.check_delta(z,a,g.FILES,db.get)
  for badpaths in ([],[g.W],list(g.FILES)+[g.M]):
   with self.assertRaises(ValueError):g.check_delta(o,a,badpaths,db.get)
  self.assertNotIn(g.W,g.FILES)
  pair=dict(g.AFTER)
  for path,digest in pair.items():
   data=(DATA/Path(path).name).read_bytes()
   self.assertEqual(hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest(),digest)
  d,off=set_tree(new,[g.M,'game/unrelated']);db.update(d)
  with self.assertRaises(ValueError):g.check_delta(a,off,[g.M],db.get)
 def test_valid_reference(self):
  self.assertTrue(val.validate(witness(),val.oracle(lock())))
  for key,bad in [('engine_web',False),('ticks',99),('chunks',[100]),('staff',10),('customers',42),('main_id',22),('worker_ids',[]),('worker_ids',[22,23]),('max_inflight',2),('frame_joins',1),('polls',0),('byte_equal',False),('epoch',2),('fps',120),('extra','hello')]:
   z=witness();z[key]=bad
   with self.assertRaises(ValueError):val.validate(z,rows())
  for i in range(7):
   z=witness();z['packets'][i][3]='0'*64
   with self.assertRaises(ValueError):val.validate(z,rows())
  for key,bad in [('status','BLOCKED_UNSEALED'),('base','deadbeef'),('base',g.S_PARENT),('fixture_source',g.S_PARENT),('native_qualified',False),('pack',{'sha256':'?'*64,'bytes':0}),('version','4.8')]:
   z=lock();z[key]=bad
   with self.assertRaises(ValueError):val.oracle(z)
 def test_predecessor_cannot_substitute_identical_packets(self):
  current=json.loads((DATA/'seal.json').read_text())
  old_pack={'bytes':790940,'sha256':'702832868872f05b54b74cd53ed43ed54f1e9f0b35515e497d5bf0234f65ce58'}
  old_core='f9c968a8a72de5a73d35e827272c6ac2595ff6b99ebba44d78dcfe17e351d3a6'
  prior_nav_pack={'bytes':791452,'sha256':'56b0f1da2811139b8a56413d5d9a19f34bbdb4cadb99636ca02b86f85538f3ee'}
  before719={'bytes':791580,'sha256':'d788d3168f130d3ae8f3d3012b6b4ba31a3ea7f2904ccce838b921dc307c7575'}
  for changes in ({'pack':before719},{'pack':prior_nav_pack},{'pack':old_pack},{'core':old_core},{'pack':old_pack,'core':old_core}):
   stale={**current,**changes}
   self.assertEqual(stale['reference'],current['reference'])
   with self.assertRaisesRegex(ValueError,'stock-navigation'):val.oracle(stale)
 def test_assets(self):
  data=(b'Deterministic offline harmless ZIP input.\n'*3000)
  for mode in (zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED):
   z=io.BytesIO()
   with zipfile.ZipFile(z,'w') as zz:
    zz.writestr('other',bytes(32768));zz.writestr(assets.INNER,data,compress_type=mode)
   raw=z.getvalue();p=assets.Window(len(raw),lambda start,end,total:raw[start:end+1]);s=g.sha256(data)
   self.assertEqual(assets.transfer(p,size=len(data),digest=s),data);self.assertLessEqual(p.total,assets.CAP);self.assertLessEqual(p.count,16)
   for n,hs in ((len(data)+1,s),(len(data),'0'*64)):
    with self.assertRaises(ValueError):assets.transfer(assets.Window(len(raw),lambda a,b,_:raw[a:b+1]),size=n,digest=hs)
 def test_range_guards(self):
  right={'Content-Range':'bytes 5-9/20','Content-Length':'5'};assets.parse_response(206,right,5,9,20)
  for status,hdr in [(200,right),(206,{**right,'Content-Range':'bytes 0-4/20'}),(206,{**right,'Content-Length':'6'}),(206,{**right,'Content-Encoding':'gzip'})]:
   with self.assertRaises(ValueError):assets.parse_response(status,hdr,5,9,20)
  with self.assertRaises(ValueError):assets.Window(2*assets.CAP,lambda *a:b'').read(-1)
  f=assets.Window(999,lambda *a:b'a');[f.read(1) for _ in range(16)]
  with self.assertRaises(ValueError):f.read(1)
 def test_resource_limits(self):
  good=lambda n:{'size':n,'digest':'sha256:'+'8'*64}
  self.assertEqual(sizes({'config':good(5),'layers':[good(10)]}),15)
  for sz in (0,OCI_LIMIT,True):
   with self.assertRaises(ValueError):sizes({'config':good(5),'layers':[good(sz)]})
 def test_unsealed(self):
  with self.assertRaises(ValueError):val.oracle({'status':'BLOCKED_UNSEALED'})
 def test_actual_sealed_artifacts(self):
  s=json.loads((DATA/'seal.json').read_text());ref=val.oracle(s)
  with tempfile.TemporaryDirectory() as tmp:
   dst=Path(tmp);assets.pinned_files(DATA,dst,s)
   self.assertEqual((dst/'game.pck').read_bytes()[:4],b'GDPC')
   self.assertTrue((dst/'game.png').read_bytes().startswith(b'\x89PNG'))
   self.assertIn('const GODOT_THREADS_ENABLED = true;', (dst/'game.html').read_text())
   self.assertEqual([k[0] for k in ref],val.TICKS)
 def test_inputs(self):
  with tempfile.TemporaryDirectory() as td:
   import gzip
   path=Path(td);dest=path/'s';dest.mkdir();z=lock();z.update({k:{'bytes':2,'sha256':g.sha256(b'ok')} for k in ('pack','html','png')})
   for ext in ('pck','html','png'):(path/('game.'+ext+'.gz')).write_bytes(gzip.compress(b'ok'))
   assets.pinned_files(path,dest,z);(path/'game.pck.gz').write_bytes(gzip.compress(b'changed'))
   with self.assertRaises(ValueError):assets.pinned_files(path,dest,z)

 def test_parents_only(self):
  s={'sha':g.S,'tree':{'sha':g.S_TREE},'parents':[{'sha':g.S_PARENT}]};a={'sha':'a'*40,'parents':[{'sha':g.S}],'tree':{'sha':'1'*40}};b={'sha':'b'*40,'parents':[{'sha':'a'*40}],'tree':{'sha':'2'*40}}
  self.assertEqual(g.parents(s,a,b),(g.S_TREE,'1'*40,'2'*40))
  for bad_s in ({**s,'tree':{'sha':'0'*40}},{**s,'parents':[{'sha':g.S}]}):
   with self.assertRaises(ValueError):g.parents(bad_s,a,b)
  for aa,bb in (({**a,'parents':[]},b),(a,{**b,'parents':[{'sha':'e'*40}]}),(a,{**b,'parents':[{'sha':'a'*40},{'sha':'f'*40}]})):
   with self.assertRaises(ValueError):g.parents(s,aa,bb)
 def test_graph_reject_symlink_or_mode(self):
  db,o=graph(['boot']);d,n=graph(['boot',g.M]);db.update(d);by=copy.deepcopy(db)
  for tree in by.values():
   for item in tree['tree']:
    if item['path']=='direct.once':item['mode']='120000'
  with self.assertRaises(ValueError):g.check_delta(o,n,[g.M],by.get)
 def test_real_guard_safety(self):
  # No artifact/server/browser is contacted; source bytes of retained #715 helpers verified separately.
  y=(DATA/'../../../.github/workflows/authority-715-once.yml').resolve().read_text()
  req=['paths: [\'.qualification/authority-715/direct.once\']','github.run_number == \'1\' && github.run_attempt == \'1\'','persist-credentials: false','github.event.before','permissions: {}','actions: read','contents: read']
  self.assertTrue(all(x in y for x in req));self.assertNotIn('workflow_dispatch:',y);self.assertNotIn('pull_request:',y)

if __name__=='__main__':unittest.main(verbosity=2)
