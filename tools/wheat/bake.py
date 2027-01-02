"""Build the exterior from the unmodified Maiqiu package, Python 3 + Shapely 2.1."""
import io,sys,json,hashlib,random,zipfile,csv
from pathlib import Path
from math import *
from collections import Counter
import numpy as np
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.spatial import cKDTree
from PIL import Image,ImageDraw
import shapely as sh
from shapely.geometry import box,shape,Point,LineString,Polygon
root=Path(__file__).resolve().parents[2]
sys.path.insert(1,str(root/'tools/shell'))
from mesh import Frame,write_geometry,groups,collision,shade,emit
import rail,mill
R=random.Random(740)
out=root/'game/wheat'
source=Path(sys.argv[1])
refresh='--full' in sys.argv
if refresh:
 assert source.is_dir()
 commit_arg=sys.argv[sys.argv.index('--full')+1]
 assert len(commit_arg)==40 and all(c in '0123456789abcdef' for c in commit_arg)
if source.is_dir():
 import survey
 (region,slug,place,commit,X,right,Y,bottom),files,design_hash=survey.load(source)
 sha=None
else:
 sha=hashlib.sha256(source.read_bytes()).hexdigest()
 region,slug,place,commit,X,right,Y,bottom=json.loads(Path(__file__).with_name('regions.json').read_text('utf8'))[sha]
authored=source.is_dir() and ((source/'房子设计/房子/麦丘.json').exists() or (source/'房子'/(source.name+'.json')).exists())
W,H=right-X,bottom-Y
if region>1:
 out=out/slug
 out.mkdir(exist_ok=True)
meta=dict(commit=commit,source=sha,trees=[],lights=[],anchors={},shots={},place=place)
area=box(X,Y,X+W,Y+H)
meta.update(origin=[X,Y],size=[W,H])
if sha:
 with zipfile.ZipFile(source) as zf:
  files={Path(k).name:zf.read(k) for k in zf.namelist() if k.endswith(('.json','.geojson','.png','.csv'))}
files['bounds']=area.bounds
def features(name):
 if name+'.geojson' not in files:return
 for f in json.loads(files[name+'.geojson'])['features']:
  geom=shape(f['geometry'])
  if not geom.is_valid:geom=geom.buffer(0)
  yield f['properties'],geom
houses=list(features('房子'))
district=[p['id'] for p,g in houses if p.get('place')==place]
assert district and len(set(district))==len(district)
meta['district']=district
levels={k:v for k,*v in json.loads(files['房子高度.json'])['房子']}
objects=list(features('小物件'))
plots=list(features('地块'))
extra=json.loads(files['新平面.json'])['加地'] if region==1 else []
for a in extra:
 ref=Polygon(a['边'])
 p,g=min(((p,g) for p,g in plots if p['kind']=='wheat'),key=lambda item:ref.symmetric_difference(item[1]).area)
 assert ref.symmetric_difference(g).area<5 and 'label' not in p
 p['label']=a['名字']
lines=list(features('线状物'))
paves=list(features('路面'))
terrain=np.asarray(Image.open(io.BytesIO(files['高度图_16位.png']))).astype(float)/50-200
yy,xx=np.mgrid[Y:Y+H+1,X:X+W+1]
original=map_coordinates(terrain,[(yy-Y-3)/6,(xx-X-3)/6],order=3,mode='nearest')
surface=original.copy()
def fit(g,level,reach):
 a,b,c,d=g.bounds
 sl=np.s_[max(0,floor(b-Y-reach)):ceil(d-Y+reach+1), max(0,floor(a-X-reach)):ceil(c-X+reach+1)]
 dist=sh.distance(sh.points(xx[sl],yy[sl]),g)
 t=np.clip((dist-.62)/reach,0,1)
 surface[sl]=level+(surface[sl]-level)*t*t*(3-2*t)
for p,g in houses:
 if p['kind']!='footbridge':fit(g,levels[p['id']][0]-.14,3.4)
roads=json.loads(files['道路高度.json'])['道路']
samples=[];paths=[];highways=[]
for p in roads:
 v=np.array(p['线形'])
 if len(v)<2 or not area.intersects(LineString(v[:,:2])):continue
 if p['种类'] in ('track','path','trail'):paths.append((p,LineString(v[:,:2]).intersection(area)))
 if p['种类']=='hw':highways.append(LineString(v[:,:2]))
 for a,b in zip(v,v[1:]):
  if not area.buffer(25).intersects(LineString([a[:2],b[:2]])):continue
  for x,y,h in np.linspace(a,b,ceil(np.linalg.norm(a[:2]-b[:2])*3)+1):
   samples.append((x,y,h,p['宽']*.5+p['人行道宽']))
grid=np.asarray(samples)
meta['road_count']=len(list(features('道路')))
meta['paving_count']=len(paves)
meta['plot_count']=len(plots)
# Include short paths which only have a 2D centerline.
if region>1:
 paths=[({'宽':p['width']},g.intersection(area)) for p,g in features('道路') if p['kind'] in ('track','path','trail')]
