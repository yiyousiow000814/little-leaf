"""Model and bake the Little Leaf street. World X, Z in game tiles, height in tiles."""
import bpy as b
from pathlib import Path
from mathutils import Quaternion, Vector
from math import sqrt,atan,pi,ceil
b.ops.wm.read_factory_settings(use_empty=True)
out=Path(__file__).resolve().parent
scene=b.context.scene
def group(name):
    c=b.data.collections.new(name)
    scene.collection.children.link(c)
    return c
street=group('01 | Willow Road')
walk=group('02 | Brick promenade')
drains=group('03 | Rain channels')
lot=group('04 | Optional driveway')
studio=group('05 | Cameras and lighting')
def add(c,name,data,at=(0,0,0)):
    o=b.data.objects.new(name,data)
    c.objects.link(o)
    o.location=at
    return o
def material(name,h,grain=0):
    m=b.data.materials.new(name)
    m.use_nodes=True
    t=m.node_tree
    bs=t.nodes.get("Principled BSDF")
    rgb=tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
    m.diffuse_color=rgb
    bs.inputs["Base Color"].default_value=rgb
    bs.inputs["Roughness"].default_value=.83
    bs.inputs["Specular IOR Level"].default_value=.13
    if grain:
        tex=t.nodes.new('ShaderNodeTexCoord')
        noise=t.nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value=grain
        noise.inputs['Detail'].default_value=3
        ramp=t.nodes.new('ShaderNodeValToRGB')
        for e,v in zip(ramp.color_ramp.elements,[.90,1.10]):
            e.color=tuple(k*v for k in rgb[:3])+(1.,)
        t.links.new(tex.outputs['Object'],noise.inputs[0])
        t.links.new(noise.outputs[0],ramp.inputs[0])
        t.links.new(ramp.outputs[0],bs.inputs['Base Color'])
        tex.location=(-850,260);noise.location=(-650,260);ramp.location=(-410,260)
    return m
tar=material("Grey sage asphalt","859891",9)
paint=material("Warm lane paint","f6edd3")
cement=material("Sandstone joint","bdaa8d")
paving=[material("Limestone "+str(i),v,6) for i,v in enumerate(["eadcc0","e5d8be","e9ddc5","e9dbc0"])]
clay=[material("Terra "+str(i),v,6) for i,v in enumerate(["dba985","d6a080","e1b18e"])]
cap=material("Ivory kerbstone","f3e6c9",5)
inset=material("Celadon inlay","99ad8d")
iron=material("Cast iron","607873")
gleam=material("Worn edge","839389")
channel=material("Gutter granite","919d91",11)
dark=material("Drain well","364e4a")
ash=material("Bay concrete","a9b2a1",7)
lane=material("Aisle","909f95",8)
rim=material("Edging","cabb9f")
gold=material("Cat eye","f6ce7b")
green=material("Garden bed","b9cb98")
# Independent solid courses with a small roundover and shared normals.
batches={}
def ribbon(c,name,mat,bevel,rows):
    v,f=batches.setdefault((c,name,mat,bevel),([],[]))
    n=len(v)
    for x,y,a,h,k in rows:
        v.extend([(x,-a,k),(y,-a,k),(y,-a,h),(x,-a,h)])
    end=len(v)-4
    f.extend([(n+3,n+2,n+1,n),(end,end+1,end+2,end+3)])
    for i in range(n,end,4):
        for j in range(4):
            p=i+j;q=i+(j+1)%4
            f.append((p,q,q+4,p+4))
def block(c,name,m,x,y,a,d,h,k,bv=.008):
    ribbon(c,name,m,bv,[(x,y,z,h,k) for z in [a,d]])
def blend(z):
    # The two stops straddle the café centre (Z = 4.5). Taper
    # immediately behind the second bus, following its rear overhang.
    if z>16.9:
        u=min(1,(z-16.9)/18.5)
        return 1-u**3.2*(4.2-3.2*u)
    t=min(1,max(0,(z+21.1)/10))
    return t*t*(3-2*t)
def outer(z):
    s=blend(z)
    return -15-5.85*s*(1.7-.7*s)
def edge(far,z):
    return -12-3.61*blend(z) if far else -3.
def slope(z):
    t=min(1,max(0,max(-5.92-z,z-11.38)/.7))
    return t*t*(3-2*t)
def band(far,name,m,a,d,u,v,h,k,bv=.007,c=walk):
    count=max(1,ceil((d-a)*8)) if far and d>-21.1 and a<35.4 else max(1,ceil((d-a)/2))
    rows=[]
    for i in range(count+1):
        z=a+(d-a)*i/count
        x=edge(far,z)
        x0,x1=sorted((x+off*(1 if far else -1) for off in (u,v)))
        top=h(z) if callable(h) else h
        rows.append((x0,x1,z,top,k))
    ribbon(c,name,m,bv,rows)
