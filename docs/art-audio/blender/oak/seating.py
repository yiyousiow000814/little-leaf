# Blender 4.5: open Oak.blend and run -P seating.py from a scratch directory.
# The editable study and four local-space tracks are written to that directory.
from pathlib import Path
import bpy as b,json,math as m,os
from mathutils import Matrix as M,Vector as V,Quaternion as Q
root=Path(__file__).resolve().parents[4]
crew=root/'game/assets/furniture/kitchen/crew'
d=Path.cwd()
s=b.context.scene
for ob in list(s.objects):
 if ob.type!='MESH':continue
 if ob.get('part') in ('Seat','Back','Table'):
  ob.hide_set(False);ob.hide_render=False
  if ob.get('part')=='Table':ob.location.y+=1
 else:b.data.objects.remove(ob,do_unlink=True)
kind=os.getenv('CAST_KIND','rabbit')
src=(crew/(kind+'.glb.bin')).read_bytes()
nodes=json.loads(src[20:20+int.from_bytes(src[12:16],'little')])['nodes']
# Keep the pom above the cushion even with the spine upright.
if kind=='rabbit':
 import struct
 size=int.from_bytes(src[12:16],'little')
 doc=json.loads(src[20:20+size])
 mesh=next(o for o in doc['meshes'] if o['name']=='Tail')
 a=doc['accessors'][mesh['primitives'][0]['attributes']['POSITION']]
 start=doc['bufferViews'][a['bufferView']]['byteOffset']
 binary=bytearray(src[28+size:])
 lift=19.55-a['min'][1]
 for i in range(a['count']):
  offset=start+i*12+4
  struct.pack_into('<f',binary,offset,struct.unpack_from('<f',binary,offset)[0]+lift)
 for edge in ('min','max'):a[edge][1]+=lift
# Fold the brush to the side at the seat, preserving the walk targets.
if kind=='fox':
 import struct
 size=int.from_bytes(src[12:16],'little')
 doc=json.loads(src[20:20+size])
 mesh=doc['meshes'][0]
 primitive=mesh['primitives'][0]
 names=mesh['extras']['targetNames']
 binary=bytearray(src[28+size:28+size+doc['buffers'][0]['byteLength']])
 while names[-1] in ('Seated curl','Seated flick'):
  names.pop();primitive['targets'].pop();mesh['weights'].pop()
  for _ in range(2):
   doc['accessors'].pop()
   del binary[doc['bufferViews'].pop()['byteOffset']:]
 pivot=V((0,20,-8))
 axis=V((0,.44,-.90)).normalized()
 down=V((0,axis.z,-axis.y))
 for label,curvature,yaw in [('Seated curl',.147,-104),('Seated flick',.124,-96)]:
  rotations=[]
  rotation=Q((0,1,0),m.radians(yaw))@Q((1,0,0),m.radians(12))
  target={}
  for attr in ['POSITION','NORMAL']:
   a=doc['accessors'][primitive['attributes'][attr]]
   start=doc['bufferViews'][a['bufferView']].get('byteOffset',0)+a.get('byteOffset',0)
   delta=[]
   for i in range(a['count']):
    v=V(struct.unpack_from('<3f',binary,start+i*12))
    if attr=='POSITION':
     # Smooth bend around a diagonal axis along the brush, keeping the underside clear of the seat.
     u=v-pivot
     along=u.dot(axis)
     length=max(0.,along-12)
     angle=min(2.28,length*curvature)
     arc=axis*(m.sin(angle)/curvature-length) + Q((1,0,0),-angle)@(axis*(length-angle/curvature))+down*((1-m.cos(angle))/curvature)
     bend=Q((1,0,0),-angle)
     rotations.append(rotation@bend)
     w=pivot+V((0,4.5,0))+rotation@(axis*along+arc+bend@(u-axis*along))
     hang=min(1.,length/16)
     w+=V((2, -10 if label=='Seated curl' else -7, 0))*hang**2
    else:w=rotations[i]@v
    delta.append(w-v)
   target[attr]=len(doc['accessors'])
   doc['accessors'].append(dict(bufferView=len(doc['bufferViews']),componentType=5126,count=len(delta),type='VEC3',min=list(map(min,zip(*delta))),max=list(map(max,zip(*delta)))))
   doc['bufferViews'].append(dict(buffer=0,byteOffset=len(binary),byteLength=12*len(delta),target=34962))
   for v in delta:binary+=struct.pack('<3f',*v)
  primitive['targets'].append(target);names.append(label);mesh['weights'].append(0.)
 doc['buffers'][0]['byteLength']=len(binary)
