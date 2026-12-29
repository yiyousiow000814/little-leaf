"""Build the continuous #740 railway in world metres. Geometry is clipped only
after resampling, never independently at an administrative boundary.
"""
import argparse
from collections import Counter, defaultdict
from pathlib import Path
import json
import math
import struct
import zlib

import numpy as np
import shapely as sh
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree

if __package__:
    from . import rails_mine
else:
    import rails_mine

ROOT=Path(__file__).resolve().parents[2]
TARGET=ROOT/'game/terrain/rails'
REPORT=ROOT/'docs/design/godot3d/homes/rails'
POWER={'横贯线','南环线','小叶线','旧城线','海边线','半岛线','眠风环线'}


def load(folder, name):
    return json.loads((Path(folder)/name).read_bytes())


class Route:
    def __init__(self, index, points, name, heights):
        self.index=index
        self.name=name
        self.line=sh.LineString(points)
        self.length=self.line.length
        self.s=np.r_[0,np.linalg.norm(np.diff(points,axis=0),axis=1).cumsum()]
        clean=np.r_[True,np.diff(self.s)>1e-7]
        self.curve=PchipInterpolator(self.s[clean],points[clean],axis=0)
        s=sh.line_locate_point(self.line,sh.points(heights[:,:2]))
        s[0]=0.
        if self.length-s[-1]<.2 or np.linalg.norm(points[-1]-heights[-1,:2])<.12:
            s[-1]=self.length
            if np.linalg.norm(points[-1]-points[0])<.01:
                heights[-1,2]=heights[0,2]
        keep=np.r_[True,np.diff(s)>.001]
        self.stations=s[keep]
        self.z=heights[keep,2]
        self.power=name in POWER
        self.main=self.power or name in ('雪山线','北岸线')
        self.bridges=[]
        self.tunnels=[]

    def sample(self,s):
        t=np.clip(np.asarray(s),0.,self.length)
        return np.column_stack([self.curve(t),np.interp(t,self.stations,self.z)])

    def dist(self,p):
        return float(self.line.project(sh.Point(p[:2])))


def read_routes(folder):
    features=load(folder,'铁路.geojson')['features']
    records=[]
    for part in load(folder,'铁路高度.json')['铁路分段']:
        if not part['起']:records.append((part['线'],[]))
        records[-1][1].extend(part['线形'])
    origins=np.array([points[0][:2] for _,points in records])
    result=[]
    for idx,f in enumerate(features):
        points=np.asarray(f['geometry']['coordinates'],float)
        if points.tolist()==[[1.,1.],[2.,1.]]:continue
        distances=np.linalg.norm(origins-points[0],axis=1)
        k=int(distances.argmin())
        if distances[k]>.12:
            # Curved industrial siding drawn without a profile in 7aa07995.
            # Keep its surveyed alignment. Sample the common ground datum.
            from PIL import Image
            from scipy.ndimage import map_coordinates
            with Image.open(Path(folder)/'高度图_16位.png') as dem:
                z=map_coordinates(np.asarray(dem),points.T[::-1]/6-.5,order=1)/50.-199.5
            name='旧矿山'
            pts=np.column_stack([points,z])
        else:
            name,pts=records[k]
            origins[k,:]=np.inf
        result.append(Route(idx,points,name,np.asarray(pts,float)))
    assert np.isinf(origins).all()
    # The #740 Iron 48 siding profile descends almost 4 m below the
    # other three tracks at the same high platform. Use Iron 91 as datum
    # through the station only. Pin both abutments and leave XY untouched.
    siding=owner(result,'待避线',[25772.4,10173.4],[25772.4,10561.2])
    trunk=owner(result,'眠风环线',[25760.,10183.3],[25760.,10567.4])
    if siding.index==13 and trunk.index==31:
        a,b=10173.4,10561.2
        lo,hi=[siding.dist([25772.4,y]) for y in (a,b)]
        s=np.unique(np.r_[siding.stations,np.linspace(lo,hi,196)])
        x,y,z=siding.sample(s).T
        ref=trunk.sample([trunk.dist([25760.,v]) for v in y])[:,2]
        w=np.clip(np.minimum(y-a,b-y)/16.,0.,1.)
        siding.z=z+(ref-z)*w*w*(3.-2.*w)
        siding.stations=s
        siding.sync=np.column_stack([x,y,z,siding.z])[(s>=lo)&(s<=hi)]
    return result


