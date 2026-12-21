"""Rebuild Dish T1-B from the checked-in illustration. Run in Blender 4.5."""
from pathlib import Path
import bpy
from math import exp, sin, cos, tau

from mathutils import Color

bpy.ops.wm.read_factory_settings(use_empty=True)
root=Path.cwd()
bpy.context.preferences.filepaths.save_version=0
out=root/'game/assets/furniture/kitchen/crew'
scene=bpy.context.scene
# Dish-T1-B.svg already applies 1.10 to all of its paths.
size=1.10*1.20
ceramic=size*1.10*.94
verts=[]
faces=[]
colors=[]
def linear(tint):
    return tuple(Color([v/255 for v in bytes.fromhex(tint)]).from_srgb_to_scene_linear())+(1,)
def lathe(profile,scale,width=1):
    n=48
    prev=None
    for radius,height,tint in profile:
        ring=[]
        for i in range(n if radius else 1):
            a=tau*i/n
            ring.append(len(verts))
            verts.append((radius*width*scale*cos(a),radius*width*scale*sin(a),height*scale))
            base=linear(tint)
            # Broad reflected softboxes, fixed to the cafe's orthographic view.
            x=sin(a+tau/8)
            spec=.27*exp(-((x+.59)/.19)**2)+.13*exp(-((x-.74)/.15)**2)
            spec*=min(1,radius/5)*max(0,cos(a+tau/8))**.35
            colors.append(tuple(v+(1-v)*spec for v in base[:3])+(1,))
        if prev:
            for i in range(n):
                j=(i+1)%n
                faces.append(tuple(dict.fromkeys((prev[i%len(prev)],prev[j%len(prev)],ring[j%len(ring)],ring[i%len(ring)]))))
        prev=ring

lathe([(0,-1.7,'b8a887'),(10,-1.7,'c4b491'),(13.6,-1.05,'d4c7a7'),
       (14,-.55,'e3d7b8'),(14,0,'f4e7c7'),(13.78,.16,'efcf91'),(13.66,.23,'c49d61'),(13.55,.25,'fff6de'),
       (12.9,.25,'faf0d8'),(10.7,.03,'faf0d8'),(10,.02,'e5d7b6'),(0,.02,'d4c7a7')],ceramic)
lathe([(0,0,'647d70'),(11.38,.04,'778f80'),(11.72,.25,'8aa095'),
       (11.78,.48,'aa884a'),(11.76,.68,'f5d797'),(11.65,.85,'d8b87d'),(11.59,.94,'657d71'),
       (11.53,1.2,'93ab9d'),(11.39,1.8,'8da899'),(11.05,2.8,'88a397'),
       (10.55,3.7,'94ada0'),(9.72,4.75,'a4bbab'),(8.67,5.68,'b6caba'),
       (7.32,6.45,'b8cbbc'),(5.7,7.04,'aec5b6'),(4.02,7.39,'abc0af'),(3.54,7.48,'8ca796'),(3.48,7.54,'d8b774'),(3.28,7.58,'f8dfa5'),(3.18,7.52,'97b0a4'),
       (2.6,7.54,'9ab1a3'),(1.6,7.59,'778e81'),(0,7.60,'647b70')],size,1.08)
lathe([(0,7.41,'8a6647'),(1.65,7.56,'b48b53'),(1.61,7.73,'f2d797'),
       (1.04,7.86,'dcb875'),(.72,8.07,'a37846'),(.69,8.61,'987244'),
       (.95,8.90,'b68646'),(1.57,9.1,'c49659'),(1.72,9.32,'e6bf78'),
       (1.76,9.6,'f7d897'),(1.65,9.86,'ffe7b1'),(1.35,10.02,'e8bd77'),
       (1.19,10.05,'c39960'),(1.08,10.08,'608576'),(.9,10.19,'8aab99'),(0,10.26,'b7cebd')],size)
mesh=bpy.data.meshes.new('Dish T1-B')
mesh.from_pydata(verts,[],faces)
mesh.polygons.foreach_set('use_smooth',[True]*len(faces))
attr=mesh.color_attributes.new(name="Glaze",type='FLOAT_COLOR',domain='POINT')
for i,col in enumerate(colors):attr.data[i].color=col
# Project the bake back onto the mesh, retaining depth against fingers.
uv=mesh.uv_layers.new(name="Cafe")
for loop in mesh.loops:
    x,y,z=verts[loop.vertex_index]
    uv.data[loop.index].uv=(.5+(x+y)*.70710678/48,.5+(z*.8660254+(y-x)*.35355339)/48)