if kind in ("fox","rabbit"):
 head=json.dumps(doc,separators=(',',':')).encode()
 head+=b' '*(-len(head)%4)
 src=struct.pack('<4sIII4s',b'glTF',2,28+len(head)+len(binary),len(head),b'JSON')+head+struct.pack('<I4s',len(binary),b'BIN\0')+binary
(d/'cast.glb').write_bytes(src)
b.ops.import_scene.gltf(filepath=str(d/'cast.glb'),bone_heuristic='BLENDER',import_shading='NORMALS')
rig=next(o for o in s.objects if o.type=='ARMATURE')
for ob in list(s.objects):
 if ob.name.startswith(('Hat','Pad','Sling')):ob.hide_render=True;ob.hide_set(True)

j=json.loads((crew/'service.json').read_text())
idle=j['idle0'][0][1]
sit=j['seat4'][0][1]

unit=39*m.sqrt(2)
scale=.91*1.15*1.15
fac=scale/unit
rig.scale=(fac,)*3
rig.rotation_mode='XYZ'
rig.rotation_euler.z=m.pi
bones=rig.pose.bones
def q(v):return Q((v[3],*v[:3])).normalized()
def mat(v):return M.LocRotScale(V(v[:3]),q(v[3:]),None)
def data(p):
 a=p.to_quaternion()
 return [round(x,6) for x in [*p.translation,a.x,a.y,a.z,a.w]]
def transform(v,r):return M.LocRotScale(V(v),r,None)
bind={o['name']:transform(o.get('translation',(0,0,0)),q(o.get('rotation',(0,0,0,1)))) for o in nodes[:16]}
coord=M.Rotation(m.pi/2,4,'X')
corr={}
absolute={}
for bone in bones:
 n=bone.name
 absolute[n]=(absolute[bone.parent.name] if bone.parent else M.Identity(4))@bind[n]
 corr[n]=(coord@absolute[n]).inverted()@bone.bone.matrix_local
def pose_key(local,frame):
 if kind=='fox':
  keys=b.data.objects['Brush'].data.shape_keys.key_blocks
  flick=.42+.31*m.sin(frame*.093)+.13*m.sin(frame*.174)
  for label,w in [('Seated curl',1-flick),('Seated flick',flick)]:
   keys[label].value=w
   keys[label].keyframe_insert('value',frame=frame)
 for bone in bones:
  n=bone.name
  parent=bone.parent
  base=parent.bone.matrix_local.inverted()@bone.bone.matrix_local if parent else bone.bone.matrix_local
  offset=corr[parent.name].inverted() if parent else coord
  bone.matrix_basis=base.inverted()@offset@local[n]@corr[n]
  bone.keyframe_insert('location',frame=frame)
  bone.keyframe_insert('rotation_quaternion',frame=frame)
def smooth(a,b,x):
 t=min(1,max(0,(x-a)/(b-a)))
 return t*t*(3-2*t)
def ramp(t,keys):
 for (a,u),(b0,v) in zip(keys,keys[1:]):
  if t<=b0:return u+(v-u)*smooth(a,b0,t)
 return keys[-1][1]
def rot(x,y=0,z=0):return Q((0,0,1),z)@Q((0,1,0),y)@Q((1,0,0),x)
def aim(j,n1,n2,target,pole):
 a,b0=j[n1],j[n2]
 delta=V(target)-a.translation
 axis=delta.normalized()
 length=b0.translation.length
 lower=j[n2.replace('Calf','Foot').replace('Fore','Paw')].translation.length
 dist=min(length+lower-.001,delta.length)
 mid=(length*length-lower*lower+dist*dist)/(2*dist)
 elbow=axis*mid+(V(pole)-axis*axis.dot(V(pole))).normalized()*m.sqrt(max(0,length*length-mid*mid))
 qa=a.to_quaternion()
 qb=qa@b0.to_quaternion()
 qa=(qa@V((0,1,0))).rotation_difference(elbow.normalized())@qa
 qb=(qb@V((0,1,0))).rotation_difference((axis*dist-elbow).normalized())@qb
 j[n1]=transform(a.translation,qa)
 j[n2]=transform(b0.translation,qa.inverted()@qb)
 return qb