dist,idx=cKDTree(grid[:,:2]).query(np.stack([xx,yy],axis=-1))
weight=np.clip((dist-grid[idx,3]-.22)/3.6,0,1)
weight=weight**2*(3-2*weight)
level=gaussian_filter(grid[idx,2],1.15)
surface=surface*weight+(level-.071)*(1-weight)
# The road is pinned at surveyed elevation. Transfer a large uphill change
# to the house and its yard rather than letting it form a bank at the door.
# Keep the original heights in the handoff for survey comparisons.
survey_levels={str(k):row.copy() for k,row in levels.items()}
frontages={}
walks=[g for p,g in paves if p['material']!='步道红砖']
walk_tree=sh.STRtree(walks)
for p,g in houses:
 if authored or not p.get('door') or p['kind'] not in ('house','cabin'):continue
 k=p['id']
 if k in (2001,11059):continue  # ferry waiting room and shop have their own stairs
 door=Point(*p['door'])
 line=sh.shortest_line(door,walks[walk_tree.nearest(door)])
 if line.length>6.:continue
 pt=line.coords[-1]
 i,j=round(pt[0]-X),round(pt[1]-Y)
 if not (0<=i<W and 0<=j<H):continue
 high=float(level[j,i])
 rise=high-levels[k][0]
 if source.is_dir() and region==6 and k in (11220,11221,11223,11224,11225,11226):
  # Six riverbank homes are 2-3 m above the road less than a metre
  # from their doors. Lower the whole slab, not the public footway.
  hw=min((LineString(a['线形']) for a in roads if a['种类']=='hw'),key=door.distance)
  high=hw.interpolate(hw.project(door)).z+.085
 elif rise<.49:continue
 h=round(high+.21,3)
 levels[k][0]=h
 frontages[str(k)]=h
 fit(g,h-.14,4.5)
meta['frontages']=frontages
# The foundation takes precedence right at the wall.
for p,g in houses:
 if p['kind']!='footbridge':fit(g,levels[p['id']][0]-.142,1.37)
surface=gaussian_filter(surface,.54)
import transport
transport.region=region
paved=sh.union_all([g for p,g in paves if p['material']!='步道红砖'])
# At shop 11059 the frontage is above pavement grade. Support it on a
# stone landing instead of pulling up the whole zebra crossing.
for p,g in houses:
 if p['id']!=11059:continue
 m=sh.contains_xy(g.buffer(5.5),xx,yy)&sh.contains_xy(paved.buffer(.45),xx,yy)
 surface[m]=level[m]-.071
# The historic mill is lower than the adjoining lot. Keep its entrance
# level, leaving the change in grade for the stair that follows the side wall.
for p,g in houses:
 if p['id']==1999:
  dx,dy=xx-7401.9,yy-8567.3
  along=.572*dx+.820*dy
  across=-.82*dx+.572*dy
  side=(along>=-5.4)&(along<=5.6)&(across>-.18)&(across<=1.73)
  surface[side]=67.58+np.clip((along[side]-1.41)*.54,0.,2.05)
if region==7:
 # Preserve the road profile through the cut, including both shoulders.
 u=((xx-6006)*9.5+(yy-8889.6)*3.2)/hypot(9.5,3.2)
 v=((yy-8889.6)*9.5-(xx-6006)*3.2)/hypot(9.5,3.2)
 ramp=np.clip((20.-np.abs(u))/6.,0.,1.)*np.clip((13.-np.abs(v))/5.,0.,1.)
 datum=np.interp(u,[-20,-10.2,0,10.1,20],[95,95.5,96.,96.9,97.7])-.071
 surface+=ramp*(datum-surface)
raised_ferry=region==6 and levels.get(2001,[0])[0]>50.
if region==6 and not raised_ferry:
 # A flight across the slope keeps a landing at the waiting-room door.
 local=(xx>=10091)&(xx<=10093)&(yy>=8633)&(yy<=8642)
 profile=47.85+np.clip((8638.54-yy)*.58,0.,2.65)
 surface[local]=np.minimum(profile[local],surface[local])
if source.is_dir() and region==6:
 # Ease the old terrain across the full 12 m highway and both verges
 # instead of leaving an abrupt berm under the lowered households.
 for p,g in houses:
  if p['id'] not in (11220,11221,11223,11224,11225,11226):continue
  fit(g,levels[p['id']][0]-.146,6.5)
 for roadrow in roads:
  if roadrow['种类']!='hw' or roadrow['名字']!='旧城公路':continue
  hw=LineString(roadrow['线形'])
  zone=((yy>8484)&(yy<8538))|((yy>8752)&(yy<8837))
  sel=zone&(xx>=10020)&(xx<=10125)
  pts=sh.points(xx[sel],yy[sel])
  dist=sh.distance(hw,pts)
  at=sh.get_z(sh.line_interpolate_point(hw,sh.line_locate_point(hw,pts)))
  influence=np.clip((11.2-dist)/2.2,0,1)
  influence*=np.maximum(np.clip((27-abs(yy[sel]-8511))/9,0,1),np.clip((42-abs(yy[sel]-8794))/10,0,1))
  surface[sel]+=influence*(at-.071-surface[sel])
surveyed_parking=source.is_dir() and (source.parent/'共用/停车的地方/停车平台'/(source.name+'.json')).exists()
if not surveyed_parking:
 meta['parking_grade']=transport.grade(surface,xx,yy,objects,plots,paved,houses,levels)
