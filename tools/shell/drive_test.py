"""Prepare steering inputs for the local Godot traffic test. Metres, XZ ground plane."""
import os,sys,math,json,struct,zlib
from pathlib import Path
rev=Path(os.environ.get('CAFE_OUT','QA3D/road-check'))
from survey import load
source=Path('tools/world_map/data/world_data.tar.xz')
import hashlib
if hashlib.sha256(source.read_bytes()).hexdigest()!=json.loads(Path('game/shell/island.json').read_bytes())['source']:
 raise ValueError("Rebuild the island after reviewing the changed survey")
survey=load(source)
import shapely as sh, numpy as np
from shapely.geometry import shape,Point,box
def raw_features(k):
 for o in survey[k+'.geojson']['features']:yield o['properties'],shape(o['geometry'])
from frontage import residential_survey
features=residential_survey(raw_features)
plots=list(features('地块'))
drive=[g for a,g in plots if a['kind']=='dvf']
m=json.loads(Path("game/shell/island.json").read_bytes())
P=[Point(*h["door"])for h in m['homes']]; doors=sh.MultiPoint(P)
sys.path.insert(0,"tools/shell")
from frontage import plan,cuts
parts,newroad,newwalk,removed=plan(features,doors)
veh,zc,probes=cuts(features,newroad)

from fleet_specs import specs
profiles=json.loads(Path('game/shell/street_links.json').read_bytes())['profiles'][-6:]
def chunk(f):
 n,b=struct.unpack('<II',f.read(8))
 data=zlib.decompress(f.read(b))
 assert len(data)==n
 return data
root=Path('game/shell')
def cars():
 with (root/'cars.bin').open('rb') as f:
  for k in json.loads((root/'cars.json').read_bytes()):
   v=np.frombuffer(chunk(f),'<f4').reshape(-1,3)
   normal=chunk(f)
   col=np.frombuffer(chunk(f),'u1').reshape(-1,4)
   ids=np.frombuffer(chunk(f),'<i4').reshape(-1,3)
   yield k,v,col,ids
def pieces(v,ids):
 peaks=np.maximum.accumulate(ids.max(1))
 lows=np.minimum.accumulate(ids.min(1)[::-1])[::-1]
 b=0
 for i in np.r_[np.where(peaks[:-1]<lows[1:])[0],len(ids)-1]:
  e=peaks[i]+1
  yield b,e,v[b:e]
  b=e
from math import pi
from scipy.integrate import cumulative_trapezoid
from shapely.affinity import rotate,translate

from frontage import bend
D=rev/'Driving';D.mkdir(parents=True,exist_ok=True)
models=['Cherry','Basil','Pearl','Rosemary','Lychee','Comet','Honey']
def unit(a):return np.stack([np.cos(a),np.sin(a)],axis=-1)
def metrics():
 for name,v,col,ix in cars():
  if name not in models:continue
  L,W,H,B,r=specs[name]
  groups=[]
  for b,e,q in pieces(v,ix):
   c=.5*(q.min(0)+q.max(0));u,h,w=c;dims=np.ptp(q,axis=0)
   if abs(abs(u)-B/2)<.17 and abs(h-r)<.018 and r*1.89<dims[1]<r*2.07 and abs(w)>.46:
    groups.append(c)
  assert len(groups)==4,(name,groups)
  wheels=[]
  for c in sorted(groups,key=lambda v:tuple(v[[0,2]])):
   spans=[]
   for b,e,q in pieces(v,ix):
    d=np.max(np.linalg.norm(q[:,:2]-c[:2],axis=1))
    if d<r+.008 and abs(q[:,2].mean()-c[2])<.199:spans.append([int(b),int(e)])
   wheels.append([c.tolist(),spans])
  hull=sh.convex_hull(sh.multipoints(v[:,::2]))
  rear=round(float(min(c[0] for c in groups)),5)
  yield name,dict(rear=rear,B=B,r=r,wheels=wheels,hull=sh.get_coordinates(hull).tolist())
