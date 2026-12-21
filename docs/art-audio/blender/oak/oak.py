# Run from a scratch directory using Blender 4.5 -b -P oak.py
import bpy as b, math as m
from pathlib import Path
from mathutils import Vector
# Reuse the exact shelf studio.
studio=(Path(__file__).resolve().parent.parent/'bookcase'/'shelf.py').read_text()
exec(studio[:studio.index('H=61/')]+studio[studio.index('def point('):studio.index('def camera(')])
Z=ppu*m.sqrt(.75)
sage=mat('Sage linen','91B49D');cream=mat('Cream stoneware','F5E6CE');brass=mat('Antique brass','C39855')
green=[mat('Foliage '+str(i),h) for i,h in enumerate(['52856A','779F70','A3BB7F','609475'])]
petal=mat('Apricot','F49E72');bud=mat('Saffron','EEB659')
def spin(name,profile,t,x=0,y=0,N=96,pleat=0):
 vs=[];fs=[]
 for j,(z,r) in enumerate(profile):
  for i in range(N):
   a=i*m.tau/N;q=r+pleat*m.cos(a*32)
   vs.append((x+q*m.cos(a),y+q*m.sin(a),z))
   if j:
    k=j*N+i;l=j*N+(i+1)%N
    fs.append((k-N,l-N,l,k))
 me=b.data.meshes.new(name);me.from_pydata(vs,[],fs)
 for f in me.polygons:f.use_smooth=True
 o=b.data.objects.new(name,me);s.collection.objects.link(o);return finish(o,name,t,0)
def disk(z,r,h,t,x=0,y=0,name='Trim'):
 b.ops.mesh.primitive_cylinder_add(vertices=96,radius=r,depth=h,location=(x,y,z))
 return finish(b.context.object,name,t,min(h*.36,r*.25))
def rod(a,c,r,t,top=None):
 a=Vector(a);c=Vector(c);v=c-a
 b.ops.mesh.primitive_cone_add(vertices=32,radius1=r,radius2=top or r,depth=v.length,location=(a+c)/2)
 o=finish(b.context.object,'Turned support',t,r*.27);o.rotation_euler=v.to_track_quat('Z','Y').to_euler()
def oval(p,r,t):
 b.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,location=p)
 o=finish(b.context.object,'Bud',t,0);o.scale=r
 for f in o.data.polygons:f.use_smooth=True
 return o
groups={}
def group(key):
 groups[key]=[o for o in s.objects if o.type=='MESH' and not o.get('part')]
 c=b.data.collections.new(key);s.collection.children.link(c)
 for o in groups[key]:
  o['part']=key
  c.objects.link(o);s.collection.objects.unlink(o)
# One grid cell with eased edges, the same 27 px service plane as before.
shadow(0,0,.60,.60,.19)
for x in (-.345,.345):
 for y in (-.345,.345):
  rod((x,y,0),(x*.90,y*.90,.505),.030,oak,.045)
  shadow(x,y,.09,.09,.4)
box('Apron',(0,0,.461),(.765,.765,.075),oak,.024)
box('Inset trim',(0,0,.497),(.925,.925,.026),dark,.012)
box('Oak dining top',(0,0,27/Z-.032),(1,1,.064),edge,.030)
group('Table')
# Seat the coat below the standing hip while keeping both shoes grounded.
drop=(18-14.75)/Z
for x in [-.18,.18]:
 for y in [-.18,.18]:
  offset=.092 if y>0 else 0
  rod((x*1.1,y*1.1-offset,0),(x,y-offset,.336-drop),.023,oak,.034)
  shadow(x*1.1,y*1.1-offset,.07,.07,.42)