if source.is_dir():
 # The outer side of a deep timber porch used to hang over the downhill
 # bank. Seat the whole entry, then ease into the yard beyond it. Never
 # transfer a mound into an adjoining driveway, sidewalk or waterway.
 from doorstep import seat_entries
 vehicles=[g.buffer(3.1) for p,g in objects if p['kind'] in transport.FLEET or p['kind'] in transport.AXLES]
 meta['aprons']=seat_entries(houses,levels,xx,yy,surface,paved,plots,region,vehicles)
if region!=7:rail.grade(files,xx,yy,surface)
water=sh.union_all([g for p,g in plots if p['kind']=='water'])
bed=surface.copy()
if region==7:rail.grade(files,xx,yy,bed)
# Cut the complete width touched by the stair cells, including the
# corners of the 1 m triangulation behind the retaining wall.
if region==1:
 under=(along>=-5.65)&(along<=5.94)&(across>-.87)&(across<2.71)
 bed[under]=np.minimum(bed[under],67.39+np.clip((along[under]-1.57)*.51,0.,1.98))
def cut_stream():
 for g in sh.get_parts(water):
  a,b,c,d=g.bounds
  sl=np.s_[max(0,floor(b-Y-3)):ceil(d-Y+4),max(0,floor(a-X-3)):ceil(c-X+4)]
  dist=sh.distance(sh.points(xx[sl],yy[sl]),g)
  bed[sl]-=.91*np.clip(1.-dist/1.84,0.,1.)**2
cut_stream()
def z(x,y,field=surface):
 u,v=min(W-.0001,max(0,x-X)),min(H-.0001,max(0,y-Y))
 i,j=int(u),int(v);s,t=u-i,v-j
 a=field[j,i]
 return float(a+(field[j,i+1]-a)*s+(field[j+1,i]-a)*t+(field[j+1,i+1]+a-field[j+1,i]-field[j,i+1])*max(s+t-1,0))
import fields
water,water_level=fields.basin(files,water,bed,z,xx,yy,original)
parking=Polygon()
if surveyed_parking:
 import village_grade
 parking=village_grade.setup(source,files,area.bounds,surface,bed,water,paves,plots)
 z.wall_top=village_grade.topo.wall_top
if region==6 and not raised_ferry:
 step=Frame(10092.41,8638.55,48.1,0,'Stone')
 rise=(z(10094.,8633.8)+.179-48.1)/16
 step.b(-.29,1.,-.262,1.95,2.03,.52,'b99e79',True)
 for j in range(16):
  high=rise*(j+1)
  step.b(0,-.145-j*.29,high-.375,1.54,.295,.75,'c5af89',True)
  step.b(.821,-.145-j*.29,1.042,.136,.295,2.924,'af9774',True)
  if j%3==0:step.b(-.704,-.14-j*.29,high+.399,.086,.082,.88,'72503a')
 step.rod((-.704,-.14,rise+.84),(-.704,-4.49,rise*16+.84),.061,'674938')
 # Fan the landing into the surveyed sloping footway. Match its boundary
 # per strip rather than terminating the stone cap on the grass bank.
 for j in range(10):
  y0=8632.61+j*.13
  def join(y):
   x=10094.3-(y-8631.3)*(.2/5.7)
   return x+.018,y,z(x,y)+.183
  a,b=join(y0),join(y0+.13)
  h=48.1+16*rise
  lip=Frame(key='Stone')
  c=(10093.15,y0,h)
  d=(10093.15,y0+.13,h)
  lip.q(c,a,b,d,'c4af8d',True)
  lip.b(10092.395,y0+.065,h-.55,1.51,.13,1.10,'c4af8d',True)
  if j==0:
   lip.q(c,a,(a[0],a[1],a[2]-1.1),(c[0],c[1],h-1.1),'af9573',True)
  if j==9:
   lip.q(d,b,(b[0],b[1],b[2]-1.1),(d[0],d[1],h-1.1),'af9573',True)
 step.b(.841,1.,1.01,.187,2.08,2.94,'b29b76',True)
 step.b(.841,1.,2.482,.24,2.09,.098,'dbc6a1')
land=Image.new('RGB',(W*5,H*5),'#96b662')
draw=ImageDraw.Draw(land)
def fill(g,c):
 for poly in sh.get_parts(g):
  if poly.geom_type!='Polygon' or poly.is_empty:continue
  # Keep interior rings clear, notably the sidewalk around the village
  # and the eight individual plots inside the allotment.
  to_px=lambda ring:[((x-X)*5,(y-Y)*5) for x,y in ring.coords]
  if not poly.interiors:
   draw.polygon(to_px(poly.exterior),fill='#'+c)
  else:
   mask=Image.new('1',land.size,0)
   brush=ImageDraw.Draw(mask)
   brush.polygon(to_px(poly.exterior),fill=1)
   for ring in poly.interiors:brush.polygon(to_px(ring),fill=0)
   land.paste('#'+c,(0,0,*land.size),mask)
def priority(row):
 return {'farm':-2,'lawn':-1,'garden':0,'vegbed':2,'veg':2,'pkwalk':3,'walk':3}.get(row[0]['kind'],1)
