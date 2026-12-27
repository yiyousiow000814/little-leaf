"""Blender edit copy of the map meshes. Game-side sign text and traffic are separate."""
import math,bpy,sys,struct,zlib,numpy as np,json
from pathlib import Path
root=Path(sys.argv[-1])
stage=Path('game/station')
bpy.ops.wm.read_factory_settings(use_empty=True)
mat=bpy.data.materials.new('Little Leaf | paint')
mat.use_nodes=True
colors=mat.node_tree.nodes.new('ShaderNodeVertexColor')
colors.layer_name='Paint'
bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
mat.node_tree.links.new(colors.outputs[0],bs.inputs['Base Color'])
bs.inputs['Roughness'].default_value=.93
glass=bpy.data.materials.new('Little Leaf | glazing')
glass.diffuse_color=(.18,.42,.47,.18)
glass.use_nodes=True
gl=next(n for n in glass.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
gl.inputs['Base Color'].default_value=(.18,.42,.47,1)
gl.inputs['Alpha'].default_value=.21
gl.inputs['Roughness'].default_value=.22
meta=json.loads((stage/'street.json').read_bytes())
cache={}
def add(k,g,group):
 c=bpy.data.collections.get(group)
 if not c:
  c=bpy.data.collections.new(group)
  bpy.context.scene.collection.children.link(c)
 obj=bpy.data.objects.new(k,g)
 c.objects.link(obj)
 return obj
for bank in ['street','rooms','willow']:
 buf=memoryview(zlib.decompress((stage/(bank+'.bin')).read_bytes()[4:]))
 off=4
 for j in range(struct.unpack_from('<I',buf)[0]):
  sz=struct.unpack_from('<I',buf,off)[0];off+=4
  k=bytes(buf[off:off+sz]).decode();off+=sz
  n,m=struct.unpack_from('<II',buf,off);off+=8
  if bank=='willow' and not k.startswith('oak_') and k not in set(p[0] for p in meta['props']):
   off+=n*40+m*4
   continue
  xyz=np.frombuffer(buf,'<f4',n*3,off).reshape(n,3)[:,[0,2,1]].copy();off+=n*24
  rgb=np.frombuffer(buf,'<f4',n*4,off);off+=n*16
  idx=np.frombuffer(buf,'<i4',m,off);off+=m*4
  mesh=bpy.data.meshes.new(k)
  mesh.vertices.add(n)
  mesh.vertices.foreach_set('co',xyz.ravel())
  mesh.loops.add(m)
  mesh.loops.foreach_set('vertex_index',idx)
  mesh.polygons.add(m//3)
  mesh.polygons.foreach_set('loop_start',np.arange(0,m,3,dtype='i'))
  mesh.update(calc_edges=True)
  layer=mesh.color_attributes.new(name='Paint',type='BYTE_COLOR',domain='POINT')
  layer.data.foreach_set('color_srgb',rgb.copy())
  mesh.materials.append(glass if k.startswith(('glass','kit_glass')) else mat)
  if bank!='willow' and not k.startswith('kit_'):
   group=k.split('_')[0]
   if group.startswith('house'):
    item=next(q for q in meta['houses'] if q['id']==int(group[5:]))
    group=group+' '+(item['name'] or (str(item['number'] or '')+' 站前街'))
   add(k,mesh,group)
  else:cache[k]=mesh
for key,x,y,z,yaw,scale in meta['props']:
 obj=add(key,cache[key],'Blender | '+key)
 obj.location=(x,y,z)
 obj.rotation_euler.z=-yaw
 obj.scale=(scale,)*3
for p in meta['spaces']:
 group=str(p['id'])+' '+p['name']+' | furniture'
 def place(k,x,y,z,yaw,scale,flip=1):
  c,s=math.cos(p['yaw']),math.sin(p['yaw'])
  obj=add(k,cache[k],group)
  obj.location=(p['x']+c*x+s*y,p['z']-s*x+c*y,p['y']+z)
  obj.rotation_euler.z=yaw-p['yaw']
  obj.scale=(scale*flip,scale,scale)
 for k,x,y,z,yaw,scale in p['items']:
  place(k if k.startswith('oak_') else 'kit_'+k,x,y,z,yaw,scale)
 for side in [-1,1]:
  for k in ['kit_door','kit_glassdoor']:place(k,p['door']+side*1.23,p['depth']/2+.12,.012,0,1,-side)
bpy.context.scene['map_commit']=meta['source']
bpy.context.scene['Café 12']= [8952.1,7078.9,62.3]
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  area.spaces.active.shading.color_type='VERTEX'
  area.spaces.active.region_3d.view_distance=69
  area.spaces.active.region_3d.view_location=(0,22,4)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str((root/'Station-Rooms.blend').resolve()),compress=True)
