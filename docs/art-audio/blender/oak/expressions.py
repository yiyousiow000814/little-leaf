"""Blender 4.5, from checkout root: blender -b -t 4 -P docs/art-audio/blender/oak/expressions.py
Rebuild from the last seated cast without changing rest transforms or service clips.
Pass -- <directory> for exported binaries outside the checkout.
"""
import json, math, struct, subprocess, sys
from pathlib import Path
from mathutils import Vector as V, Quaternion
from mathutils.bvhtree import BVHTree

base = "bbb7c8058d9d6938f2b8a07c331e8e0881392a82"
crew = Path('game/assets/furniture/kitchen/crew')
dest = Path(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else crew

def smooth(lo,hi,v):
    t=max(0,min(1,(v-lo)/(hi-lo)))
    return t*t*(3-2*t)

class Cast:
    def __init__(self,kind):
        self.path=kind+'.glb.bin'
        raw=subprocess.check_output(['git','show',base+':'+(crew/self.path).as_posix()])
        size=struct.unpack_from('<I',raw,12)[0]
        self.doc=json.loads(raw[20:20+size])
        self.buf=bytearray(raw[28+size:28+size+self.doc['buffers'][0]['byteLength']])
        self.kind=kind

    def read(self,idx,fmt):
        a=self.doc['accessors'][idx]
        view=self.doc['bufferViews'][a['bufferView']]
        start=view.get('byteOffset',0)+a.get('byteOffset',0)
        return [struct.unpack_from('<'+fmt,self.buf,start+i*struct.calcsize('<'+fmt)) for i in range(a['count'])]

    def add(self,values,fmt='3f'):
        self.buf.extend(bytes(-len(self.buf)%4))
        start=len(self.buf)
        for row in values:self.buf.extend(struct.pack('<'+fmt,*row))
        shape={'H':'SCALAR','3f':'VEC3','4B':'VEC4','4f':'VEC4'}[fmt]
        view=dict(buffer=0,byteOffset=start,byteLength=len(self.buf)-start,target=34963 if fmt=='H' else 34962)
        a=dict(bufferView=len(self.doc['bufferViews']),componentType={'H':5123,'B':5121,'f':5126}[fmt[-1]],count=len(values),type=shape)
        if fmt=='3f':
            a.update(min=list(map(min,zip(*values))),max=list(map(max,zip(*values))))
        self.doc['bufferViews'].append(view)
        self.doc['accessors'].append(a)
        return len(self.doc['accessors'])-1

    def trim(self):
        p=next(m for m in self.doc['meshes'] if m['name']=='Fur')['primitives'][0]
        pts=[V(v) for v in self.read(p['attributes']['POSITION'],'3f')]
        lo,hi={'fox':(356,738),'rabbit':(264,757),'bear':(294,719)}[self.kind]
        indices=self.read(p['indices'],'H')
        tris=[tuple(v[0] for v in indices[i:i+3]) for i in range(0,len(indices),3)]
        keep=[t for t in tris if not any(lo<=i<hi for i in t)]
        self.surface=BVHTree.FromPolygons(pts,keep)
        # Retain the original vertex identities, overwrite only the face index range.
        a=self.doc['accessors'][p['indices']]
        view=self.doc['bufferViews'][a['bufferView']]
        a['count']=len(keep)*3
        a.pop('min',None);a.pop('max',None)
        for i,t in enumerate(keep):struct.pack_into('<3H',self.buf,view['byteOffset']+6*i,*t)

    def save(self):
        self.doc['buffers'][0]['byteLength']=len(self.buf)
        self.buf.extend(bytes(-len(self.buf)%4))
        data=json.dumps(self.doc,separators=(',',':')).encode()
        data+=b' '*(-len(data)%4)
        header=struct.pack('<4sIII4s',b'glTF',2,28+len(data)+len(self.buf),len(data),b'JSON')
        (dest/self.path).write_bytes(header+data+struct.pack('<I4s',len(self.buf),b'BIN\0')+self.buf)

    def proportions(self):
        # Keep rest joints, paw contacts, feet and seat height in game space.
        def write(index,points):
            a=self.doc['accessors'][index]
            v=self.doc['bufferViews'][a['bufferView']]
            offset=v.get('byteOffset',0)+a.get('byteOffset',0)
            assert v.get('byteStride',12)==12
            for i,p in enumerate(points):
                struct.pack_into('<3f',self.buf,offset+12*i,*p)
            a['min']=list(map(min,zip(*points)))
            a['max']=list(map(max,zip(*points)))

        for mesh in self.doc['meshes']:
            for p in mesh['primitives']:
                a=p['attributes']
                if 'JOINTS_0' not in a or mesh['name']=='Brush':continue
                joints=self.read(a['JOINTS_0'],'4B')
                weights=self.read(a['WEIGHTS_0'],'4f')
                pts=self.read(a['POSITION'],'3f')
                scales=[]
                moved=[]
                for (x,y,z),js,ws in zip(pts,joints,weights):
                    joint=js[ws.index(max(ws))]
                    sx=sy=sz=1.
                    dy=0.
                    if joint==2:
                        sx,sy,sz=.79,.83,.82
                        dy=58*(1-sy)+1.85
                    elif joint==1 and mesh['name'] in ('Uniform','Sling','Fur'):
                        waist=math.exp(-((y-28)/7.6)**2)
                        sx=1-.21*waist
                        sz=1-.14*waist
                        dy=1.45*(1-smooth(20,30,y))
                    scales.append((sx,sy,sz))
                    moved.append((x*sx,y*sy+dy,z*sz))
                write(a['POSITION'],moved)
                if 'NORMAL' in a:
                    ni=a['NORMAL']
                    vectors=self.read(ni,'3f')
                    write(ni,[V(tuple(u/v for u,v in zip(n,s))).normalized() for n,s in zip(vectors,scales)])
                if mesh['name']!='Expression':continue
                for target in p.get('targets',[]):
                    if 'POSITION' in target:
                        i=target['POSITION']
                        write(i,[tuple(u*v for u,v in zip(d,s)) for d,s in zip(self.read(i,'3f'),scales)])

    def brush(self):
        mesh=self.doc['meshes'][0]
        p=mesh['primitives'][0]
        points=self.read(p['attributes']['POSITION'],'3f')
        curl=self.read(p['targets'][14]['POSITION'],'3f')
        def local(v):return V((v[0],-v[2],v[1]))
        def game(v):return (v.x,v.z,-v.y)
        # Lite.blend: differential rotation pairs for the hip, sweep and free tip.
        axes=[((1,8,24),(0,-.87,.50),1,14),((14,4,26),(.94,-.29,.21),11,23),((16,3,20),(.83,-.45,-.12),19,29)]
        bank=[[] for _ in range(7)]
        for pt,delta in zip(points,curl):
            u=(local(pt)-V((0,8,20))).dot(V((0,.90,.44)))
            rest=local(pt)+local(delta)
            if u>23:
                f=min(1,(u-23)/7)
                rest.x+=f*(.28*(rest.x-(14+(u-23)*1.2))-.92*f)
                rest.y+=f*(.52*(rest.y-1.9)+1.1*f)
                rest.z+=f*(.24*(rest.z-(20.9-(u-23)*1.06))+.52*f)
            bank[0].append(game(rest-local(pt)))
            for i,(origin,axis,lo,hi) in enumerate(axes):
                a=V(axis).normalized()
                cross=a.cross(rest-V(origin))*smooth(lo,hi,u)
                bank[1+i*2].append(game(cross))
                bank[2+i*2].append(game(a.cross(cross)))
        p['targets'][14]['POSITION']=self.add(bank[0])
        # Drop the obsolete fixed seated flick. The first arc starts at 15.
        del p['targets'][15:]
        del mesh['weights'][15:]
        del mesh['extras']['targetNames'][15:]
        for idx,name in enumerate(['Lift','LiftReturn','Sweep','SweepReturn','Tip','TipReturn'],1):
            p['targets'].append(dict(POSITION=self.add(bank[idx]),NORMAL=self.add([(0,0,0)]*len(points))))
            mesh['extras']['targetNames'].append(name)
            mesh['weights'].append(0.)

def make(kind):
    glb=Cast(kind)
    glb.trim()
    if kind=='fox':glb.brush()
    pos=[];colors=[];idx=[];blink=[];left=[];right=[]
    def front(x,y):
        return glb.surface.ray_cast(V((x,y,38)),V((0,0,-1)))[0].z
    def add(x,y,z,color,ear=0,closed=None):
        p=V((x,y,z));pos.append(p)
        colors.append((*color,1))
        blink.append(V(closed)-p if closed else V())
        for sign,out in [(1,left),(-1,right)]:
            if sign!=ear:
                out.append(V())
                continue
            base,high,angle={'rabbit':(73,94,.19),'fox':(67,76,.31),'bear':(68,77,.27)}[kind]
            origin=V((sign*(8 if kind=='rabbit' else 12),base,0))
            q=Quaternion(V((-.65,.11,-sign)),angle)
            out.append((q@(p-origin)-(p-origin))*smooth(base,high,y))

    def ring(start,n,reverse=False):
        for j in range(n):
            a=start+j;b=start+(j+1)%n
            idx.extend([a,b,a+n,b,b+n,a+n] if not reverse else [a,a+n,b,b,a+n,b+n])

    cream=(.98,.857,.65)
    def oval(cx,cy,rx,ry,shade,depth,sign=1,action='',n=12):
        start=len(pos)
        for i,r in enumerate([1,.52,0.]):
            for j in range(n if r else 1):
                a=math.tau*j/n
                x=(cx+rx*r*math.cos(a))*sign;y=cy+ry*r*math.sin(a)
                z=front(x,y)+depth+.135*(1-r*r)
                if action=='muzzle':
                    z+=1.72*(1-r*r)
                closed=None
                if action in ('eye','shine'):
                    h=eye_y+.115*(y-eye_y)-.099*(abs(x)-eye_x)**2
                    closed=(x,h,front(x,h)+(.11 if action=='eye' else -.22))
                add(x,y,z,shade(y) if callable(shade) else shade,closed=closed)
        ring(start,n,sign<0)
        for j in range(n):
            tri=[start+n+j,start+n+(j+1)%n,start+2*n]
            idx.extend(tri if sign>0 else tri[::-1])

    # A single vertex-coloured surface for all facial details, including ears.
    # The inner rim and lining meet at the same contour, without floating tufts.
    ear_roots=[]
    for sign in [-1,1]:
        if kind=='fox':
            outline=[(2,66),(5,73.8),(11.9,80.2),(15.7,82.44),(18.66,81.35),(19.18,76.1),(18.5,72),(17.4,64),(13,61),(6,62)]
            outline=[V(x) for x in outline]
            for _ in range(2):
                outline=[a.lerp(b,t) for a,b in zip(outline,outline[1:]+outline[:1]) for t in (.25,.75)]
            outline=outline[::2]
            center=V((12.9,71.9))
            rings=[(.07,-4),(.75,-3.3),(1,-.1),(.96,1.36),(.72,2.67),(.63,2.5),(.61,2.43),(.37,1.63),(.02,1.52)]
        else:
            rabbit=kind=='rabbit'
            center=V((8.35,86.76) if rabbit else (14.12,72.19))
            outline=[]
            for i in range(32 if rabbit else 24):
                a=-math.tau*i/(32 if rabbit else 24)
                x,y=math.cos(a),math.sin(a)
                outline.append(center+V(((4.42+1.26*smooth(-.27,-.9,y))*x+1.43*y,18.66*y) if rabbit else (7.16*x,7.12*y)))
            rings=[(.04,-2.7),(.54,-2.4),(.84,-1.72),(1,0),(.94,1.48),(.77,2.27),(.60,2.42),(.55,2.36),(.33,1.92),(.04,1.71)]
        for level,(r,depth) in enumerate(rings):
            start=len(pos)
            for q in outline:
                x,y=center.lerp(q,r)
                if kind=='fox':
                    z=depth-.42*(x-12)-.078*(y-72)
                    w=smooth(75.6,82.15,y)
                    color=(.7765-.152*w,.5451-.186*w,.2745-.094*w)
                    if level>=6:
                        line=69.76+.84*(x-10)+.43*math.sin(4*x)
                        blend=smooth(line-.6,line+.6,y)
                        color=tuple(V(cream).lerp(V((.96,.65,.566)),blend))
                else:
                    z=depth*(1.03+.58*smooth(83,71,y))-.35 if rabbit else 1.08+depth*1.22-.19*(x-center.x)
                    color=(.9373,.898,.7804)
                    if level>=7:
                        color=(.974,.714,.625) if rabbit else (.89,.697,.548)
                # Match the original fur at the join, before the pinna bends.
                root=V((sign*x,y,z))
                near,normal,_,distance=glb.surface.find_nearest(root)
                if near.y>61:
                    skin=(198/255,139/255,70/255) if kind=='fox' else (239/255,229/255,199/255)
                    weight=smooth(5.5 if kind=='rabbit' else 3.2,.3,distance)
                    color=tuple(V(color).lerp(V(skin),weight))
                    # Use the smooth head normals rather than the flat nearest triangle.
                    normal=(near-V((0,58.2,.0))).normalized()
                    ear_roots.append((len(pos),normal,weight))
                add(sign*x,y,z,color,sign)
            if level:ring(start-len(outline),len(outline),sign>0)
        for mid,rev in ((start,sign>0),(start-(len(rings)-1)*len(outline),sign<0)):
            for i in range(1,len(outline)-1):
                tri=[mid,mid+i,mid+i+1]
                idx.extend(tri[::-1] if rev else tri)
    eye_x,eye_y={'fox':(6.05,64.45),'bear':(6.34,64.3),'rabbit':(6.12,64.7)}[kind]
    def iris(y):
        t=smooth(eye_y+2,eye_y-2,y)
        return (.118+.167*t,.18+.24*t,.16+.122*t)
    for side in [-1,1]:
        oval(eye_x,eye_y,2.04,2.38,iris,.14,side,'eye',16)
        oval(eye_x-.52,eye_y+.82,.53,.53,(1,1,.94),.335,side,'shine',10)
        oval(eye_x+.68,eye_y-.72,.24,.24,(1,1,.94),.31,side,'shine',8)
        oval(eye_x+.66,eye_y+4.32,1.04,.425,(.99,.81,.53) if kind=='fox' else (.829,.593,.409),.042,side)
    if kind!='fox':
        oval(0,58.16,7.1 if kind=='bear' else 6.14,5.32,(.99,.918,.76),.045,1,'muzzle',26)
    cy={'fox':60.05,'bear':59.65,'rabbit':59.84}[kind]
    def pad(x,y):
        if kind=='fox':return 0.
        return max(0,1.83*(1-(x/(7.1 if kind=='bear' else 6.14))**2-((y-58.16)/5.32)**2))
    start=len(pos)
    for k,r in enumerate([1,.84,.48,.04]):
        for a in range(16):
            u=math.tau*a/16
            x=math.cos(u)*r*(1+.30*math.sin(u))*{'fox':1.52,'bear':1.94,'rabbit':1.27}[kind]
            y=cy+math.sin(u)*r*(1.23 if kind!='rabbit' else .99)
            z=front(x,y)+pad(x,y)+.14+(1-r*r)*.92
            add(x,y,z,(.69,.36,.316) if kind=='rabbit' else (.26,.157,.096))
        if k:ring(start+(k-1)*16,16)
    for j in range(1,15):idx.extend([start+48,start+48+j,start+49+j])
    start=len(pos)
    for i in range(15):
        t=i/7-1;x=2.87*t
        y=(56.5 if kind!='bear' else 56.05)+1.05*t*t+.58*math.exp(-23*t*t)
        z=front(x,y)+pad(x,y)+.138
        r=.287*(1-.23*t*t)*(.35 if i in (0,14) else 1)
        for k in range(6):
            a=math.tau*k/6
            add(x,y+r*math.sin(a),z+.7*r*math.cos(a),(.31,.177,.115))
        if i:ring(start+6*(i-1),6,True)
    # One surface with two rigid bindings, so the collar stays on the shirt.
    face_count=len(pos)
    fur=(.94,.72,.43) if kind=='fox' else (.95,.85,.65)
    def band(profile,color):
        start=len(pos)
        for k,(y,rx,rz) in enumerate(profile):
            for j in range(20):
                a=math.tau*j/20
                add(rx*math.cos(a),y,rz*math.sin(a),color)
            if k:ring(start+(k-1)*20,20,True)
    band([(40,6,5),(46,5,4.9),(52,6,6)],fur)
    band([(40.4,8,6.95),(42,8.65,7.45),(44.2,6.3,6.1),(44.6,5,4.8)],(.78,.74,.655))
    band([(19,8.6,6.8),(22,9.2,7.2),(25,8.4,6.8)],(.222,.15,.099))
    normals=[V() for _ in pos]
    for a,b,c in zip(idx[::3],idx[1::3],idx[2::3]):
        normal=(pos[b]-pos[a]).cross(pos[c]-pos[a]).normalized()
        for i in [a,b,c]:normals[i]+=normal
    for i,n,w in ear_roots:
        normals[i]=normals[i].normalized().lerp(n,w).normalized()
    doc=glb.doc
    doc['materials'].append(dict(name='Face',doubleSided=True,pbrMetallicRoughness={'metallicFactor':0,'roughnessFactor':1}))
    attrs=dict(POSITION=glb.add(pos),NORMAL=glb.add([n.normalized() for n in normals]),COLOR_0=glb.add(colors,'4f'),
               JOINTS_0=glb.add([(2,0,0,0)]*face_count+[(1,0,0,0)]*(len(pos)-face_count),'4B'),WEIGHTS_0=glb.add([(1,0,0,0)]*len(pos),'4f'))
    p=dict(attributes=attrs,indices=glb.add([(i,) for i in idx],'H'),material=len(doc['materials'])-1,
           targets=[dict(POSITION=glb.add(v)) for v in [blink,left,right]])
    doc['nodes'][-1]['children'].append(len(doc['nodes']))
    doc['nodes'].append(dict(mesh=len(doc['meshes']),name='Expression',skin=0))
    doc['meshes'].append(dict(primitives=[p],weights=[0,0,0],name='Expression',extras={'targetNames':['Blink','EarLeft','EarRight']}))
    glb.proportions()
    glb.save()

for species in ['fox','bear','rabbit']:
    make(species)