shadow(0,0,.37,.37,.20)
box('Seat shell',(0,-.05,.306-drop),(.45,.45*.78,.063),oak,.03)
box('Sage cushion',(0,-.041,14.75/Z-.027),(.434,.41*.78,.054),sage,.026)
group('Seat')
for x in [-.18,.18]:rod((x,-.184,.32-drop),(x,-.224,.679),.024,oak)
box('Curved rail',(0,-.222,.628),(.462,.072,.147),edge,.035).rotation_euler.x=.115
group('Back')
shadow(0,0,.34,.34,.35);shadow(0,0,.197,.197,.43)
disk(.030,.176,.057,oak);disk(.063,.15,.024,brass)
spin('Lamp foot',[(.07,.118),(.093,.116),(.125,.09),(.16,.041),(.20,.03)],sage)
rod((0,0,.18),(0,0,1.37),.029,oak)
for z in [.205,1.24,1.32]:disk(z,.042,.036,brass)
shade=mat('Pleated linen','FFE3A7')
spin('Pleated shade',[(1.29,.274),(1.306,.278),(1.652,.165),(1.665,.159)],shade,N=256,pleat=.006)
disk(1.297,.281,.023,edge);disk(1.66,.17,.02,edge);disk(1.675,.043,.026,brass)
oval((0,0,1.704),(.034,.034,.034),oak)
rod((.117,0,1.04),(.117,0,1.29),.005,brass);oval((.117,0,1.035),(.021,.021,.033),sage)
group('Lamp')
shadow(0,0,.32,.32,.35);shadow(0,0,.18,.18,.44)
disk(.029,.18,.05,oak)
spin('Stoneware',[(.047,.133),(.056,.151),(.09,.165),(.307,.198),(.334,.19),(.35,.177),(.35,.161),(.305,.158)],cream)
disk(.307,.166,.016,dark);disk(.12,.174,.045,sage)
rod((0,0,.3),(.018,0,1.16),.022,green[0],.012)
for i in range(13):
 a=i*2.4;z=.4+i*.054;u=Vector((m.cos(a),m.sin(a),0));v=Vector((-u.y,u.x,0));p=Vector((.012,0,z));q=p+u*.115+Vector((0,0,.1));rod(p,q,.009,green[0])
 vs=[];fs=[]
 for j in range(15):
  f=j/14;w=.10*m.sin(m.pi*f)**.72
  for k in [-1,0,1]:
   vs.append(q+u*(f*.265)+v*(w*k)+Vector((0,0,.09*m.sin(f*2.81)+.06*f-.29*w*abs(k))))
  if j:
   for h in [0,1]:
    k=j*3+h;fs.append((k-3,k,k+1,k-2))
 me=b.data.meshes.new('Leaf');me.from_pydata(vs,[],fs);o=b.data.objects.new('Leaf',me);s.collection.objects.link(o);finish(o,'Leaf',green[i%4],0);o.modifiers.new('Leaf thickness','SOLIDIFY').thickness=.006
for i,(x,y,z) in enumerate([(-.17,-.12,1.24),(.15,-.038,1.36),(-.09,.095,1.45),(.22,.14,1.21)]):
 rod((.01,0,.88),(x,y,z),.009,green[1])
 for j in range(6):
  a=j*m.pi/3;oval((x+.062*m.cos(a),y+.062*m.sin(a),z),(.053,.046,.038),petal if i%2==0 else cream).rotation_euler.z=a
 oval((x,y,z+.026),(.043,.043,.037),bud)
group('Plant')
# Camera remains fixed. Only the chair turns, so light stays in room space.
import mathutils
s.cycles.samples=16
for key,parts in groups.items():
 for o in parts:
  o.hide_render=key!='Table'
  o.hide_set(key!='Table')
place(0,(0,0,14/Z),80/ppu,1280,1152)
b.ops.wm.save_as_mainfile(filepath=str(d/'Oak.blend'))
for key,(w,h,base) in dict(Table=(80,72,22),Lamp=(40,104,14),Plant=(52,96,15),Seat=(48,48,17),Back=(48,56,9)).items():
 if "--chair-only" in __import__("sys").argv and key not in ("Seat","Back"):continue
 if "--table-only" in __import__("sys").argv and key!="Table":continue
 for name,parts in groups.items():
  for o in parts:
   o.hide_set(False)
   o.hide_render=name!=key
 place(0,(0,0,(h/2-base)/Z),max(w,h)/ppu,w*16,h*16)
 for turn in range(4 if key in ['Seat','Back'] else 1):
  render(key+str(turn)+'.png')
  if key in ['Seat','Back']:
   for o in groups[key]:o.matrix_world=mathutils.Matrix.Rotation(-m.pi/2,4,'Z')@o.matrix_world

# Fold the near apron and chair legs into the existing foreground rail page.
# Keep two sprites and their original pivots. Blender's pixel rows start below.
if "--table-only" not in __import__("sys").argv:
 import numpy as np
 for turn in (0,3):
  seat,rail=[b.data.images.load(str(d/(part+str(turn)+'.png'))) for part in ('Seat','Back')]
  def read(im):
   rgba=np.empty(len(im.pixels),np.float32)
   im.pixels.foreach_get(rgba)
   return rgba.reshape(im.size[1],im.size[0],4)
  base,front=read(seat),read(rail)
  # Leave contact shadows and the back half of the cushion in the base layer.
  a,top=8*16,32*16
  rect=front[:top]
  under=base[a:a+top]
  alpha=rect[:,:,3:4]
  add=(1-alpha)*under[:,:,3:4]
  # Only the front lip hides the far leg. The moving step is covered
  # separately in illustrated_cafe.gd, never across the settled coat.
  x=(np.arange(front.shape[1])+.5)/16-24
  if turn==3:x=-x
  # Seated pose minus rig stance plus the oak sprite rest offset (tiles).
  contact=.14-.13+.05
  u=(x-contact*39)/12.75
  rim=9+14.75+contact*19.5-4.4*np.sqrt(np.maximum(0,1-u*u))
  coverage=np.clip((rim[None,:]-(np.arange(top)[:,None]+.5)/16)*3+.5,0,1)
  add*=coverage[:,:,None]
  add[under[:,:,3:4]<.46]=0
  total=alpha+add
  rect[:,:,:3]=(rect[:,:,:3]*alpha+under[:,:,:3]*add)/np.maximum(total,1e-8)
  rect[:,:,3:4]=total
  rail.pixels.foreach_set(front.ravel());rail.save()
