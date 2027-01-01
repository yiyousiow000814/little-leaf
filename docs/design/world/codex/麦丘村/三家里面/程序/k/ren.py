# python3 ren.py 机位 宽 高 采样
import sys,json
from sel import *
from prev import setup
name,W,Hh,spp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4])
build();N0=len(PL)
if 'around' in globals():around()
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.62,.78,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=2.2
def light(kind,at,e,c,size=.1,to=None,sy=None):
    d=bpy.data.lights.new('l',kind);d.energy=e;d.color=lin(hx(c));o=bpy.data.objects.new('l',d);COL.objects.link(o);o.location=at;o.visible_camera=False
    if kind=='AREA':d.shape='RECTANGLE';d.size=size;d.size_y=sy or size;o.visible_glossy=False
    elif kind=='SUN':d.angle=size
    else:d.shadow_soft_size=size
    if to:o.rotation_euler=Vector(to).to_track_quat('-Z','Y').to_euler()
    return o
az=rad(globals().get('AZ',38));light('SUN',(0,0,5),46,'#ffe6b8',.012,(-sin(az),cos(az),-math.tan(rad(31))))
for k in KW:
    f_,c_,z_,w_,h_,b_=WIN[k];d_=dict(S=(0,1),N=(0,-1),W=(1,0),E=(-1,0))[f_];light('AREA',wat(k,0,.05,h_/2),30*w_*h_,'#e2eeff',w_,(*d_,-.15),h_)
ar_=(X1-X0)*(Y1-Y0)/12.1;light('AREA',((X0+X1)/2,(Y0+Y1)/2,H-.20),11*ar_,'#f2f2ff',.75*(X1-X0),(0,0,-1),.75*(Y1-Y0))       # 屋里来回反射的光
light('AREA',((X0*.7+X1*.3),Y1-.06,1.9),8*ar_**.5,'#f6f0ff',1.6,(.15,-1,-.1),1.6)
if RM!='R2' and RM[0]=='R':light('AREA',(3.2,2.3,2.78),11,'#f2f2ff',2.6,(0,0,-1),2.6);light('AREA',(0,4.68,2.9),14,'#f2f2ff',8,(0,0,-1),.9)
for x,y,z,e in LAMPS:light('POINT',(x,y,z),e,'#ffc47a' if z>.5 else '#ff9a4a',.05)
bm_=bpy.data.meshes.new('挡光');bm_.from_pydata([(x,y,z) for z in(globals().get('HTOP',H)+.04,globals().get('HBOT',-.05)) for x,y in globals().get('SHADE',((-6,-.1),(6,-.1),(6,9),(-6,9)))],[],[(0,1,2,3),(4,5,6,7)]);COL.objects.link(bpy.data.objects.new('挡光',bm_))
m=bpy.data.materials.new('窗外');m.use_nodes=True;t=m.node_tree;t.nodes.clear();i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load('/室内/k/tex/街.png');e=t.nodes.new('ShaderNodeEmission');e.inputs[1].default_value=3.2;o=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(i.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],o.inputs[0]);BO=[]
for f_ in sorted({WIN[k][0] for k in KW}):      # 每一面外墙外头挂一张远处的麦田
    k=next(k for k in KW if WIN[k][0]==f_);me=bpy.data.meshes.new('窗外');cx=3.65 if f_=='S' and RM=='R2' else None;P=[wat(k,dx,-7,0) for dx in(-8.005,8.005)];me.from_pydata([(*P[0][:2],-3.503),(*P[1][:2],-3.503),(*P[1][:2],6.503),(*P[0][:2],6.503)],[],[(0,1,2,3)]);u=me.uv_layers.new(name='UV');u.data.foreach_set('uv',[1,0,0,0,0,1,1,1]);me.materials.append(m);bo=bpy.data.objects.new('窗外',me);COL.objects.link(bo);bo.visible_shadow=bo.visible_diffuse=bo.visible_glossy=False;BO.append(bo)
c=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',c);COL.objects.link(o);c.clip_start=.03;S.camera=o;co=o
setup(W,Hh,spp);C=S.cycles;C.max_bounces=8;C.diffuse_bounces=5;C.use_adaptive_sampling=True;C.adaptive_threshold=.03;S.render.threads=int(__import__('os').environ.get('TH','4'))
V=S.view_layers[0];V.pass_alpha_threshold=.5
for q in('use_pass_z','use_pass_normal','use_pass_diffuse_color','use_pass_emit','use_pass_object_index'):setattr(V,q,True)
for i,q in enumerate(S.objects):q.pass_index=i+1
for b_ in BO:b_.pass_index=BO[0].pass_index
im=S.render.image_settings;im.media_type='MULTI_LAYER_IMAGE';im.file_format='OPEN_EXR_MULTILAYER';im.color_depth='32';im.exr_codec='NONE';
GL=[q for q in S.objects if q.type=='MESH' and q.data.materials and q.data.materials[0].name=='glass' and len(q.data.materials)==1]
print('三角形',sum(sum(len(p_.vertices)-2 for p_ in o.data.polygons) for _,o in PL[:N0]),'件',N0)
import subprocess
for name in name.split(','):
    p,tt,f=CAM[name];co.location=p;co.rotation_euler=(Vector(tt)-Vector(p)).to_track_quat('-Z','Y').to_euler();c.angle=rad(f);fn=f'/室内/k/out/{name}';C.samples=spp;C.use_denoising=True;C.use_adaptive_sampling=True;C.max_bounces=8;C.pixel_filter_type='BLACKMAN_HARRIS';C.filter_width=1.5
    for q in GL:q.hide_render=False
    S.render.filepath=fn+'.exr';bpy.ops.render.render(write_still=True)
    for q in GL:q.hide_render=True
    C.samples=1;C.use_denoising=False;C.use_adaptive_sampling=False;C.max_bounces=0;C.pixel_filter_type='BOX';C.filter_width=.01;S.render.filepath=fn+'_n.exr';bpy.ops.render.render(write_still=True)
    json.dump(dict(back=BO[0].pass_index if BO else -1,noline=[q.pass_index for q in S.objects if q.name.startswith(('动_窗帘','动_长窗帘'))]),open(fn+'.json','w'));subprocess.Popen(['python3','paint.py',name])
