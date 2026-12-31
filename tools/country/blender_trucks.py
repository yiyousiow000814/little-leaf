"""Editable flat-front vehicles. Run with Blender 4.5 in background, see cars93 README.
Local layout is in metres, up Y and forward -Z, converted to Blender when linked.
No source mesh is imported. Only the contact patches and license plates are fixed.
"""
import json, struct, zlib
import sys
from pathlib import Path
from math import pi, cos, sin, atan2
import bpy
import numpy as np
from mathutils import Vector, Matrix

folder = Path(sys.argv[sys.argv.index("--")+1])
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
transform = Matrix.Rotation(pi/2, 4, 'X')
dark = "1e2731"
ink = "101a20"
satin = "b9b7ac"
milk = "f7ebce"
amber = "eeb26e"
red = "eb734f"


def material(code, kind):
    name = f"{code}-{kind}"
    if name not in bpy.data.materials:
        mat = bpy.data.materials.new(name)
        rgb = np.array(list(bytes.fromhex(code)))/255.
        mat.diffuse_color = (*np.where(rgb<.04045,rgb/12.92,((rgb+.055)/1.055)**2.4),1.)
        mat.roughness = .42 if kind==4 else .76
        mat.metallic = .65 if kind==4 else 0.
    if kind==9:
        bpy.data.materials[name].diffuse_color[3]=.25
    return bpy.data.materials[name]


def link(obj, name, color, kind, center, angle=0., wheel=False, bevel=0.):
    obj.name = name
    obj.data.materials.append(material(color,kind))
    obj["steer"] = wheel
    obj.matrix_world = transform @ Matrix.Translation(center) @ Matrix.Rotation(angle,4,'Z')
    if wheel:
        obj.matrix_world = transform @ Matrix.Translation((0,.01,.017)) @ Matrix.Rotation(-.52,4,'X') @ transform.inverted() @ obj.matrix_world
    if bevel:
        mod = obj.modifiers.new("Rolled edges","BEVEL")
        mod.width = bevel
        mod.segments = 3 if bevel>.02 else 2
        mod.harden_normals=True
    return obj


def panel(name, center, dims, color, kind=1, radius=0., angle=0., wheel=False):
    bpy.ops.mesh.primitive_cube_add(size=1.)
    obj=bpy.context.object
    obj.data.transform(Matrix.Diagonal((*dims,1.)))
    return link(obj,name,color,kind,center,angle,wheel,radius)


def disc(name, center, radius, depth, color, kind=4, wheel=False, count=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=count, radius=radius, depth=depth)
    obj=bpy.context.object
    for f in obj.data.polygons:
        f.use_smooth = len(f.vertices)==4
    return link(obj,name,color,kind,center,wheel=wheel)


def text(s,center,size,color):
    curve=bpy.data.curves.new("Marking","FONT")
    curve.body=s
    curve.align_x='CENTER'
    curve.align_y='CENTER'
    curve.size=size
    curve.resolution_u=2
    obj=bpy.data.objects.new("Etching",curve)
    bpy.context.collection.objects.link(obj)
    link(obj,"Marking "+s,color,5,center)