for p,g in sorted(plots,key=priority):
 t=p['kind']
 color={'garden':'a4bb72','yard':'c7b580','vegbed':'9c744c','court':'d6ba8c','court_d':'ceac7c','green':'91ad61','water':'958767','farm':'b7b55d','parking':'a49983','park':'8caa61','jgarden':'86a566','veg':'968053'}.get(t)
 if t in ('gravelc','walk','pkwalk','spot'):color='cbb28e'
 color={'terr1':'aeb762','terr2':'b6b660','terr3':'c5bd72','dvc':'bcbaa6','dvf':'b6a584','dve':'ba976c','dvg':'b8aa8d','dvs':'c9b692','dvb':'ba8062','dvd':'918b7f','pkisle':'88ac54','turf':'88ab51','lawn':'9ab565','stall_g':'a6ad81','stall_a':'919087'}.get(t,color)
 if t.startswith('fr_'):color='90aa54'
 color=fields.COLORS.get(t,color)
 if color:fill(g,color)
paths_union=sh.union_all([g.buffer(.5*p['宽'])for p,g in paths])
for p,g in plots:
 if p['kind'] in ('pkisle','turf'):fill(g,dict(pkisle='83a652',turf='92b458')[p['kind']])
fill(paths_union,'ccb284')
print('surface',len(houses),surface.min(),surface.max(),flush=True)
def polygons(seq):
 return sh.union_all([g.buffer(0)for p,g in paves if p['material'] in seq]).simplify(.024,preserve_topology=True)
road=polygons(['巷子','柏油（公路）','平石收边','柏油','石砖'])
walk=polygons(['人行道石板']).difference(road)
hard=road.union(walk)
occupied=sh.union_all([g for p,g in houses])
sh.prepare(hard);sh.prepare(occupied)
foot=polygons(['步道红砖']).difference(hard)
railbed=rail.corridor(files)
protected=sh.union_all([hard,occupied,foot,paths_union,railbed,water,parking]+[g for p,g in plots if p['kind'] not in ('farm','wheat','park','green','lawn','turf')]+[g.buffer(.58) for p,g in objects if p['kind'] in ('bench','lamp','gdoor')])
crop=sh.union_all([g for p,g in plots if p['kind']=='wheat']).difference(protected.buffer(.49))
for p,g in plots:
 if p['kind']=='wheat':fill(g.intersection(crop),R.choice(['d9ae59','dfb95d','e7c373','d5ac52','e2be67']))
# Hide soil directly under the paved meshes on steep slopes.
for source_mask in [hard,foot]:
 sh.prepare(source_mask)
 bed[sh.contains_xy(source_mask,xx,yy)]-=.078
no_grass=sh.union_all([hard,occupied,foot,paths_union,railbed,water,crop,parking]+[g for p,g in plots if p['kind'] not in ('farm','wheat','park','green','garden','lawn','jgarden')]+[g.buffer(1.12) for p,g in objects if p['kind'] not in ('round','orange_t')])
rng=np.random.default_rng(740)
def seeds(mask,spacing):
 sh.prepare(mask)
 pts=np.mgrid[X:X+W:spacing,Y:Y+H:spacing].reshape(2,-1).T
 pts+=rng.uniform(.05,.95,pts.shape)*spacing
 pts=pts[sh.contains_xy(mask,*pts.T)]
 return np.array([(x,z(x,y),y) for x,y in pts],dtype='<f4').reshape(-1,3)
wheat=seeds(crop,1.)
grass=seeds(area.difference(no_grass.buffer(.45)),2.45)
meta['fields']=[dict(area=round(g.area,2),label=p['label'],roots=int(sh.contains_xy(g,wheat[:,0],wheat[:,2]).sum()))for p,g in plots if 'label'in p]
assert all(p['roots'] for p in meta['fields']) and not sh.contains_xy(protected,wheat[:,0],wheat[:,2]).any()
print('fields',len(wheat),len(grass),meta['fields'],flush=True)
drop=sh.union_all([g.buffer(1.96)for p,g in objects if p['kind'] in ('dropk','dropw','tactile','zeb5','zeb6','zeb7','zeb4','zeb8')])
def curb(x,y):return .021+.093*min(1,drop.distance(Point(x,y))/.97)
def layer(x,y):return .069+curb(x,y)
if surveyed_parking:
 pavement=village_grade.levels(objects,road)
 def layer(x,y):
  return float(pavement.walk(np.array([x]),np.array([y]))[0])-z(x,y)
def pave(key,g,tone,rise,solid,on_road=False):
 f=Frame(key=key)
 # Grid cut ensures the tessellation follows the local terrain at bends.
 for poly in sh.get_parts(g):
  if poly.geom_type!='Polygon' or poly.area<.004:continue
  a,b,c,d=poly.bounds
  x,y=np.meshgrid(np.arange(int(a),c),np.arange(int(b),d))
  boxes=sh.box(x.ravel(),y.ravel(),x.ravel()+1,y.ravel()+1)
  sh.prepare(poly)
  bits=sh.intersection(poly,boxes[sh.intersects(poly,boxes)])
  tris=sh.get_parts(sh.constrained_delaunay_triangles(bits))
  if surveyed_parking and (key=='Walk' and rise is layer or on_road):
   v=sh.get_coordinates(tris).reshape(-1,4,2)[:,:3].reshape(-1,2)
   heights=pavement.walk(*v.T) if key=='Walk' else pavement.road(*v.T)+(.008 if key=='Border' else 0.)
   village_grade.streets._geometry(key,np.column_stack([v,heights]).reshape(-1,3,3),tone,solid)
   continue
  for v in sh.get_coordinates(tris).reshape(-1,4,2):
   xyz=[(x,y,z(x,y)+rise(x,y)) for x,y in v[:3]]
   f.tri(*xyz,tone,solid)
