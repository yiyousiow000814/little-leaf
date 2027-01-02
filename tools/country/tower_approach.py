"""Access to the two stilted lookout cabins in #740. No ground door exists.
python tools/country/tower_approach.py <directory containing 北角渔港 and 雾松哨>
Requires NumPy and Shapely 2.1+.
"""
import json
import math
from pathlib import Path
import struct
import sys
import zlib

import numpy as np
from shapely import constrained_delaunay_triangles, get_parts
from shapely.geometry import shape, LineString

TARGET = Path(__file__).resolve().parents[2] / 'game/terrain/places'
WOOD = ['855d41','966746','855940','a07551']
BEAM, RAIL, IRON = '5a4434','ad7c51','516068'


def load(source):
    return json.loads(source.read_bytes())


class Mesh:
    """Vertex colours, clockwise winding, and matching playable surfaces."""
    def __init__(self):
        self.faces = []
        self.palette = []
        self.physics = []

    def face(self, points, colour, solid=True):
        for i in range(1,len(points)-1):
            q = [points[0],points[i],points[i+1]]
            self.faces.append(q)
            self.palette.append(colour)
            if solid:
                self.physics.append(q)

    def rod(self, start, end, width, thick, colour, solid=True):
        a,b = np.array(start,float), np.array(end,float)
        d = b-a
        side = np.cross(d,(0,1,0)) if abs(d[0])+abs(d[2])>.001 else np.array([1.,0.,0.])
        up = np.cross(side,d)
        s = side*.5*width/np.linalg.norm(side)
        t = up*.5*thick/np.linalg.norm(up)
        corners = np.array([-s-t,s-t,s+t,-s+t])
        self.face(a+corners[::-1],colour,solid)
        self.face(b+corners,colour,solid)
        for i in range(4):
            j=(i+1)%4
            self.face([a+corners[i],a+corners[j],b+corners[j],b+corners[i]],colour,solid)

    def box(self, bounds, colour, solid=True):
        x,y,z,X,Y,Z=bounds
        self.rod(((x+X)/2,y,(z+Z)/2),((x+X)/2,Y,(z+Z)/2),X-x,Z-z,colour,solid)

    def guard(self,p,q):
        a,b=np.array(p),np.array(q)
        count=math.ceil(np.linalg.norm(b-a)/1.35)
        for c in np.linspace(a,b,count+1):
            self.rod(c-[0,.10,0],c+[0,.95,0],.071,.071,BEAM)
            self.rod(c+[0,.78,0],c+[0,.83,0],.077,.077,IRON,False)
        for rise,size in [(.46,.043),(.95,.072)]:
            self.rod(a+[0,rise,0],b+[0,rise,0],size,size,RAIL)

    def platform(self,x,z,X,Z,h):
        # Split the top planking across one continuous support.
        n=math.ceil((Z-z)/.22)
        for i in range(n):
            a=z+i*(Z-z)/n
            self.box([x,h-.075,a,X,h,a+(Z-z)/n],WOOD[i%4])
        for dz in [z+.061,Z-.061]:
            self.box([x,h-.235,dz-.057,X,h-.075,dz+.057],BEAM)

    def flight(self,p,q,width,rises):
        a,b=np.array(p),np.array(q)
        d=(b-a)/(rises-1)
        d[1]=0
        side=np.cross(d,(0,1,0))
        side/=np.linalg.norm(side)
        up=np.array([0,(b[1]-a[1])/rises,0])
        for i in range(rises-1):
            k=a+(i+1)*up+i*d
            self.rod(k-[0,.042,0],k+d-[0,.042,0],width,.084,WOOD[(i*3)%4])
        for sign in [-1,1]:
            lateral=sign*side*(width/2-.058)
            self.rod(a+lateral-[0,.05,0],b+lateral-up-[0,.05,0],.112,.19,BEAM)
            self.guard(a+lateral+up,b+lateral)

    def write(self,slug):
        v=np.asarray(self.faces)
        n=np.cross(v[:,2]-v[:,0],v[:,1]-v[:,0])
        n/=np.linalg.norm(n,axis=1)[:,None]
        assert np.isfinite(n).all()
        colours=np.array([list(bytes.fromhex(c))+[255] for c in self.palette])/255
        with (TARGET/(slug+'_lookout.bin')).open('wb') as f:
            for data in [v,np.repeat(n,3,0),np.repeat(colours,3,0),np.array(self.physics)]:
                raw=data.astype('<f4').tobytes()
                encoded=zlib.compress(raw,8)
                f.write(struct.pack('<II',len(raw),len(encoded)))
                f.write(encoded)
        print(slug,'visual',len(v),'collision',len(self.physics))


