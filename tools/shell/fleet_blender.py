"""Build the metric fleet from the original 55 Blender collections (Blossom / Boulevard).
blender -b --disable-autoexec Boulevard/Blossom.blend --python-exit-code 1 -P tools/shell/fleet_blender.py
"""
from pathlib import Path
import bpy as b, numpy as np, sys, zlib, struct, json
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from fleet_specs import names,sizes
out=here.parents[1]/'game/shell'
scene=b.context.scene
groups=sorted([c for c in scene.collection.children if c.name[:2].isdigit()],key=lambda g:g.name)
assert [c.name.split('| ')[1] for c in groups]==names
for g in groups:g.hide_viewport=False
for o in b.data.objects:
 if o.type=='MESH' and o.data.shape_keys and 'Occupied' in o.data.shape_keys.key_blocks:o.data.shape_keys.key_blocks['Occupied'].value=0
b.context.view_layer.update()
deps=b.context.evaluated_depsgraph_get()
def pack(f,a):
 raw=a.tobytes();data=zlib.compress(raw,2)
 f.write(struct.pack('<II',len(raw),len(data)));f.write(data)
def get(ar,key,n,d='f'):
 v=np.empty(len(ar)*n,dtype=d);ar.foreach_get(key,v);return v.reshape(-1,n)
def unit(n):
 return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1.e-8)