for material,name,tone in [('柏油','Highway','989992'),('石砖','Cobbles','ccb592'),('巷子','Cobbles','d4ba93'),('柏油（公路）','Highway','93948d'),('平石收边','Border','e7d4ac')]:
 pave(name,polygons([material]),tone,lambda x,y:.07 if name!='Border' else .078,True,True)
pave('Walk',walk,'e2cfac',layer,True)
pave('Foot',polygons(['步道红砖']).difference(hard),'c48a6a',lambda x,y:.038,False)
if surveyed_parking:meta['path_stairs']=village_grade.path_stairs.build(source,village_grade.topo,hard,village=True)
for p,g in plots:
 if p['kind'] in ('dvf','dvb','dvs'):
  pave('Cobbles',g.difference(hard).difference(parking),dict(dvf='bfae92',dvb='bd825e',dvs='d5bf9e')[p['kind']],lambda x,y:.017,False)
 if p['kind']=='turf':
  pitch=g.buffer(-.72)
  boxline=LineString(pitch.exterior.coords)
  coords=list(boxline.coords)
  for mark in [boxline,pitch.centroid.buffer(2.8).boundary]:
   pave('Paint',mark.buffer(.054),'efedcf',lambda x,y:.038,False)
if region==7:
 # Carry the lane, pedestrian verge and narrow grass shoulders over the
 # cutting. The railway and road keep their independent surveyed heights.
 span=Frame(6006,8889.6,0,atan2(3.2,9.5),'Stone')
 def pier(u,v):
  x,y,_=span.at(u,v)
  return x,y,z(x,y)-.026
 def under(p,d):
  return p[0],p[1],p[2]-d
 concrete=Frame(key='Stone')
 steel=Frame(key='Bridge')
 for j in range(-15,15):
  for side in (-1,1):
   a=pier(j,side*7.4)
   b=pier(j+1,side*7.4)
   concrete.q(a,b,under(b,.87),under(a,.87),'ac9780',True)
   if (-5<=j<9 if side<0 else -11<=j<12):
    def post(u,h):
     x,y,z0=pier(u,side*7.27)
     return x,y,z0+h
    steel.rod(post(j,0),post(j,.92),.068,'4a5150',n=7)
    for h0 in (.45,.9):steel.rod(post(j,h0),post(j+1,h0),.054,'6b5544',n=7)
    steel.rod(post(j,.14),post(j+1,.14),.15,'a1927c',n=6,solid=True)
   for v in (0,1,2,3,4,5,6,7):
    a,b,c,d=[pier(u,side*w) for u,w in ((j,v),(j+1,v),(j+1,min(v+1,7.4)),(j,min(v+1,7.4)))]
    steel.q(a,b,c,d,'a7ad6d',True)
    concrete.q(*[under(p,.85) for p in (a,b,c,d)],'867864',True)
 for side in (-1,1):
  for i in range(-15,15):
   def corner(v):
    # Railway skew relative to the crossing, plus lateral clearance.
    return pier(-.362*v+side*4.52,v)
   a,b=corner(i*.495),corner((i+1)*.495)
   concrete.q(under(a,.78),under(b,.78),under(b,10.8),under(a,10.8),'9c907b',True)
   for v in (-7.32,7.32):
    if i==0:
     x,y,h=corner(v)
     concrete.b(x,y,h-5.35,1.17,1.23,10.12,'b8a68a',True)
kerb=Frame(key='Kerb')
for poly in sh.get_parts(walk):
 if poly.geom_type!='Polygon' or poly.is_empty:continue
 for ring in [poly.exterior,*poly.interiors]:
  coords=list(ring.segmentize(.85).coords)
  for a,b in zip(coords,coords[1:]):
   length=hypot(b[0]-a[0],b[1]-a[1])
   if length<.01:continue
   x,y=a;v,w=b;h=z(*a)+layer(*a);l=z(*b)+layer(*b)
   kerb.q((x,y,h),(v,w,l),(v,w,l-.23),(x,y,h-.23),'aa9476')
   if road.distance(Point((x+v)/2,(y+w)/2))<.17:
    dx,dy=(w-y)*.07/length,(x-v)*.07/length
    kerb.q((x-dx,y-dy,h+.006),(v-dx,w-dy,l+.006),(v+dx,w+dy,l+.006),(x+dx,y+dy,h+.006),'f1dfb8')
for axis in highways:
 for t in np.arange(.6,axis.length-3,6.):
  pt=axis.interpolate(t)
  if all(g.distance(pt)>6 for p,g in objects if p['kind']=='refuge') and road.contains(pt) and road.boundary.distance(pt)>4.:
   for j in range(5):
    a=axis.interpolate(t+j*.53);b=axis.interpolate(t+(j+1)*.53)
    dx=(b.y-a.y)*.118;dy=(a.x-b.x)*.118
    def dot(q,s):return(q.x+s*dx,q.y+s*dy,z(q.x+s*dx,q.y+s*dy)+.087)
    kerb.q(dot(a,-1),dot(b,-1),dot(b,1),dot(a,1),'ffedc0')
# Streams use the same survey edge as the water polygons. Carve under decks
# separately so that the height of roads above water stays continuous.
for g in sh.get_parts(water):
 pave('Water',g.buffer(.21),'64afa6',lambda x,y:water_level(x,y)-z(x,y),False)