def key(t,side,leaving):
 # t=0 side stance; t=1 seated. Each step has its own contact window.
 j={n:mat(row) for n,row in idle.items()}
 weight=smooth(.26,.90,t)
 lean=ramp(t,[(0,0),(.36,.17),(.60,.27),(1,.025)])
 if leaving:lean=ramp(t,[(0,0),(.43,.14),(.74,.30),(1,.025)])
 lateral=(.50 if leaving else .53)*(1-t)+.035*m.sin(2*m.pi*t)
 fwd=ramp(t,[(0,.075),(.24,.178),(.60,.172),(1,.14)])
 z=-1.9628+(14.75/(m.sqrt(.75)*scale)-19.23+1.9628)*weight
 j['Root']=transform((0,z,0),Q())
 j['Body']=transform(j['Body'].translation,rot(lean,-side*.16*(1-weight),side*.055*m.sin(m.pi*t)))
 j['Head']=transform(j['Head'].translation,rot(.045*m.sin(m.pi*t)-.32*lean,side*.12*(1-weight)))
 for sign,end in [(1,'.L'),(-1,'.R')]:
  lead=sign==side
  thigh,calf,foot='Thigh'+end,'Calf'+end,'Foot'+end
  sole=(j[thigh]@j[calf]@j[foot]).to_quaternion()
  # Reach around the leading corner, then tuck the trailing shoe in.
  u=smooth(.00,.27,t) if lead else smooth(.23,.56,t)
  lift=(2.0 if lead else 1.45)*m.sin(m.pi*u)
  reach=(.341-fwd)*unit/scale
  if lead:
   center=.30
   lock=smooth(.09,.31,t)*(1-smooth(.54,.82,t))
   lift+=2.4*m.sin(m.pi*smooth(.54,.82,t))
   foot_x=(lateral-center)*lock+lateral*smooth(.56,.82,t)
  else:
   foot_x=(lateral-.48)*(1-smooth(.18,.50,t))+lateral*smooth(.40,.73,t)
  ankle=V((sign*6.36+side*foot_x/fac,6.10/scale-z+lift,reach*u))
  lower=aim(j,thigh,calf,ankle,(sign*.08,0,1))
  j[foot]=transform(j[foot].translation,lower.inverted()@sole)
  arm='Upper'+end
  hand='Fore'+end
  aim(j,arm,hand,(sign*(16-5*weight),3.8+2.1*weight,4+7*weight+1.6*m.sin(m.pi*t)),(sign*.72,-1,-.45))
 return j,side*lateral,fwd
chairs=[o for o in s.objects if o.get("part") in ("Seat","Back")]
def slide(k):
 j,x,y=key(1,-1,False)
 # The feet brace, then draw in under the knees.
 for sign,end in [(1,'.L'),(-1,'.R')]:
  n,c,a='Thigh'+end,'Calf'+end,'Foot'+end
  sole=(j[n]@j[c]@j[a]).to_quaternion()
  target=(j[n]@j[c]@j[a]).translation
  target.z-=1.5*m.sin(m.pi*k)
  lower=aim(j,n,c,target,(sign*.08,0,1))
  j[a]=transform(j[a].translation,lower.inverted()@sole)
  aim(j,'Upper'+end,'Fore'+end,(sign*(11+3*m.sin(m.pi*k)),5.9,11-6*m.sin(m.pi*k)),(sign*.72,-1,-.45))
 return j,x,y
def bite(k):
 j,x,y=slide(1)
 # Spoon bowl 6 units beyond the wrist, above the diner-side half of the plate.
 u=smooth(.14,.46,k)*(1-smooth(.58,.93,k))
 tilt=.35-.65*u
 chest=rot(.26-.22*u,.225-.19*u)
 j['Body']=transform(j['Body'].translation,chest)
 j['Head']=transform(j['Head'].translation,rot(.09+.025*u,-.15+.13*u))
 # First lift the spoon, then arc in towards the muzzle.
 target=V((-6.0+2*u,35.65+9.1*u+1.25*m.sin(m.pi*u),26.3-16.6*u))
 local=(j['Root']@j['Body']).inverted()@(target/scale)
 aim(j,'Upper.R','Fore.R',local,(-.68,-1,-.24))
 hand=(j['Root']@j['Body']@j['Upper.R']@j['Fore.R']@j['Paw.R']).translation*scale
 return j,tilt,hand