obj=bpy.data.objects.new('CoveredDish',mesh)
scene.collection.objects.link(obj)
obj.select_set(True)
bpy.context.view_layer.objects.active=obj
mat=bpy.data.materials.new('Sage and porcelain')
mat.use_nodes=True
nodes=mat.node_tree.nodes
color=nodes.new("ShaderNodeVertexColor")
color.layer_name="Glaze"
emission=nodes.new('ShaderNodeEmission')
mat.node_tree.links.new(color.outputs[0],emission.inputs[0])
mat.node_tree.links.new(emission.outputs[0],nodes.get('Material Output').inputs[0])
mesh.materials.append(mat)
cam=bpy.data.objects.new("Cafe camera",bpy.data.cameras.new("Orthographic"))
scene.collection.objects.link(cam)
cam.location=(146.969385,-146.969385,120)
cam.rotation_euler=(-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO'
cam.data.ortho_scale=48
scene.camera=cam
scene.view_settings.view_transform='Standard'
scene.render.resolution_x=scene.render.resolution_y=576
scene.render.film_transparent=True
scene.render.engine='CYCLES'
scene.cycles.samples=12
scene.cycles.use_denoising=False

dest=out/'cloche.glb'
bpy.ops.export_scene.gltf(filepath=str(dest),export_format='GLB',use_selection=True,export_materials='NONE',export_vertex_color="NONE")
dest.replace(out/'cloche.glb.bin')
# Enamel inlay follows the dome. Bake its detail without adding runtime triangles.
verts,faces,colors=[],[],[]
def inlay(x,z,tint):
    profile=[(.94,11.59),(1.2,11.53),(1.8,11.39),(2.8,11.05),(3.7,10.55),(4.75,9.72),(5.68,8.67),(6.45,7.32),(7.04,5.7)]
    for (a,r),(b,s) in zip(profile,profile[1:]):
        if a<=z<=b:
            radius=(r+(s-r)*(z-a)/(b-a))*1.08+.053
            angle=x/11.5-tau/8
            verts.append((size*radius*cos(angle),size*radius*sin(angle),size*z))
            colors.append(linear(tint))
            return
    raise ValueError(z)
def stroke(start,end,bend,width,leaf=False):
    x,z=start
    dx,dz=end[0]-x,end[1]-z
    length=(dx**2+dz**2)**.5
    for i in range(21):
        t=i/20
        v=sin(t*tau/2)
        w=width*(v**.83 if leaf else .4+.6*v)
        for j,tint in zip((-1,-.09,0,.09,1),('b99a60','ecca80','fff6cc','fff0bc','f6dc96')):
            d=bend*v+w*j
            inlay(x+t*dx-dz*d/length,z+t*dz+dx*d/length,tint)
        k=len(verts)-5
        if i:
            for j in range(k,k+4):
                faces.append((j-5,j,j+1,j-4))
stroke((-.63,2.14),(.18,4.33),.18,.085)
stroke((-.29,3.56),(1.48,5.58),.18,.61,True)
stroke((-.32,3.15),(-1.83,4.79),-.09,.47,True)
stroke((-.26,2.87),(1.68,3.61),.15,.34,True)
for sign in (-1,1):
    stroke((sign*.98,2.13),(sign*6.7,2.54),-sign*.14,.058)
    stroke((sign*2.02,2.28),(sign*3.08,2.98),sign*.07,.14,True)
art=bpy.data.meshes.new('Little Leaf enamel')
art.from_pydata(verts,[],faces)
attr=art.color_attributes.new(name='Glaze',type='FLOAT_COLOR',domain='POINT')
for i,col in enumerate(colors):attr.data[i].color=col
art.materials.append(mat)
scene.collection.objects.link(bpy.data.objects.new('Gilt sprig',art))
bpy.ops.wm.save_as_mainfile(filepath=str(Path(__file__).resolve().with_name('Dish-T1-B.blend')))
scene.render.filepath=str(out/'cloche.png.bin')
scene.render.use_file_extension=False
bpy.ops.render.render(write_still=True)