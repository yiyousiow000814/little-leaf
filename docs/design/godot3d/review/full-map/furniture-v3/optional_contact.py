#!/usr/bin/env python3
"""Static exact-current-mesh tabletop and crossing diagnostic (no engine or game writes)."""
from pathlib import Path
import json,hashlib,zlib,struct,math,functools,collections,numpy as np
R=Path(__file__).resolve().parent
OLD=Path('/tmp/ll-westbay-11470-20270102')
CAND=OLD/'b58-candidate/game'
ORIG=OLD/'b58-runtime/game'
MESH=Path('/workspace/scratch/6cfb791ccd66/ll-b21-20270102/visual-harness/game/town/furnish')
L=json.loads((R/'placement-ledger.json').read_text())
selected=[r for r in L['author_deltas'] if r['scope']=='OTHER_EXACT_AUTHOR_DELTA' and r['status']=='READY_EXISTING_MODEL']
assert len(selected)==13
def oid(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def check(path,sha):
 h=hashlib.sha1(f'blob {path.stat().st_size}\0'.encode())
 with path.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 assert h.hexdigest()==sha,(path,h.hexdigest(),sha)
 return path
locks={
 'catalog.json':'bf1abddd5d6f2fee1031d3087a0146e141b558d7','leaf.bin':'5f6635ae584d5708b23eee166da36fb3b70472ea','leaf.json':'c1946a70ead875d208a369a63647fe52685a4749','luoyu.bin':'3bec05f3087a931a1ccbab2bcba128e1dd354b5d','luoyu.json':'bccef5d5a2a4b8f4f5ef3e11c4d9877b93474a10','meshes.bin':'32b129fe3babb776066a76ab1bb2e2d6a87869f7','meshes1.bin':'60d155efaa54906042d1748697b25ef17ff11886','meshes2.bin':'8daeb63c2119431c48ab8eeaa898bcd45661e7a1','meshes3.bin':'9ed2e334f8ed8c489282ae3147340560adf10ea8','qiaotou.bin':'419020c9bb745a739de5a283a224d91eb792c9c3','qiaotou.json':'4733368a7580b6430a1e6a092777da9943886733','wheat.bin':'c2e4dd6dc8465ae0b0e3cfea49ee0a05cbb54ad6','wheat.json':'e014b3cfc3d7d10d6adf9f98d6c4a8886701d465'}
paths={}
for p,h in locks.items():
 for folder in [CAND/'town/furnish',ORIG/'town/furnish',MESH]:
  f=folder/p
  if not f.exists():continue
  try:paths[p]=check(f,h);break
  except AssertionError:continue
 assert p in paths,(p,h)
catalog=json.loads(paths['catalog.json'].read_bytes())
banks={}
for bank,info in L['inputs'].items():
 b=check(CAND/'terrain/rooms/decor'/f'{bank}.bin',info['blob']).read_bytes();n=int.from_bytes(b[:4],'little');banks[bank]=(json.loads(b[4:4+n]),b[4+n:])
def rd(raw,span):
 a,n,l=span;b=zlib.decompress(raw[a:a+n]);assert len(b)==l;return b
@functools.lru_cache(None)
def authorparts(key):
 b=(R/'optional-author'/(key+'.glb')).read_bytes();n=int.from_bytes(b[12:16],'little');j=json.loads(b[20:20+n]);base=28+n
 assert all(set(x)<= {'children','name','mesh'} for x in j['nodes'])
 def view(i):
  s=j['bufferViews'][i];o=base+s.get('byteOffset',0);return b[o:o+s['byteLength']]
 def data(i):
  a=j['accessors'][i]; assert not a.get('byteOffset')
  w={'VEC3':12,'VEC2':8,'SCALAR':2}[a['type']]
  return view(a['bufferView'])[:w*a['count']]
 out=[]
 for mesh in j['meshes']:
  for prim in mesh['primitives']:
   attrs=prim['attributes'];mat=j['materials'][prim['material']];pbr=mat['pbrMetallicRoughness'];name=mat['name']
   assert j['accessors'][prim['indices']]['componentType']==5123 and not name.startswith('换图_')
   idx=np.frombuffer(data(prim['indices']),'<u2').reshape(-1,3)[:,::-1].astype('<i4').tobytes()
   color=b''
   if 'COLOR_0' in attrs:
    v=np.frombuffer(data(attrs['COLOR_0']),'<f4').reshape(-1,3)
    color=np.column_stack((v,np.ones(len(v),'<f4'))).tobytes()
   tex=[]
   if 'baseColorTexture' in pbr:tex.append(view(j['images'][j['textures'][pbr['baseColorTexture']['index']]['source']]['bufferView']))
   out.append(([name,pbr['roughnessFactor'],pbr['metallicFactor'],pbr.get('baseColorFactor',[1]*4)[3]],tex,[data(attrs['POSITION']),data(attrs['NORMAL']),data(attrs['TEXCOORD_0']),color,idx]))
 return oid(b),out
def owner(bank,key):
 m,raw=banks[bank];sha,wanted=authorparts(key);a=m['models'][key]
 if len(a)!=len(wanted):return (False,sha,'part count')
 for i,(p,(meta,tex,streams)) in enumerate(zip(a,wanted)):
  actual_tex=[rd(raw,q) for q in p[4]]
  actual_stream=[rd(raw,q) if q else b'' for q in p[5:10]]
  if p[:4]!=meta or actual_tex!=tex or actual_stream!=streams:
   return (False,sha,f'part {i} differs meta={p[:4]==meta} tex={actual_tex==tex} streams={[x==y for x,y in zip(actual_stream,streams)]}')
 return True,sha,'all original material fields, texture bytes, vertex/normal/UV/color/index streams equal'
@functools.lru_cache(maxsize=64)
def decor(bank,key):
 m,raw=banks[bank];out=[]
 for q in m['models'][key]:
  v=np.frombuffer(rd(raw,q[5]),'<f4').reshape(-1,3);ix=np.frombuffer(rd(raw,q[9]),'<i4').reshape(-1,3);out.append(v[ix])
 return np.concatenate(out)
@functools.lru_cache(maxsize=60)
def furnish(key):
 e=catalog[key];off,n,l=e[:3];path=paths['meshes'+(str(e[7]) if len(e)>7 and e[7] else '')+'.bin']
 with path.open('rb') as f:f.seek(off);b=zlib.decompress(f.read(n))
 assert len(b)==l
 cur=0;out=[]
 while cur<len(b):
  _,nv,ni=struct.unpack_from('<III',b,cur);cur+=12;v=np.frombuffer(b,'<f4',nv*3,cur).reshape(-1,3);cur+=nv*40;ix=np.frombuffer(b,'<i4',ni,cur).reshape(-1,3);cur+=ni*4;out.append(v[ix])
 assert cur==len(b);return np.concatenate(out)
def xf(t,x,y,z,a,sx=1.,sz=1.):
 c,s=math.cos(a),math.sin(a);m=np.array([[c,0,s],[0,1,0],[-s,0,c]])
 return (t*np.array([sx,1.,sz]))@m.T+np.array([x,y,z])
def decor_pose(bank,row):return xf(decor(bank,row[0]),*row[1:4],math.radians(row[4]))
slug={'park':'leaf','mai':'wheat','qiaotou':'qiaotou','luoyu':'luoyu'}
def actual_furn(bank,h):
 district=slug[bank];j=json.loads(paths[district+'.json'].read_bytes());a,n,l=j[h]
 with paths[district+'.bin'].open('rb') as f:f.seek(a);b=zlib.decompress(f.read(n))
 assert len(b)==l;return json.loads(b)[0]
def shape_world(f):
 sx,sz=f[5:7] if len(f)>5 else (1.,1.)
 return xf(furnish(f[0]),*f[1:5],sx,sz)
def wall_boxes(bank,plan):
 m,raw=banks[bank];r=rd(raw,plan['payload']);n=int.from_bytes(r[:4],'little');h=json.loads(r[4:4+n]);p=4+n
 arr=np.frombuffer(r,'<f4',int(h[0][0])*20,p).reshape(-1,20)[:,:12].reshape(-1,3,4)
 v=np.array([[-.5,-.5,-.5],[.5,-.5,-.5],[.5,-.5,.5],[-.5,-.5,.5],[-.5,.5,-.5],[.5,.5,-.5],[.5,.5,.5],[-.5,.5,.5]])
 tri=np.array([[0,1,2],[0,2,3],[4,6,5],[4,7,6],[0,4,5],[0,5,1],[3,2,6],[3,6,7],[0,3,7],[0,7,4],[1,5,6],[1,6,2]])
 for pair in h[1]:
  if len(pair)!=2 or pair[0]!=0:continue
  j=int(pair[1]);M=arr[j];yield f'W{j}:wall_payload_box',(v@M[:,:3].T+M[:,3])[tri]
def bounds(t):return t.min((0,1)),t.max((0,1))
def hit(a,b,margin=0):
 alo,ahi=bounds(a);blo,bhi=bounds(b);return np.all(ahi>=blo-margin) and np.all(bhi>=alo-margin)
def support_points(t):
 v=t.reshape(-1,3);bottom=v[:,1].min()
 # All true bottom-ring/foot vertices plus centre of each bottom face.
 p=v[v[:,1]<=bottom+.0015]
 q=t[np.max(t[:,:,1],axis=1)<=bottom+.0015].mean(1)
 p=np.unique(np.round(np.concatenate([p,q]),5),axis=0)
 return p
def heights_at(t,x,z):
 a=t[:,0,:];b=t[:,1,:];c=t[:,2,:];e=b-a;f=c-a
 den=e[:,0]*f[:,2]-e[:,2]*f[:,0]
 norm=np.linalg.norm(np.cross(e,f),axis=1)
 mask=(np.abs(den)>1e-10)&(np.abs(den)>=.72*norm)
 if not np.any(mask):return np.empty(0)
 a=a[mask];e=e[mask];f=f[mask];den=den[mask]
 dx=x-a[:,0];dz=z-a[:,2]
 u=(dx*f[:,2]-dz*f[:,0])/den;v=(e[:,0]*dz-e[:,2]*dx)/den
 yes=(u>=-1e-5)&(v>=-1e-5)&(u+v<=1.00001)
 return a[yes,1]+u[yes]*e[yes,1]+v[yes]*f[yes,1]
def support(t,neighbors):
 points=support_points(t);bottom=t[:,:,1].min();lo,hi=bounds(t)
 cand=[(k,q) for k,q in neighbors if hit(t,q,.08)]
 hits=[]
 for x,y,z in points:
  a=[]
  for k,q in cand:
   hs=heights_at(q,x,z)
   if len(hs):
    hs=hs[np.abs(hs-y)<=.08]
    if len(hs):a.append((float(y-hs[np.argmin(np.abs(hs-y))]),k))
  if a:hits.append(min(a,key=lambda v:abs(v[0])))
  else:hits.append((None,None))
 gaps=[g for g,k in hits if g is not None]
 return dict(samples=len(points),surfaceMatches=len(gaps),within5mm=sum(abs(x)<=.00501 for x in gaps),minGap=round(min(gaps),6) if gaps else None,maxGap=round(max(gaps),6) if gaps else None,ownerCounts=dict(collections.Counter(k for g,k in hits if k)),uncovered=len(points)-len(gaps))
def crossing(t1,t2):
 # Noncoplanar edge/triangle intersections, report actual intersection heights.
 lo=t2.min(1);hi=t2.max(1);out=[]
 def edge(p,q,t):
  d=q-p;e=t[1]-t[0];f=t[2]-t[0];h=np.cross(d,f);det=e@h
  if abs(det)<1e-11:return None
  inv=1./det;s=p-t[0];u=inv*(s@h)
  if u< -1e-7 or u>1+1e-7:return None
  h2=np.cross(s,e);v=inv*(d@h2);k=inv*(f@h2)
  if v< -1e-7 or u+v>1+1e-7 or not -1e-7<=k<=1+1e-7:return None
  return float((p+d*k)[1])
 for t in t1:
  cand=np.where(np.all(hi>=t.min(0)-1e-6,axis=1)&np.all(lo<=t.max(0)+1e-6,axis=1))[0]
  for n in cand:
   u=t2[n];y=[edge(t[j],t[(j+1)%3],u) for j in range(3)]+[edge(u[j],u[(j+1)%3],t) for j in range(3)]
   heights=[x for x in y if x is not None]
   if heights:out.append(max(heights))
 return out
results=[]
for row in selected:
 bank,h,i=row['bank'],row['id'],row['index'];plan=banks[bank][0]['plans'][h]
 assert plan['items'][i]==row['oldRuntime'];assert not row['oldRuntime'][6] and not row['newRuntime'][6]
 verified,sourcehash,own=owner(bank,row['newRuntime'][0])
 old=decor_pose(bank,row['oldRuntime']);new=decor_pose(bank,row['newRuntime'])
 # Current exact packed furniture, with previous runtime removals respected. Compare
 # proposed optional rows together within a house (no sequential false collisions).
 moves={r['index']:r['newRuntime'] for r in selected if r['bank']==bank and r['id']==h}
 for tv in L['B58']:
  if tv['bank']==bank and tv['id']==h:moves[tv['index']]=tv['newRuntime']
 others_old=[];others_new=[];unknown=[]
 for j,f in enumerate(actual_furn(bank,h)):
  if any(math.dist(f[1:4],v)<.01 for v in plan['replace']):continue
  if f[0] not in catalog:
   if math.dist([f[1],f[2],f[3]],new.mean((0,1)))<2.5:unknown.append((j,f))
   continue
  q=shape_world(f);k=f'F{j}:{f[0]}';others_old.append((k,q));others_new.append((k,q))
 for j,r in enumerate(plan['items']):
  if j==i:continue
  k=f'D{j}:{r[0]}';others_old.append((k,decor_pose(bank,r)))
  nr=moves.get(j,r);others_new.append((f'D{j}:{nr[0]}',decor_pose(bank,nr)))
 for k,q in wall_boxes(bank,plan):others_old.append((k,q));others_new.append((k,q))
 so=support(old,others_old);sn=support(new,others_new)
 def cross(t,nn):
  bottom=float(t[:,:,1].min());hits=[]
  for k,q in nn:
   if not hit(t,q,1e-6):continue
   cc=crossing(t,q)
   if cc:
    hard=sum(y>bottom+.00501 for y in cc)
    hits.append(dict(owner=k,pairs=len(cc),aboveBottom5mm=hard,maxIntersectionY=round(max(cc),6)))
  return hits
 co=cross(old,others_old);cn=cross(new,others_new)
 oldhard={c['owner']:c['aboveBottom5mm'] for c in co};newhard=[c for c in cn if c['aboveBottom5mm']>oldhard.get(c['owner'],0)]
 print(bank,h,i,row['newRuntime'][0], 'owner',verified,'support',sn,'new_hard',newhard,'unknown',len(unknown),flush=True)
 results.append(dict(bank=bank,id=h,index=i,key=row['newRuntime'][0],sourceOwnerVerified=verified,sourceSha=sourcehash,ownerDetail=own,oldSupport=so,newSupport=sn,oldCross=co,newCross=cn,newHard=newhard,unmappedNearby=unknown))
(R/'optional-contact-results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n')
print('CONTACT_DIAGNOSTIC_ROWS',len(results))
