"""Blender 4.5, run against sources/Little-Leaf-Simmer.blend from repository root.
Bake registered kitchen layers. The burner is fixed, the pan and lid travel together."""
import bpy, math, struct, json
from mathutils import Matrix, Vector
from pathlib import Path
scene=bpy.context.scene
render=scene.render
root=Path.cwd()
out=root/'game/assets/furniture/kitchen/crew/stove_detail.bin'
temp=Path(bpy.app.tempdir)
objs=scene.objects
def find(prefix):
    return next(o for o in objs if o.name.startswith(prefix))
base=find('Range ')
pot=find('Kettle ').parent
socket=find('03 ')
lid=find('Lid ').parent
render.use_persistent_data=True
render.use_border=True
render.use_crop_to_border=True
render.use_stamp=False
render.dither_intensity=0
scene.cycles.samples=8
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
    pad=max(0,-64-y)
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

# Preserve the authored 60 Hz transforms from finish.py before overriding the
# grip. The base of the skillet stays planted 25 projected units above ground.
pan_scale=1.10
pivot=Vector((0,0,25/math.sqrt(.75)))
rim_scale=1.20*1.10*.94*1.12  # ratio of covered_meal.py plate to Dish-T1-B.svg
src=Path(bpy.data.filepath).parent
ref=json.loads((src/'rim.json').read_bytes())
poses={}
for turn in range(4):
    source=3 if turn in (0,3) else 1
    rot=Matrix.Rotation((source-turn)*math.pi/2,3,'Z')
    q=rot.to_quaternion()
    for k in range(24):
        scene.frame_set((644 if source==1 else 552)+k)
        origin=pot.matrix_world.translation.copy()
        poses[turn,k]=(origin,rot@(lid.location-origin),q@lid.rotation_quaternion@q.inverted())

scene.frame_set(5)
for o in (base,pot,socket,lid):o.animation_data_clear()
pot.scale=(pan_scale,)*3
lid.scale=(pan_scale,)*3
socket.rotation_euler.z=math.radians(57)
socket.rotation_euler.x=-.045
# Seat the metal ferrule below the lip on the kettle wall.
socket.location.z-=1.1
pot.location=(1-pan_scale)*pivot
lid.location=pivot+(lid.location-pivot)*pan_scale
for turn in range(4):
    base.rotation_euler.z=-turn*math.pi/2
    bpy.context.view_layer.update()
    render_pass('grip%d'%turn,(-30,-50,60,38),12,('Handle ',),('Kettle ','Lid '))

# Keep the original animated jet sockets. Each flame tapers into a pale core.

def fire_mesh():
    verts,faces,colors=[],[],[]
    for core in (False,True):
        for k in range(12):
            t=k/11
            center=1.55*t*t
            radius=(.52 if core else 1.03)*(.83+.27*math.sin(t*math.pi*1.6))*(1-t**1.65)
            for j in range(16):
                a=j*math.tau/16
                verts.append((math.cos(a)*radius,math.sin(a)*radius*.59+center+(.27 if core else 0),t*(.78 if core else 1.77)))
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
        o.location=(-.93,1.55,0)
        twin=o.copy()
        twin.location=(.93,1.55,0)
        twin.scale.z=.84
        scene.collection.objects.link(twin)

# Offset adjacent tips within each pair, keeping ignition and cut-off on the
# original clock. The steady portion closes on a 39 frame loop.
tips=[o for o in objs if o.type=='MESH' and o.name.startswith('Jet ')]
def flicker(j,strength):
    for i,o in enumerate(tips):
        phase=math.tau*j/39
        a=math.sin(phase*4+i*2.39)+.45*math.sin(phase*7-i*.67)
        o.scale.z=(.84 if o.location.x>0 else 1)+.16*a*strength
        o.rotation_euler.y=.105*strength*math.sin(phase*3+i*1.7)
base.rotation_euler.z=0
for j in range(1,44):
    scene.frame_set(485+j*3 if j<5 else 173+4*(j-5))
    flicker(j-5,1)
    render_pass('gas%d'%j,(-16,-34,32,20),8,('Jet ',),('Trivet ','Port ','Hob '))

# Retain the original steam over the final eight pot keys.
with bpy.data.libraries.load(str(src/'Covered-Rim.blend')) as (lib,dst):
    dst.objects=[ref['object']]
arc=dst.objects[0]
scene.collection.objects.link(arc)
arc.name='Rim release'
samples={}
for f in range(1,25):
    if f==16:continue
    scene.frame_set(f)
    mesh=arc.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    samples[f]=[v.co.copy() for v in mesh.vertices]