bridges=set()
for p,axis in features('桥和隧道'):
 if p['on']!='road' or axis.wkb in bridges:continue
 bridges.add(axis.wkb)
 x,y=axis.coords[0];u,v=axis.coords[-1]
 angle=atan2(v-y,u-x)
 q=Frame(x,y,0,angle,'Bridge')
 center=axis.interpolate(.5,normalized=True)
 near=min(roads,key=lambda r:LineString(r['线形']).distance(center))
 width=near['宽']*.5+near['人行道宽']
 n=ceil(axis.length/1.6)
 for sign in (-1,1):
  prev=None
  for j in range(n+1):
   a,b,_=q.at(axis.length*j/n,sign*width)
   h=z(a,b)+.1
   f=Frame(a,b,h,angle,'Bridge')
   f.b(0,0,.52,.17,.2,1.14,'8c7964',True)
   if region==6 and axis.length>40 and j%6==3:
    bottom=water_level(a,b)-1.7
    f.rod((0,-sign*.44,bottom-h),(0,-sign*.44,-.65),.58,'816e5b',.39,10,True)
    f.b(0,-sign*.44,-.6,1.3,1.21,.53,'998571')
   if prev:
    for k in (.4,1.):
     f.rod((0,0,k),(-axis.length/n,0,k+prev-h),.072,'956746',n=8)
    f.b(-axis.length/(2*n),0,-.476,axis.length/n+.02,.27,.94,'ad9b80',True)
   prev=h
meta['road_bridges']=len(bridges)
if surveyed_parking:
 meta['parking_grade']=village_grade.build(source)
 parked,meta['parking_grade']['adjustments']=village_grade.clear_entries(objects,houses,hard)
meta['rail']=rail.build(files,z,houses,levels,objects)
import buildings,shops,transport,gardens,fences,importlib
fixture_z=z
buildings.region=gardens.region=region
if region>1:
 import shop2
 shops=importlib.import_module('shop'+str(region))
if region in (5,6):
 import docks
 meta['docks']=docks.build(files,z,objects,plots,water_level)
 meta['lights'].extend(meta['docks']['lights'])
 fixture_z=docks.fixture_z(files,z,plots,water_level)
transport.ground=z
if surveyed_parking:
 transport.support=village_grade.tyres()
buildings.garages=fences.garage_centres(objects,houses)
# Replace the hedge along the narrow mill entry by a thin retaining wall.
mill_access=LineString([(7397.86,8563.5),(7404.34,8572.8)]).buffer(.91)
edge_lines=[(p,g.difference(mill_access) if p['kind']=='hedge' and g.intersects(mill_access) else g) for p,g in lines]
if region>1:
 edge_lines=[(p,seg) for p,g in lines for seg in sh.get_parts(g.intersection(area)) if seg.geom_type=='LineString' and seg.length>.01]
if source.is_dir() and region==6:
 # The boundary wall at this doorway used to cross the exterior landing.
 access=LineString([(10052.3,8814.8),(10050.46,8813.74)]).buffer(.83)
 edge_lines=[(p,g.difference(access) if p['kind'] in ('hedge','lowwall','fence') else g) for p,g in edge_lines]
if region==7:
 # Leave a gate-width opening in the bordering garden for the hall entrance.
 hall_access=LineString([(5754.9,8813.05),(5755.86,8815.68),(5757,8815.7)]).buffer(.94)
 edge_lines=[(p,g.difference(hall_access) if p['kind']=='hedge' else g) for p,g in edge_lines]
 pave('Walk',hall_access.difference(hard.union(occupied)),'c6ab80',lambda x,y:.045,True)
if authored:
 import home_exteriors
 edge_lines=home_exteriors.open_walls(source,edge_lines,z)
meta['edges']=fences.build(edge_lines,objects,z,hard,houses,levels)
count=Counter()
def base(x,y):
 return fixture_z(x,y)+(layer(x,y) if walk.contains(Point(x,y)) else .07 if road.contains(Point(x,y)) else .018)
