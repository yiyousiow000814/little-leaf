"""Validate a strict synthetic 52-person no-FPS evidence receipt. No artifact is executable before final sealing."""
import re,json
from once import is64,require
CHUNKS=[1,2,7,13,15,31,31]
TICKS=[1,3,10,23,38,69,100]
KEYS={'schema','origin','engine_web','ticks','customers','staff','chunks','main_id','worker_ids','max_inflight','frame_joins','polls','packets','byte_equal','fps','epoch'}
def packets(rows):
 require(type(rows) is list and len(rows)==7)
 for i,row in enumerate(rows):
  require(isinstance(row,list) and len(row)==4 and type(row[0]) is int and row[0]==TICKS[i] and type(row[1]) is int and 0<=row[1]<2**32 and type(row[2]) is int and 0<row[2]<=2000000 and is64(row[3]))
 return rows
# Old and current kernels have the same seven outputs on this fixture. Packet
# identity alone cannot prove that the production precomputed-navigation path ran.
# Only this exact packed driver refuses disabled navigation or unbuilt/unread tables.
NAV_CORE = '24127e1edbb681058b4b16bf527565d8070d9fe533ef5642da19c2c8a5a95e97'
NAV_PACK = {'bytes':783548,'sha256':'733c3b78467d3192b61e753bd31cf2e16931eb5cfb2822eee6379888ae30c6df'}
def oracle(lock):
 require(type(lock) is dict and set(lock)=={'status','pack','html','png','seed','core','world','reference','version','base','fixture_source','native_qualified'})
 from once import S,SOURCE
 require(lock['status']=='REVIEWED_INPUTS' and lock['base']==S and lock['fixture_source']==SOURCE and lock['version']=='4.6.3.stable' and lock['native_qualified'] is True)
 for k in ('pack','html','png'):
  x=lock[k];require(type(x) is dict and set(x)=={'sha256','bytes'} and is64(x['sha256']) and type(x['bytes']) is int and 0<x['bytes']<={'pack':2097152,'html':1048576,'png':1048576}[k])
 require(lock['core']==NAV_CORE and lock['pack']==NAV_PACK,'not the reviewed stock-navigation kernel')
 require(all(is64(lock[k]) for k in ('seed','core','world')));return packets(lock['reference'])
def validate(v,ref):
 require(type(v) is dict and set(v)==KEYS)
 require(v['schema']=='LL715A2' and v['origin']=='godot-authority' and v['engine_web'] is True and v['fps'] is None and v['byte_equal'] is True)
 require((v['customers'],v['staff'],v['ticks'],v['epoch'])==(41,11,100,1) and v['chunks']==CHUNKS)
 require(type(v['main_id']) is int and v['main_id']>0 and isinstance(v['worker_ids'],list) and len(v['worker_ids'])==1 and type(v['worker_ids'][0]) is int and v['worker_ids'][0]>0 and v['worker_ids'][0]!=v['main_id'])
 require(type(v['max_inflight']) is int and v['max_inflight']==1 and type(v['frame_joins']) is int and v['frame_joins']==0 and type(v['polls']) is int and 0<v['polls']<1000000)
 require(packets(v['packets'])==packets(ref),'typed packets differ')
 return True
