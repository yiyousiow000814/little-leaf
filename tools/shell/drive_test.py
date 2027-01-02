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
def park(j,R,far,N=240,pull_away=None):
 i,x,y,a,end,edge,h=profiles[j];k=models[j];rear=fleet[k]['rear']
 parked=next((row for row in m['cars'] if row[0]==k),None)
 sign=1 if j in (3,4) else -1
 origin=np.array([parked[1],parked[3]]) if j not in (2,4) else np.array([x,y])
 link=min((i for i in axes if i!=19),key=lambda i:axes[i].distance(Point(x,y)))
 axis=axes[link];s=axis.project(Point(x,y))
 direction=np.subtract(axis.interpolate(s+.2).coords[0],axis.interpolate(s-.2).coords[0])
 signed=link if direction@unit(a-pi/2)>0 else -link
 centre=track(signed)
 return parking(centre,origin,a,rear,sign,R,far,N,pull_away=pull_away)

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
def bay_geometry(j,exit_turn=False):
 radius=[4.25,4.05,3.25,3.25,3.25,4.45][j]
 # A tight bend needs slightly more lateral room to swing the nose clear.
 pull_away=(math.radians(31),1.5*fleet[models[j]]['B'],.05 if j==2 else -.12) if exit_turn else None
 return park(j,radius,[.34,.32,.36,0.,0.,.32][j],pull_away=pull_away)

def bay_path(j):
 curve,approach,departure=bay_geometry(j)
 # Brake into the shift. Hold the same pose while selecting gear.
 # Match reverse duration to the actual length of the manoeuvre.
 def reverse_time(path):return round((dist(path)[-1]/1.85+1.52)*FPS)/FPS
 if j in (3,4):
  # Nose out: pull up, back straight into the turn, leave forwards.
  before=speedpath(approach,2.5,0,1.60)
  enter=speedpath(curve[::-1],reverse_time(curve),1.48,1.56)
  leave=speedpath(np.vstack([curve,departure[1:]]),5.62,1.97,0)
  return np.vstack([before,stationary(before[-1],.5),enter[1:],
                    stationary(enter[-1],1.22),leave[1:]])
 enter=speedpath(np.vstack([approach[:-1],curve[::-1]]),5.1,0,1.95)
 back,_,out=bay_geometry(j,exit_turn=True)
 reverse=speedpath(back,reverse_time(back),1.48,1.56)
 forward_time=round((dist(out)[-1]/2.25+.95)*FPS)/FPS
 forward=speedpath(out,forward_time,1.9,0)
 return np.vstack([enter,stationary(enter[-1],1.22),reverse[1:],
                   stationary(reverse[-1],7/FPS),forward[1:]])

def street(points,period,hold=None):
 # A lower speed through the turn. Pause with the nose behind the yield
 # marks, then ease into the turn once the cross traffic has cleared.
 path=path_sample(points,.81)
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

from left_traffic import lane,route,parking
from world_lanes import island_axes
import frontage
axes=island_axes(frontage.routes(features),next(g for p,g in features('道路') if p['kind']=='rural'),
                 next(g for p,g in features('道路') if p['kind']=='street'))
widths={9:6.84,14:8.56}
def track(i):
 return lane(axes[abs(i)],widths.get(abs(i),6.2),i<0)

def flow():
 return dict(Honey=street(route(track(9),(5709,15892),(5739,15913)),11),
             Cherry=street(route(track(-9),(5729,15912),(5709,15893)),11))

def tee_turn():
 return dict(Basil=street(route(track(-9),(5745,15914),(5709,15894)),14),
             Honey=street(route(track(11),(5726,15929),(5709,15899),track(-9),frontage.tee,5.6),14,(8.1,3.8,7.3)))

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
  coords=lane(axis,6.2,sign<0)
  road=route(coords,axis.interpolate(s[0]),axis.interpolate(s[-1]))
  t=path_sample(road,1.0)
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