arc.animation_data_clear()
arc.shape_key_clear()
arc.parent=None
arc.matrix_world=Matrix.Identity(4)
arc.scale=(rim_scale,)*3
tree=arc.data.materials[0].node_tree
tree.animation_data_clear()
def release(f):
    entry=ref['legs'][str(f)]
    arc.location=pivot+(Vector(entry['anchorXYZ'])-pivot)*rim_scale
    for v,p in zip(arc.data.vertices,samples[f]):v.co=p
    arc.data.update()
    tree.nodes['Heat and movement gate'].outputs[0].default_value=entry['gate']
    tree.nodes['Seconds from release'].outputs[0].default_value=entry['age']
# The completed meal releases two soft, offset wisps through the side
# seams. Bake in dish coordinates. The game occludes the roots with the
# actual plate silhouette, so the enamel and leaf motif stay clear.
def bake_wisps():
    scene.frame_set(5)
    mat=bpy.data.materials.new('Rim vapor')
    mat.use_nodes=True
    nodes=mat.node_tree.nodes
    link=mat.node_tree.links.new
    alpha=nodes.new('ShaderNodeAttribute')
    alpha.attribute_name='Density'
    mist=nodes.new('ShaderNodeEmission')
    mist.inputs[0].default_value=(1.0,.972,.892,1)
    mix=nodes.new('ShaderNodeMixShader')
    link(alpha.outputs['Fac'],mix.inputs[0])
    link(nodes.new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[1])
    link(mist.outputs[0],mix.inputs[2])
    link(mix.outputs[0],nodes.get('Material Output').inputs[0])
    direction=Vector((1,1,0)).normalized()
    away=Vector((-1,1,0)).normalized()
    def ease(t):
        t=max(0,min(t,1))
        return t*t*(3-2*t)
    for frame in range(7):
        verts,faces,density=[],[],[]
        for side,delay,height,phase in [(-1,0,19,.1),(1,.16,15,1.5)]:
            t=max(0,frame/6-delay)
            root=16.5
            for i in range(49):
                u=i/48
                h=(height+6*ease(t/.72))*u
                wave=math.sin(7*u-3*t+phase)
                x=root+5.3*(1-math.exp(-7*u))+(1.1+1.6*u)*wave+1.8*t*u
                half=1.45+3.2*u+.52*math.sin(10*u-4*t+phase)
                strength=.66*ease(u/.12)*ease((1-u)/.49)
                strength*=ease((frame/6-delay+.08)/.19)*ease((.36+1.5*t-u)/.36)*ease((u+.58-.95*t)/.38)
                for j in range(17):
                    w=(j-8)/8
                    pos=pivot+direction*(side*(x+w*half))+away*(1.8+u*2.5+wave+w*w)
                    pos.z+=h
                    verts.append(pos)
                    density.append(strength*(1-w*w)**2.5)
                    if i and j:
                        k=len(verts)-1
                        faces.append((k-18,k-17,k,k-1))
        mesh=bpy.data.meshes.new('Release')
        mesh.from_pydata(verts,[],faces)
        mesh.materials.append(mat)
        mesh.attributes.new('Density','FLOAT','POINT').data.foreach_set('value',density)
        obj=bpy.data.objects.new('Dish vapor',mesh)
        scene.collection.objects.link(obj)
        render_pass('rim%d'%frame,(-32,-56,64,36),6,('Dish vapor',))
        bpy.data.objects.remove(obj,do_unlink=True)
        bpy.data.meshes.remove(mesh)
bake_wisps()
for turn in range(4):
    base.rotation_euler.z=-math.pi/2*turn
    rear=turn in (1,2)
    for k in range(24):
        scene.frame_set((644 if rear else 552)+k)
        flicker(k+6,1-k/24)
        origin,delta,orientation=poses[turn,k]
        pot.location=Matrix.Rotation(turn*math.pi/2,3,'Z')@origin+(1-pan_scale)*pivot
        lid.location=origin+pivot+(delta-pivot)*pan_scale
        lid.rotation_quaternion=orientation
        draw=('Kettle ','Handle ','Lid ','Jet ','Steam   /   warm')
        if k>=16:
            release((1 if rear else 17)+k-16)
            draw+=('Rim release',)
        render_pass('end%d-%d'%(turn,k),(-44,-80,88,72) if k>=16 else (-30,-50,60,38),6,draw,
                    ('Deck ','Hob ','Trivet ','Port ','Body ','Vent '))
out.write_bytes(b''.join(layers))
