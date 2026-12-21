import bpy as b, math as m, sys
from pathlib import Path
from mathutils import Vector,Matrix
src=(Path(__file__).parent.parent/'oak/oak.py').read_text()
exec(src[:src.index('groups={}')])
d=Path(__file__).parent
s.cycles.samples=24
s.render.use_persistent_data=True
b.context.preferences.filepaths.save_version=0
prefs=b.context.preferences.addons['cycles'].preferences
for device in prefs.get_devices_for_type('OPTIX'):
 if device.type=='OPTIX':
  prefs.compute_device_type='OPTIX'
  device.use=True
  s.cycles.device='GPU'
def metal(n,h,r=.37,a=.26):
 t=mat(n,h);bs=t.node_tree.nodes['Principled BSDF']
 bs.inputs['Metallic'].default_value=a;bs.inputs['Roughness'].default_value=r
 return t
def group(n):
 c=b.data.collections.new(n);s.collection.children.link(c)
 for obj in list(s.collection.objects):
  if obj.type not in ('LIGHT','CAMERA'):
   c.objects.link(obj);s.collection.objects.unlink(obj)
def ring(name,x,y,z,r,rim,t):
 b.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=rim,major_segments=160,minor_segments=8,location=(x,y,z))
 o=finish(b.context.object,name,t,0)
 for p in o.data.polygons:p.use_smooth=True
 return o
wood=mat('Oat maple','E8BD91',True)
body=mat('Maple end grain','DEAD81',True)
ivory=mat('Warm enamel','F8E8C9')
linen=mat('Linen','F3DDB5')
black=metal('Espresso vinyl','272526',.36,.33)
rubber=mat('Turntable mat','493D34')
track=metal('Microgrooves','423C3B',.43,.26)
label=mat('Pear label','7C9F64')
gold=metal('Satin spindle','F3CA80',.35,.44)
inset=mat('Almond','BB8C65')
shadow(0,0,.65,.65,.29)
for x in (-.39,.39):
 for y in (-.39,.39):
  shadow(x,y,.117,.117,.4)
  rod((x,y,.001),(x*.963,y*.963,.146),.049,body,.062)
# One continuous rounded cabinet profile with a softened aperture.
def loop(w,h,r):
 out=[]
 for j in range(4):
  for k in range(13):
   a=m.pi*(j+k/12)/2
   out.append(((w-r)*(1 if j in [0,3] else -1)+r*m.cos(a),.442+(h-r)*(1 if j<2 else -1)+r*m.sin(a)))
 return out
outer=loop(.50,.324,.064);inner=loop(.43,.254,.028)
n=len(outer)
verts=[(x,y,z) for path,y in [(outer,-.5),(outer,.5),(inner,.5),(inner,-.5)] for x,z in path]
faces=[]
for i in range(4):
 for j in range(n):
  k=(j+1)%n;u=i*n;v=((i+1)%4)*n
  faces.append((u+j,v+j,v+k,u+k))
me=b.data.meshes.new('Maple joinery');me.from_pydata(verts,[],faces);me.update()
o=b.data.objects.new('Waterfall edge',me);s.collection.objects.link(o);finish(o,'Waterfall edge',wood,.016)
box('Back panel',(0,.443,.442),(.876,.085,.516),body,.022)
group('01   •   One tile maple cabinet')
colors=[mat('Jacket '+str(i),col) for i,col in enumerate(['F5D496','8DAB8A','E88D61','F6E2BF','7B9A7C'])]
for i,x in enumerate([-.366,-.282,-.198,-.114,.012]):
 tilt=-.20 if i==4 else 0
 p=Vector((x,-.194+.009*m.cos(i*2),.420 if not tilt else .422))
 def jacket(n,offset,size,c,r):
  o=box(n,p+Matrix.Rotation(tilt,3,'Y')@Vector(offset),size,c,r);o.rotation_euler.y=tilt
 jacket('Sleeve',(0,0,0),(.078,.464,.46),colors[i],.011)
 if i in [0,2,4]:
  for z in [-.16,-.136]:jacket('Spine foil',(0,-.232,z),(.057,.003,.007),ivory,.001)
