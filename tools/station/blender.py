"""Extract evaluated, unmirrored transport meshes, Blender 4.5.9 LTS."""
import bpy, numpy as np,sys, json,hashlib
from pathlib import Path
root=Path(sys.argv[-1])
models={}
hashes={}
def arr(items,attr,n):
 a=np.empty(len(items)*n,dtype='f')
 items.foreach_get(attr,a)
 return a.reshape((-1,n))
def open_source(file):
 p=Path('docs/art-audio/blender/transport')/file
 hashes[file]=hashlib.sha256(p.read_bytes()).hexdigest()
 bpy.ops.wm.open_mainfile(filepath=str(p.resolve()),load_ui=False,use_scripts=False)
 for c in bpy.data.collections:c.hide_viewport=False
 for o in bpy.context.scene.objects:
  o.hide_set(False)
  o.hide_viewport=False
 bpy.context.view_layer.update()
def extract(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 m=e.to_mesh();m.calc_loop_triangles()
 mat=np.array(e.matrix_world)
 idx=np.array([q.loops for q in m.loop_triangles],dtype=int).flatten()
 if not len(idx):e.to_mesh_clear();return
 positions=arr(m.vertices,'co',3)[np.array([l.vertex_index for l in m.loops])[idx]]@mat[:3,:3].T+mat[:3,3]
 normals=arr(m.corner_normals,'vector',3)[idx]@np.linalg.inv(mat[:3,:3])
 normals/=np.maximum(np.linalg.norm(normals,axis=1,keepdims=True),1e-7)
 pal=[]
 for material in m.materials:
  bs=next((n for n in material.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None) if material and material.use_nodes else None
  col=bs.inputs['Base Color'].default_value if bs else material.diffuse_color if material else [1,1,1]
  pal.append(list(col)[:3])
 rgb=np.array(pal or [[.5,.5,.5]])[np.repeat([q.material_index for q in m.loop_triangles],3)]
 rgb=np.clip(1.055*np.maximum(rgb,0)**(1/2.4)-.055,0,1)
 e.to_mesh_clear()
 return np.column_stack([positions,normals,rgb*.91+.055]).astype('f')
for name,file,nums in [('car','blossom/Blossom.blend',[1,3,5,8,11,18,20,31,52]),('bus','Coaches.blend',[1,3])]:
 open_source(file)
 for i in nums:
  c=next(c for c in bpy.context.scene.collection.children if c.name[:2]==f'{i:02}')
  groups={}
  for o in c.objects:
   if o.type not in ('MESH','CURVE','FONT','SURFACE') or o.name.startswith(('Shadow','Contact')):continue
   a=extract(o)
   if a is None:continue
   # Map axes are east/south/up. Preserve physical left and right after Y-up conversion.
   flip=1 if name=='bus' else 0
   a[:,[flip,flip+3]]*=-1
   a=a.reshape(-1,3,9)[:,[0,2,1],:].reshape(-1,9)
   if o.name.split('.')[0]=='Door':assert a[:,0].mean()<0
   n=o.name.split('.')[0]
   key='body'
   if n in ('Tyre','Sidewall','Rim','Hub','Hub ring','Cap','Ivory rim') and max(a[:,2])<.74 and (name!='bus' or abs(a[:,1].mean())<2.4):
    key='w'+str(int(a[:,0].mean()>0)*2+int(a[:,1].mean()>0))
   groups.setdefault(key,[]).append(a)
  for key,parts in groups.items():models[name+str(i)+'_'+key]=np.concatenate(parts)
open_source('Willow.blend')
for o in bpy.context.scene.objects:
 if not o.users_collection or o.users_collection[0].name[:2] not in ('02','03') or o.type not in ('MESH','CURVE','FONT') or 'shade' in o.name.lower():continue
 a=extract(o)
 if a is None:continue
 y=a[:,1];c=(min(y)+max(y))*.5
 if abs(c)>8.9:y-=np.sign(c)*7.5
 elif np.ptp(y)>10:y*=.25
 elif 'Standing seams' in o.name and abs(c)<2:pass
 elif 'Tinted' in o.name or 'Panel rail' in o.name:continue
 elif abs(c-2.695)<2.25:y-=2.695
 else:continue
 models.setdefault('shelter',[]).append(a)
models['shelter']=np.concatenate(models['shelter'])
open_source('street/WillowRoad.blend')
for o in bpy.context.scene.objects:
 if o.name.split('.')[0] not in ('Catch basin','Drain frame','Crossbar'):continue
 a=extract(o)
 if a is None:continue
 q=a.reshape(-1,3,9)
 pick=q[(q[:,:,0].mean(1)>-4)&(q[:,:,1].mean(1)<20)]
 if not len(pick):continue
 models.setdefault('drain',[]).append(pick.reshape(-1,9))
models['drain']=np.concatenate(models['drain'])
open_source('../oak/Oak.blend')
for key,groups in [('oak_table',['Table']),('oak_chair',['Seat','Back']),('oak_plant',['Plant'])]:
 parts=[]
 for o in bpy.context.scene.objects:
  if not any(c.name in groups for c in o.users_collection) or 'contact' in o.name.lower() or o.type not in ('MESH','CURVE'):continue
  a=extract(o)
  if a is not None:parts.append(a)
 models[key]=np.concatenate(parts)
for k,v in models.items():print('MESH',k,len(v),v[:,:3].min(0).round(3),v[:,:3].max(0).round(3))
np.savez_compressed(root/'transport.npz',**models)
(root/'transport.json').write_text(json.dumps(hashes,indent=2))