def turnhead(distance=11.,flare=7.,radius=3.15):
 from frontage import turn_centre
 x,z=turn_centre.coords[0]
 u=np.linspace(0,pi,260)
 xy=np.stack([x+radius*np.cos(u),z+radius*np.sin(u)],axis=1)
 def leg(sign):
  path=track(sign*15)
  d=np.linspace(distance,0,181)
  coords=sh.get_coordinates(sh.line_interpolate_point(path,path.length-d if sign>0 else d))
  w=np.clip(1.-d/flare,0,1)[:,None]
  goal=np.column_stack((np.full_like(d,x+sign*radius),z-d))
  return coords+(goal-coords)*w*w*(3.-2*w)
 t=path_sample(np.vstack([leg(1)[:-1],xy,leg(-1)[-2::-1]]),.78)
 return {'Pearl':speedpath(t,11.,0,0)}

def centre_turns():
 yield dict(Cherry=street(route(track(9),(5823,15902),(5838,15883),track(12),frontage.west,5.6),8),
            Basil=street(route(track(-9),(5861,15890),(5825,15905)),8))
 yield dict(Honey=street(route(track(9),(5827,15901),(5872,15883)),11),
            Cherry=street(route(track(-11),(5845,15914),(5861,15889),track(9),axes[11].coords[0],5.6),11))
 yield dict(Honey=street(route(track(-10),(5861,15908),(5873,15882),track(9),axes[10].coords[0],6.),13,(8.1,3.8,6.2)),
            Basil=street(route(track(-9),(5874,15885),(5829,15903)),13))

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
 # A stopped axle can change steering lock without translating the car.
 # Blend into the outgoing tangent during the shift, including on a bend.
 stopped=np.flatnonzero(ds==0)
 for gap in np.split(stopped,np.where(np.diff(stopped)>1)[0]+1):
  if len(gap)<2 or gap[0]==0 or gap[-1]+1==len(ds):continue
  # On a quick reverse-to-drive shift, start unwinding as the car
  # settles. Only blend within 2 cm/s so the rolling path stays intact.
  lo,hi=gap[0],gap[-1]
  if ds[lo-1]<0<ds[hi+1]:
   while lo>1 and -.02/FPS<ds[lo-1]<0:lo-=1
   while hi+2<len(ds) and 0<ds[hi+1]<.02/FPS:hi+=1
   gap=np.arange(lo,hi+1)
  u=np.linspace(0,1,len(gap)+2)[1:-1]
  steer[gap]=steer[gap[0]-1]+(steer[gap[-1]+1]-steer[gap[0]-1])*u*u*(3-2*u)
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
 if '--fleet' in sys.argv:
  Path('game/traffic/fleet.json').write_bytes(json.dumps(fleet).encode())
  return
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
def protected_axes(i):
 # Protect the full centre even between dashed segments. Only exempt the
 # junction being crossed, or the actual flare where a U-turn is required.
 if neighbours and i==3:
  return axes[15].difference(frontage.turn_centre.buffer(6.4))
 if not (district or neighbours) and i:
  x,y=profiles[i-1][1:3]
  return min(axes.values(),key=lambda a:a.distance(Point(x,y)))
 if neighbours and i:return axes[[9,10,11][i]]
 roads=sh.union_all([axes[k] for k in (9,10,11,12,14)])
 # Through traffic still owns its half of the main road past a side road.
 # Remove side-road stubs in the priority road before opening the turning throat.
 return axes[9].union(sh.union_all([axes[k] for k in (10,11,12,14)]).difference(axes[9].buffer(3.48)))

def protected(i,key):
 line=protected_axes(i)
 if district and (i,key) in [(3,"Cherry"),(4,"Honey")]:
  point=axes[11 if i==3 else 10].coords[0]
  line=line.difference(Point(point).buffer(4.5))
 return line

