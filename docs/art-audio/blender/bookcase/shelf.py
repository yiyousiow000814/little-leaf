import bpy as b, math as m, random
from mathutils import Vector
from pathlib import Path
d=Path.cwd()
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES'
s.cycles.samples=12
s.cycles.use_denoising=True
s.cycles.max_bounces=5
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGBA'
s.render.film_transparent=True
s.render.resolution_percentage=100
s.world=b.data.worlds.new('Soft fill')
s.world.use_nodes=True
s.world.node_tree.nodes['Background'].inputs[0].default_value=(1,.96,.885,1)
s.world.node_tree.nodes['Background'].inputs[1].default_value=.72
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
def srgb(hex):
 return tuple(((v/255+.055)/1.055)**2.4 for v in bytes.fromhex(hex))+(1,)
def mat(name,h,wood=False):
 t=b.data.materials.new(name); t.use_nodes=True
 n=t.node_tree.nodes;l=t.node_tree.links.new
 bs=n['Principled BSDF'];bs.inputs['Roughness'].default_value=.54
 c=srgb(h);bs.inputs[0].default_value=c
 if wood:
  v=n.new('ShaderNodeTexCoord'); k=n.new('ShaderNodeVectorMath');k.operation='MULTIPLY';k.inputs[1].default_value=(5,36,25)
  a=n.new('ShaderNodeTexNoise');a.inputs['Scale'].default_value=3.1;a.inputs['Detail'].default_value=2
  ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=tuple(q*.75 for q in c[:3])+(1,);ramp.color_ramp.elements[1].color=tuple(q*1.19 for q in c[:3])+(1,)
  l(v.outputs['Object'],k.inputs[0]);l(k.outputs[0],a.inputs[0]);l(a.outputs[0],ramp.inputs[0]);l(ramp.outputs[0],bs.inputs[0])
 return t
oak=mat('Honey oak','D6A06B',True);edge=mat('Soft maple','E2B27D',True);dark=mat('Inset oak','AC774B',True)
page=mat('Pages','F7E7C8'); gold=mat('Foil','E6C184')
colors=[mat('Linen '+str(i),c) for i,c in enumerate(['789883','ADC1A0','C4795C','D99C50','EBD6B3','698986','A5ADA0','B88A63'])]
# A small amount of scattered cloth colour survives in narrow gaps.
for cloth in colors:
 bs=cloth.node_tree.nodes['Principled BSDF']
 bs.inputs['Emission Color'].default_value=bs.inputs['Base Color'].default_value
 bs.inputs['Emission Strength'].default_value=.09
def finish(o,name,t,r):
 o.name=name;o.data.materials.append(t)
 if r:
  mod=o.modifiers.new('Edge radius','BEVEL');mod.width=r;mod.segments=5;mod.harden_normals=True
  o.modifiers.new('Soft normals','WEIGHTED_NORMAL')
 return o
def box(name,pos,dims,t,r=.008):
 b.ops.mesh.primitive_cube_add(size=1,location=pos);o=b.context.object;o.dimensions=dims
 b.ops.object.transform_apply(location=False,rotation=False,scale=True)
 return finish(o,name,t,r)
def shadow(x,y,w,h,a=.23):
 t=b.data.materials.new('Contact');t.use_nodes=True;n=t.node_tree.nodes;l=t.node_tree.links.new
 coord=n.new('ShaderNodeTexCoord');dist=n.new('ShaderNodeVectorMath');dist.operation='DISTANCE';dist.inputs[1].default_value=(.5,.5,0)
 ramp=n.new('ShaderNodeValToRGB');r=ramp.color_ramp;r.interpolation='EASE';r.elements[0].color=(a,a,a,1);r.elements[1].position=.49;r.elements[1].color=(0,0,0,1)
 mix=n.new('ShaderNodeMixShader');emit=n.new('ShaderNodeEmission');emit.inputs[0].default_value=srgb('603E23')
 l(coord.outputs['UV'],dist.inputs[0]);l(dist.outputs[1],ramp.inputs[0]);l(ramp.outputs[0],mix.inputs[0]);l(n.new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[1]);l(emit.outputs[0],mix.inputs[2]);l(mix.outputs[0],n['Material Output'].inputs[0])
 b.ops.mesh.primitive_plane_add(size=2,location=(x,y,-.0005-len(s.objects)*.000005))
 o=finish(b.context.object,'Soft contact',t,0);o.scale=(w,h,1);o.visible_shadow=False;o.visible_diffuse=False