def owner(routes,name,a,b):
    p,q=sh.Point(a[:2]),sh.Point(b[:2])
    return min((r for r in routes if r.name==name),
               key=lambda r:r.line.distance(p)+r.line.distance(q))

def surveyed(folder):
    routes=read_routes(folder)
    for b in load(folder,'铁路桥.json')['铁路桥']:
        start,end=b['起点'],b['终点']
        r=owner(routes,b['线'],start,end)
        lo,hi=sorted([r.dist(start),r.dist(end)])
        if r.index==25 and b['编号']=='铁66' and abs(lo-5475.62)<.1:
            # The revised southern highway cuts diagonally under both lines.
            # End the embankment and start the girder on the same 75 cm tie.
            lo=5463.
        r.bridges.append((lo,hi,b))
    for t in load(folder,'隧道.json')['铁路隧道']:
        start,end=[(k['x'],k['y']) for k in t['洞口']]
        r=owner(routes,t['线'],start,end)
        lo,hi=sorted([r.dist(start),r.dist(end)])
        r.tunnels.append((lo,hi,t))
    return routes


def within(s,items,extra=0.):
    mask=np.zeros(s.shape,bool)
    for a,b,_ in items:
        mask|=(s>=a-extra)&(s<=b+extra)
    return mask

def cant(r):
    """Track-top difference (metres). Never use the slope of the hillsides."""
    if not r.main:
        return np.zeros_like(r.x)
    x=r.x
    heading=np.unwrap(np.arctan2(r.t[:,1],r.t[:,0]))
    def curvature(span):
        return (np.interp(x+span, x, heading)-np.interp(x-span, x, heading))/(2*span)
    local,wide=curvature(4.),curvature(14.)
    # +normal is the right side of the alignment in the east/south plane.
    # A right-hand bend therefore raises the negative side. Do not roll
    # tangents next to a curve, junction frogs, or the other side of an S.
    eligible=(abs(wide)>.0025)&(wide*local>0)&(abs(local)>.00005)
    eligible &= r.draw & r.ties & ~r.station & ~r.gate & (r.extend==0)
    eligible[[0,-1]]=False
    for a,b in r.switches:
        eligible[max(0,min(a,b)-3):max(a,b)+4]=False
    for i in r.joins:
        eligible[max(0,i-3):i+4]=False
    delta=np.zeros_like(x)
    for sign in (-1,1):
        use=eligible & (sign*wide<0)
        # Hold both ends of every transition at zero, even if a rail mesh
        # spans four sleeper intervals. Tiny survey kinks stay level.
        for a,b in np.flatnonzero(np.diff(np.r_[False,use,False])).reshape(-1,2):
            if x[b-1]-x[a]<18.:continue
            s=x[a:b]
            delta[a:b]=sign*np.clip(np.minimum(s-x[a],x[b-1]-s)-3.,0.,30.)*.002
    return delta