for p,g in objects:
 t=p['kind'];x,y=g.coords[0];a=p.get('angle',0)
 s=p.get('scale',1.)
 h=base(x,y)
 if surveyed_parking and transport.vehicle(t):h=transport.support(x,y)
 if t in ('lily','goose','duck','reed'):
  p=dict(p,afloat=water.covers(g))
  if p['afloat']:h=water_level(x,y)+.014
 f=Frame(x,y,h,a,'Props')
 if t=='person':continue
 if t in ('round','orange_t','birch','pottedtree','sakura','pine','oak','poplar','olive','palm','ginkgo'):
  meta['trees'].append([x,h,y,(1.02 if t=='pottedtree' else 2.36)*s,'round' if t=='pottedtree' else t,a])
  if t=='pottedtree':f.rod((0,0,-.11),(0,0,.49),.33,'b55934',.447,13)
 elif t=='bench':
  for j in range(4):f.b(0,j*.135-.21,.467,1.92,.125,.081,'bd824b',True)
  for j in range(3):f.b(0,-.291,.685+j*.124,1.92,.065,.112,'aa693a')
  for i in [-.717,.717]:
   for j in [-.2,.2]:f.b(i,j,.194,.089,.089,.664,'474943')
   f.b(i,-.313,.614,.069,.071,.753,'474943')
 elif t=='lamp':
  f.rod((0,0,-.19),(0,0,3.24),.086,'425956',.057,8,True)
  f.rod((0,0,-.08),(0,0,.36),.174,'475356',.121)
  f.sub(0,0,key='PorchLight').rod((0,0,3.22),(0,0,3.659),.164,'ffd682',.224)
  f.rod((0,0,3.657),(0,0,3.89),.327,'40514a',.061)
  for j in range(4):
   q=f.sub(0,0,0,pi*j/2.)
   q.rod((.16,0,3.2),(.226,0,3.68),.022,'374844')
  meta['lights'].append([x,h+3.31,y])
 elif t in ('zeb4','zeb5','zeb6','zeb7','zeb8'):
  for j in range(6):
   q=f.sub(0,(j-2.5)*.558)
   w=int(t[-1])/2-.09
   xy=[q.at(i,l)[:2] for i,l in [(-w,-.178),(w,-.178),(w,.178),(-w,.178)]]
   pave('Paint',Polygon(xy).intersection(road),'fff3d5',lambda x,y:.085,False)
 elif t=='refuge':
  for sign in (-1,1):
   q=f.sub(sign*2.64,0)
   q.rod((0,0,-.08),(0,0,.154),.69,'e7d7b7',.66,18,True)
   q.rod((0,0,.15),(0,0,.79),.078,'4c6355')
   q.rod((0,0,.59),(0,0,.74),.08,'ebb245')
 elif t=='tactile':
  for j in range(10):
   for l in (-1,1):
    u,v,_=f.at((j-4.5)*.305,l*.1525)
    q=Frame(u,v,base(u,v),a,'Walk')
    q.b(0,0,.009,.30,.3,.016,'c79248')
    for m in (-1,0,1):
     for e in (-1,0,1):q.rod((m*.085,e*.085,.015),(m*.085,e*.085,.026),.022,'daaa66')
 elif t in ('awning','awning_g','chimney'):shop2.fixture(p,f)
 elif t.startswith('st_'):
  import market
  market.stall(f,t)
 elif t=='boat' and region==3:
  import docks
  docks.build(files,z,[(p,g)],[],water_level)
 elif region in (5,6) and t in docks.KINDS:pass
 elif t=='boom' and rail.is_boom(p,g,files):pass
 elif t in ('dropk','dropw','fgate_o','fbstair','fblift','windmill','bgate','gdoor') or t.startswith('cgate_'):pass
 elif not (transport.prop(f,p,R) or gardens.prop(f,p,R,z,occupied)):raise ValueError(t)
 count[t]+=1
meta['planted']=len(meta['trees'])
if region>1:
 fields.grow(meta,plots,z,area,sh.union_all([hard,foot,occupied,paths_union,railbed,water]+[g.buffer(1.5) for p,g in objects]))
for points,color in meta.pop('flower_bands',[]):
 fill(points,color)
wild=list(csv.DictReader(io.StringIO(files['野树.csv'].decode('utf-8-sig'))))
for tree in wild:
 x,y=float(tree['x']),float(tree['y'])
 meta['trees'].append([x,z(x,y),y,float(tree['树冠半径']),tree['种类'],R.uniform(0,tau)])
# Additional rows within the surveyed vegetable polygons. Preserve all
# existing planted markers and posts, including their working clearances.
plots_grown=[]
avoid=sh.union_all([occupied,hard,foot,paths_union]+[g.buffer(1.68 if p['kind']=='greens' else .72) for p,g in objects])
for p,g in plots:
 if p['kind'] not in ('vegbed','veg') or region>=4 and p['kind']=='veg':continue
 bed_area=g.buffer(-.34).difference(avoid)
 q=Frame(g.centroid.x,g.centroid.y,0,-.573 if p['kind']=='vegbed' else .2,'Shrubs')
 total=0
 for row in range(-13,14):
  for col in range(-21,22):
   u,v,_=q.at(row*.92+R.uniform(-.036,.036),col*.506+R.uniform(-.06,.06))
   if not bed_area.contains(Point(u,v)) or R.random()<.08:continue
   total+=1
   scale=R.uniform(.73,1.16)
   plant=Frame(u,v,z(u,v),R.random()*tau,'Shrubs')
   if row%4==0:
    plant.rod((0,0,-.04),(0,0,.74*scale),.017,'685934',n=5)
    for k in range(3):plant.ball(.08*cos(k*2),.08*sin(k*2),(.29+.109*k)*scale,.078,'cd5e36',n=5)
   for k in range(7):
    tip=(.22+.15*(row%4==0))*scale
    tip*=R.uniform(.73,1.1)
    leaf=plant.sub(0,0,0,k*2.39)
    h=(.066*k if row%4==0 else -.03)
    color=R.choice(['588536','659039','82a240','719c42','89aa54'])
    leaf.q((0,0,h),(.118,-.089,h+.108),(.215,0,h+tip),(.113,.081,h+.109),color)
   plant.ball(0,0,.135*scale,.097*scale,'a5be62',n=5)
 plots_grown.append(total)
