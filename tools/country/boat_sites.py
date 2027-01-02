import subprocess,json,sys,math
from pathlib import Path
import numpy as np
from collections import defaultdict,Counter
rev='b64759358e76a448eb40542ea690805cde18fb3a'
folder='docs/design/world/codex/'
def asset(path):
 return subprocess.check_output(['git','-c','gc.auto=0','show',f'{rev}:{folder}'+path])
def records():
 names=subprocess.check_output(['git','-c','gc.auto=0','-c','core.quotepath=false','ls-tree','-r','--name-only',rev,folder]).decode().splitlines()
 p=subprocess.Popen(['git','-c','gc.auto=0','cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
 try:
  for name in sorted(n for n in names if n.endswith('/小物件.geojson')):
   p.stdin.write((rev+':'+name+'\n').encode());p.stdin.flush()
   n=int(p.stdout.readline().split()[2])
   rows=json.loads(p.stdout.read(n))['features'];p.stdout.read(1)
   yield name[len(folder):].rsplit('/',1)[0],rows
 finally:
  p.stdin.close();p.wait()
boats=set('boat rowboat trawler sailer dhow yakata swanboat raftboat boat_rib hull ferryboat_s ferryboat tug fireboat lifeboat barge logbarge cargoship'.split())
untouched=set('coaster bulker reefer dinghy raft raft_w rafted punt lighter wreck boat_flip boat_dry outrig waterbus'.split())
def collect(data):
 sites=defaultdict(list)
 for key,rows in data.items():
  for i,r in enumerate(rows):
   p=r['properties'];k=p['kind'];x,z=r['geometry']['coordinates']
   if k in boats|untouched:sites[x,z,k].append([key,i,p])
 return sites
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
import io
from PIL import Image
def height(grid,points):
 return map_coordinates(grid,np.atleast_2d(points).T[::-1]/6.-.5,order=1,mode='nearest')
def grid(k):
 return np.asarray(Image.open(io.BytesIO(asset('城外/全图/'+k+'高度图_16位.png'))),float)/50.-200.
import crossings as terrain
import shapely as sh
import places,csv
GAME=Path('game')
OUT=GAME/'terrain/boats'
REPORT=Path('docs/design/godot3d/homes/boats/sites')

def design(k,t):
 if k=='boat':
  if t in ['灯河港','极光湾','盐湾']:return t
  if t in ['热带岛屿','椰影岛','贝壳岛']:return '热带岛屿'
  if t in ['湖尾村','桥头村','沙漠绿洲','渡口村']:return '湖尾村'
  return '海边小镇'
 if k=='rowboat':return t if t in ['千层湾','灯河港','樱花小镇','湖尾村'] else '小叶镇_划桨'
 if k=='trawler':return '极光湾' if t=='极光湾' else '北角渔港'
 if k=='sailer':return t if t in ['旧城区','盐湾'] else '风渡村'
 if k=='ferryboat_s':return '星川' if t=='星川' else '共用_小渡轮'
 return dict(dhow='盐湾',yakata='樱花小镇',swanboat='小叶镇_天鹅',raftboat='渡口村',
             boat_rib='西湾村',hull='西湾村',ferryboat='共用_渡轮',tug='共用_拖船',
             fireboat='共用_消防船',lifeboat='共用_救援船',barge='共用_驳船',
             logbarge='共用_驳船',cargoship='共用_货轮').get(k)
def build(data,sites,dem,water):
 models={d['船']:d for d in json.loads(asset('共用/船/模型/船.json'))}
 anchors=[(f['geometry']['coordinates'],key.split('/')[0])for key,rows in data.items() if not key.startswith('城外/') for f in rows]
 tree=cKDTree([r[0] for r in anchors])
 terrain.dem=dem
 pts=np.asarray([p[:2] for p in sites])
 grounds=terrain.terrain(pts)
 wet=height(water,pts)
 out={}
 for i,((x,z,k),src) in enumerate(sites.items(),1):
  ((key,n,p),)=src
  t=key.split('/')[0]
  if t=='城外':t=anchors[tree.query([x,z])[1]][1]
  alias=design(k,t)
  skip='对照表保留或未指定' if not alias else ''
  if (x,z)==(20603.2,13484.8):skip='与潮见村重复，角度比例一致、相距0.05米'
  if t=='海边小镇' and k=='boat' and x in (6735.6,6245.63):skip='原翻船'
  if i==323:skip="教学船保留原儿童梯、船舵、甲板和入口"
  if i in [261,262,263,301,306]:skip='docks.skiff 倒扣在岸上'
  if i in [396,407,441]:skip='保留不完美设计，分别为修理龙骨、岸桩系绳、鸟巢'
  m=next((name for name in models if alias and name.startswith(alias)),None)
  assert m or skip
  land=float(grounds[i-1]);sea=max(0.,float(wet[i-1]))
  dry=k in ('hull','boat_rib') or land>=sea
  if t=='小叶镇' and k in ('rowboat','swanboat'):dry=False;sea=47.0888  # 云影湖 uses local water, missing from the world raster.
  if i==225:assert (x,z,k)==(11130.6,10331,'ferryboat') and not skip
  if i==248:assert t=='星川' and k=='ferryboat_s' and not skip
  if i==210:land=1.55  # 船台
  if i==363:land=1.55;dry=True  # Timber surface in breeze/streets
  if i==390:land=1.9995
  if i==391:land=3.5873
  y=land+models[m]['吃水'] if dry and m else sea
  out[i]=dict(id=i,model=m,x=x,y=round(y,4),z=z,yaw=-p.get('angle',0.),dry=dry,town=t,kind=k,
              source=key,index=n,scale=p.get('scale',1),ground=round(land,4),water=round(sea,4),skip=skip)
 return out
def save(out):
 OUT.mkdir(parents=True,exist_ok=True)
 # Preserve the source position during the old mesh lookup.
 out={**out,248:dict(out[248],x=24819.9,z=10408.9)}
 rows=[list(d.values())[:9] for d in out.values()if not d['skip']]
 (OUT/'moorings.json').write_text('[\n'+',\n'.join(json.dumps(r,ensure_ascii=False,separators=(',',':')) for r in rows)+'\n]\n', encoding='utf8',newline='\n')
 print('moorings',len(rows),'dry',sum(r[6] for r in rows))
import mesh,reg_port,coast_port,things,docks,desert_props,villages14_props
from random import Random
def templates(rows,dims):
 pieces=[]
 for r in rows:
  k,t,x,z,s,a=(r[q] for q in ('kind','town','x','z','scale','yaw'))
  if r['id']==225:x,z=11134.,10300.  # First bake predated the vehicle berth
  f=mesh.Frame(x,z,0,-a,'Paint')
  mesh.groups.clear()
  if t=='贝壳岛':continue
  elif t=='沙漠绿洲':desert_props.fixture({'kind':k,'scale':s},f)
  elif t=='小叶镇':things.fixture({'kind':k,'scale':s},f)
  elif t in ('桥头村','湖尾村','渡口村'):
   if k=='raftboat':docks.ferry(f)
   elif k=='rowboat':docks.skiff(f,4.6,1.7,True,'abcdef')
   else:docks.skiff(f,10.8*s,3.3*s,False,'abcdef')
  elif k=='raftboat':villages14_props.harvest(f,k,s,Random(1))
  elif k=='hull':
   f=reg_port._Marine(x,z,0,-a,'Props')
   reg_port._ribs(f,s,lambda x,z:0,t=='灯河港' and z>13300)
  else:
   w,d=[v*s for v in dims[k][2:4]]
   if t=='海边小镇':coast_port._boat(f,k,w,d,'abcdef')
   elif k in ('cargoship','barge'):
    import _reg_docks
    _reg_docks.freight(f,k,w,d)
   elif k=='rowboat' or (k=='boat' and w<=7.7):reg_port._canoe(f,'rowboat',w,d,'abcdef')
   else:reg_port._ship(f,k,w,d,'abcdef')
  v=np.vstack([np.asarray(tris,dtype='f')[:,:3]for tris in mesh.groups.values()if tris])
  pieces.append((r['id'],v))
  mesh.collision.clear()
 if not pieces:return None
 arr=np.concatenate([a for i,a in pieces])
 return np.repeat([i for i,a in pieces],[len(a) for i,a in pieces]),arr,cKDTree(arr[:,:,:2].reshape(-1,6))
def sources():
 for p in [*sorted((GAME/'town').glob('*/earth.json')),*sorted((GAME/'wheat').glob('*/village.json')),GAME/'shell/island.json']:
  info=places.read_json(p)
  loc=info.get('place','贝壳岛')
  yield loc,p,info
def batches(p,info):
 for name,path,rows,head in places.sources(p,info):
  if name not in ('streets','fixtures','island','village'):continue
  with path.open('rb')as fp:
   for j in range(head):places.read(fp,False)
   for mat,owner in rows:
    adr=path.relative_to(GAME).as_posix(),fp.tell()
    if mat not in ('Paint','Props','Timber','Waterside','Ferry','Iron','Shipboard','PorchLight','Stone','Window','Windows','Stonework')and head!=3:
     for j in range(3+(not head)):places.read(fp,False)
     continue
    vertices=places.read(fp).reshape(-1,3,3)
    for j in range(2+(not head)):places.read(fp,False)
    yield mat,adr,vertices
def matches(out,dims):
 channel=defaultdict(list)
 for i,r in out.items():
  if r['source'].startswith('城外/'):continue
  if not r['skip'] or i==270:channel[r['town']].append(r)
 for town,p,info in sources():
  if town not in channel:continue
  local=channel[town]
  if town=='贝壳岛':continue
  ids,v,tree=templates(local,dims)
  site=cKDTree([[r['x'],r['z']]for r in local])
  for mat,adr,g in batches(p,info):
   pts=g[:,:,[0,2]]
   ctr=pts[:,0]
   if not np.all((ctr.min(axis=0)<=site.maxes+60.)&(ctr.max(axis=0)>=site.mins-60.)):continue
   idx=np.where(np.isfinite(site.query(ctr,distance_upper_bound=60.)[0]))[0]
   if not len(idx):continue
   a,b=tree.query(pts[idx].reshape(-1,6),distance_upper_bound=.0001)
   hit=np.where(np.isfinite(a))[0]
   if not len(hit):continue
   ii=b[hit];ii0=idx[hit]
   yield mat,adr,len(g),ii0,ids[ii],g[ii0,0,1]-v[ii,0,2],g
def cutmap(out,dims):
 # Match all three XZ corners against the original craft templates. This
 # leaves piers, ropes, quays and unrelated boats even in shared batches.
 removed=Counter()
 registry={}
 def add(adr,i,g,idx):
  if adr not in registry:registry[adr]=[g,np.zeros(len(g),'i')]
  used=registry[adr][1]
  assert not np.any(used[idx])
  used[idx]=int(i)
  removed[int(i)]+=len(idx)
 for mat,adr,n,idx,ids,dy,g in matches(out,dims):
  for i in set(ids):
   r=out[i]
   hits=idx[ids==i]
   if r['kind']=='hull':
    # Rib bracing is graded before extrusion. The deck, beams and rails
    # of the hull were emitted as a single continuous run before splitting.
    c,s=math.cos(r['yaw']),math.sin(r['yaw'])
    local=(g[:,:,[0,2]]-[r['x'],r['z']])@np.array([[c,s],[-s,c]])
    inside=np.all(np.abs(local)<np.array([11.9,3.75])*r['scale']+.24,axis=(1,2))
    a,b=int(hits[0]),int(hits[-1])
    assert inside[a:b+1].all(),(i,a,b)
    while a and inside[a-1]:a-=1
    while b+1<n and inside[b+1]:b+=1
    hits=np.arange(a,b+1)
   add(adr,i,g,hits)
 # The new car berth supersedes the two mooring lines on the old
 # passenger pier. Keep both quay bollards, the pier and other boats.
 p=GAME/'town/oldcity/earth.json'
 for mat,adr,g in batches(p,places.read_json(p)):
  if mat not in ('Iron','Timber'):continue
  for x,x2 in [(11148.2,11149.9),(11119.8,11118.1)]:
   lo,hi=sorted((x,x2))
   if mat=='Iron':lo=hi=x
   mask=np.all((g[:,:,0]>lo-.205)&(g[:,:,0]<hi+.205)&
               (g[:,:,2]>=(10299.9 if mat=='Iron'else 10294.25))&(g[:,:,2]<10300.06),axis=1)
   if not mask.any():continue
   idx=np.flatnonzero(mask)
   assert len(idx)==(24 if mat=='Iron' else 105)
   add(adr,225,g,idx)
 assert removed[225]==1671+258 and removed[248]==1371
 # The only island ferry uses an older single-mesh prefab. Its hull,
 # mast and railings form one uninterrupted block of 3050 triangles.
 r=out[398]
 assert r['town']=='贝壳岛' and r['kind']=='ferryboat_s'
 p=GAME/'shell/island.json'
 for mat,adr,g in batches(p,places.read_json(p)):
  if mat!='objects163_437':continue
  idx=np.where(np.all(np.abs(g[:,:,[0,2]]-[r['x'],r['z']])<5.2,axis=(1,2)))[0]
  assert len(idx)==3050 and idx[-1]-idx[0]==3049
  add(adr,398,g,idx)
 rural=defaultdict(list)
 f=GAME/'terrain/crossings'
 current=defaultdict(list)
 with (f/'pages.bin').open('rb') as fp:
  for page,(start,n) in places.read_json(f/'index.json')['pages'].items():
   fp.seek(start)
   for k,rows in json.loads(fp.read(n)).items():
    if k in boats:current[page].extend([[k,p[0],p[2]] for p in rows])
 for i,r in out.items():
  if r['skip']:continue
  if r['source'].startswith('城外/'):
   x,z=r['x'],r['z']
   rural[f'{int(x//256)}_{int(z//256)}'].append([r['kind'],x,z])
  else:assert i in removed,(i,r)
 assert current.keys()==rural.keys()
 for page,found in current.items():assert sorted(found)==sorted(rural[page])
 index=defaultdict(dict)
 for (path,offset),(g,used) in registry.items():
  ends=np.flatnonzero(np.diff(np.r_[False,used!=0,False])).reshape(-1,2)
  index[path][offset]=[len(g),ends.ravel().tolist()]
 for i,n in removed.items():
  if out[i]['kind']=='hull':print('hull',i,n)
 print('retire',len(removed),len(registry),sum(removed.values()))
 (OUT/'legacy.json').write_text(json.dumps([index,rural],separators=(',',':'))+'\n',encoding='utf8',newline='\n')
 return removed
import struct
def hull(name,fold):
 # Read just the authored close-tier vertices, including movable gear
 # in its neutral pose. The supplied GLBs use pivots, without scale.
 b=asset('共用/船/模型/'+name+'.glb')
 n=struct.unpack_from('<I',b,12)[0]
 info=json.loads(b[20:20+n])
 block=b[28+n:]
 near=next(node for node in info['nodes'] if node['name']=='近')
 pieces=[]
 for i in near['children']:
  node=info['nodes'][i]
  assert not {'rotation','matrix','scale','children'}&node.keys(),node
  for p in info['meshes'][node['mesh']]['primitives']:
   acc=info['accessors'][p['attributes']['POSITION']]
   view=info['bufferViews'][acc['bufferView']]
   assert 'byteStride' not in view and acc['componentType']==5126
   pts=np.frombuffer(block,'<f4',count=acc['count']*3,offset=view.get('byteOffset',0)+acc.get('byteOffset',0)).reshape(-1,3)
   if fold and node["name"].startswith("桨_"):
    from scipy.spatial.transform import Rotation
    side=np.sign(node["translation"][2])
    pts=Rotation.from_euler("xy",[-side*.295,-side*1.49]).apply(pts)
   pieces.append(pts+node.get('translation',[0,0,0]))
 v=np.vstack(pieces)
 if name=='渡口村_竹排':v=v[np.max(np.abs(v[:,[0,2]]),axis=1)<5.]
 return v
def footprints(out,dims):
 raw={}
 for d in out.values():
  if d['skip'] and d['id']==270:continue
  if d['skip']:
   old=dims.get(d['kind'])
   if not old:continue
   w,z=np.array(old[2:4])*d['scale']*.5
   pts=np.array([[-w,-z],[w,-z],[w,z],[-w,z]])
  else:
   name=d['model']
   code=(name,d['id'] in [14,17,18,83,114,118,205,206,207,208,246,251,252,253,254,255,267,284,285,288,387])
   if code not in raw:raw[code]=hull(*code)
   pts=raw[code][:,[0,2]]
  c,s=math.cos(d['yaw']),math.sin(d['yaw'])
  xy=pts@np.array([[c,-s],[s,c]])+[d['x'],d['z']]
  yield d,sh.MultiPoint(xy).convex_hull
def risks(out,dims):
 lines=[]
 seen=[]
 tags=[]
 def geo(key):
  return json.loads(asset(key+'.geojson'))['features']
 def group(kind,bodies):
  bodies=list(bodies)
  if bodies:tags.append((kind,sh.STRtree([sh.make_valid(g) for g in bodies])))
 under='城外/全图/'
 group('桥轴',(sh.geometry.shape(v['geometry']) for v in geo(under+'桥和隧道')if v['properties']['kind']=='bridge'))
 group('陆地',(sh.geometry.shape(v['geometry']) for v in geo(under+'海岸线')))
 docks=[]
 for region in sorted({d['source'] for d in out.values() if not d['skip']}):
  for v in geo(region+'/地块'):
   if v['properties']['kind'] in ['pier','quay','deck','platform']:docks.append(sh.geometry.shape(v['geometry']))
 group('码头或平台',docks)
 for d,shape in footprints(out,dims):
  i=d['id']
  def flag(tag,other,area,where):
   lines.append([i,d['town'],d['x'],d['z'],d['kind'],tag,other,round(area,3),round(where.x,2),round(where.y,2)])
  if not d['skip']:
   for name,tree in tags:
    if name=='陆地' and (d['dry'] or d['y']>0):continue
    for j in tree.query(shape,predicate='intersects'):
     shared=sh.intersection(shape,tree.geometries[j])
     area=shared.length if name=='桥轴' else shared.area
     if area>.005:flag(name,'',area,shared.centroid)
  for other,near in seen:
   if d['skip'] and other['skip']:continue
   if not shape.intersects(near):continue
   shared=near.intersection(shape)
   if shared.area>.005:flag('船',other['id'],shared.area,shared.centroid)
  seen.append((d,shape))
 return sorted(lines)
def report(out,removed,lines):
 REPORT.mkdir(parents=True,exist_ok=True)
 with (REPORT/'sites.csv').open('w',encoding='utf-8-sig',newline='')as fp:
  writer=csv.writer(fp,lineterminator='\n')
  writer.writerow(['编号','来源','索引从0起','地区','种类','X','Z','原方向弧度','原比例','模型','Y','yaw','上岸','原件撤除三角数或实例','说明'])
  for i,d in out.items():
   active=not d['skip']
   writer.writerow([i,d['source'],d['index'],d['town'],d['kind'],d['x'],d['z'],-d['yaw'],d['scale'],d['model'] if active else '',d['y'] if active else '',d['yaw'] if active else '',d['dry'] if active else '',removed.get(i,'实例' if active else ''),d['skip']])
 with (REPORT/'clearance.csv').open('w',encoding='utf-8-sig',newline='')as fp:
  writer=csv.writer(fp,lineterminator='\n')
  writer.writerow(['编号','地区','X','Z','种类','投影重叠类型','另一编号','重合平方米或桥轴长度','重合中心X','重合中心Z'])
  writer.writerows(lines)
 print('risks',Counter(row[5]for row in lines))
if __name__=='__main__':
 db=dict(records())
 sites=collect(db)
 assert len(sites)==441
 out=build(db,sites,grid(''),grid('水面'))
 dims=json.loads(asset('共用/小物件名称和大小.json'))['物件']
 save(out)
 removed=cutmap(out,dims)
 report(out,removed,risks(out,dims))