def zones(folder):
    routes=surveyed(folder)
    for i,r in enumerate(routes):
        if r.index!=121 or r.name!='旧矿山':continue
        points,profile,land,report=rails_mine.survey(np.asarray(r.line.coords),folder)
        assert not (r.power or r.bridges or r.tunnels)
        routes[i]=Route(121,points,r.name,profile)
        routes[i].mine_land=land
        routes[i].mine_report=report
    lookup={item['站'] for item in load(folder,'铁路高度.json')['车站']}
    stations=[p['geometry']['coordinates'] for p in load(folder,'地标和店铺.geojson')['features']
              if p['properties'].get('name') in lookup and p['properties'].get('icon')=='train']
    crossings=[(k['x'],k['y']) for k in load(folder,'铁路高度.json')['铁路和道路交叉'] if '平交' in k['方式']]
    station_tree,gate_tree=cKDTree(stations),cKDTree(crossings)
    overhead=[]
    for b in load(folder,'城外公路桥.json')['桥']:
        if '铁路' not in str(b.get('下面','')) or b.get('最小高差',100)>8.:continue
        a,z=b['两头']
        line=sh.LineString([a[:2]]+[p[:2] for p in b['墩']]+[z[:2]])
        overhead.append((line,b['宽']*.5+b['人行道宽'],b['编号']))
    for r in routes:
        r.x=np.r_[np.arange(0.,r.length-.2,.75),r.length]
        r.p=r.sample(r.x)
        # Tangents use geometric metres rather than the uneven spacing of survey knots.
        t=r.sample(r.x+.65)-r.sample(r.x-.65)
        r.t=t/np.linalg.norm(t[:,:2],axis=1)[:,None]
        r.n=np.column_stack([-r.t[:,1],r.t[:,0],r.t[:,2]*0])
        r.station=station_tree.query(r.p[:,:2])[0]<121.
        r.gate=gate_tree.query(r.p[:,:2])[0]<10.
        r.tunnel=within(r.x,r.tunnels)
        r.bridge=within(r.x,r.bridges)
        r.draw=np.ones(len(r.x),bool)
        r.underpasses=[]
        if r.power:
            for axis,half,key in overhead:
                if not r.line.intersects(axis):continue
                # Include the mast's 2.8 m lateral offset and the deck fascia.
                nearby=sh.dwithin(sh.points(r.p[:,:2]),axis,half+3.65)
                for left,right in np.flatnonzero(np.diff(np.r_[False,nearby,False])).reshape(-1,2):
                    r.underpasses.append((r.x[left],r.x[right-1],key))
        r.ties=np.ones(len(r.x),bool)
        r.extend=np.zeros(len(r.x))
        r.joins={}
        r.switches=[]
        r.buffers=[]
    # Collapse coincident named routes before cutting the network into chunks.
    # Project to the neighbouring tangent: sample offsets alone misidentify
    # parallel tracks and create a doubled set of sleepers.
    priority=sorted(routes,key=lambda q:(not q.power,not q.main,-q.length))
    for i,r in enumerate(priority):
        others=[q for q in priority[:i] if sh.dwithin(q.line,r.line,4.5)]
        peer=np.full(len(r.x),np.inf)
        junction=np.zeros((len(r.x),3))
        for q in others:
            if not hasattr(q,'tree'):q.tree=cKDTree(q.p)
            dist,ids=q.tree.query(r.p)
            gap=np.sum((r.p-q.p[ids])[:,:2]*q.n[ids,:2],axis=1)
            along=np.sum((r.p-q.p[ids])[:,:2]*q.t[ids,:2],axis=1)
            align=np.abs(np.sum(q.t[ids,:2]*r.t[:,:2],axis=1))>.82
            mask=(dist<4.35)&(np.abs(along)<.53)&align&(np.abs(r.p[:,2]-q.p[ids,2])<.5)&q.draw[ids]
            close=mask&(np.abs(gap)<2.69)
            extend=ids[close]
            q.extend[extend]=np.where(np.abs(q.extend[extend])>np.abs(gap[close]),q.extend[extend],gap[close])
            r.ties[close]=False
            better=mask&(np.abs(gap)<peer)
            junction[better]=q.p[ids[better]]+along[better,None]*q.t[ids[better]]
            peer[mask]=np.minimum(peer[mask],np.abs(gap[mask]))
        r.draw[peer<.15]=False
        for k in np.flatnonzero((peer[1:]<.15)!=(peer[:-1]<.15)):
            step=1 if r.draw[k+1] else -1
            start=k+1 if step>0 else k
            if peer[start]<.46:
                # The branch rail terminates at the actual running edge;
                # cutting both centrelines independently leaves an open tip.
                seam=k+1
                r.joins[seam]=junction[start]+r.p[seam]-r.p[start]
            span=np.arange(start,min(len(r.x),start+70) if step>0 else max(-1,start-70),step)
            if len(span)>3 and np.any(peer[span]<1.4) and np.any(peer[span]>1.44):
                fork=int(span[np.argmin(abs(peer[span]-1.44))])
                if abs(peer[fork]-1.44)<.55:r.switches.append((start,fork))
    for r in routes:
        r.n[:,2]=cant(r)/1.44
        if hasattr(r,'mine_land'):
            rails_mine.masks(r)
            continue
        if r.line.is_closed:continue
        for i in (0,-1):
            p=r.p[i]
            if not any(q!=r and q.line.distance(sh.Point(p[:2]))<.45 and
                       abs(q.sample([q.dist(p)])[0,2]-p[2])<.52 for q in routes):
                r.buffers.append(1 if i==0 else len(r.x)-2)
    return routes