fleet=dict(metrics())
def swept(k,t):
 h=np.asarray(fleet[k]['hull'])-[fleet[k]['rear'],0]
 loc=t[:,None,:2]+h[None,:,0,None]*unit(t[:,2])[:,None]+h[None,:,1,None]*unit(t[:,2]+pi/2)[:,None]
 return sh.convex_hull(sh.multipoints(np.concatenate([loc[:-1],loc[1:]],axis=1)))
def park(j,side,R,far,N=240):
 i,x,y,a,end,edge,h=profiles[j];k=models[j];rear=fleet[k]['rear']
 parked=next((row for row in m['cars'] if row[0]==k),None)
 sign=1 if j in (3,4) else -1
 origin=np.array([parked[1],parked[3]]) if j not in (2,4) else np.array([x,y])
 o=origin+unit(a)*rear*sign
 # Clothoid entry and exit. Rear axle follows the path, not the centre.
 pad=.80
 length=pi/2*R+pad
 u=np.linspace(0,length,N)
 c=np.minimum(1,np.minimum(u,length-u)/pad)
 theta=cumulative_trapezoid(c,u,initial=0)
 theta*=side*pi*.5/theta[-1]
 q=cumulative_trapezoid(unit(theta),u,axis=0,initial=0)
 run=end+far-np.dot(o-[x,y],unit(a))-q[-1,0]
 if run<.02:return
 q[:,0]+=run
 t=np.linspace(0,run,max(3,int(50*run)),endpoint=False)
 exit=np.linspace(0,3.2,91)[1:]
 q=np.vstack([np.stack([t,np.zeros_like(t)],1),q,q[-1]+exit[:,None]*[0,side]])
 angles=np.r_[np.zeros_like(t),theta,np.full_like(exit,theta[-1])]
 path=o+q[:,0,None]*unit(a)+q[:,1,None]*unit(a+pi/2)
 return np.column_stack([path,angles+a+(pi if sign==-1 else 0)])
def area(j):
 i,x,y,a,end,edge,h=profiles[j]
 mask=Point(x,y).buffer(18)
 return newroad.intersection(mask).union(veh.intersection(newwalk).intersection(mask)).union(drive[i].buffer(.03)).buffer(.006)


from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import CubicSpline
def path_sample(path,sigma):
 lengths=np.r_[0.,np.linalg.norm(np.diff(path,axis=0),axis=1).cumsum()]
 ds=np.linspace(0,lengths[-1],int(lengths[-1]/.022))
 xy=CubicSpline(lengths,path)(ds)
 if sigma:
  padded=np.pad(xy,((170,170),(0,0)),mode='reflect',reflect_type='odd')
  xy=gaussian_filter1d(padded,sigma/ds[1],axis=0)[170:-170]
 deriv=np.gradient(xy,axis=0)
 return np.column_stack([xy,np.unwrap(np.arctan2(deriv[:,1],deriv[:,0]))])
FPS=30
def dist(t):return np.r_[0.,np.cumsum(np.linalg.norm(np.diff(t[:,:2],axis=0),axis=1))]
def speedpath(t,period,start,stop):
 length=dist(t)
 n=round(FPS*period)
 ts=np.arange(n+1)/FPS
 rule=np.clip(ts/max(start,.001),0,1)*np.clip((period-ts)/max(stop,.001),0,1)
 rule=rule**2*(3-2*rule)
 if not start:rule[0]=1.
 if not stop:rule[-1]=1.
 s=cumulative_trapezoid(rule,ts,initial=0)
 return CubicSpline(length,t)(length[-1]*s/s[-1])
