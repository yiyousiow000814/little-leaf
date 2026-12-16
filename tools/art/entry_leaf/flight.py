import bpy as b, math, os,sys,json
from math import *
from mathutils import Vector
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES'
s.cycles.samples=16
s.cycles.use_denoising=False
s.cycles.max_bounces=0
s.render.resolution_x,s.render.resolution_y=1360,880
s.render.resolution_percentage=100
s.render.film_transparent=True
s.render.image_settings.color_mode='RGBA'
s.view_settings.view_transform='Standard'
s.render.fps=60
s.frame_start=1;s.frame_end=517
b.ops.object.camera_add()
cam=b.context.object;s.camera=cam
cam.data.clip_end=1000
def ease(a,b,t):
 x=min(1,max(0,(t-a)/(b-a)));return x*x*(3-2*x)
def node(n,parent=None,xyz=(0,0,0)):
 o=b.data.objects.new(n,None);s.collection.objects.link(o);o.parent=parent;o.location=xyz;o.empty_display_size=.08;return o
def pose(o,loc,rot,f,scale=None):
 for key,x in [('location',loc),('rotation_euler',rot),('scale',None if scale is None else (scale,)*3)]:
  if x!=None:setattr(o,key,x);o.keyframe_insert(data_path=key,frame=f)
leaf=node('Title sprig',cam)
# Curved grid in midrib space. Map the original sprig exactly in resting pose.
mat=b.data.materials.new('Original wordmark leaf')
mat.use_nodes=True
n=mat.node_tree.nodes; link=mat.node_tree.links.new
tex=n.new('ShaderNodeTexImage');tex.image=b.data.images.load(os.path.abspath('sprig.png'));tex.image.pack()
em=n.new('ShaderNodeEmission');link(tex.outputs['Color'],em.inputs[0])
mix=n.new('ShaderNodeMixShader');link(tex.outputs['Alpha'],mix.inputs[0])
link(n.new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[1])
link(em.outputs[0],mix.inputs[2]);link(mix.outputs[0],n['Material Output'].inputs[0])
verts=[];faces=[];uv=[]
for i in range(31):
 for j in range(19):
  u=i/24-.11;v=j/20-.45
  verts.append((u,v,0))
  uv.append(((663+52*u+73*v)/783,1-(433+73*u-52*v)/518))
  k=i*19+j
  if i*j:faces.append((k-20,k-1,k,k-19))
m=b.data.meshes.new('Vein aligned flexible surface');m.from_pydata(verts,[],faces);m.update()
o=b.data.objects.new('Leaf',m);s.collection.objects.link(o);o.parent=leaf
m.materials.append(mat);layer=m.uv_layers.new()
for l in m.loops:layer.data[l.index].uv=uv[l.vertex_index]
o.shape_key_add(name='Flat');fold=o.shape_key_add(name='Cupped edges');fold.slider_min=-1
for i,(u,v,_) in enumerate(verts):fold.data[i].co.z=.18*u*u+.73*v*v+.31*u*v
def screen(x,y,z,F):return ((x-680)*z/F,(440-y)*z/F,-z)
# Time, stem location, bank, blade length, side roll. Hermite tangents
# are shared at each knot, including zero velocity at rest.
keys=[
 (0,920,520,-.952,79,0),
 (.76,920,520,-.952,79,0),
 (1.02,920,520,-.845,79,.16),
 (1.21,920.5,519.4,-.979,79,-.12),
 (1.32,921.3,520.6,-1.008,79,-.09),
 (1.398,922.6,523.8,-1.037,79,.026),
 (1.485,924.4,536.6,-1.137,79.8,.26),
 (1.59,922,567,-1.365,81,.56),
 (1.72,907,621,-1.82,83,.86),
 (1.99,826,679,-2.97,93,.09),
 (2.37,656,624,-3.29,99,-.83),
 (2.63,618,558,-2.65,102,-.42),
 (2.98,652,543,-1.54,96,.83),
 (3.23,710,561,-.56,91,1.04),
 (3.68,834,387,.19,87,-.28),
 (3.90,837,316,-.09,83,-.78),
 (4.18,758,279,-1.64,74,.63),
 (4.49,649,298,-2.9,69,.14),
 (4.86,582,242,-3.31,63,-1.04),
 (5.13,604,168,-4.5,59,-.22),
 (5.51,709,93,-5.99,49,.92),
 (5.85,737,32,-6.35,39,-.50),
 (6.16,704,24,-5.61,32,-.14),
 (6.62,689,59,-5.32,20,.46),
 (7.02,688.5,73,-5.65,12.5,0),
 (9,688.5,73,-5.65,12.5,0)]
def wind(t):
 j=next(j for j in range(len(keys)-1) if keys[j+1][0]>=t)
 a,b=keys[j:j+2];dt=b[0]-a[0];u=(t-a[0])/dt
 def slope(i,k):
  if i==0 or i==len(keys)-1:return 0
  l,m,r=keys[i-1:i+2]
  if (r[k]-m[k])*(m[k]-l[k])<=0:return 0
  return (r[k]-l[k])/(r[0]-l[0])
 return [a[k]+(b[k]-a[k])*u*u*(3-2*u)+dt*u*(1-u)*((1-u)*slope(j,k)-u*slope(j+1,k)) for k in range(1,6)]
data=[]
for f in range(1,518):
 t=(f-1)/60
 dive=ease(1.55,4.83,t);pitch=radians(-6+36*dive)
 F=1110/(1-.94*ease(3.1,4.87,t))
 height=11.6-5.3*dive
 pose(cam,(0,7*dive,height),(pi/2-pitch,0,0),f)
 cam.data.lens=F*36/1360;cam.data.keyframe_insert(data_path='lens',frame=f)
 data.append([F,pitch,height])
 x,y,r,size,roll=wind(t)
 z=10.5-3*ease(1.4,2.8,t)+4*ease(3.0,6.8,t)
 fold.value=.18*ease(.85,1.27,t)*(1-ease(1.27,1.65,t))+ease(1.23,1.85,t)*(.42+.51*sin(6.9*t))*(1-ease(6.3,7,t))
 fold.keyframe_insert(data_path='value',frame=f)
 pose(leaf,screen(x,y,z,F),(roll,.16*sin(7*t)*ease(1.45,1.85,t)*(1-ease(6.15,7,t)),r),f,size*z/F)
json.dump(data,open('cam.json','w'))
s.frame_set(101)
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Flight.blend'))
s.render.filepath=os.path.abspath('fix')+'/'
s.frame_start=45;s.frame_end=423
s.render.use_border=True
for f in [1]+list(range(45,424)):
 t=(f-1)/60
 pts=[wind(t)[:2]]
 pad=125 if t<5 else 70
 s.render.border_min_x=max(0,(min(v[0] for v in pts)-pad)/1360)
 s.render.border_max_x=min(1,(max(v[0] for v in pts)+pad)/1360)
 s.render.border_min_y=max(0,1-(max(v[1] for v in pts)+pad)/880)
 s.render.border_max_y=min(1,1-(min(v[1] for v in pts)-pad)/880)
 s.frame_set(f);s.render.filepath=os.path.abspath('fix/%04d.png'%f)
 b.ops.render.render(write_still=True)