def shots(routes):
    result=[]
    for r in routes:
        live=np.flatnonzero(r.draw)
        if len(live)<3:continue
        for label,f in zip(('A','B','C'),(.16,.48,.79)):
            i=live[min(len(live)-1,int(f*len(live)))]
            p=r.p[i].copy()
            p[2]+=2.2
            step=-1 if label=='C' else 1
            towards=r.sample([r.x[i]+step*31])[0]+r.n[i]*({'A':4.,'B':-10.,'C':-2.}[label])
            towards[2]+=1.25
            result.append([f'{r.name}_{r.index:03d}_{label}',p[[0,2,1]].round(3).tolist(),towards[[0,2,1]].round(3).tolist()])
    for title,p in [('星川中央站',[25760,10350]),('铜栗车站',[11372,3315]),('跨海',[20455,11923.5]),('眠风',[20770.3,8386]),('小叶铁路',[9267.9,7523])]:
        r=min((k for k in routes if k.main),key=lambda k:k.line.distance(sh.Point(p)))
        s=r.dist(p)
        for tag,offset in [('approach',-85.),('centre',0.),('leave',52.)]:
            eye,target=r.sample([s+offset,s+offset+32])[:,[0,2,1]]
            eye[1]+=2.2
            target[1]+=1.1
            result.append([title+'_'+tag,eye.round(3).tolist(),target.round(3).tolist()])
    return result

UP=np.array([0.,0.,1.])
SWAP=[0,2,1]


def color(hexcode):
    # MultiMesh colors and all mesh colors use linear values.
    a=np.array([int(hexcode[i:i+2],16) for i in (0,2,4)])/255.
    return np.r_[((a+.055)/1.055)**2.4,1.]


def norm(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-6)


class Chunk:
    """Curved sweeps use indexed quads. All detail is instanced by shape."""
    def __init__(self,center):
        self.center=center
        self.faces=[]
        self.tints=[]
        self.nearby=[[],[]]

    def face(self,a,b,dye):
        if not len(a):return
        q=np.stack([a[:,0],a[:,1],b[:,1],b[:,0]],axis=1)
        self.faces.append(q)
        self.tints.append(np.tile(color(dye),(len(q),1)))

    def instance(self,kind,mid,dx,dy,dz,dye):
        shade=color(dye) if isinstance(dye,str) else dye
        dx,dy,dz,p=np.broadcast_arrays(dx,dy,dz,np.atleast_2d(mid)-self.center)
        mat=np.stack([dx,dy,dz,p],axis=-1)[:,SWAP,:].reshape(-1,12)
        self.nearby[kind].append(np.column_stack([mat,np.broadcast_to(shade,(len(mat),4))]))

    def rod(self,a,b,width,dye,box=False):
        axis=b-a
        side=norm(np.cross(axis,[1,0,0] if abs(norm(axis)[0])<.85 else [0,1,0]))
        self.instance(0 if box else 1,(a+b)*.5,side*width,axis,norm(np.cross(side,axis))*(-width),dye)

    def write(self,archive):
        q=(np.concatenate(self.faces)-self.center)[:,:,SWAP]
        n=norm(np.cross(q[:,2]-q[:,0],q[:,1]-q[:,0]))
        # Order along an increasing lateral coordinate produces an up normal.
        v=q.reshape(-1,3)
        normals=np.repeat(n,4,axis=0)
        colors=np.repeat(np.concatenate(self.tints),4,axis=0)
        idx=np.arange(len(q),dtype='<i4')[:,None]*4+np.array([0,1,2,0,2,3],dtype='<i4')
        blobs=[v,normals,colors,idx]+[np.vstack(g) if g else np.empty(0) for g in self.nearby]
        raw=[arr.astype('<i4' if i==3 else '<f4').tobytes() for i,arr in enumerate(blobs)]
        output=struct.pack('<6I',*map(len,raw))+b''.join(raw)
        coded=zlib.compress(output,2)
        address=archive.tell()
        archive.write(coded)
        return [address,len(coded),len(output)]


