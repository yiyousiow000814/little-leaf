"""Replay the native simulation using only exported geometry, independent of the authoring scene."""
import bpy, csv, struct, math
from pathlib import Path
from collections import defaultdict
root=Path(__file__).resolve().parents[1]
out=root/'Saved/Review'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
scene=bpy.context.scene
scene.render.fps=20
scene.frame_start=1
with (out/'Motion.csv').open() as stream:
    scene.frame_end=1+max(int(row[0]) for row in csv.reader(stream))
scene.sync_mode='FRAME_DROP'
scene.world=bpy.data.worlds.new('Morning')
scene.world.color=(.98,.99,1.0)
scene.render.engine='CYCLES'
scene.cycles.samples=6
scene.cycles.transparent_max_bounces=32
scene.cycles.use_denoising=True
scene.view_settings.view_transform='Standard'
scene.render.resolution_x=1440
scene.render.resolution_y=900
scene.render.resolution_percentage=100
bpy.ops.object.light_add(type='SUN',location=(1,4,10))
sun=bpy.context.object
sun.rotation_euler=(.48,.38,0)
sun.data.energy=.78
sun.data.angle=.72
from mathutils import Vector
bpy.ops.object.camera_add()
cam=bpy.context.object
scene.camera=cam
cam.data.type='ORTHO'
cam.data.ortho_scale=17.8
cam.location=Vector((5.92,-4.51,.83))+Vector((13,-13,11.4))
cam.rotation_euler=Vector((-13,13,-11.4)).to_track_quat('-Z','Y').to_euler()
mat=bpy.data.materials.new('Leaf palette')
mat.use_nodes=True
attr=mat.node_tree.nodes.new('ShaderNodeVertexColor')
attr.layer_name='Palette'
bsdf=mat.node_tree.nodes.get('Principled BSDF')
bsdf.inputs['Roughness'].default_value=.94
bsdf.inputs['Specular IOR Level'].default_value=.14
scene.view_settings.exposure=-.24
bsdf.inputs['Emission Strength'].default_value=.19
mat.node_tree.links.new(attr.outputs['Color'],bsdf.inputs['Emission Color'])
mat.node_tree.links.new(attr.outputs['Color'],bsdf.inputs['Base Color'])
data=(root/'Content/Leaf/Cafe.llm').read_bytes()
magic,n=struct.unpack_from('<4sI',data)
offset=8
import sys
sys.path.insert(0,str(root/'Tools'))
import DaybookLight
daybook=DaybookLight.preview(scene.view_settings.exposure)
parts={}
for _ in range(n):
    name,v,m=struct.unpack_from('<24sII',data,offset)
    offset+=32
    name=name.rstrip(b'\0').decode()
    vertices=[]; normals=[]; colors=[]
    for x,y,z,a,b,c,r,g,blue in struct.iter_unpack('<6f3B',data[offset:offset+v*27]):
        vertices.append((x/100,-y/100,z/100))
        normals.append((a,-b,c))
        colors.append((r/255,g/255,blue/255,1))
    offset+=27*v
    indices=list(struct.iter_unpack('<III',data[offset:offset+4*m]))
    offset+=4*m
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(vertices,[],indices)
    mesh.update()
    mesh.polygons.foreach_set('use_smooth',[True]*len(indices))
    mesh.normals_split_custom_set_from_vertices(normals)
    layer=mesh.color_attributes.new(name='Palette',type='BYTE_COLOR',domain='POINT')
    for dest,color in zip(layer.data,colors):dest.color_srgb=color
    ob=bpy.data.objects.new(name,mesh)
    if name=='page':ob.rotation_mode='YXZ'
    if name.startswith(('glint','vapor','recall','ink','flames','stream')):
        special=mat.copy()
        b=special.node_tree.nodes.get('Principled BSDF')
        b.inputs['Emission Strength'].default_value=1.35 if name.startswith('glint') else (.26 if name=='recall' else .62)
        ob.visible_shadow=False
        if name.startswith('vapor'):
            tree=special.node_tree
            transparent=tree.nodes.new('ShaderNodeBsdfTransparent')
            emission=tree.nodes.new('ShaderNodeEmission')
            emission.inputs[0].default_value=(1.18,1.14,1.06,1)
            mix=tree.nodes.new('ShaderNodeAddShader')
            emission.inputs[1].default_value=.087
            transparent.inputs[0].default_value=(.947,.947,.947,1)
            tree.links.new(transparent.outputs[0],mix.inputs[0])
            tree.links.new(emission.outputs[0],mix.inputs[1])
            tree.links.new(mix.outputs[0],tree.nodes.get('Material Output').inputs[0])
        mesh.materials.append(special)
    elif name in ('book','bell','page'):mesh.materials.append(daybook)
    else:mesh.materials.append(mat)
    scene.collection.objects.link(ob)
    parts[name]=ob
stages='Closed Welcome Seat Order Cook Collect Carry Serve Eat Stand Daybook Exit Clear Return Wash Reset'.split()
last_stage=None
last=defaultdict(dict)
with (out/'Motion.csv').open() as src:
    for frame,stage,key,*pose in csv.reader(src):
        t=int(frame)+1
        if t>scene.frame_end:break
        if stage!=last_stage:
            scene.timeline_markers.new(stages[int(stage)],frame=t)
            last_stage=stage
        x,y,z,yaw,pitch,size,show,length=map(float,pose)
        ob=parts[key]
        for prop,value in [('location',(x,-y,z)),('rotation_euler',(-math.radians(10.758) if key=='page' else 0,-math.radians(pitch),-math.radians(yaw))),('scale',(size*show,size*show,size*show*length))]:
            prev=last[key].get(prop)
            if value==prev:continue
            if prev is not None:
                ob.keyframe_insert(data_path=prop,frame=t-1)
            setattr(ob,prop,value)
            ob.keyframe_insert(data_path=prop,frame=t)
            last[key][prop]=value
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        space=area.spaces.active
        space.overlay.show_overlays=False
        space.shading.color_type='VERTEX'
        space.shading.show_cavity=True
        space.region_3d.view_perspective='CAMERA'
        space.region_3d.view_camera_zoom=9.
bpy.ops.object.select_all(action='DESELECT')
scene.frame_set(221)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'LittleLeaf-Review.blend'),compress=True)
scene.render.filepath=str(out/'Replay-Blender.png')
bpy.ops.render.render(write_still=True)