wheelparts={'Wheel arch','Arch','Tyre','Sidewall','Steel wheel','Rim','Disc','Hub','Hub ring','Cap'}
specs={};counter=0
show=b.data.scenes.new('Island | 55')
with (out/'cars.tmp').open('wb') as f:
 for idx,(g,key,(L,W,H)) in enumerate(zip(groups,names,sizes)):
  parts=[];ax=[]
  for o in g.objects:
   part=o.name.split('.')[0]
   if part in ('Shadow','Contact','Text') or o.hide_render:continue
   ob=o.evaluated_get(deps);d=ob.data
   M=np.array(ob.matrix_world,dtype='f')
   v=get(d.vertices,'co',3)@M[:3,:3].T+M[:3,3]
   if part in ('Tyre','Sidewall'):ax.append((v.min(0)+v.max(0))/2)
   parts.append((o,part,v,d,M))
  ax=np.array(ax)
  assert len(ax)==4,(key,ax)
  full=np.vstack([r[2] for r in parts])
  body=np.vstack([v for o,p,v,d,M in parts if p=='Lower coachwork'])
  coat=next(d.materials[0].name for o,p,v,d,M in parts if p=='Lower coachwork')
  ymid=(full[:,1].max()+full[:,1].min())/2
  sx=W/np.ptp(body[:,0]);sy=L/np.ptp(full[:,1]);sz=H/full[:,2].max()
  radius=round(min(.35,max(.282,.282+.044*(L-3.27)+.05*(H-1.55))),4)
  glass=next(v for o,p,v,d,M in parts if p=='Panoramic glass')
  lo,hi=glass[:,2].min(),glass[:,2].max()
  rc=(glass[:,1].min()+glass[:,1].max())*.5
  taper=.016 if rc<-.27 else .067 if H>1.6 else .127
  belt=min(H-.582,.806+(H-1.44)*.31)
  gutter=min(H-.11,belt+.54+(H-1.5)*.24)
  if key in ('Petal','Sorbet'):gutter=H-.044
  ceiling=full[:,2].max()
  if hi>ceiling-.011:hi=ceiling-.011
  truck=rc<-.298
  sporty=key in ('Cherry','Petal','Lagoon','Sorbet','Comet','Gull','Auburn','Plum','Fawn')
  utility=key in ('Scout','Juniper','Basil','Rosemary','Timber','Dusk','Alpine','River','Campfire')
  height_add=.139 if truck else .172 if utility else .098 if sporty else .143
  H+=height_add
  sill=.234 if utility else .223 if truck else .185 if sporty else .208
  radius=round(min(.351,max(.289,.292+.038*(L-3.33)+(.027 if utility else .012 if truck else 0))),4)
  belt+=height_add*.84;gutter+=height_add*.94
  front,rear=glass[:,1].min(),glass[:,1].max()
  ymin,ymax=body[:,1].min(),body[:,1].max()
  emin,emax=body[:,2].min(),body[:,2].max()
  roll=.158 if sporty else .067 if truck or utility else .117
  def style(v):
   x,y,z=v.T.copy()
   w=x/.55
   r=np.clip((z-lo)/(hi-lo),0,1)
   top=np.clip((z-hi)/(ceiling-hi),0,1)
   u=np.clip((y-rc)/(.5*(rear-front)),-1,1)
   y-=(y-rc)*r*roll
   bow=.07 if sporty else .055 if not utility else .034
   k=np.clip((z-emin)/(lo-emin),0.,1.)
   y-=bow*np.clip((y-rc)*1.7,-1,1)*w*w*(.41+.59*k)
   x*=1-r*(.088 if sporty else .048)+.022*np.sin(k*np.pi)
   nose=np.clip((front-y)/max(.16,front-ymin),0.,1.)
   aft=np.clip((y-rear)/max(.16,ymax-rear),0.,1.)
   z=np.interp(z,[0,emin,lo,hi,ceiling],[sill*.8,sill,belt,gutter,H])
   # A curved bonnet, a softer falling shoulder and crown, with a flat deck for goods.
   z-=k*(1-r)*((.147 if sporty else .076 if truck else .117)*nose**1.62+(.0 if truck else .066)*aft**1.35)
   z-=k*(.045+.035*r)*w*w
   z-=r*(.051 if sporty else .036)*(u**2)
   if not truck:z+=k*(.035+.023*sporty)*(u+.18)*(1-r)
   return np.stack([sx*x,(y-ymid)*sy,z],1).astype('f')
  wheels=sorted({round((x[1]-ymid)*sy,4) for x in ax})
  assert len(wheels)==2
  def fit_mesh(part,verts,faces,mat,smooth=True):
   me=b.data.meshes.new(part)
   me.from_pydata(verts,[],faces);me.update()
   me.materials.append(b.data.materials[mat])
   me.polygons.foreach_set("use_smooth",np.full(len(me.polygons),smooth,dtype=bool))
   me.update()
   return me
  def panels(rings,closed=True):
   n=len(rings[0])
   return [(k*n+j,k*n+(j+1)%n,(k+1)*n+(j+1)%n,(k+1)*n+j)for k in range(len(rings)-1)for j in range(n if closed else n-1)]
  def body_shell():
   # Cross sections trace the actual wheel opening, from rolled sill up to a domed bonnet.
   y0,y1=(ymin-ymid)*sy,(ymax-ymid)*sy
   ra=radius+.051
   samples=list(np.linspace(y0,y1,86))
   for by in wheels:samples.extend(by+ra*np.sin(np.linspace(-np.pi/2,np.pi/2,41)))
   rings=[];hull=[]
   for Y in sorted(set(samples)):
    y=Y/sy+ymid
    proximity=min(abs(by-Y)for by in wheels)
    arch=radius+np.sqrt(max(0,ra*ra-proximity**2)) if proximity<=ra else sill
    low=max(arch,sill)
    # Slightly asymmetric front and back radii, rolled edges and flared arches.
    bend=np.clip(1-min(Y-y0,y1-Y)/.344,0,1)
    half=W*.5-.23*(1-np.sqrt(max(0.,1-bend*bend)))
    wid=half+.021*np.exp(-(proximity/.46)**2)
    contour=[]
    for side in (1,-1):
     q=[]
     for frac,dz,dx in [(0,0,-.058),(.05,0,-.019),(.21,0,0),(.56,0,.014),(.78,0,.02),(.894,0,.011),(.965,0,-.018),(.993,0,-.067),(1,0,-.161),(1,.016,-.361),(1,.023,-.551)]:
      x=max(.025,wid+dx)
      q.append((side*x,Y,low,frac,dz+.025-.082*bend**2,x/sx,y,emax))
     contour+=q if side==1 else q[::-1]
    rings.append(contour)
   v=np.asarray(sum(rings,[]));n=len(rings[0])
   a=style(v[:,5:]);f=v[:,3]
   verts=np.stack([v[:,0],a[:,1]*(.29+.71*f)+v[:,1]*(.71-.71*f),v[:,2]+(a[:,2]+v[:,4]-v[:,2])*f],1)
   faces=[p[::-1] for p in panels(rings)]+[tuple(range(n)),tuple(reversed(range(len(verts)-n,len(verts))))]
   return fit_mesh('Sculpted shell',verts,faces,coat)
  def lips():
   for side in (-1,1):
    # Fine, continuous shaped trim between the arches, below the door skin.
    if not truck:
     a1=wheels[0]+radius+.15;a2=wheels[1]-radius-.15
     rail=[]
     for yy in np.linspace(a1,a2,11):
      f=(yy-a1)/(a2-a1)
      z=sill+.116+.021*(f-.45)**2
      rail.append([(side*(W/2+.006+.011*np.cos(t)),yy,z+.013*np.sin(t)) for t in np.arange(10)*np.pi*.2])
     yield fit_mesh("Sill bead",sum(rail,[]),panels(rail),"Brushed trim")
   for by in wheels:
    for side in (1,-1):
     data=[]
     for phi in np.linspace(-.29,np.pi+.29,41):
      row=[]
      for delta,off in [(.045,-.029),(.04,.007),(.046,.025),(.062,.038),(.08,.03),(.092,.006),(.092,-.04)]:
       r=radius+delta
       row.append((side*(W/2+off),by+r*np.cos(phi),radius+r*np.sin(phi)))
      data.append(row)
     faces=panels(data,False)
     yield fit_mesh('Rolled wheel lip',sum(data,[]),faces if side==1 else [p[::-1] for p in faces],coat)
  wb=round(float(np.ptp(ax[:,1])*sy),4)
  specs[key]=[L,W,H,wb,radius]
  pv=[];nv=[];cv=[];ix=[];count=0
  col=b.data.collections.new(key);show.collection.children.link(col)
  from types import SimpleNamespace
  for item in list(lips())+[body_shell()]:
   parts.append((SimpleNamespace(name=item.name),'new',get(item.vertices,'co',3),item,np.eye(4,dtype='f')))
  for o,part,v,d,M in parts:
   if part=='Ribbon' and v[:,2].max()<1.0:continue
   if part in ('Coachline','Coach line','Sill','Sill trim','Reveal','Waist trim','Lower coachwork','Deck','Flare','Fender','Fender lip','Pontoon fender','Mudguard','Pontoon'):continue
   m=d.materials[0]
   scale=np.array([sx,sy,sz],dtype='f')
   centre=v.mean(0)
   ua=ax[np.argmin(np.linalg.norm(ax-centre,axis=1))]
   on_wheel=part in wheelparts|{'Enamel trim','Alloy spoke','Electric hub','Hub vent','Domed hubcap','Axle cap','Bearing'} and abs(centre[1]-ua[1])<.14 and abs(centre[2]-ua[2])<.14
   if part=='new':scale[:]=1.
   elif on_wheel:
    scale[1:]=radius/ua[2]
    v[:,1]=(ua[1]-ymid)*sy+(v[:,1]-ua[1])*scale[1]
    v[:,2]*=scale[2]
    # Keep tyres inside the fender. The dark wheel well sits behind them.
    if part in ('Arch','Wheel arch'):
     v[:,0]=np.sign(centre[0])*(W*.5-.18)+(v[:,0]-ua[0])*sx
     m=b.data.materials['Tyres.001']
    else:v[:,0]=np.sign(centre[0])*(W*.5-.134)+(v[:,0]-ua[0])*sx
   else:
    v=style(v)
    if part in ('Door grip','Latch','Cab latch','Handle','Logo','Door seam','Brass handle','Pull','Hinge','Recessed pull','Charging dot','Charging door','Door inset'):
     v[:,0]+=np.sign(centre[0])*.021
    scale[2]=(belt-sill)/(lo-emin) if centre[2]<lo else (gutter-belt)/(hi-lo)
   d.calc_loop_triangles()
   loop=get(d.loops,'vertex_index',1,'i').ravel()
   normals=unit(get(d.corner_normals,'vector',3)@np.linalg.inv(M[:3,:3])/scale)
   # Re-use vertices where both the position and split normal agree.
   face=get(d.loop_triangles,'loops',3,'i')
   ids,first,inv=np.unique(loop.astype(np.int64)*2**36+((np.rint((normals+1)*1023).astype(np.int64))@np.array([1,4096,16777216])),return_index=True,return_inverse=True)
   ix.append(inv.ravel()[face]+count);count+=len(first)
   pv.append(v[loop[first]][:,[1,2,0]]*[-1,1,1]);nv.append(normals[first][:,[1,2,0]]*[-1,1,1])
   rgb=m.diffuse_color[:3];tag=0
   if 'reflected skylight' in m.name or part in ('Panoramic glass','Tint','Glass roof'):tag=85
   elif m.name==coat:tag=255
   elif part in ('Silver','Chrome','Steel wheel','Rim','Bumper','Hub ring','Headlight trim'):tag=170
   cv.append(np.tile([*[int(round(255*max(0,min(1,t))**(1/2.2)))for t in rgb],tag],(len(first),1)))
   # Retain independently editable parts in the metric file, in a labelled 5 x 11 yard.
   new=d.copy()
   new.vertices.foreach_set('co',v.ravel());new.update()
   new.normals_split_custom_set(normals)
   obj=b.data.objects.new(o.name,new);col.objects.link(obj)
   obj.location=((idx%11-5)*2.88,(idx//11-2)*5.8,0)
  for a,dtype in [(pv,'<f4'),(nv,'<f4'),(cv,'u1'),(ix,'<i4')]:pack(f,np.vstack(a).astype(dtype))
  counter+=count
  print(key,count,'vertices',specs[key],flush=True)
(here/'axles.json').write_text(json.dumps(specs,indent=1))
(out/'cars.tmp').replace(out/'cars.bin')
(out/'cars.json').write_text(json.dumps(names))
print(counter,flush=True)
show.unit_settings.system='METRIC'
b.context.window.scene=show
for s in list(b.data.scenes):
 if s!=show:b.data.scenes.remove(s)
b.data.orphans_purge(do_recursive=True)
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(here/'IslandCars.blend'),compress=True)