def powerline(r):
    if not r.power:return [],[]
    poles=[]
    r.piers={}
    i=0
    while i<len(r.x):
        if r.draw[i] and not (r.bridge[i] or r.tunnel[i] or r.gate[i] or abs(r.extend[i])>.12):
            poles.append(i)
        i+=43 if np.any(np.abs(np.diff(r.t[i:i+64,:2],axis=0))>.0013) else 64
    for _,_,bridge in r.bridges:
        for pier in bridge['墩']:
            i=np.argmin(abs(r.x-r.dist(pier)))
            if r.draw[i]:
                r.piers[i]=r.sample([r.dist(pier)])[0]
                poles=[j for j in poles if abs(r.x[j]-r.x[i])>13.]
                poles.append(i)
    # Flank the bridge rather than running a support through its deck.
    # Lower the wire smoothly before the deck, matching tunnel clearance.
    r.contact=np.where(r.tunnel,5.1,5.5)
    for lo,hi,_ in r.underpasses:
        t=np.clip(np.maximum(lo-r.x,r.x-hi)/30.,0.,1.)
        r.contact=np.minimum(r.contact,5.1+.4*t*t*(3.-2.*t))
        if not any(lo<=r.x[i]<=hi for i in poles):continue
        poles=[i for i in poles if not lo<=r.x[i]<=hi]
        for side in (-1,1):
            target=lo-4 if side<0 else hi+4
            near=np.flatnonzero((abs(r.x-target)<4)&r.draw&~r.tunnel&~r.bridge&~r.gate&(abs(r.extend)<=.12))
            if not len(near):continue
            i=int(near[np.argmin(abs(r.x[near]-target))])
            if all(abs(r.x[j]-r.x[i])>13. for j in poles):poles.append(i)
    poles=sorted(poles)
    anchors=np.unique(np.r_[poles,np.arange(0,len(r.x),12),len(r.x)-1,
                            np.flatnonzero(np.diff(r.draw)),np.flatnonzero(np.diff(r.draw))+1]).astype(int)
    wires=[(a,b) for a,b in zip(anchors,anchors[1:]) if r.draw[a] and r.draw[b]]
    return poles,wires


def powergear(chunk,r,start,end,counts):
    def anchor(k):
        return r.p[k]+UP*r.contact[k]
    for i in r.poles:
        if not start<=i<end:continue
        base=r.piers.get(i,r.p[i])+r.n[i]*2.8
        base[2]=r.p[i,2]-(.695 if r.bridge[i] else .53)
        hook=anchor(i)
        tip=hook-r.n[i]*.37+UP*.19
        elbow=base.copy()
        elbow[2]=tip[2]
        chunk.rod(base,base+UP*7.2,.25,'6f7d74')
        depth=0. if r.bridge[i] else 1.25
        if depth and r.index in (23,25) and np.linalg.norm(base[:2]-[8106.,8302.])<108.:
            depth=max(depth,-r.soil[i]+.1)
        chunk.rod(base-UP*depth,base+UP*.52,.34,'989888')
        chunk.rod(base+UP*.48,base+UP*.55,.37,'bcb6a5')
        for h in (5.65,6.6,7.15):
            chip=base+UP*h
            chunk.rod(chip,chip+UP*.065,.284,'455853')
        chunk.rod(elbow,tip,.087,'708177')
        chunk.rod(elbow-UP*1.36,tip+r.n[i]*.56,.068,'61716b')
        chunk.rod(hook,hook+UP*.21,.079,'d0bf95')
        for h in (.048,.108,.168):
            disc=hook+UP*h
            chunk.rod(disc,disc+UP*.036,.154,'cddbc9')
        counts['poles']+=1
    for a,b in r.wires:
        if start<=a<end:
            chunk.rod(anchor(a),anchor(b),.026,'59595b')
            counts['wire_spans']+=1