# Longitudinal surfaces include overscan at every join.
ribbon(street,"Carriageway",tar,0,[(edge(True,z/8)+.37,-3.37,z/8,0.,-.17) for z in range(-28*8,64*8+1)])
for z in range(-28,64,3):
    block(street,"Broken centre line",paint,-7.54,-7.46,z,z+.91,.004,-.006,.004)
# Two understated stopping boxes painted on the asphalt, clear of the gutter.
for centre in (-1.5,10.5):
    for side in (-1,1):
        z=centre+side*5.54
        block(street,"Bay end",paint,-15.13,-11.76,z-.042,z+.042,.004,-.006,.004)
    for i in range(-5,6):
        z=centre+i
        block(street,"Bay edge",paint,-11.845,-11.76,z-.28,z+.28,.004,-.006,.004)
for far in (True,False):
    def height(z):
        return .074*slope(z)+.006 if far else .08
    band(far,"Kerb foundation",cement,-28,64,-.58,.012,lambda z:height(z)-.026,-.14)
    band(far,"Channel bed",channel,-28,64,0,.387,-.043,-.19,.004,drains)
    band(far,"Stone lip",channel,-28,64,.327,.381,.001,-.12,.01,drains)
    band(far,"Paving foundation",cement,-28,64,-3,-.5,.001,-.16)
    if far:
        ribbon(walk,"Recess footing",cement,.005,[(outer(i/8),edge(True,i/8)-2.93,i/8,.001,-.099) for i in range(-169,285)])
    for z in range(-28,64):
        band(far,"Rounded sill",cap,z+.005,z+.995,-.225,.026,height,-.078,.018)
        band(far,"Soldier course",clay[(5*z+z//2)%3],z+.009,z+.991,-.548,-.224,lambda t:height(t)-.003,-.071,.016)
        if far and z in range(-7,13):
            # The lowered sill ends at the same line as the rest of the kerb.
            # Continue the dark channel, shallow and flush at the doors.
            band(True,"Flush gutter",iron,z+.005,z+.995,.023,.329,lambda t:-.004-.027*slope(t),-.086,.008,drains)
        elif z%6==(1 if far else 4):
            for u,v in [(.025,.077),(.293,.338)]:
                band(far,"Drain frame",iron,z,z+1,u,v,-.002,-.073,.006,drains)
            band(far,"Catch basin",dark,z,z+1,.07,.30,-.039,-.081,.002,drains)
            for j in range(8):
                band(far,"Crossbar",gleam,z+.004+j*.132,z+.071+j*.132,.065,.305,-.004,-.03,.007,drains)
        else:
            band(far,"Gutter invert",iron,z+.005,z+.995,.023,.329,-.031,-.086,.008,drains)
        # Lay straight, constant-pitch joints. Only the edge of a cut slab
        # follows the curb or planting line. Keep the boarding apron level.
        if far:
            for i in range(9):
                column=-13-i
                rows=[]
                def width(t):
                    return min(column+.994,edge(True,t)-.555)-max(column+.006,outer(t)+.005)
                a,d=z+.006,z+.994
                if width(a)<.006 and width(d)<.006:continue
                if min(width(a),width(d))<.006:
                    lo,hi=a,d
                    for j in range(16):
                        mid=(lo+hi)*.5
                        if (width(mid)<.006)==(width(a)<.006):lo=mid
                        else:hi=mid
                    if width(a)<.006:a=hi
                    else:d=lo
                for j in range(13):
                    t=a+(d-a)*j/12
                    lo=max(column+.006,outer(t)+.005)
                    hi=min(column+.994,edge(True,t)-.555)
                    top=.024+.044*slope(t) if i==3 else .068
                    rows.append((lo,hi,t,top,-.035))
                if len(rows)>1:
                    ribbon(walk,"Cut limestone",paving[(i+z*3+z//3)%4],.014,rows)
        else:
            for i,(u,v) in enumerate([(.55,1.07),(1.07,2.04),(2.04,3.)]):
                block(walk,"Pavers",paving[(i+z*3+z//3)%4],-3+u+.005,-3+v-.005,
                      z+.005,z+.995,[.069,.052,.022][i],-.035,.017)
        if not far and z%4==2:
            for x in [-1.96,-.96]:
                for r,h,m in [(.22,.073,cap),(.149,.079,inset)]:
                    ribbon(walk,"Lozenge",m,.004,[(x-d,x+d,z+a,h,.004) for a,d in [(-r,.001),(0,r),(r,.001)]])
# Optional driveway insert, with two level dropped crossings. Replaces the
# cafe-side curb from its gutter inwards, including the zebra and four bays.
def pad(name,m,x,y,z,d,h,bv=.008):
    block(lot,name,m,x,y,z,d,h,h-.09,bv)
pad('Parking threshold',tar,-3.48,0,-7.9,-3.8,0)
pad('Through aisle',lane,0,19.4,-15.2,-3.8,0)
for i in range(10):
    t=-7.65+.40*i
    pad('Zebra',paint,-2.875,-.125,t-.115,t+.115,.006,.005)
pad("Give way",paint,.32,.46,-7.86,-5.98,.007)
for z in [-8.37,-3.36]:
    for x in [-2.61,-2.24,-1.87,-1.50,-1.13,-.76,-.39]:
        pad("Buff warning tile",clay[2],x-.175,x+.175,z-.198,z+.198,.064)
        for u in [-.075,.075]:
            for v in [-.087,.087]:
                pad("Tactile stud",cap,x+u-.034,x+u+.034,z+v-.034,z+v+.034,.082,.014)
for i in range(4):
    x=2.2+i*4.4
    pad('Parking pad',ash,x-2.14,x+2.14,-14.92,-8.66,.003)
    pad('Wheel stop',iron,x-1.05,x+1.05,-14.78,-14.53,.112,.032)
    for u in [-.79,.56]:
        pad('Reflector',gold,x+u,x+u+.23,-14.79,-14.52,.118,.009)
for i in range(5):
    x=i*4.4
    pad('Stall stripe',paint,x-.03,x+.03,-14.95,-8.65,.008)
    pad('Stall end',paint,max(0,x-.31),x+.31,-8.72,-8.61,.009)
pad('Garden border',rim,17.74,19.4,-15.2,-8.68,.074)
pad('Grass',green,17.85,19.31,-15.08,-8.8,.079)
pad('Coping',cap,0,19.4,-3.99,-3.8,.064)
pad('Edge',cap,19.23,19.4,-8.68,-3.81,.062)
pad('Divider',cap,0,17.76,-15.2,-14.95,.071)
pad('Path bedding',cement,0,17.75,-16.4,-15.2,.034)
for i in range(18):pad('Back walk',paving[i%4],i+.006,min(17.75,i+.994),-16.39,-15.21,.077,.018)
for (c,name,m,bv),(v,f) in batches.items():
    me=b.data.meshes.new(name)
    me.from_pydata(v,[],f)
    me.update()
    o=add(c,name,me)
    me.materials.append(m)
    if bv:
        edge_mod=o.modifiers.new('Worn edge','BEVEL')
        edge_mod.width=bv;edge_mod.segments=3;edge_mod.harden_normals=True
        edge_mod.limit_method='ANGLE';edge_mod.angle_limit=.25
        o.modifiers.new('Panel normals','WEIGHTED_NORMAL')
scene.world=b.data.worlds.new('Cloudlight')
scene.world.use_nodes=True
bg=scene.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.78,.81,.84,1)
bg.inputs[1].default_value=.89
sun=b.data.lights.new('Hazy sun','SUN')
sun.energy=1.24;sun.angle=.38
add(studio,'Key',sun).rotation_euler=(.31,-.49,-.4)
for name,x,z,width,height,res in [('Willow',-10.5,-9,1952,768,1.875),('Approach',-10.5,21,1952,768,1.875),('Lane',-7.5,54,1024,576,2.5),('Driveway',7.8,-10,1280,848,2.5)]:
    cam=add(studio,name,b.data.cameras.new(name),Vector((x,-z,0))+Vector((38,-38,38*sqrt(2/3))))
    cam.rotation_mode='QUATERNION'
    cam.rotation_quaternion=Vector((-1,1,-sqrt(2/3))).to_track_quat('-Z','Y') @ Quaternion((0,0,1),atan(.5))
    cam.data.type='ORTHO'
    cam.data.ortho_scale=width/(39*sqrt(2))
    cam['dimensions']=[round(width*res),round(height*res)]
scene.camera=b.data.objects['Willow']
scene.render.engine='CYCLES'
scene.cycles.samples=20
scene.cycles.use_denoising=True
scene.cycles.max_bounces=3
scene.render.film_transparent=True
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGBA'
scene.render.resolution_percentage=100
scene.render.resolution_x,scene.render.resolution_y=scene.camera['dimensions']
scene.view_settings.view_transform='Standard'
lot.hide_render=True
b.ops.wm.save_as_mainfile(filepath=str(out/'WillowRoad.blend'),compress=True)
prefs=b.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='OPTIX'
prefs.get_devices()
for dev in prefs.devices:dev.use=dev.type=='OPTIX'
if any(dev.use for dev in prefs.devices):scene.cycles.device='GPU';scene.cycles.denoiser='OPTIX'
for name in ['Willow','Approach','Lane','Driveway']:
    scene.camera=b.data.objects[name]
    for c in [street,walk,drains]:c.hide_render=name=='Driveway'
    lot.hide_render=name!='Driveway'
    scene.render.resolution_x,scene.render.resolution_y=scene.camera['dimensions']
    scene.render.filepath=str(out/(name+'.png'))
    b.ops.render.render(write_still=True)