def stationary(t,d):return np.tile(t,(round(FPS*d),1))
def bay_path(j):
 cfg=[(3.15,2.59,1,3.48,2.72,1),(3.35,2.67,1,3.1,2.53,1),(3.34,2.64,1,3.16,2.53,1),
 (3.65,4.18,-1,3.75,3.61,1),(3.86,4.16,1,3.6,3.75,-1),(3.26,5.43,-1,3.95,4.78,1)]
 r1,x1,d1,r2,x2,d2=cfg[j]
 incoming=park(j,d1,r1,x1)[::-1]
 outgoing=park(j,d2,r2,x2)
 # For nose-out bays first drive past the opening, pause and reverse.
 # For nose-in bays shift forward only after backing into the lane.
 if j in [3,4]:
  reach=incoming[0]-np.r_[unit(incoming[0,2])*3.99,0.]
  before=speedpath(np.stack([reach,incoming[0]]),2.2,0,1.47)
  before=np.vstack([before,stationary(incoming[0],.63)])
  after=stationary(outgoing[-1],0)
 else:
  before=stationary(incoming[0],0)
  exit=outgoing[-1]+np.r_[unit(outgoing[-1,2])*5.7,0.]
  after=np.vstack([stationary(outgoing[-1],.57),speedpath(np.stack([outgoing[-1],exit]),2.8,1.65,0)])
 fwd=j not in [3,4]
 approach=speedpath(incoming,5.1 if fwd else 7.4,0 if fwd else 1.57,1.95)
 leave=speedpath(outgoing,6.65 if fwd else 5.27,1.65,1.77 if fwd else 0)
 return np.vstack([before,approach,stationary(approach[-1],1.22),leave,after])
def street(points,period,hold=None):
 # A lower speed through the turn. Pause with the nose behind the yield
 # marks, then ease into the turn once the cross traffic has cleared.
 p=np.array(points)
 curve=CubicSpline(dist(p),p,bc_type='natural')(np.linspace(0,dist(p)[-1],601))
 path=path_sample(curve,1.10)
 if hold:
  d,arrive,leave=hold
  split=np.searchsorted(dist(path),d)
  braking=speedpath(path[:split+1],arrive,0,2.)
  return np.vstack([braking,stationary(braking[-1],leave-arrive),
                    speedpath(path[split:],period-leave,1.85,0)[1:]])
 arc=dist(path)
 speed=np.clip(1/np.sqrt(.039+abs(np.gradient(path[:,2],arc))),2.45,4.65)
 clock=cumulative_trapezoid(1/speed,arc,initial=0)
 return CubicSpline(clock,path)(np.linspace(0,clock[-1],round(FPS*period)+1))

def flow():
 return dict(Honey=street([(5710,15892),(5710,15899),(5710.7,15904.8),(5714,15908.45),
                           (5721,15909.65),(5731,15910.8),(5739,15911.6)],11),
             Cherry=street([(5729,15913.8),(5719,15912.7),(5712.25,15911.05),
                            (5708.25,15907.7),(5707,15902),(5706.9,15893)],11))

def tee_turn():
 return dict(Basil=street([(5745,15914.98),(5733,15914.25),(5719,15912.7),(5712.25,15911.05),
                           (5708.25,15907.7),(5707,15902),(5707.1,15894)],14),
             Honey=street([(5723.66,15928.9),(5721.85,15922.5),(5721.96,15916.6),
                           (5720.25,15913.56),(5716.4,15912.07),(5711,15910.45),
                           (5707.55,15905.5),(5707,15899)],14,(9.0,3.8,7.3)))