def turnouts(chunk,r,start,end,counts):
    for i in r.buffers:
        if not start<=i<end:continue
        t,n=r.t[i],r.n[i]
        p=r.sample([1. if i==1 else r.length-1.])[0]
        for side in (-1,1):
            foot=p+n*side*.72
            chunk.rod(foot,foot+UP*.99,.14,'694738',True)
            chunk.rod(foot+t*(.8 if i==1 else -.8),foot+UP*.78,.14,'704d36',True)
        for k in range(-3,4):
            chunk.instance(0,p+n*k*(2.2/7)+UP*.96,t*.17,UP*.28,n*(2.2/7),'c14639' if k%2 else 'f6eedc')
        counts['buffers']+=1
    for i,fork in r.switches:
        if not start<=i<end:continue
        p,t,n=r.p[i],r.t[i],r.n[i]
        along=1. if fork>i else -1.
        chunk.instance(0,p+n*1.87-UP*.45,t*1.52,UP*.34,n*.72,'7c7164')
        for endcap in (-1.,1.):
            chunk.instance(0,p+n*1.87+t*.44*endcap+UP*.055,t*.043,UP*.025,n*.55,'ab8334')
        chunk.instance(0,p+n*1.87-UP*.15,t*1.3,UP*.32,n*.6,'d2b04a')
        chunk.instance(0,p+n*1.87+UP*.025,t*1.19,UP*.048,n*.54,'ebcb65')
        chunk.rod(p+n*1.67-UP*.09,p-n*.84-UP*.09,.05,'5a5556',True)
        for side in (-1,1):
            toe=p+n*.69*side-UP*.035
            chord=r.p[i+int(along)*3]+r.n[i+int(along)*3]*.56*side-UP*.035
            chunk.rod(toe,chord,.055,'989997',True)
            f=r.p[fork]+r.n[fork]*side*.72-UP*.043
            chunk.rod(f-r.t[fork]*along*.86,f+r.t[fork]*along*.82-r.n[fork]*side*.21,.068,'777374',True)
        counts['turnouts']+=1

