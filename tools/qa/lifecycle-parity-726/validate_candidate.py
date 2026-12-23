"""Pure acceptance candidate for a separately reviewed future controller. No admission, network, environment lookup or execution."""
import json,hashlib,math,re
SOURCE='e9dfac1c2d75ddc9480f85a5e18ced0375dbb83c'
PACK='2b4045e4c2425dca5c631e733055bf3c683716cdb6b81413292957810200b25c'
SEAL='7a6b8f30db1cb758979e9ff68d382d9d377b4b7f44bccb926d943290830f479e'
def need(expr):
 if not expr:raise ValueError('Unqualified private correctness receipt')
def h(x):return hashlib.sha256(x).hexdigest()
def exact(a,b):return json.dumps(a,sort_keys=True,separators=(',',':'),allow_nan=False)==json.dumps(b,sort_keys=True,separators=(',',':'),allow_nan=False)
def load(b):
 def pairs(seq):
  d={}
  for k,v in seq:need(k not in d);d[k]=v
  return d
 return json.loads(b.decode('utf-8','strict'),object_pairs_hook=pairs,parse_constant=lambda _:need(False))
def integer(x,lo,hi):return type(x) is int and lo<=x<=hi
def verify(line,pack,seal,*,expect_web):
 need(type(expect_web) is bool and type(line) is bytes and type(pack) is bytes and type(seal) is bytes)
 need(0<len(pack)<=2097152 and h(pack)==PACK and len(seal)<32768 and h(seal)==SEAL)
 lock=load(seal)
 need(lock['pack']=={'size':len(pack),'sha256':PACK} and lock['origin']==SOURCE)
 prefix=b'LL723C1:' if expect_web else b'LL723C1_NATIVE:'
 need(line.startswith(prefix) and len(line)<=8192 and b'\n' not in line and b'\r' not in line)
 v=load(line[len(prefix):]);ref=lock['reference']
 need(type(v) is dict and set(v)=={'schema','origin','commit','engine_web','ordering','windows','evidence','total_bytes','max_inflight','frame_joins','fps'})
 need(v['schema']=='LL723C1' and v['origin']=='godot-authority' and v['commit']==SOURCE and v['engine_web'] is expect_web and v['fps'] is None)
 need(integer(v['max_inflight'],1,1) and integer(v['frame_joins'],0,0) and integer(v['total_bytes'],1744384,1744384))
 # Byte-exact length/digest, deterministic actual callback endpoints, save bytes, meal/payment event,
 # ordered recall indices and freeze observations: expected exclusively from independent stock native tapes.
 need(exact(v['windows'],ref['windows']) and exact(v['evidence'],ref['evidence']))
 w=v['ordering']
 need(type(w) is dict and set(w)=={'schema','origin','engine_web','ticks','customers','staff','chunks','main_id','worker_ids','max_inflight','frame_joins','polls','packets','byte_equal','fps','epoch'})
 need(w['schema']=='LL715A2' and w['origin']=='godot-authority' and w['engine_web'] is expect_web and w['fps'] is None and w['byte_equal'] is True)
 for k,n in [('ticks',100),('customers',41),('staff',11),('epoch',1),('max_inflight',1),('frame_joins',0)]:need(integer(w[k],n,n))
 need(exact(w['chunks'],[1,2,7,13,15,31,31]) and exact(w['packets'],ref['crowd']))
 need(integer(w['main_id'],1,2**63-1) and type(w['worker_ids']) is list and len(w['worker_ids'])==1 and integer(w['worker_ids'][0],1,2**63-1) and w['worker_ids'][0]!=w['main_id'] and integer(w['polls'],1,999999))
 return True