def meet(link,station,names,stagger=0):
 # Fixed roadside geometry, left traffic. A driver only responds to a
 # visible vehicle within the local view ahead. No lock across a whole lane.
 import frontage
 axis=dict(frontage.routes(features))[link]
 view=newroad.union(newwalk).buffer(.35)
 paths=[]
 u=np.linspace(-24,24,561)
 for sign in [1,-1]:
  s=station+sign*u
  xz=sh.get_coordinates(sh.line_interpolate_point(axis,s))
  v=np.gradient(xz,axis=0)
  t=path_sample(xz+unit(np.arctan2(v[:,1],v[:,0])-pi/2)*1.48,1.32)
  paths.append(CubicSpline(dist(t)-dist(t)[len(t)//2],t))
 records={k:[] for k in names}
 progress=[-19.,-19.+stagger]
 velocities=[4.,4.]
 for frame in range(340):
  a,b=[f(z) for f,z in zip(paths,progress)]
  distance=np.linalg.norm(a[:2]-b[:2])
  sight=distance<16 and view.covers(sh.LineString([a[:2],b[:2]]))
  for j,pose in enumerate([a,b]):
   records[names[j]].append(pose)
   other=[b,a][j]; forward=unit(pose[2])
   sighted=sight and np.dot(other[:2]-pose[:2],forward)>-1.
   target=2.62 if sighted else 4.
   velocities[j]+=np.clip(target-velocities[j],-1.4/FPS,1.05/FPS)
   progress[j]+=velocities[j]/FPS
  if max(progress)>=17:break
 return {k:np.asarray(v) for k,v in records.items()}

def turnhead():
 # R15 terminates at a circular turning head. Ease out to the turning
 # circle inside the flare and finish travelling back on the opposite side.
 from frontage import turn_centre
 x,z=turn_centre.coords[0]
 u=np.linspace(0,pi,260)
 radius=3.15
 xy=np.stack([x+radius*np.cos(u),z+radius*np.sin(u)],axis=1)
 w=np.linspace(0,1,140)
 spread=1.47+(radius-1.47)*w*w*(3.-2*w)
 lead=np.stack([x+spread,z-8.1*(1.-w)],axis=1)
 exit=np.stack([x-spread,z-8.1*(1.-w)],axis=1)[::-1]
 t=path_sample(np.vstack([lead[:-1],xy,exit[1:]]),.78)
 return {'Pearl':speedpath(t,11.,0,0)}

def centre_turns():
 # Left into the re-aligned R12, against westbound main street traffic.
 yield dict(Cherry=street([(5823,15901.7),(5831,15898.9),(5834.75,15897.18),
                            (5836.1,15894.3),(5837.1,15887.5),(5838.12,15882.9)],8),
            Basil=street([(5861,15890.65),(5848,15896.2),(5839,15899.84),(5825,15904.6)],8))
 yield dict(Honey=street([(5827,15900.55),(5857,15888.87),(5861,15887.2),
                          (5868,15884.25),(5872,15882.5)],11),
            Cherry=street([(5845,15914),(5844.3,15909.8),(5842.3,15903.7),
                            (5841.68,15899.7),(5844.1,15896.4),(5851,15893.2),
                            (5861,15888.9)],11))
 yield dict(Honey=street([(5860.95,15908),(5858.3,15901),(5856.3,15895.6),
                          (5856.9,15891.5),(5860.7,15887.3),(5867.8,15884.1),(5873,15882.1)],13,(9.1,3.8,6.2)),
            Basil=street([(5874,15885.4),(5863,15889.75),(5854,15893.5),
                         (5845,15897.45),(5829,15903.18)],13))

neighbours='--neighbours' in sys.argv
district='--district' in sys.argv and not neighbours
if district or '--recheck' in sys.argv:
 D=rev/'Streets'/('Pass' if district else 'Parking')
 D.mkdir(parents=True,exist_ok=True)
def routes():
 if district:
  return [flow(),tee_turn(),*centre_turns()]
 if neighbours:
  return [flow(),meet(10,59,['Cherry','Basil']),meet(11,179,['Honey','Lychee'],.9),turnhead()]
 return [flow()]+[{k:bay_path(j)} for j,k in enumerate(models[:6])]
def control(k,t):
 theta=t[:,2];dtheta=np.diff(theta)
 delta=np.diff(t[:,:2],axis=0)
 axis=unit(theta[:-1]+dtheta*.5)
 ds=(axis*delta).sum(1)
 steer=np.arctan(fleet[k]['B']*np.divide(dtheta,ds,out=np.zeros_like(ds),where=abs(ds)>1e-7))
 assert max(abs(steer))<.73,(k,max(abs(steer)))
 return dict(start=t[0].tolist(),cmd=np.stack([ds*FPS,steer],axis=1).tolist())
def camera(i):
 if district:
  return [[[5713,31,15914],[5715,6,15905],57],[[5715,29,15923],[5721,6,15912],61],
          [[5836,30,15899],[5840,6,15895],56],[[5854,34,15908],[5847,6,15898],58],
          [[5859,31,15902],[5856,6,15892],58]][i]
 if neighbours and i:
  return [None,[[5887,25,15939],[5876,6.3,15946],54],[[5718,24,15977],[5727,5,15968],54],[[5953,26,15844],[5956.8,4,15838],52]][i]
 if i==0:
  return [[5713,31,15914],[5715,6,15905],57]
 _,x,z,a,end,edge,h=profiles[i-1]
 u=unit(a);v=unit(a+pi/2)
 def at(d,y,w):
  p=[x,z]+u*d+v*w
  return [p[0],y+h,p[1]]
 return [at(end+8.2,8.8,[2,-3,3,-4,4,3][i-1]),at(end-.5,.4,0),51]
def prepare():
 scenes=[dict(actors={k:control(k,t) for k,t in tracks.items()},camera=camera(i)) for i,tracks in enumerate(routes())]
 (D/'inputs.json').write_text(json.dumps(dict(fleet=fleet,scenes=scenes,district=district or neighbours)))


def edges():
 # Read the nonvertical faces of actual kerbstones, including bevels and joints.
 blocks=[]
 with (root/'island.bin').open('rb') as f:
  for _ in range(3):chunk(f)
  for name,size in m['groups']:
   blob=chunk(f);chunk(f);chunk(f)
   if name.startswith('Trim_') or name=='Planter':
    tri=np.frombuffer(blob,'<f4').reshape(-1,3,3)
    blocks.append(tri[:,:,[0,2]])
 faces=sh.polygons(np.concatenate(blocks))
 return sh.STRtree(faces[sh.area(faces)>1e-8])
def verify():
 kerb=edges()
 report=json.loads((D/'actual.json').read_text())
 assert report['misses']==0,report['misses']
 results=[];frames=0
 expected=routes()
 assert len(report['traces'])==len(expected)
 for i,(scene,ref) in enumerate(zip(report['traces'],expected)):
  assert set(scene)==set(ref)
  if district or neighbours:surface=newroad.intersection(Point(next(iter(ref.values()))[0,:2]).buffer(58))
  else:surface=area(i-1) if i else newroad.intersection(bend.buffer(36))
  spans={}
  for key,data in scene.items():
   trace=np.asarray(data)
   drift=np.linalg.norm(trace[:,:2]-ref[key][:,:2],axis=1).max()
   assert drift<.008,(key,drift)
   hull=swept(key,trace[:,:3])
   spans[key]=hull
   clearance=sh.distance(hull,surface.boundary).min()
   assert sh.covers(surface,hull).all(),(key,'kerb')
   _,distance=kerb.query_nearest(hull,return_distance=True)
   nearest=distance.min()
   assert nearest>.04,(key,'raised stone',nearest)
   jump=abs(np.diff(trace[:,7:],axis=0)).max()
   travel=abs(trace[:,6]).max()
   speed=max(np.diff(dist(trace)))*FPS
   print(i,key, 'edge, margin, step, travel, max m/s',*[round(x,4) for x in (nearest,clearance,jump,travel,speed)])
   assert travel<.11 and jump<.04
   row=dict(index=i,car=key,stone=nearest,margin=clearance,jump=jump,travel=travel,drift=drift,max_speed=speed,first=frames,count=len(data))
   for other,shape_ in spans.items():
    if other==key:continue
    gap=sh.distance(hull,shape_).min()
    print(other,key,'gap',round(gap,3))
    assert gap>.45
    row[other]=gap
   for name,x,y,z,a,_ in m['cars']:
    if name in scene or math.hypot(x-trace[0,0],z-trace[0,1])>50:continue
    l,w=specs[name][:2]
    parked=translate(rotate(box(-l/2,-w/2,l/2,w/2),a,(0,0),True),x,z)
    assert sh.distance(parked,hull).min()>.3,(name,key)
   results.append(row)
  frames+=len(trace)
 print('frames',frames)
 (D/'metrics.json').write_text(json.dumps(results,indent=2))

if __name__=='__main__':
 if '--verify' in sys.argv:verify()
 else:prepare()
