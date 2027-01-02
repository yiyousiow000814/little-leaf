"""Export the island geometry as local, vertex-painted Blender objects."""
from pathlib import Path
import sys,struct,zlib,json
import numpy as np
import bpy
folder=Path(__file__).resolve().parents[2]/"game/shell"
out=Path(sys.argv[-1])/"Shell-Architecture.blend"
meta=json.loads((folder/'island.json').read_bytes())
def get(f):
 n,b=struct.unpack('<II',f.read(8));buf=zlib.decompress(f.read(b));assert len(buf)==n
 return buf
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene['world_origin_east_south']=[5826,16017]
mt=bpy.data.materials.new('Paint')
mt.use_nodes=True
nodes=mt.node_tree.nodes
v=nodes.new('ShaderNodeVertexColor')
v.layer_name='Paint'
mt.node_tree.links.new(v.outputs[0],nodes.get('Principled BSDF').inputs['Base Color'])
collections={}
for tag in ['Exteriors','Interiors','Harbour and gardens']:
 c=bpy.data.collections.new(tag)
 scene.collection.children.link(c)
 collections[tag]=c
with (folder/'island.bin').open('rb') as f:
 get(f);get(f);get(f)
 for name,num in meta['groups']:
  co=np.frombuffer(get(f),'<f4').reshape(-1,3)[:,[0,2,1]].copy()
  co[:,0]-=5826;co[:,1]=16017-co[:,1]
  get(f)
  colors=np.frombuffer(get(f),'<f4')
  pos=(co.min(axis=0)+co.max(axis=0))/2
  co-=pos
  me=bpy.data.meshes.new(name)
  me.vertices.add(num*3)
  me.vertices.foreach_set('co',co.ravel())
  me.loops.add(num*3)
  me.loops.foreach_set('vertex_index',np.arange(num*3,dtype='<i4').reshape(-1,3)[:,[0,2,1]].ravel())
  me.polygons.add(num)
  me.polygons.foreach_set('loop_start',np.arange(0,num*3,3,dtype='<i4'))
  me.update(calc_edges=True)
  attr=me.color_attributes.new(name='Paint',type='BYTE_COLOR',domain='POINT')
  attr.data.foreach_set('color_srgb',colors)
  me.materials.append(mt)
  obj=bpy.data.objects.new(name,me)
  obj.location=pos
  collections[{'I':'Interiors','H':'Exteriors'}.get(name[0],'Harbour and gardens')].objects.link(obj)
for s in bpy.data.screens:
 for a in s.areas:
  if a.type=='VIEW_3D':
   view=a.spaces.active;view.clip_end=4000;view.shading.color_type='VERTEX'
   view.region_3d.view_distance=165;view.region_3d.view_location=(0,148,4)
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
bpy.ops.wm.open_mainfile(filepath=str(out))
assert len(bpy.context.scene.objects)==len(meta['groups'])
print("Reopened",len(bpy.context.scene.objects),sum(len(o.data.polygons) for o in bpy.context.scene.objects))