group('02   •   Record sleeves')
box('Soft edge deck',(0,0,.795),(.887,.887,.068),ivory,.032)
x,y=-.059,.017
disk(.835,.352,.022,rubber,x,y,'Rubber mat')
disk(.852,.355,.019,black,x,y,'Vinyl')
for i,r in enumerate([.153,.194,.246,.302,.34]):
 ring('Track gap',x,y,.861,r,.0019,track)
for i in range(17):ring('Fine groove',x,y,.861,.157+i*.011,.00055,track)
disk(.863,.129,.005,label,x,y,'Pistachio')
ring('Paper border',x,y,.865,.118,.0017,linen)
disk(.877,.016,.033,gold,x,y,'Centre pin')
group('03   •   Record and platter')
b.ops.object.empty_add(type='PLAIN_AXES',location=(x,y,0))
rot=b.context.object;rot.name='Play  •  33 ⅓ rpm';rot.empty_display_size=.045
for i,(a,c,w,h,t) in enumerate([(.061,.019,.019,.04,-.75),(.075,-.016,.014,.028,-1.88)]):
 o=oval((a,c,.865),(.002,.002,.002),ivory);o.scale=(w,h,.002);o.rotation_euler.z=t;o.parent=rot;o.name='Leaf print'
rot.rotation_euler.z=0;rot.keyframe_insert(data_path='rotation_euler',frame=1)
rot.rotation_euler.z=-m.tau;rot.keyframe_insert(data_path='rotation_euler',frame=73)
for f in rot.animation_data.action.fcurves:
 for k in f.keyframe_points:k.interpolation='LINEAR'
 f.modifiers.new('CYCLES')
s.frame_start=1;s.frame_end=72;s.render.fps=40;s.frame_set(1)
group('04   •   Little Leaf label')
u,v=.336,.312
disk(.856,.072,.058,inset,u,v,'Pivot foot')
disk(.901,.067,.086,linen,u,v,'Pivot')
disk(.943,.045,.008,gold,u,v,'Pin cap')
rod((u,v,.906),(.29,-.14,.898),.015,gold)
rod((.29,-.14,.898),(.194,-.216,.898),.015,gold)
oval((.29,-.14,.898),(.015,.015,.015),gold)
box('Headshell',(.193,-.216,.898),(.07,.139,.047),linen,.017).rotation_euler.z=-.914
box('Needle',(.165,-.238,.869),(.025,.027,.016),rubber,.005)
box('Switch recess',(.345,-.335,.829),(.067,.129,.012),inset,.005)
box('Start',(.345,-.307,.848),(.054,.067,.039),sage,.009)
group('05   •   Tonearm')
place(0,(0,0,19/Z),86/ppu,86*16,86*16)
b.context.view_layer.update()
print('CAMERA',s.render.resolution_x,ppu,Z)
if "--label" not in sys.argv:b.ops.wm.save_as_mainfile(filepath=str(d/'Little-Leaf-Vinyl.blend'),compress=True)
if '--label' in sys.argv:
 for o in s.objects:
  if o.type=='MESH' and o.parent!=rot and o.name not in ("Pistachio","Paper border","Centre pin"):o.hide_render=True
 place(0,(x,y,.865),16/ppu,256,128)
 s.cycles.samples=8
 for i in range(72):
  s.frame_set(i+1);render('label%02d.png'%i)
else:
 for i in range(4):
  render('Deck%d.png'%i)
  for o in s.objects:
   if not o.parent and o.type not in ('CAMERA','LIGHT'):
    o.matrix_world=Matrix.Rotation(-m.pi/2,4,'Z')@o.matrix_world
  b.context.view_layer.update()