def pier(m,src,x,z,h):
    # The source polygon already reaches the north shore. At its landward
    # end the cap runs up into the existing bank without excavating it.
    plot=next(shape(i['geometry']) for i in load(src/'地图/地块.geojson')['features']
              if i['properties']['kind']=='mole' and shape(i['geometry']).intersects(LineString([(x,z),(x,z-1)])))
    def surface(px,pz):
        return (px-x,h+min(2.48,max(0.,(px-5038)*.093)),pz-z)
    for tri in get_parts(constrained_delaunay_triangles(plot)):
        corners=list(tri.exterior.coords)[:3]
        if not tri.exterior.is_ccw:
            corners.reverse()
        m.face([surface(*p) for p in corners],'a49c8c')
    edge=list(plot.exterior.coords)
    for p,q in zip(edge,edge[1:]):
        a,b=surface(*p),surface(*q)
        # Salt-stained waterline, two stacked stone courses and a dressed cap.
        for low,high,colour in [(-17.,.26,'56676a'),(.26,.76,'747b76'),(.76,1.31,'7c807b')]:
            m.face([(a[0],low,a[2]),(b[0],low,b[2]),(b[0],high,b[2]),(a[0],high,a[2])],colour)
        m.face([a,(a[0],1.31,a[2]),(b[0],1.31,b[2]),b],'928e80')
        if max(p[0],q[0])<5037 and max(p[1],q[1])>1288:
            m.rod(np.array(a)-[0,.075,0],np.array(b)-[0,.075,0],.105,.154,'bab398')
    # Broad cap with a cut-stone parapet on both sides. Leave the
    # shore approach open for pedestrians and the tower approach clear.
    rim=plot.buffer(-.16,quad_segs=3).exterior
    n=math.ceil(rim.length/2.3)
    for i in range(n):
        a,b=[np.array(surface(*rim.interpolate(t,normalized=True).coords[0])) for t in (i/n,(i+1)/n)]
        if max(a[0],b[0])+x>5056 or max(a[2],b[2])>-8:
            continue
        m.rod(a,b,.265,.42,['7b8078','878981','7c807c'][i%3])
        m.rod(a+[0,.23,0],b+[0,.23,0],.285,.065,'b9ad96')
        if i%8==0:
            m.rod(a+[0,.255,0],a+[0,.56,0],.22,.24,IRON)
            m.rod(a+[0,.56,0],a+[0,.62,0],.31,.30,BEAM)


def base(m,x,z,y,h):
    m.box([x-.14,y-.34,z-.14,x+.14,y+.16,z+.14],'777a74')
    m.rod((x,y+.16,z),(x,h-.075,z),.146,.146,BEAM)
    for at in [y+.2,h-.25]:
        m.box([x-.079,at,z-.079,x+.079,at+.10,z+.079],IRON,False)


def fishnet(m,h):
    # Three runs along the east face. Keep transfer platforms off
    # the existing crossed braces and carry the front gallery on knees.
    w=1.01
    inside,outside=3.145,4.205
    back,front=-5.30,-1.88
    t=[h+7*i/3 for i in range(4)]
    for i,x in enumerate([inside,outside,inside]):
        a,b=(back,front) if i%2==0 else (front,back)
        m.flight([x,t[i],a],[x,t[i+1],b],w,13)
    for y,a,b in [(t[1],front,front+1.12),(t[2],back-1.12,back)]:
        m.platform(2.64,a,4.71,b,y)
        tip=b-.055 if y==t[1] else a+.055
        m.guard([2.70,y,tip],[4.65,y,tip])
        for x in [2.70,4.65]:
            m.guard([x,y,a+.055],[x,y,b-.055])
    y=t[-1]
    m.platform(2.64,front,3.65,1.61,y)
    m.platform(-.725,.6,2.64,1.61,y)
    m.guard([3.595,y,front],[3.595,y,1.555])
    m.guard([-.67,y,1.555],[3.595,y,1.555])
    m.guard([-.67,y,.66],[-.67,y,1.555])
    for x,z,level in [(2.75,-6.18,t[2]),(4.48,-6.18,t[2]),(2.77,-1.56,y),
                      (4.13,-1.56,t[1]),(3.41,-.54,y),(2.68,.68,y),(-.6,1.25,y)]:
        base(m,x,z,h,level)
    for x,z,bx,bz in [(3.41,-.54,3.48,1.5),(2.68,.68,1.47,1.49),(-.6,1.25,.68,1.49)]:
        m.rod((x,y-1.63,z),(bx,y-.21,bz),.13,.13,BEAM)
    for x in [2.71,3.51]:
        m.rod((x,y-.175,-1.88),(x,y-.175,1.59),.12,.20,BEAM)
    for a,b in [(2.76,4.45),(4.45,2.76)]:
        m.rod((a,h+2.45,-6.18),(b,t[2]-.28,-6.18),.085,.10,BEAM)


