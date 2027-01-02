# python3 拍件.py 画法夹 出图.jpg 每行几张 单格宽 单格高 方位角,仰角[,靠近] 路径.glb=标签 …
# 一件家具一格，同一种灯光和画法（画法夹里要有 paint.py 和 exr.py，现成的在 codex/麦丘村/三家里面/程序/k）。方位角 0 是正面，正数往它的左手边转。只印出图大小。
import sys,os,math,json,subprocess,tempfile
import bpy,numpy as np
from mathutils import Vector
from PIL import Image,ImageDraw,ImageFont
kit,out,cols,W,H,ang,*items=sys.argv[1:];cols,W,H=int(cols),int(W),int(H);A=[float(q) for q in ang.split(',')]+[1];az,el,near=A[:3]
spp=int(os.environ.get('SPP','24'));T=tempfile.mkdtemp()+'/';tag='j'
open(T+'画.py','w').write(__import__('re').sub(r"f='[^']*/out/'\+",lambda m:'f=%r+'%T,open(kit+'/paint.py').read()))
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;COL=S.collection
lin=lambda s:[(lambda c:c/12.92 if c<=.04045 else((c+.055)/1.055)**2.4)(int(s[i:i+2],16)/255) for i in(1,3,5)]
m=bpy.data.materials.new('地');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*lin('#e0c49a'),1);b.inputs['Roughness'].default_value=.9
me=bpy.data.meshes.new('地');me.from_pydata([(-30,-30,0),(30,-30,0),(30,30,0),(-30,30,0)],[],[(0,1,2,3)]);me.materials.append(m);COL.objects.link(bpy.data.objects.new('地',me))
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.84,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.9
def light(k,at,e,c,size,to):
    d=bpy.data.lights.new('l',k);d.energy=e;d.color=lin(c);o=bpy.data.objects.new('l',d);COL.objects.link(o);o.location=at;o.rotation_euler=Vector(to).to_track_quat('-Z','Y').to_euler()
    if k=='SUN': d.angle=size
    else: d.size=size
light('SUN',(0,0,5),3.2,'#ffeccb',.12,(.55,.75,-1.0))
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);COL.objects.link(co);S.camera=co;c.clip_start=.03;c.angle=math.radians(28)
S.render.engine='CYCLES';C=S.cycles;S.render.resolution_x,S.render.resolution_y=W,H;S.view_settings.view_transform='Standard'
VL=S.view_layers[0];VL.pass_alpha_threshold=.5
for q in('use_pass_z','use_pass_normal','use_pass_diffuse_color','use_pass_emit','use_pass_object_index'):setattr(VL,q,True)
im=S.render.image_settings;im.media_type='MULTI_LAYER_IMAGE';im.file_format='OPEN_EXR_MULTILAYER';im.color_depth='32';im.exr_codec='NONE'
base=set(bpy.data.objects);G=[];fo=ImageFont.truetype(os.environ.get('FONT','/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'),max(13,W//22))
for n,it in enumerate(items):
    p,_,lab=it.partition('=')
    for o in set(bpy.data.objects)-base: bpy.data.objects.remove(o)
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(p));bpy.context.view_layer.update();new=[o for o in bpy.data.objects if o not in base and o.type=='MESH'];P=np.array([o.matrix_world@v.co for o in new for v in o.data.vertices])
    for j,o in enumerate(new): o.pass_index=j+2
    lo,hi=P.min(0),P.max(0);ctr=(lo+hi)/2;R=max(np.linalg.norm(hi-lo)/2,.3);a,e=math.radians(az),math.radians(el);d=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
    D=R/math.sin(math.radians(14)*min(1,H/W))*.86/near;co.location=Vector(ctr)+d*D;co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    f=T+tag+str(n);C.samples=spp;C.use_denoising=True;C.denoiser='OPENIMAGEDENOISE';C.max_bounces=4;C.pixel_filter_type='BLACKMAN_HARRIS';C.filter_width=1.5;S.render.filepath=f+'.exr';bpy.ops.render.render(write_still=True)
    C.samples=1;C.use_denoising=False;C.max_bounces=0;C.pixel_filter_type='BOX';C.filter_width=.01;S.render.filepath=f+'_n.exr';bpy.ops.render.render(write_still=True)
    json.dump(dict(back=-1,noline=[]),open(f+'.json','w'));G.append(subprocess.Popen([sys.executable,T+'画.py',tag+str(n),'0'],cwd=kit,env={**os.environ,'PYTHONPATH':os.path.abspath(kit)}))
    if n%4==3: [g.wait() for g in G]
rows=-(-len(items)//cols);I=Image.new('RGB',(cols*W,rows*H),'#f7f2e6');D=ImageDraw.Draw(I)
for n,it in enumerate(items):
    G[n].wait();f=T+tag+str(n);x,y=n%cols*W,n//cols*H;I.paste(Image.open(f+'.jpg'),(x,y));lab=it.partition('=')[2]
    if lab: D.text((x+10,y+6),lab,font=fo,fill='#3b3350',stroke_width=2,stroke_fill='#f7f2e6')
    for q in('.exr','_n.exr','.json','.jpg'): os.remove(f+q)
I.save(out,quality=90);print(out,I.size)