meta['vegetables']=plots_grown
meta['fixtures']=dict(count)
meta['wild']=len(wild)
assert sum(count.values())==sum(p['kind']!='person' for p,g in objects)
meta['heights']={str(p['id']):survey_levels[str(p['id'])] for p,g in houses}
for key,x,y,u,v,elev,aim in [
 ('Village',7422,8774,7383,8558,199,0),('Survey',7386,8598,7386,8598,530,0),('Main',7384,8599,7415,8582,2,3.35),
 ('Shop',7397,8589,7407,8601,1.76,3.05),('Mill',7319,8479,7304,8449,2.28,12.15),
 ('Lane',7401,8449.4,7374,8454,1.74,2.5),('School',7328,8486,7339,8509,2.,4.3),
 ('Park',7298,8505,7284,8470,16.,.4),('Rail',7514,8564,7520,8528,9.,2.9),
 ('Bend',7350,8485,7352,8410,39,1),('Night',7385,8596,7415,8582,2,3.8),
 ('Diner',7348,8631,7363,8643,1.72,2.45),('Farm',7281,8471,7311,8444,8.,8.),
 ('Bell',7321,8641,7325,8628,1.9,2.),('Repair',7449,8615,7431,8627,4.,3.),
 ('Allotment',7301,8588,7333,8603,18.,1.),('Stop',7354,8628,7362,8611,1.88,2.54),
 ('Depot',7315,8657,7335,8677,13.,2.),('Flour',7404.48,8572.68,7401.9,8567.3,1.73,1.05),('MillDoor',7401.0,8568.05,7401.9,8567.3,1.59,1.45),
 ('Orchard',7442,8381,7444,8407,3.,3.),('South',7508,8722,7499,8696,3.,2.),
 ('Rails',7437,8530,7468,8501,5.,1.),('Corn',7338,8448,7355,8450,2.18,1.8),('Brook',7122,8422,7124,8439,9,0),('RailPark',7541,8619,7543,8597,14,0),
 ('West',7593,8499,7614,8503,2.,2.),('Upper',7395,8555,7380,8540,92,1),
 ('Tracks',7424,8546,7474,8496,16.,1.),('Green',7331,8469,7370,8447,2.,2.2),('Wind',7328,8446,7304,8449,2.,9.),('Rows',7330,8433,7304,8449,1.65,9.)]:
 meta['shots'][key]=[[x,z(x,y)+elev,y],[u,z(u,v)+aim,v]]
if region>1:
 import views
 meta['shots']=views.frames(region,area,houses,objects,z,hard,occupied)
def save(name):
 print(name,sum(map(len,groups.values())),flush=True)
 block={}
 with (out/(name+'.bin')).open('wb') as fp:
  if name=='village':
   for raw in (bed.astype('<f4').tobytes(),land.tobytes(),wheat.tobytes(),grass.tobytes()):emit(fp,raw)
  write_geometry(fp,block)
 meta[name]=block['groups']
 groups.clear()
 collision.clear()
if source.is_dir() and not refresh:
 # The street/terrain layer stays byte-identical. Match every source placement
 # before changing the separately encoded house stream.
 old=json.loads((out/'village.json').read_text('utf8'))
 assert old['heights']==json.loads(json.dumps(meta['heights']))
 assert old['fixtures']==meta['fixtures'] and old['origin']==meta['origin']
 assert old['district']==meta['district']
 assert old.get('frontages',{})==meta['frontages']
 meta=old
 meta["anchors"]={}
 meta['exterior_source']=design_hash
 groups.clear()
 collision.clear()
else:
 if authored:home_exteriors.lower_wells(source,bed,X,Y)
 if refresh:
  meta.update(commit=commit_arg,exterior_source=design_hash)
 save('village')
if source.is_dir() and region>1:
 buildings.design=region
 buildings.avoid=hard.union(occupied)
 if surveyed_parking:buildings.avoid=buildings.avoid.union(parked)
if source.is_dir() and 'aprons' in meta:
 from doorstep import stone_landing
 entrance_limits=hard.union(occupied)
 sh.prepare(entrance_limits)
 meta['entry_steps']={}
owners=home_exteriors.rows(source,houses) if authored else ((p,g,None)for p,g in houses if p['kind']!='footbridge')
for p,g,plan in owners:
 key=p['id']
 part=p['parts'][0]
 start=len(collision)
 if plan:
  home_exteriors.house(source,plan,levels[key],meta,base)
  meta.setdefault('designed',[]).append(key)
 elif key==2076:mill.mill(part,levels[key],meta)
 else:
  buildings.build(p,g,levels)
  if 'aprons' in meta and key in meta['aprons'] and region not in (4,5,6) and key not in buildings.SHOP_WIDTH:
   count_steps=stone_landing(p,g,levels[key][0],z,entrance_limits)
   if count_steps is not None:meta['entry_steps'][key]=count_steps
  shops.decorate(p,g,levels,base if region>1 and source.is_dir() else z)
  if region==1 and source.is_dir() and p['kind']=='house' and key in (11040,11052,11068,11079,11092,11101):
   from doorstep import boots
   eye=boots(p,g,levels[key][0])
   meta['shots']['Boots'+str(key)]=eye
 meta['anchors'][key]=[part['x'],levels[key][0],part['y'],start*3,3*(len(collision)-start),part['angle']]
 for group in list(groups):
  if not groups[group]:groups.pop(group)
  elif '#' not in group:groups[group+'#'+str(key)]=groups.pop(group)
if authored:
 assert len(meta['entries'])==[96,94,72,99,24,58,49][region-1]
save('homes')
(out/'village.json').write_bytes((json.dumps(meta,ensure_ascii=False,indent=1)+'\n').encode())
print('complete',len(meta['anchors']),sum(count.values()))
