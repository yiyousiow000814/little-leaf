"""Build the prototype meshes in Blender. Units are tiles, +X is character forward."""
from pathlib import Path
from math import pi,sin,cos,radians
import random,struct,bpy
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
(root/'Saved').mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
sc=bpy.context.scene
random.seed(19)
group='grounds'
mats={}
def paint(o,c,smooth=True):
    o['part']=group
    if c not in mats:
        m=bpy.data.materials.new(c)
        m.diffuse_color=(*[(v/255/12.92 if v<11 else ((v/255+.055)/1.055)**2.4) for v in bytes.fromhex(c)],1)
        m.roughness=.78
        mats[c]=m
    o.data.materials.append(mats[c])
    if smooth:
        for f in o.data.polygons:f.use_smooth=True
    return o
def box(c,p,d,r=.016,a=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=p)
    o=bpy.context.object
    for v in o.data.vertices:
        v.co=Vector([u*k for u,k in zip(v.co,d)])
    if r:
        b=o.modifiers.new('Edge','BEVEL')
        b.width=min(r,min(d)*.46)
        b.segments=3
        b.harden_normals=True
        o.modifiers.new('Normals','WEIGHTED_NORMAL')
    o.rotation_euler.z=a
    return paint(o,c,False)
def ell(c,p,d,a=0,n=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=n,ring_count=max(6,n//2),radius=1,location=p)
    o=bpy.context.object
    o.scale=d
    o.rotation_euler.y=a
    return paint(o,c)
def tube(c,p,q,r,r2=None,n=16):
    v=Vector(q)-Vector(p)
    bpy.ops.mesh.primitive_cone_add(vertices=n,radius1=r,radius2=r if r2 is None else r2,depth=v.length,location=Vector(p)+v*.5)
    o=bpy.context.object
    o.rotation_euler=v.to_track_quat('Z','Y').to_euler()
    for f in o.data.polygons:f.use_smooth=len(f.vertices)==4
    return paint(o,c,False)
def cap(c,p,q,r):
    tube(c,p,q,r)
    for k in (p,q):ell(c,k,(r,r,r),n=12)
def disc(c,x,y,z,r,h,top=None):
    tube(c,(x,y,z),(x,y,z+h),r,top,32)
cream='fff1cf';ivory='fff7e5'; pine='385e51';sage='a5c1b2';mint='b1cbbb';gold='e8ae53';bronze='aa7148';wood='cb9061';birch='ebc397';ink='344b46';leaf='719559';rose='da795c'
box('b9ce94',(5,4,-.31),(90,90,.36),0)
box('80938e',(-6.26,4,-.10),(6,70,.17),0)
for j in range(-14,15): box(cream,(-6.26,2*j,-.008),(.066,.85,.01),0)
for j in range(-10,20):
    for i in range(3):
        box(random.choice(['ebdfc3','e7dcc0','ebdfc7']),(-.76-i,j+.5,-.066),(.997,.997,.122),.008)
    box('eed3a4',(-3.19,j+.5,.006),(.139,.99,.052),.009)
def tree(x,y,k):
    tube(wood,(x,y,-.15),(x,y,1.67*k),.125*k,.08*k)
    for i in (-1,1):
        tube(wood,(x,y,.62*k),(x+i*.38*k,y,1.35*k),.078*k,.035*k)
    for dx,dy,z,r,col in [(-.38,.15,1.55,.54,'89a276'),(.38,.05,1.57,.53,'97af81'),(0,-.26,1.6,.64,'96ad76'),(.04,.02,2,.63,'abc28c')]:
        ell(col,(x+dx*k,y+dy*k,z*k),(r*k,r*k,r*.87*k),n=16)
for x,y,k in [(0,-6,1.05),(8,-4.1,.84),(13.5,-2,1.14),(6,12.3,1.04),(14,9,.78),(-1,-4,1)]:
    tree(x,y,k)
for i in range(82):
    x,y=random.uniform(.1,15),random.uniform(-4,13)
    if -.45<y<9.45 and x<12.45:continue
    for a in [-.8,0,.8]:
        ell(random.choice(['8baa64','a0b973','d6db88']),(x+a*.07,y,-.09),(.04,.04,random.uniform(.07,.17)),a,8)
    if i%3==0:ell(cream,(x,y,.015),(.047,.047,.046),n=8)
group='floor'
box('c29f73',(6,4.5,-.10),(12,9,.175),.018)
for i in range(12):
    for j in range(9):
        box(random.choice(['efcb9e','efca9d','f0cc9f','efcb9e']),(i+.5,j+.5,-.044),(.981,.981,.088),.005)
        if random.random()<.54:
            box('e1cda7',(i+random.uniform(.25,.75),j+random.uniform(.1,.9),.001),(.19,.009,.002),0)
def wall(back,start,end,z,h):
    def trim(c,w,floor,height,offset=0,lo=start,hi=end,r=.006):
        x,y=(lo+hi)*.5,-.13+offset
        box(c,(x,y,floor+height/2) if back else (y,x,floor+height/2),(hi-lo,w,height) if back else (w,hi-lo,height),r)
    trim('dbe2c9',.26,z,h)
    trim(cream,.29,z+h-.06,.086,0,start-.002,end+.002)
    if z==0:
        trim('98ad89',.272,0,.73,0,start-.001,end+.001)
        trim('92a481',.28,0,.09,0,start-.002,end+.002)
        trim('d3daba',.29,.71,.06,0,start-.002,end+.002)
group='rear'
wall(True,-.26,12,0,2.64)
group='west'
wall(False,0,5,0,2.64)
wall(False,6,9,0,2.64)
wall(False,5,6,2.456,.184)
for y in [4.969,6.031]:
    box(pine,(-.13,y,1.23),(.297,.084,2.46))
    box(gold,(.022,y,1.23),(.013,.021,2.46))
box(pine,(-.13,5.5,2.436),(.297,1.16,.095))
box(birch,(-.13,5.5,-.017),(.26,1,.034))
group='kitchen'
def inset(x,profiles):
    # Closed rounded rectangle cross sections, outside wall to inner floor.
    # Each tuple gives y, half-width, half-depth, corner radius, z and finish.
    last=None
    for y,w,d,r,z,c in profiles:
        ring=[]
        for q,(u,v) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for j in range(11):
                a=(q+j/10)*pi/2
                ring.append((x+u*(w-r)+r*cos(a), y+v*(d-r)+r*sin(a),z))
        if last:
            n=len(ring)
            strip=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
            mesh=bpy.data.meshes.new('Recess')
            mesh.from_pydata(last+ring,[],strip)
            if c=='e4e0d9':
                # Sample the light falloff under the overhang in vertex colour.
                import bmesh
                bm=bmesh.new()
                bm.from_mesh(mesh)
                bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=5,use_grid_fill=True)
                bm.to_mesh(mesh)
                bm.free()
            mesh.update()
            obj=bpy.data.objects.new('Recess',mesh)
            sc.collection.objects.link(obj)
            paint(obj,c)
        last=ring

for x in [10.5]:
    box(pine,(x,1.5,.064),(.88,.84,.122),.033)
    # A plinth and four panels leave space inside for the basin or cup magazine.
    box('b4cabf',(x,1.5,.196),(.982,.92,.236),.036)
    for sign in (-1,1):
        box('b4cabf',(x+sign*.472,1.5,.45),(.038,.888,.399),.013)
        box('b4cabf',(x,1.50+sign*.448,.45),(.959,.024,.399),.011)
    box(mint,(x,1.96,.365),(.845,.029,.45),.014)
    cap('72958a',(x-.12,2.02,.48),(x+.12,2.02,.48),.018)
# Basic White Water. Mounts sit on the 39 px grid, independent of the
# sink's compressed worktop. See Water0full / Water3full and asset_plain_water.gd.
# Input z below is in world tiles. Only the static kitchen has the 0.645 remap.
def water_box(color,x,y,z0,z1,width,depth,r):
    return box(color,(9.5+x,1.5+y,(z0+z1)/1.29),(width,depth,(z1-z0)/.645),r)
water_box('748f83',0,0,.003,.026,.936,.928,.012)
# Continue the magazine through the pedestal, with no cap over the moving disc.
inset(9.5,[(y,w,d,r,z/.645,color) for y,w,d,r,z,color in [
    (1.5,.482,.482,.022,.022,None),
    (1.5,.482,.482,.022,.322,'a4bdb1'),
    (1.899,.072,.072,.0719,.322,'a4bdb1'),
    (1.899,.072,.072,.0719,.166,'48645c')]])
# A shallow, rounded enamel top overhangs the deeper blue tank.
water_box('d9d7ce',0,-.211,.354,.679,.897,.393,.047)
water_box('426359',0,-.008,.356,.641,.472,.036,.014)
water_box('e5e3dd',0,0,.619,.799,.946,.811,.037)
water_box('819e90',0,0,.797,.806,.931,.798,.004)
water_box('a6c4d4',0,0,.804,1.023,.933,.798,.032)
water_box('e1dfd9',0,0,1.019,1.055,.946,.818,.023)
water_box('e9e7e0',0,0,1.047,1.067,.922,.797,.015)
# The reference dispenser has a flush jet in the underside of the canopy.
disc('d8d7ce',9.5,1.899,.617/.645,.018,.008/.645)
disc('7f978f',9.5,1.899,.613/.645,.009,.002/.645)
inset(9.5,[(y,w,d,r,z/.645,color) for y,w,d,r,z,color in [
    (1.50,.499,.50,.004,.316,None),
    (1.50,.499,.50,.004,.354,'d9d7cf'),
    (1.50,.496,.497,.004,.358,'e9e6df'),
    (1.899,.189,.093,.026,.358,'e4e0d9'),
    (1.899,.189,.093,.026,.363,'4b6b60'),
    (1.899,.186,.090,.024,.366,'527469'),
    (1.899,.079,.079,.0789,.366,'527469'),
    (1.899,.077,.077,.0769,.371,'9eb5a5'),
    (1.899,.072,.072,.0719,.374,'678d7d'),
    (1.899,.070,.070,.0699,.370,'547266'),
    (1.899,.070,.070,.0699,.168,'48645c')]])
for sign in (-1,1):
    for x in (.096,.141):
        water_box('b1c6b5',sign*x,.399,.366,.371,.018,.137,.005)
group='glassLift'
disc('426458',0,0,-.019,.069,.015)
disc('acc3b3',0,0,-.004,.065,.004)
group='kitchen'
collar=tube('82a699',(9.5,1.897,.701/.645),(9.5,1.908,.701/.645),.054,n=48)
collar.scale.y=1/.645
group='waterSwitch'
tube('4a7169',(0,-.012,0),(0,0,0),.044,n=48)
# A convex teardrop, on the centre of the moving key.
ring=[(0,.031),(.008,.015),(.016,0),(.018,-.010),(.015,-.017),(.009,-.023),(0,-.025)]
ring+= [(-x,z) for x,z in ring[-2:0:-1]]
icon=bpy.data.meshes.new('Droplet')
icon.from_pydata([(0,.002,0)]+[(x,.001,z) for x,z in ring],[],[(0,k+1,(k+1)%len(ring)+1) for k in range(len(ring))])
drop=bpy.data.objects.new('Water mark',icon)
sc.collection.objects.link(drop)
paint(drop,'d0dedf')
group='kitchen'
# One continuous rolled rim and sloping bowl, deep enough to receive the full plate.
# In exported coordinates the rim is 46.83cm and the strainer is just below 30cm.
inset(10.5,[
    (1.50,.499,.492,.038,.624,None),
    (1.50,.499,.492,.038,.699,'d6d4cb'),
    (1.50,.489,.482,.035,.719,'e4e1d8'),
    (1.50,.477,.470,.029,.726,'eeebe2'),
    (1.552,.443,.415,.122,.726,'e7e3db'),
    (1.552,.431,.405,.120,.733,'f6f2e6'),
    (1.552,.417,.394,.117,.725,'eae9dc'),
    (1.552,.406,.386,.113,.704,'b5ccc1'),
    (1.552,.399,.382,.110,.659,'92afa6'),
    (1.552,.392,.375,.105,.504,'789c94'),
    (1.552,.385,.368,.100,.467,'77978d'),
    (1.552,.363,.346,.096,.441,'87a99f'),
    (1.552,.338,.321,.093,.432,'a1bdb3'),
    (1.552,.074,.074,.0739,.421,'a9c6bc')])
disc('65877f',10.5,1.552,.417,.076,.009)
disc('ced9cc',10.5,1.552,.426,.068,.012)
disc('607d78',10.5,1.552,.438,.051,.006)
for i in range(6):
    a=i*pi/3
    disc('344b46',10.5+.032*cos(a),1.552+.032*sin(a),.444,.009,.003)
disc('a0b8b0',10.5,1.552,.444,.012,.006)
disc('b7ccc2',10.5,1.102,.719,.075,.045)
disc('688a82',10.5,1.548,1.101,.036,.064)
# Original cast_rig.gd drink tray. Each cylinder uses the authored
# lower/upper radii and a center height relative to the glass foot.
# Chef tile is fixed. Moving employee rings belong to the actor presentation layer.
group='floor'
box('a6a190',(8.5,2.5,.005),(.995,.995,.006),0)
for dx in (-.093,0,.093):disc('fff7db',8.5+dx,2.54,.013,.078,.003)
box('fff7db',(8.5,2.45,.015),(.231,.116,.004),0)
# Simulation-only fixtures, matched to cafe_starter_preset.gd.
group='fixtures'
for y in [0.20]:
    box('c49b80',(5.5,y,.634),(.94,.065,1.15),.018)
    for i in [-1,1]:box('d7a689',(5.5+i*.44,y+.17,.635),(.083,.396,1.25),.022)
    for j in range(4):
        h=.089+j*.38
        box('e0ae8d',(5.5,y+.17,h),(.94,.396,.065),.013)
        if j<3:
            for i in range(7):
                height=.25+.055*sin(i*12.4+j*3.1)
                box(['75948c','d39377','a8b9a4','ffdda8','aebdc0','d1a789'][(i+j*4)%6],
                    (5.17+i*.111,.409,h+.04+height/2),(.098,.235,height),.005)
for x,y in [(1.5,1.5),(10.5,6.5)]:
    disc('bc9a7e',x,y,0,.175,.036)
    disc('ddd8c6',x,y,.036,.149,.22,.175)
    disc('987256',x,y,.257,.151,.008)
    tube('759261',(x,y,.25),(x,y,1.11),.016)
    for j in range(9):
        t=j*2.4
        b=(x+.19*cos(t),y+.19*sin(t),.37+.08*j)
        tube('6e8e59',(x,y,b[2]-.108),b,.011)
        ell(['6b945f','84a772','aabc7f'][j%3],b,(.132,.053,.035),t)
    for i,j in [(-.12,.06),(.11,.1),(.026,-.105),(0,0)]:
        h=1.242-.96*abs(i)-.47*abs(j)
        tube('799457',(x,y,.8),(x+i,y+j,h),.009)
        for n in range(5):
            t=2*pi*n/5
            ell('ffecce' if j>0 else 'f2ac91',(x+i+.051*cos(t),y+j+.051*sin(t),h),(.054,.047,.034),t)
        disc('e0ab58',x+i,y+j,h,.04,.044)
disc('ad8661',1.5,7.5,.005,.182,.034,.162)
disc('93af9e',1.5,7.5,.04,.14,.043,.126)
tube('c4966c',(1.5,7.5,.068),(1.5,7.5,1.28),.024)
disc('f2d3aa',1.5,7.5,1.135,.263,.286,.153)
disc('c8996f',1.5,7.5,1.42,.053,.021)
# Broom pivot is at floor level; the upper shaft passes the near paw.
group='broom'
tube('97633a',(.073,0,.148),(-.244,0,.877),.016)
box('ad6135',(.065,0,.154),(.082,.301,.065),.017)
for k in range(-6,7):
    tube('e6b652' if k%2 else 'd89c40',(.066,.021*k,.136),(.125,.029*k,.023),.012,.021)
group='drinkTray'
for r0,r1,h,z,c in [(8.25,8.25,.58,.12,'b4c6cf'),(8.46,8.21,.52,.56,'e7f0ef'),(7.92,7.92,.11,.80,'a0b4be')]:
    k=1/(39*2**.5)
    disc(c,0,0,(z-h*.5-.88)*k,r0*k,h*k,r1*k)
import sys
sys.path.insert(0,str(root/'Tools'))
import Props
def set_part(value):
    global group
    group=value
Props.make(box,ell,tube,cap,disc,set_part)
import Daybook
Daybook.build(paint,set_part)
# Export smooth corner normals and sRGB palette once, in tile-local groups.
# The engine uses cm and clockwise triangles. Dynamic parts keep joint-local origins.
from collections import defaultdict
parts=defaultdict(list)
from mathutils import Matrix
# Authored in metres (Oak) and Godot pixel units (Simmer).
unit=39*2**.5
sources=[]
def load_model(file,accept):
    with bpy.data.libraries.load(str(root/'Art/Original'/file)) as (lib,dst):
        dst.objects=lib.objects
    for ob in dst.objects:
        if ob and ob.type=='MESH' and accept(ob):
            sc.collection.objects.link(ob)
            sources.append(ob)
load_model('Oak.blend',lambda o:o.get('part') in ('Seat','Back','Table') and 'contact' not in o.name.lower())
load_model('Little-Leaf-Simmer.blend',lambda o:o.name.startswith(('Body','Deck','Hob','Trivet','Dial','Port','Kettle','Lid','Handle')))
oak={'Honey oak':'cea786','Soft maple':'ead2bc','Inset oak':'c39777','Sage linen':'b7cdbf'}
def tint(m):
    if m.name in oak:return bytes.fromhex(oak[m.name])
    return bytes(round(255*min(1,1.055*max(v,0)**(1/2.4)-.055)) for v in m.diffuse_color[:3])
dg=bpy.context.evaluated_depsgraph_get()
for ob in list(sc.objects):
    obj=ob.evaluated_get(dg)
    mesh=obj.data
    mesh.calc_loop_triangles()
    name=ob.get('part')
    m=obj.matrix_world.copy()
    if ob in sources:
        colors=[tint(mat) for mat in mesh.materials]
        if ob.name.startswith('Deck'):colors=[bytes.fromhex('e5e4db') for _ in colors]
        if ob.name.startswith('Body'):colors=[bytes.fromhex('aabfb6' if 'enamel' in mat.name else '8da59d') for mat in mesh.materials]
        if name in ('Seat','Back','Table'):
            m=Matrix.Rotation(pi,4,'Z')@m
            if name=='Table':m=Matrix.Translation((3.5,3.5,0))@m
            name='tables' if name=='Table' else 'chair'
        elif ob.name.startswith(('Kettle','Lid','Handle')):
            name='potCap' if ob.name.startswith('Lid') else 'pot'
            m=Matrix.Rotation(pi*.75,4,'Z')@Matrix.Scale(1.10/unit,4)@Matrix.Translation((.339,-.651,-28.87))@m
        else:
            name='kitchen'
            m=Matrix.Translation((8.5,1.5,0))@Matrix.Rotation(pi,4,'Z')@Matrix.Scale(1/unit,4)@m
    else:
        colors=[bytes.fromhex(ob.data.materials[0].name)]
        if name=='kitchen':m=Matrix.Diagonal((1,1,.645,1))@m
    normal=m.to_3x3().inverted().transposed()
    verts=[m@v.co*100 for v in mesh.vertices]
    ns=[(normal@n.vector).normalized() for n in mesh.corner_normals]
    for t in mesh.loop_triangles:
        color=colors[t.material_index]
        for loop in reversed(t.loops):
            pos=verts[mesh.loops[loop].vertex_index]
            tint_rgb=Daybook.finish(ob.name.split('.')[0],pos,ns[loop],color) if name in ('book','bell') else color
            if name=='kitchen' and ob not in sources and color==bytes.fromhex('e4e0d9'):
                from math import exp
                shade=exp(-((pos.y-151)/27)**2-((pos.x-950)/41)**4)
                tint_rgb=bytes(round(v-shade*strength) for v,strength in zip(color,(40,43,49)))
            parts[name].append(struct.pack('<ffffff',*pos,*ns[loop])+tint_rgb)
# Reuse the actual table and seat geometry at the secondary dining group.
for name,dx,dy in [('tables',300,200),('chair',650,664.3)]:
    for data in parts[name]:
        x,y=struct.unpack_from('<ff',data)
        parts['fixtures'].append(struct.pack('<ff',x+dx,y+dy)+data[8:])
with (root/'Saved/Environment.bin').open('wb') as f:
    f.write(b'LLM1'+struct.pack('<I',len(parts)))
    for name,raw in parts.items():
        unique=dict.fromkeys(raw)
        idx={v:k for k,v in enumerate(unique)}
        f.write(struct.pack('<24sII',name.encode(),len(idx),len(raw)))
        f.write(b''.join(idx))
        f.write(struct.pack('<%dI'%len(raw),*(idx[v] for v in raw)))
print('leaf parts',len(parts),'triangles',sum(map(len,parts.values()))//3)
