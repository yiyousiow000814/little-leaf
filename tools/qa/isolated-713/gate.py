"""Non-executing review fragment. Trusted outer operator supplies the exact GH-issued run document,
edge and Merkle trees, directly (never data from marker/PR code). Cannot launch a process."""
import hashlib
import re
R='yiyousiow000814/little-leaf'
W='.github/workflows/stock-713-provider-preflight.yml'
M='.qualification/stock-713/provider-preflight.once'
BYTES=b'Little Leaf #713 stock-only provider preflight | v1 | NO benchmark, player data, or retry.\n'
def must(ok,err):
 if not ok: raise ValueError(err)
def slot(g,r,e,now):
 must(g['purpose']=='provider-preflight-only-713-v1' and type(g['a']) is str and re.fullmatch('[0-9a-f]{40}',g['a']) and 0<=now-g['issued']<600 and g['issued']<g['expires']<=g['issued']+600 and now<g['expires'],'expired/unbound owner approval')
 must(type(g['wid']) is int and g['wid']>0 and r['workflow_id']==g['wid'] and r['path']==W and type(r['id']) is int and r['id']>0 and type(r['run_number']) is int and r['run_number']==1 and type(r['run_attempt']) is int and r['run_attempt']==1,'not the unique first workflow slot')
 must(r['repository']==R and e['repository']==R and e['type']==r['event']=='push' and e['ref']=='refs/heads/main' and r['head_branch']=='main' and e['protected'] is True and all(e[k] is False for k in ('created','deleted','forced')),'wrong event')
 must(e['run_id']==r['id'] and e['attempt']==1 and e['before']==g['a'] and e['after']==r['head_sha'] and re.fullmatch('[a-f0-9]{40}',e['after']) and e['before']!=e['after'],'wrong edge')
 must(e['parents']==([g['a'],g['merge_parent']] if g.get('merge_parent') else [g['a']]),'wrong parents')
 return 'ELIGIBLE_EDGE_ONLY'
def marker_delta(old,new,trees,blobs):
 def indexed(tree):
  if tree is None:return {}
  t=trees[tree]
  must(t['truncated'] is False and t['sha']==tree,'incomplete tree')
  items=t['tree'];d={v['path']:(v['mode'],v['type'],v['sha']) for v in items}
  must(len(d)==len(items) and all('/' not in n and n not in ('.','..','') for n in d),'invalid direct tree')
  return d
 for i,name in enumerate(M.split('/')):
  a,b=indexed(old),indexed(new);x=a.pop(name,None);y=b.pop(name,None)
  must(a==b and y is not None,'not marker only')
  if i<2:
   must(y[:2]==('040000','tree') and (x is None or x[:2]==('040000','tree')),'not a directory')
   old,new=x[2] if x else None,y[2]
  else:
   must(x is None and y[:2]==('100644','blob') and blobs[y[2]]==BYTES,'bad marker')
 return 'EXACT_MARKER_ONLY'