def verify_shift(j,key,trace,commands):
 # Locate the lane-side gear change from signed wheel travel. The other
 # pause is in the bay itself, where a straight reverse segment is normal.
 v,steer=np.asarray(commands).T
 reverse=np.flatnonzero(v < -1e-5)
 nose_out=j in (3,4)
 if nose_out:
  end=reverse[0]
  start=np.flatnonzero(v[:end]>1e-5)[-1]+1
  arc=trace[end:]
 else:
  start=reverse[-1]+1
  end=start+np.flatnonzero(v[start:]>1e-5)[0]
  arc=trace[start::-1]
 assert end-start==(15 if nose_out else 7) and max(abs(v[start:end]))<1e-5,key
 assert max(abs(v[start-1]),abs(v[end]))<.015,key
 assert max(abs(np.diff(v)))*FPS<2.6,key
 turn_step=max(abs(np.diff(steer[start-4:end+4])))
 assert turn_step<.025,(key,'steering step',turn_step)
 rest=trace[start:end+1,:3]
 drift=np.linalg.norm(rest[:,:2]-rest[0,:2],axis=1).max()
 assert drift<.004 and np.ptp(rest[:,2])<.001,(key,'shift motion',drift)
 # Measure the actual heading against the local road, independently of
 # the turn solver. On a bend the tangent changes even during pull-away.
 axis=protected_axes(j+1)
 def heading_gap(pose):
  d=axis.project(Point(pose[:2]))
  tangent=np.subtract(axis.interpolate(d+.7).coords[0],axis.interpolate(d-.7).coords[0])
  return math.degrees(math.remainder(math.atan2(tangent[1],tangent[0])-pose[2],pi))
 remaining=heading_gap(rest[0])
 if not nose_out:
  assert 15<remaining<35,(key,'shift angle',remaining)
  first_metre=end+np.searchsorted(dist(trace[end:]),1.)
  assert heading_gap(trace[first_metre])<remaining-8,(key,'failed to turn on launch')
  assert abs(heading_gap(trace[-1]))<2,(key,'not tracking road')
  assert max(abs(np.diff(steer[end:])))<.065,(key,'steering jerk')
 target=bay_geometry(j,exit_turn=not nose_out)[0][-1]
 error=np.linalg.norm(rest[0,:2]-target[:2])
 yaw=math.remainder(rest[0,2]-target[2],2*pi)
 assert error<.008 and abs(yaw)<.005,(key,'alignment',error,yaw)
 # Independently check the rendered arc. A straight tail hidden inside
 # the planner's curve would also move its endpoint, defeating that check.
 k=np.searchsorted(dist(arc),.45)
 bend=abs(math.remainder(arc[k,2]-arc[0,2],2*pi))
 assert bend>.015,(key,'straight reverse at shift',bend)
 return dict(shift_frame=int(start),hold_frames=int(end-start),shift_drift_m=drift,
             pose_error_m=error,shift_steer_step_rad=turn_step,shift_angle_deg=remaining)

def verify():
 from markings import paints
 dividers=sh.union_all(list(paints(dividers_only=True)))
 kerb=edges()
 report=json.loads((D/'actual.json').read_text())
 assert report['misses']==0,report['misses']
 results=[];frames=0
 expected=routes()
 if not (district or neighbours):
  inputs=json.loads((D/'inputs.json').read_bytes())['scenes']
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
   stripe=sh.distance(hull,dividers).min()
   axis_gap=sh.distance(hull,protected(i,key)).min()
   assert stripe>.055 and axis_gap>.055,(i,key,'divider',stripe,axis_gap)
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
   row=dict(index=i,car=key,stripe=stripe,axis_gap=axis_gap,stone=nearest,margin=clearance,jump=jump,travel=travel,drift=drift,max_speed=speed,first=frames,count=len(data))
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
   if not (district or neighbours) and i:
    commands=inputs[i]["actors"][key]["cmd"]
    assert np.allclose(commands,control(key,ref[key])["cmd"],atol=1e-7),key
    row.update(verify_shift(i-1,key,trace,commands))
   results.append(row)
  frames+=len(trace)
 print('frames',frames)
 (D/'metrics.json').write_text(json.dumps(results,indent=2))

def verify_live():
 from markings import paints
 data=json.loads((rev/'live.json').read_bytes())
 assert data['misses']==0
 spans={}
 divider=sh.union_all(list(paints(dividers_only=True)))
 for k,trace in data['traces'][0].items():
  trace=np.asarray(trace)
  assert len(trace)==330 and dist(trace)[-1]>35
  h=swept(k,trace[:,:3])
  spans[k]=h
  assert sh.covers(newroad,h).all()
  print('live',k,'axis, paint, kerb',*[round(sh.distance(h,g).min(),4) for g in (axes[9],divider,newroad.boundary)])
  assert min(sh.distance(h,g).min() for g in (axes[9],divider,newroad.boundary))>.08
 gap=sh.distance(spans['Cherry'],spans['Honey']).min()
 print('live meeting',gap)
 assert gap>.45

if __name__=='__main__':
 if '--live' in sys.argv:verify_live()
 elif '--verify' in sys.argv:verify()
 else:prepare()