def resin(m,h):
    # The landing at the foot is level with the existing packed yard.
    first=h-.13
    t=[first+(h+12-first)*i/4 for i in range(5)]
    for i in range(4):
        a,b,z=(-.6,-5.08,2.42) if i%2==0 else (-5.08,-.6,1.20)
        m.flight([a,t[i],z],[b,t[i+1],z],1.18,17)
    for i in [1,2,3,4]:
        a,b=(-6.28,-5.08) if i%2==1 else (-.60,.60)
        end=3.01 if i<4 else 1.79
        y=t[i]
        m.platform(a,.6,b,end,y)
        tip=a+.055 if i%2==1 else b-.055
        m.guard([tip,y,.655],[tip,y,end-.055])
        m.guard([a+.055,y,end-.055],[b-.055,y,end-.055])
        if i<4:
            m.guard([a+.055,y,.655],[b-.055,y,.655])
    for x in [-6.16,-5.18,-.50,.50]:
        for z in [.72,2.89]:
            level=t[3] if x<-5 else (t[4] if z<2 else t[2])
            base(m,x,z,first,level)
    for x in [-6.16,.5]:
        for i in range(0 if x<-5 else 1,3 if x<-5 else 2):
            for a,b in [(.72,2.89),(2.89,.72)]:
                m.rod((x,t[i]+.21,a),(x,t[i+1]-.20,b),.088,.085,BEAM)
    for x in [-.50,.50]:
        m.rod((x,t[4]-1.7,.72),(x,t[4]-.18,1.68),.115,.125,BEAM)
    m.rod((-6.16,t[2]-.20,.72),(-4.30,t[2]-.20,-.70),.14,.15,BEAM)


def adjust(source,offset,v):
    if source not in ('town/fishnet/houses00.bin','town/resin/houses00.bin'):return v
    port='fishnet' in source
    if offset==(45281 if port else 450045):
        a=np.frombuffer(v,'<f4').reshape(-1,3,3)
        assert np.array_equal(np.where(a.max(1)[:,1]<(7 if port else 18))[0],np.arange(8))
        return v[8*36:]
    if (port and offset==51090) or (not port and offset in (578824,579478)):
        a=np.frombuffer(v,'<f4').reshape(-1,3).copy()
        h=8.6 if port else 19.3
        below=a[:,1]<h
        a[below,1]=h+(a[below,1]-h)*.0475
        return a.tobytes()
    return v


def lining(m,level,size,colour):
    # Inner faces follow the authored room. Do not close the door or put
    # another liner behind its moving leaf. Beam and deck bear on the posts.
    w=size/2
    a=w-.39
    bottom=level-.009
    high=level+(2.38 if size==5 else 1.97)
    d=size-.39
    for x in [-a,a]:
        m.box([x-.01,bottom,-d,x+.01,high,-.39],colour)
    m.box([-a,bottom,-d-.01,a,high,-d+.01],colour)
    for lo,hi in [(-a,-.49),(.49,a)]:
        m.box([lo,bottom,-.40,hi,high,-.38],colour)
    m.box([-.49,level+1.82,-.40,.49,high,-.38],colour)
    # Narrow cover around the cut header in the source frame.
    tone='f4ecd8' if size==5 else '8a4a34'
    for sign in [-1,1]:
        x=sign*(.481 if size==5 else .505)
        m.box([x-.054,level+.02,.052,x+.054,level+1.827,.093],tone)
    m.box([-.592,level+1.78,.03,.592,level+1.856,.12],BEAM)
    m.box([-w,level-.22,-size,w,level-.186,0],BEAM)
    for p in [-.72*w,.72*w]:
        m.box([p-.14,level-.445,-size,p+.14,level-.217,0],BEAM)
        z=p-w
        m.box([-w,level-.638,z-.12,w,level-.44,z+.12],BEAM)
    for x in [-w+.13,w-.13]:
        m.box([x-.072,level+.4,-.07,x+.072,level+1.43,.06],BEAM)
    # Low side battens improve the shaded seam where wall meets floor.
    for x in [-a,a]:
        m.box([x-.034,level,-d,x+.034,level+.092,-.39],BEAM)
    m.box([-a,level,-d-.034,a,level+.092,-d+.034],BEAM)


def build(root):
    for name,slug,key,raise_by in [('北角渔港','fishnet',2119,7),('雾松哨','resin',2121,12)]:
        src=root/name
        h=next(i for i in load(src/'房子'/(name+'.json')) if i['编号']==key)
        assert h['外观']['门'][0]['底']==raise_by
        x,z=h['位置']['门面正中']
        y=h['位置']['一楼地板海拔']
        mesh=Mesh()
        if slug=='fishnet':
            pier(mesh,src,x,z,y)
            fishnet(mesh,y)
        else:
            resin(mesh,y)
        # Threshold return covers the doorway reveal below the flush floor.
        level=y+raise_by
        mesh.box([-.54,level-.175,-.65,.54,level-.014,.22],BEAM)
        room=next(i for i in load(src/'里面'/(name+'.json')) if i['编号']==key)
        lining(mesh,level,h['宽'],room['里面'][0]['墙色'].lstrip('#'))
        mesh.write(slug)


if __name__=='__main__':
    build(Path(sys.argv[1]))
