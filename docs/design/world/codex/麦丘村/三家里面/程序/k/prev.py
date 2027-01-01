# 一件一件放大看：python3 prev.py 张号 名字...
import sys
from things import *
from PIL import Image,ImageDraw,ImageFont
def parse(a):
    n,*r=a.split(':');K={}
    for q in r:k,v=q.split('=');K[k]=float(v) if v.replace('.','').isdigit() and '.' in v else int(v) if v.isdigit() else v
    return n,K
def setup(W,H,spp):
    S.render.engine='CYCLES';C=S.cycles;S.render.threads_mode='FIXED';S.render.threads=4;C.samples=spp;C.use_denoising=True;C.denoiser='OPENIMAGEDENOISE';C.max_bounces=6;C.transparent_max_bounces=12;C.sample_clamp_indirect=3;C.caustics_reflective=C.caustics_refractive=False;S.render.resolution_x,S.render.resolution_y=W,H;S.view_settings.view_transform='Standard'
if __name__=='__main__':
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.82,.95,1);w.node_tree.nodes['Background'].inputs[1].default_value=.75
    l=bpy.data.lights.new('s','SUN');l.energy=3.2;l.color=(1,.9,.74);l.angle=.05;o=bpy.data.objects.new('s',l);COL.objects.link(o);o.rotation_euler=Vector((.55,.75,-.8)).to_track_quat('-Z','Y').to_euler()
    me=bpy.data.meshes.new('g');me.from_pydata([(-9,-9,0),(9,-9,0),(9,9,0),(-9,9,0)],[],[(0,1,2,3)]);me.materials.append(mat('plaster'));g=bpy.data.objects.new('g',me);COL.objects.link(g)
    ca=me.color_attributes.new('Col','FLOAT_COLOR','CORNER');ca.data.foreach_set('color',[1.]*16)
    c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);COL.objects.link(co);S.camera=co;c.angle=rad(30);setup(460,460,24);ims=[]
    for a in sys.argv[2:]:
        az=0
        if '@' in a:a,az=a.split('@');az=float(az)
        n,K=parse(a);o=put(n,**K);bpy.context.view_layer.update();B=[Vector(v.co) for v in o.data.vertices];lo=Vector([min(v[i] for v in B) for i in range(3)]);hi=Vector([max(v[i] for v in B) for i in range(3)]);g.location.z=lo.z-.0005;m=(lo+hi)/2;r=(hi-lo).length/2
        d=Vector((sin(rad(az-25)),-cos(rad(az-25)),.48)).normalized();co.location=m+d*(r/sin(rad(15))*.93);co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();c.clip_start=.01;S.render.filepath=f'/室内/k/out/_p.png';bpy.ops.render.render(write_still=True);im=Image.open('/室内/k/out/_p.png').convert('RGB');ims.append(im.copy());bpy.data.objects.remove(o)
    k=min(4,len(ims));sh=Image.new('RGB',(k*464,-(-len(ims)//k)*464))
    for i,m in enumerate(ims):sh.paste(m,(i%k*464,i//k*464))
    sh.save(f'/室内/k/out/p{sys.argv[1]}.jpg',quality=92)
