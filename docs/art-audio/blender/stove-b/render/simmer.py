"""Blender 4.5, run against sources/Little-Leaf-Simmer.blend from repository root.
Bake registered kitchen layers. The burner is fixed, the pan and lid travel together."""
import bpy, math, struct
from pathlib import Path
scene=bpy.context.scene
render=scene.render
root=Path.cwd()
out=root/'game/assets/furniture/kitchen/crew/simmer.bin'
temp=Path(bpy.app.tempdir)
objs=scene.objects
def find(prefix):
    return next(o for o in objs if o.name.startswith(prefix))
base=find('Range ')
pot=find('Kettle ').parent
socket=find('03 ')
lid=find('Lid ').parent
steam=find('Steam   /   sheltered')
render.use_persistent_data=True
render.use_border=True
render.use_crop_to_border=True
render.use_stamp=False
render.dither_intensity=0
scene.cycles.samples=14
scene.cycles.use_denoising=True
render.image_settings.color_mode='RGBA'
render.image_settings.file_format='PNG'
layers=[]
shift=scene.camera.data.shift_y
def render_pass(key,rect,scale,show,mask=()):
    x,y,w,h=rect
    render.resolution_percentage=25*scale
    render.border_min_x=(48+x)/96
    render.border_max_x=(48+x+w)/96
    pad=16 if key.startswith("vapor") else 0
    scene.camera.data.shift_y=shift+pad/96
    render.border_min_y=(-y-h+32-pad)/96
    render.border_max_y=(-y+32-pad)/96
    for ob in objs:
        if ob.type!='MESH':continue
        ob.is_holdout=ob.name.startswith(mask)
        ob.hide_render=not (ob.name.startswith(show) or ob.is_holdout)
    path=temp/(key+'.png')
    render.filepath=str(path)
    bpy.ops.render.render(write_still=True)
    data=path.read_bytes()
    assert struct.unpack('>II',data[16:24])==(w*scale,h*scale)
    layers.append(struct.pack('<16siiiiI',key.encode(),x,y,w,h,len(data))+data)
# A longer beech grip at the cook's right. Pitch the end up slightly.
scene.frame_set(5)
for o in [base,pot,socket,lid]:o.animation_data_clear()
for o in objs:
    if o.name.startswith('Handle '):
        for v in o.data.vertices:
            v.co.z+=max(0,v.co.z-18.4)*.77
socket.rotation_euler.z=math.radians(57)
socket.rotation_euler.x=-.145
for turn in range(4):
    base.rotation_euler.z=-math.pi*.5*turn
    bpy.context.view_layer.update()
    render_pass('grip%d'%turn,(-32,-52,64,42),12,('Handle ',),('Kettle ','Lid '))
# Preserve the original 20 Hz pressure release and vapor geometry, but seat the lid.
base.rotation_euler.z=0
for j in range(26):
    scene.frame_set(198+3*j)
    steam.scale=(1,1,.80)
    render_pass('vapor%d'%j,(-24,-72,48,52),6,(steam.name,),('Lid ','Kettle '))
# Keep the original animated jet sockets. Each flame tapers into a pale core.
base.rotation_euler.z=0
def fire_mesh():
    verts,faces,colors=[],[],[]
    for core in (False,True):
        for k in range(12):
            t=k/11
            center=1.45*t*t
            radius=(.52 if core else 1.03)*(.83+.27*math.sin(t*math.pi*1.6))*(1-t**1.65)
            for j in range(16):
                a=j*math.tau/16
                verts.append((math.cos(a)*radius,math.sin(a)*radius*.59+center+(.27 if core else 0),t*(.89 if core else 1.65)))
                colors.append((.18,.80,1,.93) if core else (.02+.10*t,.20+.35*t,1,.76*(1-t**2)))
                if k:
                    i=len(verts)-1
                    n=i+1 if j<15 else i-15
                    faces.append((i-16,n-16,n,i))
    mesh=bpy.data.meshes.new('Pilot')
    mesh.from_pydata(verts,[],faces)
    attr=mesh.color_attributes.new(name='Gas',type='FLOAT_COLOR',domain='POINT')
    for i,c in enumerate(colors):attr.data[i].color=c
    mat=bpy.data.materials.new('Gas')
    mat.use_nodes=True
    nodes=mat.node_tree.nodes
    wire=mat.node_tree.links.new
    color=nodes.new('ShaderNodeVertexColor')
    color.layer_name='Gas'
    emission=nodes.new('ShaderNodeEmission')
    emission.inputs[1].default_value=1.25
    wire(color.outputs[0],emission.inputs[0])
    mix=nodes.new('ShaderNodeMixShader')
    wire(color.outputs[1],mix.inputs[0])
    wire(nodes.new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[1])
    wire(emission.outputs[0],mix.inputs[2])
    wire(mix.outputs[0],nodes.get('Material Output').inputs[0])
    mesh.materials.append(mat)
    return mesh
jet=fire_mesh()
for o in list(objs):
    if o.type=='MESH' and o.name.startswith('Jet '):
        o.data=jet
        o.location=(-.94,1.15,0)
        twin=o.copy()
        twin.location=(.94,1.15,0)
        twin.scale.z=.80
        scene.collection.objects.link(twin)
for j in range(1,44):
    scene.frame_set(485+j*3 if j<5 else 173+4*(j-5))
    render_pass('gas%d'%j,(-15,-34,30,20),8,('Jet ',),('Trivet ','Port ','Hob '))
out.write_bytes(b''.join(layers))