s.render.fps=30
s.frame_start=1;s.frame_end=156
original={o:o.location.copy() for o in chairs}
for f in range(1,157):
 s.frame_set(f)
 leaving=f>115
 t=min(1,(156-f)/41 if leaving else (f-1)/39)
 tuck=smooth(43,65,f)*(1-smooth(93,114,f))
 j,x,y=slide(tuck) if t>=1 else key(t,1 if leaving else -1,leaving)
 shift=.15*tuck-.13
 for o in chairs:
  o.location=original[o]+V((0,shift,0))
  o.keyframe_insert('location',frame=f)
 rig.location=(x,y+shift,0)
 rig.keyframe_insert('location',frame=f)
 pose_key(j,f)
from mathutils.bvhtree import BVHTree
def bvh(o,g):
 obj=o.evaluated_get(g)
 me=obj.data
 pts=[obj.matrix_world@v.co for v in me.vertices]
 return BVHTree.FromPolygons(pts,[p.vertices[:] for p in me.polygons]),min(p.z for p in pts)
s.frame_set(1)
g=b.context.evaluated_depsgraph_get()
obstacles={o.name:bvh(o,g)[0] for o in s.objects if o.type=='MESH' and o.get('part') in ('Table','Seat','Back') and 'hadow' not in o.name}
hits={}
for f in range(1,157):
 s.frame_set(f)
 obstacles.update({o.name:bvh(o,g)[0] for o in chairs if 'hadow' not in o.name})
 for ob in rig.children:
  if ob.type!='MESH' or ob.hide_render:continue
  tree,h=bvh(ob,g)
  if ob.name==('Fur' if kind=='fox' else 'Legs') and f%5==0:print("SOLES",f,round(h*unit,3))
  for name,solid in obstacles.items():
   if tree.overlap(solid):hits.setdefault(ob.name+' '+name,[]).append(f)
print("HITS",{k:(min(v),max(v),len(v)) for k,v in hits.items()})
# Isolate the full bite on the seated rig, checking the same solids.
for f in range(74):
 j,tilt,hand=bite(f/73)
 if f in [0,37]:print('SPOON',f,hand+rot(tilt)@V((0,0,6)))
 pose_key(j,300+f)
 for o in chairs:
  o.location=original[o]+V((0,.02,0))
  o.keyframe_insert('location',frame=300+f)
 rig.location=(0,.16,0)
 rig.keyframe_insert("location",frame=300+f)
 s.frame_set(300+f)
 obstacles.update({o.name:bvh(o,g)[0] for o in chairs if 'hadow' not in o.name})
 for ob in rig.children:
  if ob.type!='MESH' or ob.hide_render:continue
  tree,h=bvh(ob,g)
  for name,solid in obstacles.items():
   if tree.overlap(solid):hits.setdefault(ob.name+' '+name,[]).append(300+f)
print("WITH_BITE",{k:(min(v),max(v),len(v)) for k,v in hits.items()})
s.frame_set(76)
for o in s.objects:
 if o.type=='LIGHT':o.hide_render=False
cam=s.camera
def camera(v):
 center=V((0,.12,1.03))
 cam.location=center+V(v)*4
 cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.ortho_scale=3.35
camera((m.sqrt(1.5),-m.sqrt(1.5),1))
s.render.resolution_x=512;s.render.resolution_y=512
s.cycles.samples=5
s.render.film_transparent=False
s.render.filepath='//preview/'
b.ops.wm.save_as_mainfile(filepath=str(d/'Seating.blend'))
# Sample Blender pose channels in the GLB's original local coordinate system.
bank={}
for leaving in [False,True]:
 for side in [-1,1]:
  track=[]
  for i in range(17):
   t=i/16
   j,x,y=key(t,side,leaving)
   pose_key(j,200+i)
   sample={}
   for bone in bones:
    n=bone.name
    parent=bone.parent
    base=parent.bone.matrix_local.inverted()@bone.bone.matrix_local if parent else bone.bone.matrix_local
    local=(corr[parent.name] if parent else coord.inverted())@base@bone.matrix_basis@corr[n].inverted()
    sample[n]=data(local)
   track.append([0,sample,[round(abs(x),6),round(y,6)]])
  bank[('rise' if leaving else 'sit')+('L' if side<0 else 'R')]=track
bank["tuck"]=[[0,{n:data(v) for n,v in slide(i/16)[0].items()}] for i in range(17)]
bank["bite"]=[]
for i in range(25):
 j,tilt,_=bite(i/24)
 bank["bite"].append([round(tilt,6),{n:data(v) for n,v in j.items()}])
(d/'chair.json').write_text(json.dumps(bank,separators=(',',':')))