def section(r,start,end,counts,rng):
    if hasattr(r,'mine_land'):
        assert start==0 and end==len(r.x)-1
        return rails_mine.section(r,Chunk(np.round(r.p[end//2])),counts)
    sel=np.unique(np.r_[np.arange(start,end,4),end,start+np.flatnonzero(
        np.diff(r.draw[start:end+1])|np.diff(r.bridge[start:end+1])|np.diff(r.tunnel[start:end+1]))])
    seg=np.stack([sel[:-1],sel[1:]],axis=1)
    seg=seg[r.draw[seg[:,0]]]
    if not len(seg):return
    center=np.round(r.p[(start+end)//2])
    chunk=Chunk(center)
    p,n=r.p[seg],r.n[seg]
    for i,node in r.joins.items():
        if start<=i<=end:p[seg==i]=node
    def strip(profile,dyes,mask=None,cant=True):
        def at(pair):
            a,h=pair
            offsets=n if cant else n*[1.,1.,0.]
            v=p+offsets*a+UP*np.asarray(h)[...,None]
            return v if mask is None else v[mask]
        prev=at(profile[0])
        for node,dye in zip(profile[1:],dyes):
            curr=at(node)
            chunk.face(prev,curr,dye)
            prev=curr
    ground=~(r.bridge[seg[:,0]]|r.tunnel[seg[:,0]])
    # Roll the formation top into the DEM only outside bridges and tunnels.
    strip([(-2.6,r.soil[seg]),(-2.6,-.529),(2.6,-.529),(2.6,r.soil[seg])],
          ['8f7b5c','a79b7d','8f7b5c'],ground,False)
    strip([(-1.9,-.71),(-1.45,-.29),(1.45,-.29),(1.9,-.71)],
          ['aa9e89','b9ad9c' if r.main else 'a79882','aa9e89'])
    profile=[(-.067,-.155),(-.016,-.129),(-.016,-.05),(-.035,-.042),(-.035,0.),
             (.035,0.),(.035,-.042),(.016,-.05),(.016,-.129),(.067,-.155)]
    for k in [-.72,.72]:
        strip([(a+k,h) for a,h in profile],['686264','4f4b4c','4f4b4c','575355','b9bcc0','575355','4f4b4c','4f4b4c','686264'])
    ii=start+np.flatnonzero(r.ties[start:end]&r.draw[start:end])
    t,n,p=r.t[ii],r.n[ii],r.p[ii]
    u=norm(np.cross(t,n))
    concrete=r.bridge[ii]|r.tunnel[ii]|r.station[ii]
    shades=np.where(concrete[:,None],color('b9b4a8'),color('7a5a42'))
    shades[:,:3]*=rng.uniform(.91,1.07,(len(ii),1))
    offset=r.extend[ii,None]
    chunk.instance(0,p+n*offset*.5-UP*.265,t*.25,u*.21,n*(2.60+abs(offset)),shades)
    counts['sleepers']+=len(ii)
    counts['concrete']+=int(sum(concrete))
    counts['long']+=int(sum(abs(r.extend[ii])>.15))
    if not r.main:
        for k in ii[~concrete][::19]:
            foot=r.p[k]+r.n[k]*rng.choice([-1.39,1.39])+r.t[k]*.28-UP*.31
            for _ in range(5):
                chunk.rod(foot,foot+r.t[k]*rng.uniform(-.11,.11)+r.n[k]*rng.uniform(-.1,.1)+UP*rng.uniform(.13,.31),.026,'90934d',True)
    powergear(chunk,r,start,end,counts)
    turnouts(chunk,r,start,end,counts)
    return chunk

def mine_report(route,counts):
    report=dict(route.mine_report)
    report['posts']=counts['mine_posts']
    report['break_locations']=[route.sample(pair)[:,:2].round(3).tolist() for pair in rails_mine.BREAKS]
    (TARGET/'mine121.json').write_text(json.dumps(report,indent=1)+'\n',encoding='utf8')


def mine_only(D):
    route=next(r for r in zones(D/'城外/全图') if hasattr(r,'mine_land'))
    counts=Counter()
    chunk=section(route,0,len(route.x)-1,counts,None)
    rails_mine.update_page(TARGET,chunk)
    mine_report(route,counts)
    print(route.mine_report['route'],counts)


def bake(D):
    from scipy.ndimage import map_coordinates
    source=D/'城外/全图'
    routes=zones(source)
    views=shots(routes)
    (D.parent/'rail_views.json').write_text(json.dumps(views,ensure_ascii=False),'utf8')
    # Surveyed tracks and bridge limits follow the current design, but the
    # bottom skirt must meet the heightfield that the game actually loads.
    with (ROOT/'game/terrain/atlas/full.bin').open('rb') as f:
        dem=rails_mine.packet(f).reshape(2934,4668)
    data=np.rint((dem+200.)*50.).astype('<u2')
    counts=Counter()
    manifest=[]
    archive=None
    rng=np.random.default_rng(740)
    TARGET.mkdir(exist_ok=True,parents=True)
    REPORT.mkdir(exist_ok=True,parents=True)
    ar=-1
    lines=[]
    for r in routes:
        if hasattr(r,'sync'):
            np.savetxt(REPORT/'iron48.csv',r.sync,fmt='%.4f',delimiter=',',comments='',
                       header='x,y,old_height,new_height')
        r.poles,r.wires=powerline(r)
        z=map_coordinates(data,r.p[:,:2].T[::-1]/6-.5,order=1)/50.-200.
        r.soil=np.minimum(-.9,z-r.p[:,2]-1.)
        if r.index in (23,25):
            # The two approach skirts and mast footings border the new road
            # cut. Sample the outer toes on the live 1 m tile, not its centre.
            ids=np.flatnonzero(np.linalg.norm(r.p[:,:2]-[8106.,8302.],axis=1)<110.)
            with (ROOT/'game/terrain/atlas/10_10.bin').open('rb') as f:
                lift=rails_mine.packet(f).reshape(769,769)
            for side in (-2.85,2.85):
                q=(r.p[ids]+r.n[ids]*side)[:,:2].T[::-1]-3.
                h=map_coordinates(dem,q/6.,order=1)+map_coordinates(lift,q-7680.,order=1)
                r.soil[ids]=np.minimum(r.soil[ids],h-r.p[ids,2]-.6)
        for start in range(0,len(r.x)-1,288):
            end=min(len(r.x)-1,start+288)
            chunk=section(r,start,end,counts,rng)
            if chunk is None:continue
            if archive is None or archive.tell()>30_000_000:
                if archive:archive.close()
                ar+=1
                archive=(TARGET/f'line_{ar:02d}.bin').open('wb')
            manifest.append([*chunk.center[SWAP].tolist(),ar,*chunk.write(archive)])
        lines.append([r.index,r.name,round(r.length,3),round(np.diff(r.x)[r.draw[:-1]].sum(),3),len(r.switches),len(r.buffers),len(r.poles)])
    archive.close()
    for route in routes:
        if hasattr(route,'mine_land'):mine_report(route,counts)
    (TARGET/'lines.json').write_text(json.dumps(manifest,separators=(',',':')),'utf8')
    (REPORT/'lines.csv').write_text('feature,line,metres,unique_metres,turnouts,buffers,poles\n'+
        ''.join(','.join(map(str,row))+'\n' for row in lines),'utf8')
    print(counts,len(manifest),len(lines),sum(row[3] for row in lines))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('design',type=Path)
    parser.add_argument('--mine-only',action='store_true')
    args=parser.parse_args()
    (mine_only if args.mine_only else bake)(args.design)