H=61/(39*m.sqrt(1.5))
# Closed outline of a bent oak shell, full width at the sides.
def arc(w,h,rad):
 a=[(-w,.07)]
 for sign in [-1,1]:
  for i in range(15):
   theta=m.pi-(i+(14 if sign==1 else 0))*m.pi/28
   a.append((sign*(w-rad)+rad*m.cos(theta),h-rad+rad*m.sin(theta)))
 return a+[(w,.07)]
def extrude(name,a,y0,y1,t,r):
 N=len(a);vs=[(x,y,z) for y in (y0,y1) for x,z in a]
 fs=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]
 me=b.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update()
 o=b.data.objects.new(name,me);s.collection.objects.link(o);return finish(o,name,t,r)
extrude('Bent oak shell',arc(.5,H,.119)+arc(.439,H-.061,.058)[::-1],.08,.5,oak,.013)
extrude('Backboard',arc(.446,H-.05,.065),.459,.494,oak,.005)
for x in [-.436,.436]:
 for y in [.144,.318]:
  shadow(x,y,.095,.095,.42)
  box('Foot',(x,y,.054),(.084,.084,.108),dark,.017)
for x in [-.32,0,.32]:shadow(x,.217,.32,.21,.26)
rng=random.Random(81)
for row,base in enumerate([.105,.479,.853]):
 box('Shelf', (0,.278,base),(.895,.388,.048),edge,.009)
 x=-.412
 for i,c in enumerate([[0,5,1,4,2,7,3,4],[4,3,1,0,7,2,4,5],[5,0,1,4,7,3,6,0]][row]):
  w=rng.uniform(.077,.113);h=rng.uniform(.219,.302);y=rng.uniform(.119,.162)
  if row==1 and i==4:
   for k in range(3):
    mid=x+.165+.014*(k%2)
    box('Stacked book',(mid,.284,base+.063+.08*k),(.31,.258,.076),colors[[0,4,2][k]],.009)
    box('Gilt title',(mid,.154,base+.063+.08*k),(.114,.004,.007),gold,.002)
   break
  if x+w>.423:break
  X=x+w/2;Z=base+.024+h/2
  box('Pages',(X,y+.146,Z),(w-.014,.242,h-.012),page,.004)
  # Start behind the rounded spine. Coplanar side faces trapped the bounce light.
  for side in [-1,1]:box('Cloth cover',(X+side*(w/2-.0045),y+.155,Z),(.008,.236,h-.001),colors[c],.003)
  box('Rounded spine',(X,y+.023,Z),(w,.046,h),colors[c],.013)
  if (row+i)%3!=1:
   for dz in [-.31,.31]:box('Spine rule',(X,y,Z+h*dz),(w*.69,.002,.005),gold,.001)
  x+=w+.006
  if i==3:x+=.029
objs=list(s.objects)
def point(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
for pos,power,size,col in [((-2.6,-3.2,4.8),370,4.2,(1,.895,.77)),((3,-1,3.4),155,3.2,(.83,.94,1)),((-.7,2.8,3),210,3,(1,.94,.81))]:
 b.ops.object.light_add(type='AREA',location=pos);o=b.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.data.color=col;point(o,(0,0,.5))
b.ops.object.camera_add();cam=s.camera=b.context.object;cam.data.type='ORTHO'
def place(t,center,scale,w,h):
 v=Vector((m.sqrt(1.5),-m.sqrt(1.5),1));v.rotate(__import__('mathutils').Euler((0,0,t*m.pi/2)))
 cam.location=Vector(center)+v*4;point(cam,center);cam.data.ortho_scale=scale;s.render.resolution_x=w;s.render.resolution_y=h
def render(name):
 s.render.filepath=str(d/name);b.ops.render.render(write_still=True)
ppu=39*m.sqrt(2)
def camera(t):place(t,(0,0,32/(ppu*m.sqrt(.75))),104/ppu,1280,1664)
camera(0)
b.ops.wm.save_as_mainfile(filepath=str(d/'Leaf-Bookcase.blend'))
tile=mat('Floor','E9CEA6');gap=mat('Grout','C6A476');rim=mat('Alignment','648E80')
box('Floor',(0,0,-.043),(15,15,.04),gap,0)
for i in range(-3,4):
 for j in range(-3,4):box('Tile',(i,j,-.012),(.993,.993,.024),tile,.002)
for side in [-1,1]:
 box('Guide',(0,.498*side,.0006),(1,.006,.001),rim,0)
 box('Guide',(.498*side,0,.0006),(.006,1,.001),rim,0)
floor=[o for o in s.objects if o.type=='MESH' and o not in objs]
for t in [0,3,1,2]:
 place(t,(0,0,.56),2.65,910,868);render('Edge%d.png'%t)
for o in floor:o.hide_render=True
for t in range(4):
 camera(t);render('Shelf%d.png'%t)