def cockpit(style):
    classic=style=="touring"
    heavy=style=="utility"
    color={"touring":"764936","urban":"42444b","utility":"303940","sport":"252936"}[style]
    motif={"touring":"cf9955","urban":"74bcb9","utility":"deb176","sport":"ef7959"}[style]
    bpy.ops.mesh.primitive_torus_add(major_radius=.156,minor_radius=.0235,major_segments=56,minor_segments=10)
    obj=bpy.context.object
    for f in obj.data.polygons:
        f.use_smooth=True
    link(obj,"Steering rim",color,8,(0.,0.,0.),wheel=True)
    for a in (0.,pi):
        panel("Thumb pad",(.115*cos(a),.004,.0),(.078,.05,.042),color,8,.013,0,True)
        panel("Rocker switch",(.109*cos(a),.008,.022),(.032,.027,.008),ink,1,.003,0,True)
        for dy in (0,.012):
            panel("Switch legends",(.109*cos(a),dy,.0265),(.014,.002,.002),milk,1,0,0,True)
    for a in (0,pi,-pi/2):
        panel("Wheel spoke",(.081*cos(a),.081*sin(a),.005),(.123,.032,.023),
              satin if classic else color,4 if classic else 8,.008,a,True)
        panel("Spoke rib",(.072*cos(a),.072*sin(a),.018),(.057,.01,.005),motif,4,.002,a,True)
    disc("Horn base",(0,0,.014),.066,.039,color,8,True)
    disc("Horn ring",(0,0,.035),.048,.009,satin,4,True)
    disc("Horn pad",(0,0,.04),.043,.012,dark,8,True)
    for s in (-1,1):
        panel("Leaf crest",(s*.009,.001,.047),(.025,.009,.003),motif,4,.001,s*.68,True)
    if style=="sport":
        panel("Alignment marker",(0,.155,.021),(.012,.041,.006),motif,8,.002,0,True)
    # Twin instruments. The needles and bezels have independent depth.
    panel("Instrument cowl",(0,.052,-.19),(.307,.146,.155),dark,8,.031)
    panel("Shade lip",(0,.116,-.171),(.302,.024,.17),color,8,.011)
    panel("Instrument well",(0,.054,-.111),(.283,.12,.019),ink,1,.009)
    for sign in (-1,1):
        x=sign*.074
        disc("Brushed rim",(x,.052,-.1),.056,.009,satin)
        disc("Dial face",(x,.052,-.095),.0515,.006,milk if classic else "13222a",1)
        mark=ink if classic else milk
        for i in range(33):
            a=pi*1.22-i*pi*1.44/32
            length=.009 if i%4==0 else .004
            r=.048-length/2
            panel("Graduation",(x+r*cos(a),.052+r*sin(a),-.091),(length,.0018,.0013),
                  red if i>28 else mark,1,0,a)
            if i%8==0:
                text(str(i//8*(40 if sign==1 else 2)),(x+.032*cos(a),.052+.032*sin(a),-.090),.009,mark)
        text("km/h" if sign==1 else "x1000",(x,.032,-.090),.008,mark)
        a=pi*1.22
        panel("Needle",(x+.018*cos(a),.052+.018*sin(a),-.087),(.048,.003,.002),red,5,0,a)
        disc("Needle boss",(x,.052,-.086),.006,.006,satin,count=12)
    text("P",(0,.058,-.098),.024,motif)
    text("0",(0,.031,-.098),.017,milk)
    # Stitching sits in the turned seam, away from the hands.
    for i in range(23):
        panel("Stitch",(-.132+i*.012,.111,-.085),(.006,.0016,.0017),motif)
    panel("Hazard",(.0,-.017,-.109),(.025,.011,.014),red,1,.003)
    if heavy:
        panel("Switch row",(.0,-.082,-.1),(.15,.041,.026),dark,1,.005)
        for s in (-1,1):
            for i in range(3):
                panel("Rocker",(s*(.012+.023*i),-.082,-.084),(.017,.026,.013),ink,1,.002)
                panel("Witness",(s*(.012+.023*i),-.076,-.076),(.009,.003,.002),amber,5)

def lean(o,angle):
    o.matrix_world=o.matrix_world@Matrix.Rotation(angle,4,'X')
    return o


def pipe(name,a,b,r,color=dark,kind=1,count=12):
    a,b=Vector(a),Vector(b)
    obj=disc(name,(a+b)*.5,r,(b-a).length,color,kind,count=count)
    obj.matrix_world=obj.matrix_world@(b-a).to_track_quat('Z','Y').to_matrix().to_4x4()
    return obj


def arch(name,x,y,z,inner,outer,width,color,start=0.,stop=pi,count=36,kind=3):
    verts=[]
    for i in range(count+1):
        a=start+(stop-start)*i/count
        for dx,r in ((-1,inner),(-1,outer),(1,outer),(1,inner)):
            verts.append((x+dx*width*.5,y+r*sin(a),z+r*cos(a)))
    faces=[]
    for i in range(count):
        for k in range(4):
            j=4*i+k
            m=4*i+(k+1)%4
            faces.append((j,m,m+4,j+4))
    if stop-start<6:
        faces.extend([(3,2,1,0),tuple(range(4*count,4*count+4))])
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces)
    obj=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    for i,face in enumerate(mesh.polygons):
        face.use_smooth=i%2==1 and i<count*4
    return link(obj,name,color,kind,(0,0,0))


def truck_wheels(axles):
    for i,(x,r,z) in enumerate(axles,1):
        pipe("Axle",(-x,r,z),(x,r,z),.086,ink)
        for side in (-1,1):
            at=len(bpy.context.collection.objects)
            w=r*.55
            edge=side*(x+w*.5)
            def ring(name,r1,r2,depth,off,col,kind=4):
                arch(name,edge+side*off,r,z,r1*r,r2*r,depth,col,0,2*pi,48,kind)
            ring("Tyre",.575,.96,w,-w/2,"282730",3)
            ring("Shoulder",.94,1.,w*.85,-w/2,"24232a",3)
            ring("Rolled sidewall",.64,.91,.018,.001,"30303a",3)
            ring("Bead",.6,.64,.022,.005,ink,3)
            ring("Rim",.51,.6,w+.024,-w/2,satin)
            ring("Rim step",.485,.547,.03,.009,"81888b")
            def cap(name,off,rad,length,col,dy=0,dz=0,seg=32):
                a=edge+side*off
                pipe(name,(a,y0+dy,z+dz),(a+side*length,y0+dy,z+dz),rad,col,4,seg)
            y0=r
            cap("Dish",-w,.523*r,w,"abb0b0")
            cap("Hub",0,.23*r,.035,"535d67")
            cap("Grease cap",.03,.152*r,.032,"c0b59e")
            for j in range(8):
                a=j*pi/4
                cap("Vent",.002,.068*r,.006,ink,r*.403*cos(a),r*.403*sin(a),12)
                cap("Lug",.002,.037*r,.024,satin,r*.274*cos(a+.19),r*.274*sin(a+.19),6)
            for obj in list(bpy.context.collection.objects)[at:]:
                obj["axle"]=i
                obj["side"]=side
            arch("Splash liner",side*x,r,z,r+.055,r+.083,w+.09,ink,-.17,pi+.17)
            arch("Wheel arch lip",side*(x+w*.5+.023),r,z,r+.058,r+.102,.042,"38404a",-.19,pi+.19)
            panel("Mud flap",(side*x,r*.72,z+r+.085),(w+.036,r*.85,.029),dark,3,.008)



def skin(name,rows,color,kind=0,reverse=False,smooth=True):
    width=len(rows[0])
    mesh=bpy.data.meshes.new(name)
    faces=[]
    for i in range(len(rows)-1):
        for j in range(width-1):
            k=i*width+j
            q=(k,k+width,k+width+1,k+1)
            faces.append(q[::-1] if reverse else q)
    mesh.from_pydata([p for row in rows for p in row],[],faces)
    for face in mesh.polygons:
        face.use_smooth=smooth
    obj=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    return link(obj,name,color,kind,(0,0,0))


def cabin(code,info,w,roof,paint,trim):
    (_,plate,z0),(_,_,rear)=info["plates"]
    x,r,ax=info["axles"][-1]
    big=w>.9
    soft=code=="g_ying"
    rescue=code=="f_cen"
    end=z0+(1.96 if big else 1.74)
    belt=roof-(.91 if big else .8)
    floor=2*r+.115
    low=plate-.135
    mid=(end+z0)/2
    rake=.225 if soft else .123 if rescue else .182
    rad=.332 if soft else .217 if rescue else .285
    height=roof-belt
    def profile(h):
        # Pressed belt, rising screen, cant rails and crowned roof.
        t=max(0.,min(1.,(h-belt)/height))
        return (h,w-.016-.03*t-.054*t*t,z0+.068+rake*t,t)

    def corner(spec,u,s):
        # u = 0..1 across the half screen, 1..2 around the corner, then along door
        h,b,f,t=spec
        radius=min(rad,b*.44)
        bow=.086 if soft else .052
        if u<=1:
            return (s*u*(b-radius),h,f+bow*u*u)
        if u<=2:
            a=(u-1)*pi/2
            return (s*(b-radius+radius*sin(a)),h,f+bow+radius*(1-cos(a)))
        depth=f+bow+radius
        v=u-2
        return (s*(b-.018*v+.019*sin(v*pi)),h,depth+(end-.095-depth)*v)

    def ring(spec):
        pts=[corner(spec,u,1) for u in np.r_[np.linspace(0,1,9),np.linspace(1,2,13)[1:],np.linspace(2,3,11)[1:]]]
        a=pts[-1]
        pts.extend([(a[0]-.021,a[1],a[2]+.06),(a[0]-.094,a[1],a[2]+.086),(0,a[1],a[2]+.086)])
        return [(-xx,y,z) for xx,y,z in pts[:0:-1]]+pts

    def band(name,sections,color,kind=0):
        skin(name,[ring(row) for row in sections],color,kind)

    sill=[(floor-.037,w-.038,z0+.052,0),(floor+.017,w-.007,z0+.039,0),
          (belt-.164,w,z0+.035,0),(belt-.116,w+.002,z0+.036,0),
          (belt-.062,w-.003,z0+.046,0),profile(belt)]
    band("Cab waist",sill,paint)
    skin("Inner cab",[ring(row) for row in sill],"465461",8,True)
    # Close the scalloped corner of the skirt below the pressed belt.
    for s in (-1,1):
        skirt=[]
        for h in [plate-.035, floor-.052,floor+.006]:
            row=[]
            for u in np.linspace(.58,2.04,16):
                xx,_,zz=corner((floor-.037,w-.038,z0+.052,0),u,s)
                row.append((xx*.998,h,min(zz+.006,ax-r-.067)))
            skirt.append(row)
        skin("Apron",skirt,paint,0,s<0)
    band("Rubbing strip",[(belt-.119,w+.009,z0+.026,0),(belt-.084,w+.008,z0+.028,0)],milk if rescue or soft else trim,1)
    # Wrap the glass and corner pillars around the same loft. Rounded window
    # corners are trimmed in surface coordinates, leaving no rectangular hole.
    for s in [-1,1]:
        grid={key:[] for key in ("screen","seal","pillar","side","front seal","rear seal","post")}
        for t in [0,.004,.014,.028,.052,.087,.14,.25,.43,.61,.78,.86,.905,.936,.96,.976,.987,.996,1]:
            h=belt+t*height
            spec=profile(h)
            k=min(t,1-t)*height
            rr=.122 if soft else .084
            d=rr-(max(0,rr*rr-max(rr-k,0)**2))**.5
            a=1.53-d/(rad*pi*.5)
            b=1.945+d*1.45
            c=2.906-.98*d
            for name,u1,u2,num in [("screen",0,a,21),("seal",a,a+.041,2),
                 ("pillar",a+.041,b-.038,8),("front seal",b-.038,b,2),
                 ("side",b,c,13),("rear seal",c,c+.018,2),("post",c+.018,3,4)]:
                grid[name].append([corner(spec,u,s) for u in np.linspace(u1,u2,num)])
        for name,rows in grid.items():
            glass=name in ("screen","side")
            seal="seal" in name
            skin(name,rows,"7399ad" if glass else ink if seal else paint,9 if glass else 3 if seal else 0,s<0)
            if not glass:
                skin("Lining",rows,ink if seal else "475865",3 if seal else 8,s>0)
        for h in [belt,roof]:
            spec=profile(h)
            for a,b in [(0,1.48),(2.065,2.82)]:
                path=[corner(spec,u,s) for u in np.linspace(a,b,10)]
                for q,p in zip(path,path[1:]):
                    pipe("Gasket",q,p,.012,ink,3,8)
        pipe("A pillar lining",corner(profile(belt),1.74,s),corner(profile(roof),1.74,s),.031,dark,3)
        for u in [2.861]:
            pipe("Rear channel",corner(profile(belt),u,s),corner(profile(roof),u,s),.016,ink)
        # Two-piece door release and side repeater.
        panel("Handle pocket",(s*(w+.003),belt-.211,end-.346),(.041,.084,.226),dark,3,.018)
        panel("Door pull",(s*(w+.029),belt-.196,end-.346),(.03,.034,.179),satin,4,.014)
        panel("Repeater",(s*(w+.016),belt-.207,z0+.469),(.021,.045,.107),"f6af46",5,.009)["lamp"]=3
        pipe("Door seam",(s*w,floor+.022,end-.223),(s*(w+.003),belt-.017,end-.223),.007,ink)
        mx=s*(w+.174)
        pipe("Mirror bracket",(s*(w-.052),belt+.112,z0+.332),(mx,belt+.169,z0+.185),.023)
        panel("Mirror shell",(mx,belt+.243,z0+.164),(.159,.272,.103),trim if soft else dark,1,.046)
        panel("Silvered glass",(mx,belt+.243,z0+.214),(.122,.225,.019),"afc5c8",4,.009)
        pipe("Wiper arm",(s*.29,belt-.012,z0+.038),(s*.52,belt+.071,z0+.074),.011)
        pipe("Blade",(s*.173,belt+.048,z0+.068),(s*(w-.255),belt+.102,z0+.126),.014,ink)
    band("Crowned roof",[profile(roof),(roof+.048,w-.11,z0+.1+rake,1),
        (roof+.095,w-.169,z0+.155+rake,1),(roof+.129,w-.265,z0+.255+rake,1)],milk if soft else paint)
    hoop=ring((roof+.129,w-.265,z0+.255+rake,1))
    center=(0,roof+.193,mid+.1)
    skin("Roof dome",[hoop,[center]*len(hoop)],milk if soft else paint)
    for s in [-1,1]:
        rows=[]
        for h in [belt,roof]:
            row=[corner(profile(h),3,s)]
            row.append((s*(w-.083),h,end-.018))
            row.append((0,h,end-.018))
            rows.append(row)
        skin("Back corner",rows,paint,0,s<0)
        skin("Back corner trim",rows,dark,1,s>0)
    panel("Rear bulkhead",(0,(roof+floor)/2,end-.063),((w-.103)*2,roof-floor+.049,.089),paint,0,.039)
    panel("Cab floor",(0,floor-.012,mid+.122),(w*2-.145,.067,end-z0-.41),dark,3,.026)
    panel("Headliner",(0,roof+.019,mid+.315),(w*2-.52,.046,end-z0-.866),"d4caba",2,.022)
    # Press the wheel opening into the lower side panel in one continuous strip.
    for s in [-1,1]:
        radius=r+.084
        positions=[z0+.237]+[ax-radius*cos(t) for t in np.linspace(0,pi,41)]+[end-.06]
        rows=[[],[],[]]
        for i,z in enumerate(positions):
            y=low if i in (0,len(positions)-1) else r+radius*sin(pi*(i-1)/40)
            for row,(dx,h) in zip(rows,[(.032,y),(.018,y+.016),(.022,floor+.014)]):
                row.append((s*(w-dx),h,z))
        skin("Wheel surround",rows,paint,0,s<0)
        panel("Step",(s*(w-.079),low+.048,end-.206),(.274,.088,.353),dark,3,.022)
        panel("Tread",(s*(w+.028),low+.094,end-.206),(.069,.012,.315),satin,4,.005)
    for s in [-1,1]:
        # Rolled lower corner, behind the headlight pod.
        panel("Fender cheek",(s*(w-.176),floor-.098,z0+.272),(.284,.204,.291),paint,0,.082)
        arch("Enamel arch",s*(w-.008),r,ax,r+.085,r+.119,.045,paint,0,pi,44,0)
    panel("Lower cowl",(0,(low+floor)/2,z0+.2),(w*2-.049,floor-low+.08,.298),paint,0,.111)
    panel("Bumper",(0,plate,z0+.141),(2*w+.024,.239,.249),trim,0,.09)
    panel("Rubber lip",(0,low,z0+.168),(w*1.93,.067,.243),dark,3,.03)
    panel("Plate recess",(0,plate,z0+.011),(.46,.153,.021),"eee3cc" if soft else ink,1,.008)
    grille=plate+.329
    h=.257 if soft else .326
    if belt-grille>.46 and code=="g_qiao":
        panel("Service panel lip",(0,belt-.206,z0+.052),(w*.82,.037,.042),paint,0,.019)
        for dy in range(2):
            panel("Fresh air",(0,belt-.251-dy*.031,z0+.043),(.417,.016,.025),dark,3,.007)
    panel("Grille surround",(0,grille,z0+.058),(w*1.067,h,.103),satin if soft else dark,4,.05)
    panel("Grille",(0,grille,z0+.026),(w*.994,h-.044,.041),ink,3,.019)
    for j in range(3):
        panel("Intake",(0,grille+.067*(j-1),z0+.005),(w*.935,.019,.009),satin if rescue else "556477",4,.004)
    disc("Crest",(0,grille,z0+.003),.072,.01,satin)
    disc("Centre",(0,grille,z0-.002),.056,.006,trim)
    for s in [-1,1]:
        u=s*w*.728
        if soft or rescue:
            disc("Lamp pod",(u,grille,z0+.101),.144,.165,paint,0)
            disc("Chrome ring",(u,grille,z0+.027),.138,.039,satin)
            disc("Headlamp",(u,grille,z0+.01),.114,.015,"fff2ce",5)["lamp"]=1
            disc("Projector",(u,grille,z0+.002),.081,.006,"ddebee",5)["lamp"]=1
        else:
            panel("Lamp bezel",(u,grille,z0+.062),(.374,.222,.119),dark,1,.04)
            panel("Headlamp",(u,grille,z0+.019),(.318,.161,.034),"eef4ec",5,.016)["lamp"]=1
            for dx in [-.073,.073]:
                disc("Reflector",(u+dx,grille,z0+.003),.056,.006,"fff3d5",5)["lamp"]=1
        if soft or rescue:
            disc("Lens ring",(u,grille,z0+.001),.085,.004,"bacac6",4)
        panel("Signal",(u,plate,z0+.025),(.15,.057,.028),"ed9336",5,.012)["lamp"]=3
    return end,belt,floor

def interior(code,info,w,belt,floor,end,trim):
    z0=info['plates'][0][2]
    wheel=(w*.46,belt+.008,z0+.614)
    y=wheel[1]
    upholstery="8b5a4c" if code=="g_ying" else "465465"
    panel("Carpet",(0,floor+.051,z0+1.01),(w*1.71,.023,1.297),"353943",7)
    panel("Dashboard",(0,belt-.128,z0+.346),(w*2-.334,.214,.265),"323942",8,.045)
    panel("Crash pad",(0,belt-.025,z0+.337),(w*2-.328,.078,.217),"424d55",8,.031)
    panel("Firewall",(0,(belt+floor)/2,z0+.302),(w*2-.156,belt-floor,.077),"313a44",3,.029)
    panel("Dash shelf",(0,belt-.046,z0+.21),(w*2-.574,.065,.174),"313a44",8,.031)
    panel("Fascia strip",(0,belt-.118,z0+.478),(w*2-.26,.021,.011),trim,4)
    panel("Glovebox",(-w*.46,belt-.178,z0+.483),(.385,.084,.022),dark,1,.009)
    panel("Latch",(-w*.46,belt-.161,z0+.497),(.106,.016,.014),satin,4)
    panel("Centre stack",(0,belt-.148,z0+.484),(.24,.29,.053),ink,1,.022)
    panel("Radio",(0,belt-.086,z0+.514),(.204,.084,.012),"496175",1,.005)

    panel("Acoustic lining",(0,belt+.068,end-.121),((w-.092)*2,1.029,.047),"4a505a",7,.019)
    panel("Back shelf",(0,belt+.367,end-.147),(w*1.68,.053,.094),dark,8,.022)
    for k in range(5):
        panel("Preset",(k*.04-.08,belt-.15,z0+.515),(.029,.019,.012),"778084",1,.004)
    panel("Tuning bar",(0,belt-.1,z0+.521),(.16,.004,.002),"b6d9d3")
    panel("Station",(-.027,belt-.1,z0+.523),(.004,.021,.002),amber)
    for k in range(9):
        panel("Scale",(k*.018-.072,belt-.076,z0+.521),(.002,.014 if k%2==0 else .008,.002),milk)
    for i in [-1,0,1]:
        disc("HVAC",(i*.066,belt-.192,z0+.516),.025,.03,satin)
        disc("Dial",(i*.066,belt-.192,z0+.535),.021,.016,dark)
    for s in [-1,1]:
        x=s*w*.46
        seat=end-.572
        foot=floor+.067
        base=max(foot+.104,y-.39)
        panel("Seat base",(x,(foot+base)*.5,seat),(.41,base-foot,.381),dark,1,.036)
        panel("Seat cushion",(x,base+.032,seat),(.492,.127,.48),upholstery,7,.058)
        panel("Centre pad",(x,base+.089,seat),(.31,.032,.417),"687a85",7,.015)
        for dx in [-.197,.197]:
            panel("Bolster",(x+dx,base+.096,seat),(.079,.064,.408),upholstery,7,.031)
        lean(panel("Seat back",(x,base+.341,seat+.215),(.475,.602,.151),upholstery,7,.071),.119)
        lean(panel("Back panel",(x,base+.36,seat+.141),(.316,.46,.041),"647685",7,.019),.119)

        panel("Threshold",(s*(w-.083),floor+.023,z0+.992),(.107,.087,1.18),dark,3,.017)
        panel("Footwell return",(s*(w-.102),floor+.099,z0+.43),(.089,.205,.312),"465461",8,.027)
        panel("Foot mat",(x,floor+.071,z0+.612),(.435,.016,.48),ink,3,.007)
        for k in range(6):
            panel("Grip",(x-.141+k*.056,floor+.08,z0+.599),(.012,.006,.286),dark,3)
        panel("Belt guide",(s*(w-.15),belt+.216,end-.18),(.079,.114,.079),ink,1,.021)
        lean(panel("Belt",(s*(w-.15),belt-.016,end-.226),(.016,.506,.051),"242630",7),.19)
        panel("Dial index",(s*.066,belt-.18,z0+.544),(.004,.009,.005),milk)
        pad="aa8063" if code=="g_ying" else "708591"
        for k in range(4):
            lean(panel("Pleat",(x,base+.224+k*.079,seat+.102+k*.0095),(.284,.064,.029),pad,7,.014),.119)
        for k in [-1,1]:
            pipe("Seat welt",(x+k*.161,base+.127,seat+.088),(x+k*.161,base+.572,seat+.141),.004,pad,7,8)
        for k in [-1,1]:
            pipe("Head rest post",(x+k*.087,base+.61,seat+.257),(x+k*.087,base+.73,seat+.257),.011,satin,4)
        panel("Headrest",(x,base+.765,seat+.25),(.297,.176,.145),upholstery,7,.058)
        panel("Seatbelt catch",(x-s*.267,base+.089,seat+.08),(.039,.114,.076),ink,1,.012)
        panel("Release",(x-s*.267,base+.146,seat+.08),(.029,.013,.051),red)
        panel("Door trim",(s*(w-.124),(floor+belt)*.5,seat-.18),(.067,belt-floor-.02,.898),dark,8,.025)
        panel("Armrest",(s*(w-.173),belt-.166,seat-.157),(.112,.061,.369),upholstery,8,.022)
        panel("Door release",(s*(w-.161),belt-.071,seat-.299),(.018,.034,.145),satin,4,.008)
        for j in range(4):
            panel("Vent",(s*w*.75,y-.069+.012*j,z0+.48),(.117,.006,.017),ink)
    # Foot controls and transmission tunnel with a handbrake between seats.
    panel("Console box",(0,floor+.152,z0+1.057),(.204,.246,.514),dark,8,.039)
    panel("Arm pad",(0,floor+.275,z0+1.137),(.195,.064,.328),upholstery,8,.031)
    pipe("Brake lever",(-.049,floor+.273,z0+.941),(-.049,floor+.32,z0+.768),.021)
    for i in [-1,1]:
        a=wheel[0]+i*.086
        pipe("Pedal arm",(a,belt-.192,z0+.345),(a,floor+.123,z0+.527),.012)
        lean(panel("Pedal",(a,floor+.127,z0+.536),(.082,.107,.021),ink,3,.009),.49)
    pipe("Column",(wheel[0],y-.117,z0+.38),wheel,.052)
    at=len(bpy.context.collection.objects)
    cockpit("utility")
    for o in list(bpy.context.collection.objects)[at:]:
        o.matrix_world=Matrix.Translation(transform.to_3x3()@Vector(wheel))@o.matrix_world
        o['interior']=True
    return wheel


def rear_body(code,info,w,end,roof,paint,trim):
    (_,_,nose),(_,plate,rear)=info["plates"]
    ax,r,az=info["axles"][0]
    start=end+.073
    stop=rear-.041
    z=(start+stop)*.5
    l=stop-start
    bed=r*2+.167
    for s in [-1,1]:
        panel("Frame rail",(s*w*.41,r+.121,(nose+rear)*.5),(.117,.19,rear-nose-.45),dark,4,.011)
        panel("Taillight",(s*w*.72,plate,rear-.086),(.324,.142,.144),ink,3,.017)
        panel("Tail lens",(s*w*.773,plate,rear-.016),(.17,.114,.021),"bd3233",5,.01)["lamp"]=2
        panel("Indicator",(s*w*.613,plate,rear-.016),(.079,.114,.021),"f2a746",5,.01)["lamp"]=3
        if az-r-start>.62:
            panel("Side guard",(s*w*.916,(r+bed)*.5,(az-r+start)*.5),(.155,bed-r-.078,az-r-start-.22),trim,0,.045)
            panel("Reflective strip",(s*(w*.916+.079),bed-.185,(az-r+start)*.5),(.011,.036,az-r-start-.38),milk)
    panel("Rear bumper",(0,plate,rear-.147),(w*1.87,.214,.171),trim,0,.032)
    panel("Number plate",(0,plate,rear-.033),(.46,.15,.066),"eee3cc" if code=="g_ying" else ink,1,.013)
    panel("Cargo base",(0,bed-.044,z),(2*w,.088,l),trim,0,.022)
    if code in ("g_xing","g_ying"):
        top=roof+(.42 if code=="g_xing" else .163)
        h=top-bed
        panel("Insulated van body",(0,bed+h/2,z),(2*w-.041,h,l-.089),"f9f3ed" if code=="g_ying" else "e9edf5",0,.06)
        for s in [-1,1]:
            for y in [bed+.097,top-.089]:
                panel("Edge extrusion",(s*(w-.018),y,z),(.035,.062,l-.069),satin,4,.012)
            for k in [start+.11,stop-.112]:
                panel("Corner moulding",(s*(w-.02),bed+h*.5,k),(.027,h-.221,.06),satin,4,.01)
            panel("Painted sill",(s*(w-.017),bed+.214,z),(.024,.137,l-.247),trim,0,.009)
            panel("Pin stripe",(s*(w-.019),bed+.328,z),(.022,.025,l-.247),paint,0)
            panel("Rear door",(s*(w-.112)*.5,bed+h*.5,stop-.025),(w-.134,h-.172,.051),milk,0,.018)
            pipe("Door lock",(s*.192,bed+.125,stop+.019),(s*.192,top-.125,stop+.019),.016,satin,4)
            for a in [.21,.79]:
                panel("Hinge",(s*(w-.185),bed+h*a,stop+.01),(.202,.058,.02),satin,4)
            if code=="g_xing":
                for j in range(8):
                    d=z+l*(j-3.5)/9
                    panel("Pressed rib",(s*(w-.021),bed+h*.565,d),(.021,h*.669,.049),"d8dfe6",0,.009)
                for j in range(4):
                    panel("Side marker",(s*w,bed+.213,z+l*(j-1.5)*.252),(.016,.053,.115),"fab268",5,.007)
                # Three swept parcels with a shooting star above the waist.
                for j in range(3):
                    y=bed+h*(.68-j*.111)
                    u=z+l*(.029+j*.048)
                    lean(panel("Streamline",(s*(w-.003),y,u),(.018,.089,l*(.4-.061*j)),
                               ["45608c","669dab","d99351"][j],0,.008),.115)
                for angle in [.0,pi/2]:
                    lean(panel("Star",(s*w,bed+h*.696,z-l*.256),(.021,.385,.064),"d99351",0,.009),angle+.27)
            if code=="g_ying":
                panel("Service shutter",(s*w,bed+h*.58,z),(.038,h*.514,l*.62),paint,0,.016)
                for j in range(7):
                    panel("Lath",(s*(w+.021),bed+h*(.38+.065*j),z),(.009,.012,l*.57),"bc7187")
                panel("Awning",(s*(w+.052),bed+h*.899,z),(.179,.074,l*.705),trim,0,.023)
        if code=="g_xing":
            cap=panel("Wind deflector",(0,roof+.334,start-.494),(2*w-.252,.095,.859),paint,0,.046)
            lean(cap,-.365)
            for s in [-1,1]:
                pipe("Fairing brace",(s*.641,roof+.072,start-.156),(s*.641,roof+.469,start-.112),.02)
    elif code=="g_qiao":
        for s in [-1,1]:
            panel("Bed sides",(s*(w-.043),bed+.164,z),(.072,.316,l),paint,0,.019)
            for j in range(6):
                panel("Stake",(s*w,bed+.162,start+.08+(l-.16)*j/5),(.051,.35,.077),trim,4,.009)
        panel("Tailgate",(0,bed+.157,stop-.044),(w*1.91,.312,.085),paint,0,.012)
        for i in range(5):
            for j in range(3):
                panel("Beam",(i*.253-.52,bed+.064+j*.122,z+.247),(.222,.111,l-.947),"a14b35",4,.013)
        p=start+.233
        pipe("Slew base",(0,bed,p),(0,bed+.388,p),.215,dark,4)
        panel("Crane post",(0,(bed+roof)*.5,p),(.211,roof-bed,.219),trim,0,.031)
        panel("Jib",(0,roof,p+l*.277),(.18,.175,l*.616),trim,0,.021)
        panel("Extension",(0,roof,p+l*.691),(.115,.12,l*.227),dark,4,.014)
        pipe("Ram",(0,roof-.78,p+.066),(0,roof-.075,p+.912),.049,satin,4)
        pipe("Cable",(0,roof,p+l*.774),(0,roof-.497,p+l*.774),.01)
        arch("Hook",0,roof-.54,p+l*.774,.057,.087,.042,red,pi*.79,pi*2.23,20,4)
    else:
        panel("Pump enclosure",(0,bed+.284,z),(2*w-.055,.57,l-.07),paint,0,.04)
        for s in [-1,1]:
            for i in range(2):
                dz=z+(i-.5)*l*.48
                panel("Locker",(s*(w-.018),bed+.282,dz),(.045,.476,l*.445),"722d28",0,.017)
                for j in range(7):
                    panel("Roll shutter",(s*(w+.008),bed+.092+j*.063,dz),(.024,.059,l*.415),"c4c7c1",4,.006)
            pipe("Ladder",(s*.274,roof+.182,start),(s*.274,roof+.182,stop),.031,satin,4)
            for k in [start+.127,stop-.127]:
                pipe("Rack",(s*.274,bed+.543,k),(s*.274,roof+.182,k),.027,dark)
            pipe("Beacon base",(s*.38,roof+.112,nose+.647),(s*.38,roof+.18,nose+.647),.124,dark)
            pipe("Beacon",(s*.38,roof+.115,nose+.647),(s*.38,roof+.285,nose+.647),.102,"ff8139",5)
        for i in range(10):
            k=start+.109+(l-.218)*i/9
            pipe("Rung",(-.278,roof+.182,k),(.278,roof+.182,k),.018,satin,4)
        for i in range(7):
            arch("Hose",(i-3)*.073,bed+.806,z,.106,.201,.068,"d4a555",0,pi*2,24,3)

def hardware(code,info,w,roof,belt,end,paint,trim):
    (_,plate,nose),(_,_,rear)=info["plates"]
    _,r,_=info["axles"][0]
    bed=2*r+.167
    start=end+.073
    span=rear-.041-start
    z=start+span*.5
    for s in (-1,1):
        # A return at the leading edge of the door continues into its sill.
        x=s*(w+.013)
        za,zb=nose+.457,end-.293
        y=2*info["axles"][-1][1]+.207
        pipe("Door swage",(x,y,za),(x,y,zb),.007,paint,0,8)
        panel("Door finger recess",(s*(w+.008),belt-.215,zb-.041),(.035,.064,.173),dark,1,.017)
        pipe("Lock barrel",(x,belt-.214,zb+.084),(x+.009*s,belt-.214,zb+.084),.017,satin,4)
        for k in range(4):
            pipe("Step groove",(s*(w+.001),plate-.035,end-.29+k*.054),
                  (s*(w+.056),plate-.035,end-.29+k*.054),.005,ink,3,8)
        # Wheels are below the deck. Guard rails and a dark chassis close the
        # gap between the insulated body and the upper edge of the rear tyre.
        panel("Deck underside",(s*w*.539,bed-.141,z),(.145,.106,span-.102),"4c4d53",4,.019)
        panel("Rear apron",(s*(w-.104),plate-.016,rear-.288),(.156,.153,.384),trim,0,.039)
        for k in range(3):
            panel("Side grille",(s*(w*.916+.079),bed-.308-k*.046,start+.244),(.018,.024,.183),dark,3,.008)
        if code=="g_xing":
            for j in range(3):
                dz=start+.52+j*.45
                panel("Lower rail latch",(s*w*.992,bed-.362,dz),(.044,.081,.135),satin,4,.016)
                panel("Lock recess",(s*(w*.992+.021),bed-.365,dz),(.016,.033,.081),dark,3,.007)
            for t in [.0,.045]:
                panel("Hatch shoulder",(s*.452,belt-.242-t,nose+.056),(.314,.021,.045),trim,1,.009)
            for k in range(5):
                panel("Air inlet",(s*.208,belt-.342-.028*k,nose+.034),(.346,.017,.026),"3f5165",3,.008)
            panel("Drip moulding",(s*(w-.085),roof-.056,end-.694),(.051,.037,1.037),trim,1,.018)
        if code=="g_qiao":
            # Stabiliser legs in their stowed position, shoes above the ground.
            dz=start+.182
            pipe("Jack body",(s*(w+.034),bed-.071,dz),(s*(w+.034),bed-.479,dz),.078,trim,0)
            pipe("Piston",(s*(w+.034),bed-.479,dz),(s*(w+.034),bed-.61,dz),.052,satin,4)
            pipe("Jack foot",(s*(w+.034),bed-.591,dz),(s*(w+.034),bed-.65,dz),.124,dark,4)
            for j in range(2):
                pipe("Safety band",(s*(w+.034),bed-.199-j*.102,dz),(s*(w+.034),bed-.255-j*.102,dz),.081,ink)
            for j in range(5):
                k=start+.383+j*(span-.162)*.2
                panel("Gate hinge",(s*(w+.027),bed+.062,k),(.067,.088,.127),trim,4,.012)
                pipe("Hinge pin",(s*(w+.057),bed+.047,k-.079),(s*(w+.057),bed+.047,k+.079),.018,dark)
            for i in range(4):
                panel("Service fin",(s*.218,belt-.326-i*.041,nose+.049),(.375,.023,.043),dark,3,.01)
        if code=="g_ying":
            for k in [-1,1]:
                dz=z+k*span*.275
                pipe("Serving brace",(s*(w+.012),bed+.221,dz),(s*(w+.154),bed+.39,dz),.018,trim,4)
            for j in range(3):
                panel("Tail stripe",(s*(w-.013),bed+.566+j*.07,z-span*.403),(.028,.023,.117),trim,0,.009)
            for j in range(5):
                t=j*2*pi/5
                pipe("Flower petal",(s*w,belt-.354+.062*sin(t),nose+1.078+.062*cos(t)),
                     (s*(w+.02),belt-.354+.062*sin(t),nose+1.078+.062*cos(t)),.042,milk,0,14)
            pipe("Flower centre",(s*w,belt-.354,nose+1.078),(s*(w+.026),belt-.354,nose+1.078),.033,amber,0)
        if code=="f_cen":
            for k in [start+.127,rear-.168]:
                pipe("Ladder stay",(s*.274,bed+.665,k),(s*.274,roof+.169,k+(.304 if k<z else -.304)),.021,satin,4)
                pipe("Ladder clamp",(s*.325,roof+.181,k),(s*.226,roof+.181,k),.049,dark)
            pipe("Hose guide",(s*.372,bed+.8,z),(s*.372,bed+.591,z+.28),.034,satin,4)
            pipe("Hose guide",(s*.372,bed+.8,z),(s*.372,bed+.591,z-.28),.034,satin,4)
            for j in range(2):
                y=bed+.683+j*.117
                pipe("Nozzle",(s*.586,y,z-.697),(s*.586,y,z-.123),.042,"bcc1bf",4)
                pipe("Coupling",(s*.586,y,z-.691),(s*.586,y,z-.609),.059,"ab6732",4)
                for dz in [-.526,-.201]:
                    pipe("Nozzle clamp",(s*.586,y,z+dz),(s*.586,y,z+dz+.046),.055,dark)
                    pipe("Rest",(s*.586,bed+.52,z+dz),(s*.586,y,z+dz),.019,dark)
            # Fire service door medallion
            for size,col,depth in [(.128,milk,.019),(.108,paint,.026),(.083,amber,.033)]:
                pipe("Rescue badge",(s*w,belt-.335,nose+1.028),
                     (s*(w+depth),belt-.335,nose+1.028),size,col,0,24)

def fittings(code,info,w,roof,belt,end,paint,trim):
    (_,plate,nose),(_,_,rear)=info["plates"]
    _,r,_=info["axles"][0]
    bed=2*r+.167
    start=end+.073
    length=rear-.041-start
    z=start+length/2
    # Separate face designs. The lamp surrounds follow the outer pressing.
    for s in (-1,1):
        u=s*w*.728
        h=plate+.329
        if code in ("g_ying","f_cen"):
            disc("Inner reflector",(u,h,nose-.004),.079,.009,"adc6cb",4)
            disc("Low beam",(u,h,nose-.01),.056,.009,"f8f4cc",5)["lamp"]=1
            panel("Lens glint",(u,h+.024,nose-.016),(.085,.012,.004),milk,4)
        else:
            for j in [-1,1]:
                disc("Inner reflector",(u+.073*j,h,nose),.061,.01,"a0b9c1",4)
                disc("Glass bead",(u+.073*j,h,nose-.009),.046,.009,"fff1ca",5)["lamp"]=1
                panel("Lens glint",(u+.073*j,h+.015,nose-.015),(.072,.012,.003),milk,4)
            panel("Running light",(u,h+.079,nose),(.262,.012,.008),"d7e9ed",4)
        for j in range(2):
            disc("Bumper screw",(s*(w*.384+.15*j),plate,nose+.014),.014,.015,satin,count=10)
        panel("Pedestrian reflector",(s*(w-.073),plate+.036,nose+.081),(.062,.088,.041),amber,5,.011)["lamp"]=3
        pipe("Door edging",(s*(w-.003),belt-.157,nose+.373),(s*(w-.003),2*r+.12,nose+.384),.006,ink,3)
    if code=="g_xing":
        panel("Nose badge",(0,belt-.346,nose+.025),(.13,.089,.023),satin,4,.01)
        for k in range(3):
            panel("Visor light",((k-1)*.428,roof+.045,nose+.292),(.131,.041,.059),"ffc56c",5,.018)
    if code=="g_qiao":
        for s in [-1,1]:
            panel("Tool box",(s*(w-.019),bed-.386,start+.528),(.047,.443,.758),paint,0,.022)
            panel("Tool box latch",(s*(w+.012),bed-.273,start+.528),(.022,.068,.124),dark,1,.01)
        for t in [.336,.803]:
            u=start+t*length
            panel("Webbing",(0,bed+.375,u),(1.33,.016,.092),dark,7,.007)
            for s in [-1,1]:
                pipe("Chain",(s*.632,bed+.378,u),(s*(w-.096),bed+.123,u),.021,dark,4)
                panel("Tie down",(s*(w+.021),bed+.159,u),(.075,.245,.091),dark,4,.018)
                panel("Buckle",(s*(w+.062),bed+.167,u),(.032,.088,.073),satin,4,.012)
        for s in [-1,1]:
            for dx in [.0,.029]:
                pipe("Hydraulic line",(s*.123,bed+.206,start+.24+dx),(s*.123,roof-.18,start+.24+dx),.011,ink,3)
            pipe("Ram pivot",(s*.09,roof-.033,start+.235),(s*.144,roof-.033,start+.235),.067,"737c86",4)
        for i in range(5):
            for j in range(3):
                panel("Hollow section",(i*.253-.52,bed+.064+j*.122,rear-.2665),(.181,.082,.012),"6d382b",4)
    if code=="g_ying":
        for s in [-1,1]:
            for j in range(7):
                d=z+length*(j-3)*.097
                lean(panel("Awning scallop",(s*(w+.118),bed+(roof+.163-bed)*.878,d),(.096,.101,length*.096),
                           "fcdfa8" if j%2 else "c8667d",7,.041),.0)
            panel("Counter",(s*(w+.064),bed+(roof+.163-bed)*.314,z),(.201,.044,length*.68),"ac7650",6,.013)
            panel("Slide lock",(s*(w+.028),bed+(roof+.163-bed)*.403,z),(.04,.074,.145),satin,4,.02)
        for i in range(5):
            a=2*pi*i/5
            disc("Blossom",(.063*sin(a),belt-.191+.063*cos(a),nose+.024),.041,.023,milk,0,count=16)
        disc("Pollen",(0,belt-.191,nose+.01),.033,.026,amber)
    if code=="f_cen":
        # Axle and saddle hold the reel above the pump, with a side coupling.
        for s in [-1,1]:
            pipe("Spindle",(s*.264,bed+.806,z),(s*.441,bed+.806,z),.056,satin,4)
            panel("Hose saddle",(s*.348,bed+.684,z),(.053,.29,.252),paint,0,.022)
            arch("Reel flange",s*.298,bed+.806,z,.166,.221,.036,paint,0,pi*2,36,0)
            for j in range(4):
                a=pi*j/2
                pipe("Spoke",(s*.298,bed+.806,z),(s*.298,bed+.806+.183*cos(a),z+.183*sin(a)),.017,paint,0)
            for k in range(2):
                dz=z+(k-.5)*length*.48
                panel("Locker handle",(s*(w+.023),bed+.143,dz),(.047,.052,.187),dark,1,.011)
                panel("Latch",(s*(w+.049),bed+.143,dz),(.014,.024,.128),satin,4)
            pipe("Coupler",(s*.28,bed+.17,rear-.131),(s*.28,bed+.17,rear-.028),.083,satin,4)
        for i in range(4):
            panel("Warning strip",((i-1.5)*.142,roof+.166,nose+.598),(.137,.089,.161),
                  "ff9e33" if i in (0,3) else "e9f1f8",5,.031)["lamp"]=3
        panel("Roof bar",(0,roof+.114,nose+.612),(.91,.042,.193),dark,3,.017)
        for a in [-1,1]:
            panel("Chevron",(a*.179,belt-.267,nose+.036),(.386,.082,.022),milk,0,.009,a*.29)

def contact(data,faces):
    # Hemisphere rays only for static geometry. Tyres and steering rotate,
    # so their occlusion must not be baked into the body or vice versa.
    from mathutils.bvhtree import BVHTree
    points=data[:,:3].copy()
    polys=np.vstack(faces)
    fixed=data[:,12]==0
    tree=BVHTree.FromPolygons(points.tolist(),polys[fixed[polys[:,0]]].tolist(),all_triangles=True)
    rays=[]
    for i in range(32):
        h=(i+.5)/16-1
        a=i*2.399963
        r=(1-h*h)**.5
        rays.append(Vector((r*cos(a),r*sin(a),h)))
    for idx in np.flatnonzero(fixed):
        n=Vector(data[idx,3:6])
        origin=Vector(points[idx])+n*.003
        occ,total=0.,0.
        for ray in rays:
            d=n.dot(ray)
            if d<.1:
                continue
            total+=d
            depth=tree.ray_cast(origin,ray,.35)[3]
            if depth is not None:
                occ+=d*(1-depth/.35)
        data[idx,9]=.96-.63*occ/max(total,.001)
def export(glass):
    bpy.context.view_layer.update()
    graph=bpy.context.evaluated_depsgraph_get()
    arrays=[]
    faces=[]
    medium=[]
    far=[]
    offset=0
    for obj in bpy.context.collection.objects:
        if obj.type not in {"MESH","CURVE","FONT"}:
            continue
        if (obj.data.materials[0].name.endswith("-9"))!=glass:
            continue
        part=obj.evaluated_get(graph)
        mesh=part.to_mesh()
        mesh.calc_loop_triangles()
        mat=obj.data.materials[0]
        matrix=transform.inverted() @ obj.matrix_world
        # Vertex normals may split at machined edges. Merge only exact corners.
        p=np.array([tuple(matrix@v.co) for v in mesh.vertices])
        index=np.empty(len(mesh.loops),np.int32)
        mesh.loops.foreach_get("vertex_index",index)
        normals=np.empty(len(mesh.loops)*3,np.float32)
        mesh.corner_normals.foreach_get("vector",normals)
        normals=normals.reshape(-1,3)@np.array(matrix.to_3x3()).T
        combined=np.hstack([p[index],normals])
        unique,indices=np.unique(combined,axis=0,return_inverse=True)
        a=np.zeros((len(unique),14),dtype="<f4")
        a[:,:6]=unique
        a[:,6:9]=mat.diffuse_color[:3]
        a[:,9:]=(.955,0 if glass else int(mat.name.split("-")[1]),10 if obj.get("interior") else obj.get("lamp",0),
                  4 if obj["steer"] else obj.get("axle",0),obj.get("side",0))
        tri=np.array([t.loops[:] for t in mesh.loop_triangles],dtype=int)
        if len(tri):
            faces.append(indices.ravel()[tri[:,::-1]]+offset)
            diag=np.linalg.norm(np.ptp(a[:,:3],axis=0))
            fitting=obj.get("lamp") or obj.name.startswith(("Hook","Mirror","Blade","Vent","Rim","Hinge","Wiper","Jib","Ram","Glass gasket"))
            if glass or fitting or diag>.072:
                medium.append(faces[-1])
                if glass or fitting or (diag>.256 and not obj.get("interior")):
                    far.append(faces[-1])
            arrays.append(a)
            offset+=len(a)
        part.to_mesh_clear()

    data=np.vstack(arrays)
    if not glass:
        contact(data,faces)
    assert np.isfinite(data).all()
    parts=list(np.split(data,[3,6,10,12],axis=1))
    for group in (faces,medium,far):
        parts.append(np.vstack(group).astype("<u4"))
    return b"".join(struct.pack("<I",p.nbytes)+p.tobytes() for p in parts)


specs={
    "g_xing":(1.075,2.59,"e6ebf5","3c4378"),
    "g_qiao":(1.007,2.55,"869ea9","dba139"),
    "g_ying":(.802,2.135,"e7a0af","a34f68"),
    "f_cen":(.798,2.226,"bd3a2e","e1cf9b"),
}

fleet=Path("game/terrain/fleet").resolve()
catalog=json.loads((fleet/"catalog.json").read_bytes())
destination=folder/"raw"
destination.mkdir(exist_ok=True,parents=True)
folder.mkdir(exist_ok=True,parents=True)
pivots={}
for model,(width,height,body,accent) in specs.items():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system='METRIC'
    info=catalog[model]
    truck_wheels(info["axles"])
    end,belt,floor=cabin(model,info,width,height,body,accent)
    wheel=interior(model,info,width,belt,floor,end,accent)
    pivots[model]=wheel
    rear_body(model,info,width,end,height,body,accent)
    fittings(model,info,width,height,belt,end,body,accent)
    hardware(model,info,width,height,belt,end,body,accent)
    bpy.context.scene["model"]=model
    bpy.context.scene["wheel"]=wheel
    bpy.ops.wm.save_as_mainfile(filepath=str(folder/(model+".blend")),compress=True)
    buffers=export(False)+export(True)
    (destination/(model+".bin")).write_bytes(struct.pack("<I",len(buffers))+zlib.compress(buffers,7))
    print(model,len(buffers),flush=True)
(folder/"pivot.json").write_text(json.dumps(pivots),encoding="utf8")
(destination/"pivots.json").write_text(json.dumps({k:[x,y+.01,z+.017] for k,(x,y,z) in pivots.items()},indent=2)+"\n",encoding="utf8")
