"""Bake #740 railway structures; track, sleepers and overhead wire come from rails.py.

    python tools/country/trainbridges.py MAP/城外/全图
"""
from __future__ import annotations
from collections import Counter
from functools import lru_cache
import json
from math import sin, cos, radians, pi, hypot, ceil, floor, tau, sqrt
from pathlib import Path
from random import Random
import struct
import sys
import zlib

import numpy as np
from PIL import Image
import shapely as sh
from rails import read_routes, owner
from scipy.spatial import cKDTree

OUT = Path(__file__).resolve().parents[2]/"game/terrain/trainbridges"
STONE, BEAM, PLATE, TRUSS, BOX, BOW = "石拱 梁 下承钢板梁 下承钢桁架 箱梁 系杆拱".split()
BED = -.695
SIDES = (-1, 1)
PALETTE = {
    "北岸线 北角冷库": ("8e9488","b1b5a6","4f6b5c"),
    "雪山线 铜栗停车线": ("8f9198","b3b5ba","56616b"),
    "旧城线 旧城货港支线": ("c0a27e","d9c3a1","7a4c36"),
    "海边线 半岛线 海边停车线": ("cdbc9b","e4d8bd","5f8f93"),
    "眠风环线": ("a9a294","ccc5b4","8c4a3c"),
    "跨海": ("e4ddcc","c9c1ae","f4f1e8"),
    "横贯线 南环线 小叶线 待避线": ("cfc8ba","d9d2c4","5f7f6d"),
}
COLORS = {k:v for names,v in PALETTE.items() for k in names.split()}


def read(D, key):
    return json.loads((D/(key+'.json')).read_bytes())


@lru_cache(None)
def south_road_ground():
    from snowedge import terrain
    from scipy.interpolate import RegularGridInterpolator
    x,y=np.arange(8060,8180),np.arange(8260,8330)
    return RegularGridInterpolator((x,y),terrain(x[:,None],y[None,:]))


def ground(x,y):
    u,v = x/6-.5,y/6-.5
    i,j = floor(u),floor(v)
    u,v = u-i,v-j
    return ((dem[j,i]*(1-u)+dem[j,i+1]*u)*(1-v) +
            (dem[j+1,i]*(1-u)+dem[j+1,i+1]*u)*v)/50-200


@lru_cache(None)
def pass_ground():
    # Near-mesh elevation includes the metre-scale residual, which can
    # overcut the 6 m DEM by more than 70 cm on the south-pass cliffs.
    from snowedge import terrain
    from scipy.interpolate import RegularGridInterpolator
    x,y=np.arange(10980,11431),np.arange(3310,4470)
    return RegularGridInterpolator((x,y),terrain(x[:,None],y[None,:]))


def ticks(a,b,n):
    return [a+(b-a)*i/n for i in range(n+1)]


def pairs(seq):
    return zip(seq,seq[1:])


@lru_cache(None)
def tint(c, scale=1):
    return ''.join('%02x'%min(255,round(k*scale)) for k in bytes.fromhex(c[:6]))


def stone(col):
    return col[:6]+'01'


class Surface:
    """Gather a palette of flat triangle colours before writing Godot buffers."""
    def __init__(self):
        self.xyz = []
        self.inks = []
        self.palette = {}

    def q(self,a,b,c,d,color):
        k = self.palette.setdefault(color,len(self.palette))
        self.xyz.extend((a,b,c,a,c,d))
        self.inks.append(k)

    def band(self,a,b,col):
        for i in range(len(a)):
            self.q(a[i-1],a[i],b[i],b[i-1],col)

    def block(self,a,b,col):
        self.band(a,b,col)
        self.q(*a,col)
        self.q(*b[::-1],col)

    def tube(self, x,y,z,r,h,col,n=16,r2=None):
        if r2 is None:r2=r
        def ring(a,t):
            return [(x+a*cos(tau*i/n),y+a*sin(tau*i/n),t) for i in range(n)]
        lo,hi=ring(r,z),ring(r2,h)
        self.band(lo,hi,col)
        for i in range(1,n-1,2):
            self.q(hi[0],hi[i],hi[i+1],hi[(i+2)%n],col)

    def pack(self):
        xyz = np.asarray(self.xyz,'<f4')[:,[0,2,1]]
        assert np.isfinite(xyz).all() and len(self.palette)<256
        table = b''.join(bytes.fromhex(c if len(c)>6 else c+'00') for c in self.palette)
        palette = np.frombuffer(table,'u1').reshape(-1,4).astype('<f4')/255
        colors = np.repeat(palette[self.inks],6,axis=0)
        raw = xyz.tobytes()+colors.tobytes()
        return len(raw),zlib.compress(raw,5),len(xyz)//3


def platform_zone(D):
    paths=[*D.parent.parent.glob('*/地图/地块.geojson'),*D.parent.glob('格子/*/地块.geojson')]
    parts=[sh.geometry.shape(g['geometry']) for p in sorted(paths)
           for g in json.loads(p.read_bytes())['features'] if g['properties'].get('kind')=='platform']
    zone=sh.union_all(parts).buffer(1.)
    sh.prepare(zone)
    return zone


def markers(D):
    files=sorted((D.parent/'格子').glob('*/小物件.geojson'))+[D.parent.parent/'长桥镇/地图/小物件.geojson']
    return [(g['properties']['kind'],g['geometry']['coordinates']) for p in files
            for g in json.loads(p.read_bytes())['features'] if g['properties']['kind'] in ('cctv','sospole')]


class Axis:
    def __init__(self, b, routes, rescue, devices):
        self.b=b
        self.key=b['编号']
        self.line=b['线']
        self.rng=Random(self.key)
        target=np.array([b['起点']]+[[x,y,h] for x,y,_,h,*_ in b['墩']]+[b['终点']])
        points=sh.points(target[:,:2])
        route=owner(routes,self.line,b['起点'],b['终点'])
        s=sh.line_locate_point(route.line,points)
        assert np.all(np.diff(s)>5),self.key
        self.route=route
        self.routes=routes
        self.s=s.tolist()
        self.extent=(s[0],s[-1])
        error=route.sample(s)-target
        self.audit={'id':self.key,'route':self.line,'piers':len(s)-2,
                    'spans':dict(Counter(q['样子'] for q in b['跨'])),
                    'max_xy':round(float(np.linalg.norm(error[:,:2],axis=1).max()),3),
                    'max_z':round(float(abs(error[:,2]).max()),3)}
        # The road runs obliquely under the western end. Use the same
        # chainage as rails.py and retain the original survey in the audit.
        if self.line=="横贯线" and abs(target[0,0]-8121.4)<.1 and abs(target[0,1]-8283.1)<.1:
            assert 5475.5 < s[0] < 5475.8
            self.audit["survey_start"]=target[0].tolist()
            self.s[0]=s[0]=5463.
            self.audit["start"]=route.sample(s[:1])[0].round(4).tolist()
        self.start=s[0]-8
        u=self.start+np.arange(ceil((s[-1]+8-self.start)*4)+2)*.25
        clamped=np.clip(u,0,route.length)
        points=route.sample(clamped)
        delta=route.sample(clamped+.48)-route.sample(clamped-.48)
        delta/=np.linalg.norm(delta[:,:2],axis=1)[:,None]
        points+=(u-clamped)[:,None]*delta
        self.rows=np.column_stack((points,delta[:,:2])).tolist()
        self.rescue=next((q for q in rescue if q['线']==self.line and b['从']<=q['起'] and b['到']>=q['止']),None)
        self.stone,self.rim,self.iron=COLORS['跨海' if self.rescue else self.line]
        self.extras=[]
        if self.rescue:
            r=self.rescue
            self.audit['rescue']=r['桥']
            locations=[]
            for k,xy in devices:
                t=route.dist(xy)
                if not s[0]<=t<=s[-1] or route.line.distance(sh.Point(xy))>=5:continue
                key={'cctv':'镜头','sospole':'求救电话'}[k]
                # Resolve the signed offset relative to the same smoothed track.
                for _ in range(3):
                    normal=np.array(self.point(t,1)[:2])-self.point(t)[:2]
                    shift=np.array(xy)-self.point(t)[:2]
                    y=float(shift@normal)
                    t+=shift@[normal[1],-normal[0]]
                assert np.linalg.norm(np.array(xy)-self.point(t,y)[:2])<.01
                self.extras.append((t,key,y))
                locations.append([k,*xy])
            self.audit['equipment']=locations
            assert all(sum(item[1]==k for item in self.extras)==r[k] for k in ('镜头','求救电话'))
            for ladder in r['下水梯']:
                t=route.line.project(sh.Point(ladder['x'],ladder['y']))
                assert s[0]<=t<=s[-1]
                self.extras.append((t,'下水梯',3.22))

    def point(self,s,y=0,h=0):
        u=(s-self.start)*4
        i=int(u)
        t=u-i
        a,b=self.rows[i],self.rows[i+1]
        return (a[0]+(b[0]-a[0])*t-y*(a[4]+(b[4]-a[4])*t),
                a[1]+(b[1]-a[1])*t+y*(a[3]+(b[3]-a[3])*t),
                a[2]+(b[2]-a[2])*t+h)


# The pre-widening width is retained for exact comparison against a previous bake.
PLATE_CLEAR = 5.2


class Span:
    def __init__(self,axis,i,main,detail):
        self.A,self.i,self.m,self.d=axis,i,main,detail
        self.p=axis.point
        self.a,self.b=axis.s[i:i+2]
        self.L=self.b-self.a
        spec=axis.b['跨'][i]
        self.shape=spec['样子']
        self.H=spec['轨面到底面']
        self.st,self.cap,self.fe=axis.stone,axis.rim,axis.iron
        self.shift=(PLATE_CLEAR-4.4)/2 if self.shape==PLATE else 0.
        self.width=3.36+self.shift if self.shape==PLATE else 2.95
        self.lowered={}
        self.spine=ticks(self.a,self.b,ceil(self.L/1.5))
        # An at-grade crossing can sit inside a mapped bridge span. Keep the
        # support underneath, but leave the actual road and its shoulders open.
        gates=level.query([self.p(t) for t in self.spine])[0]
        self.crossing=np.minimum(gates[1:],gates[:-1])<=6.
        if np.any(self.crossing):
            x,y,_=self.p(self.spine[gates.argmin()])
            axis.audit.setdefault('crossings',[]).append([i+1,round(x,2),round(y,2),self.shape])
        self.boarding={}
        for side in SIDES:
            run=np.array([self.p(t,2.66*side)[:2] for t in self.spine])
            hit=sh.contains_xy(platforms,*run.T)
            self.boarding[side]=hit[1:]|hit[:-1]
            if np.any(hit):
                x,y=run[hit.argmax()]
                axis.audit.setdefault('station',[]).append([i+1,side,round(x,2),round(y,2),self.shape])

    def strip(self,a,b,y0,y1,z0,z1,c,mesh=None):
        def end(t):
            return [self.p(t,y0,z0),self.p(t,y1,z0),self.p(t,y1,z1),self.p(t,y0,z1)]
        (mesh or self.m).block(end(a),end(b),c)

    def rod(self,u,v,r,c,mesh=None):
        # Square section; rotate the end faces to be normal to the web.
        x,y,z=u
        a,b,t=v
        dx,dy,dz=a-x,b-y,t-z
        length=hypot(dx,dz)
        if length<.001:return
        U,V=-r*dz/length,r*dx/length
        def end(x,y,z):
            return [self.p(x+U,y-r,z+V),self.p(x+U,y+r,z+V),
                    self.p(x-U,y+r,z-V),self.p(x-U,y-r,z-V)]
        (mesh or self.m).block(end(x,y,z),end(a,b,t),c)

    def deck(self):
        w=self.width
        h=self.H
        skew="survey_start" in self.A.audit and self.i==1
        def end(x):
            if skew:
                # The road shoulder passes under the outside flange. Taper
                # the fascia to the first span's depth, keep the full web.
                assert self.shape==BEAM and h==2.
                return [self.p(x,y,z) for y,z in ((-w,BED),(w,BED),(w,-h),(-2.,-h),
                                                  (-2.30,-1.2),(-w,-1.2))]
            if self.shape==BOX:
                return [self.p(x,y,z) for y,z in ((-w,BED),(w,BED),(w,-.99),(1.6,-h),(-1.6,-h),(-w,-.99))]
            bot=-1.50 if self.shape==STONE else -h
            return [self.p(x,y,z) for y,z in ((-w,BED),(w,BED),(w,bot),(-w,bot))]
        col={STONE:stone(self.st),PLATE:self.fe,TRUSS:self.fe,BOX:self.st,BOW:self.st}.get(self.shape,self.cap)
        rings=list(map(end,self.spine))
        for u,v in pairs(rings):self.m.band(u,v,col)
        for r in (rings[0],rings[-1]):
            if skew:
                self.m.q(r[0],r[1],r[4],r[5],col)
                self.m.q(*r[1:5],col)
                continue
            self.m.q(*r[:4],col)
            if len(r)==6:self.m.q(r[0],r[3],r[4],r[5],col)
        for side in SIDES:
            for occupied,(a,b) in zip(self.boarding[side],pairs(self.spine)):
                if occupied or self.crossing.any() and level.query(self.p((a+b)*.5))[0]<7:continue
                t=side*w
                if network.query(self.p((a+b)*.5,t))[0]<2.12:continue
                self.strip(a,b,t-side*.12,t+side*.033,BED-.15,BED+.052,
                           tint(self.cap,1.055),self.d)
        if self.shape==STONE:self.arch()
        if self.shape==PLATE:self.plates()
        if self.shape==TRUSS:self.truss()
        if self.shape==BOW:self.tie()
        self.rails()

    def arch(self):
        R=self.L*.5-1
        axis=(self.a+self.b)*.5
        h=-R-1.5
        # The exposed soffit follows a semicircle, with a .7 m radial band.
        for i,(u,v) in enumerate(pairs(ticks(0,pi,28))):
            def rim(t,side,r=R,w=2.50):
                return self.p(axis+r*cos(t),w*side,h+r*sin(t))
            self.m.q(rim(u,-1),rim(u,1),rim(v,1),rim(v,-1),tint(self.st,.82))
            for side in SIDES:
                self.m.q(rim(u,side),rim(v,side),self.p(axis+R*cos(v),side*2.5,-1.46),
                         self.p(axis+R*cos(u),side*2.5,-1.46),stone(self.st))
                col=tint(self.cap,1.08 if i in (13,14) else (.98,1.03,.96)[i%3])
                self.m.q(rim(u,side,R,2.535),rim(v,side,R,2.535),
                         rim(v,side,R+.7,2.535),rim(u,side,R+.7,2.535),col)
                self.d.q(rim(u,side,R,2.539),rim(u+.0018,side,R,2.539),
                         rim(u+.0018,side,R+.69,2.539),rim(u,side,R+.69,2.539),tint(self.st,.8))
        for a,b in ((self.a,self.a+1),(self.b-1,self.b)):
            self.strip(a,b,-2.5,2.5,h,-1.46,stone(self.st))

    def parallel(self):
        # Compare like elevations only. A track below a bridge is not an
        # adjacent running line. Interpolate between samples on both lines.
        u=np.array(ticks(self.a,self.b,ceil(self.L/.20)))
        centre=np.array([self.p(t) for t in u])
        across=np.array([self.p(t,1) for t in u])-centre
        result={s:float('inf') for s in SIDES}
        for r in self.A.routes:
            if r is self.A.route:continue
            if r.line.distance(sh.LineString(centre[:,:2]))>8:continue
            along=sh.line_locate_point(r.line,sh.points(centre[:,:2]))
            # Find the foot on the same interpolated curve as the rails.
            for _ in range(3):
                d=r.sample(along+.1)-r.sample(along-.1)
                along=np.clip(along+.2*((centre-r.sample(along))[:,:2]*d[:,:2]).sum(1)
                              /np.maximum((d[:,:2]**2).sum(1),1e-6),0.,r.length)
            delta=r.sample(along)-centre
            offset=(delta*across).sum(1)
            for s in SIDES:
                near=(s*offset>1e-5)&(abs(delta[:,2])<5.)
                if near.any():
                    result[s]=min(result[s],np.linalg.norm(delta[near,:2],axis=1).min())
        return result

    def plates(self):
        self.gaps=self.parallel() if self.shift else {}
        for s in SIDES:
            # A raised inside web across a turnout would obstruct the branch.
            points=[self.p(t,2.29*s) for t in ticks(self.a,self.b,ceil(self.L/.33))]
            gap=network.query(points)[0]
            if gap.min()<2:
                x,y,_=points[gap.argmin()]
                self.A.audit.setdefault('junctions',[]).append(
                    [self.i+1,s,round(x,2),round(y,2),round(float(gap.min()),2)])
            old=gap.min()<2 or np.any(self.boarding[s]) or self.crossing.any()
            self.lowered[s]='kept' if old else 'adjacent' if self.gaps.get(s,99.)<5.5-1.e-6 else ''
            if self.lowered[s]:
                for a,b in pairs(self.spine):
                    self.strip(a,b,(2.2+self.shift)*s,(2.5+self.shift)*s,-.89,-.71,self.fe)
                continue
            for a,b in pairs(self.spine):
                self.strip(a,b,(2.29+self.shift)*s,(2.41+self.shift)*s,-.81,1.07,self.fe)
                for t in (-.6,1.05):
                    self.strip(a,b,(2.2+self.shift)*s,(2.50+self.shift)*s,t-.042,t+.05,tint(self.fe,.81))
            for t in self.spine:
                self.strip(t-.045,t+.045,(2.245+self.shift)*s,(2.48+self.shift)*s,-.57,1.03,tint(self.fe,1.13),self.d)

    def truss(self):
        # Station spans carry their beams within the deck envelope. No upright
        # or free-standing crossbar is left across the boarding path.
        if any(np.any(v) for v in self.boarding.values()):
            for s in SIDES:
                for a,b in pairs(self.spine):
                    self.strip(a,b,2.05*s,2.62*s,-1.2,BED,tint(self.fe,.85))
            return
        pts=ticks(self.a,self.b,round(self.L/6))
        for t in pts:
            self.strip(t-.135,t+.135,-2.8,2.8,6.11,6.3,self.fe)
        for s in SIDES:
            y=s*2.66
            for i,(a,b) in enumerate(pairs(pts)):
                for t in (-.81,6.14):self.strip(a,b,y-.16,y+.16,t-.155,t+.16,self.fe)
                v,w=((-.69,6.2) if i%2 else (6.2,-.69))
                self.rod((a,y,v),(b,y,w),.104,self.fe)
            for t in pts:
                self.strip(t-.12,t+.12,y-.11,y+.11,-.72,6.13,self.fe)
                self.strip(t-.26,t+.26,y-.145,y+.145,5.75,6.31,tint(self.fe,.87),self.d)

    def tie(self):
        def crown(x):return -.68+.8*(x-self.a)*(self.b-x)/self.L
        for s in SIDES:
            y=2.86*s
            for a,b in pairs(ticks(self.a,self.b,48)):
                self.rod((a-.015,y,crown(a)),(b+.015,y,crown(b)),.26,self.fe)
            for t in np.arange(self.a+5,self.b-1,5):
                self.rod((t,y,-.68),(t,y,crown(t)),.055,tint(self.fe,.85))
            t=(self.a+self.b)/2
            self.strip(t-.49,t+.49,y+s*.11,y+s*.23,-1.47,-.49,'efba41')

    # At two diverging turnouts the widened last posts enter a neighbour's
    # swept envelope. On 58 it is the car end on its own return curve.
    END_INSETS={('铁49',1,2):(0.,.48),('铁50',20,10):(.44,0.),('铁58',1,16):(0.,.62)}
    # Only the splayed, earth-retaining side at these shared throats runs
    # under another track. Keep a full-height return on the free side.
    LOW_WINGS={('铁46',-1):(-1,),('铁73',-1):(-1,),('铁74',-1):SIDES,
               ('铁75',-1):(-1,),('铁106',1):(1,),('铁107',1):(-1,)}

    def rails(self):
        for side in SIDES:
            # Hold back the inner parapet at points and parallel passing loops.
            y=side*(3.295+self.shift if self.shape==PLATE else 2.60)
            run=[self.p((a+b)*.5,y) for a,b in pairs(self.spine)]
            open_side=(network.query(run)[0]>2.16)&~self.boarding[side]&~self.crossing
            parapet=self.shape==STONE
            rail='5c6a62' if self.shape==BEAM else self.fe
            for part,(ok,(a,b)) in enumerate(zip(open_side,pairs(self.spine))):
                if not ok:continue
                inset=None
                if side==1 and self.shift:
                    inset=self.END_INSETS.get((self.A.key,self.i+1,part))
                    if inset:
                        a+=inset[0]
                        b-=inset[1]
                        assert b-a>.5
                if parapet:
                    self.strip(a,b,y-.138,y+.138,BED,BED+.55,stone(self.st))
                    self.strip(a,b,y-.17,y+.17,BED+.5,BED+.55,self.cap,self.d)
                    if self.A.line=='雪山线':
                        self.strip(a,b,y-.16,y+.16,BED+.55,BED+.576,'f5f9ff',self.d)
                if any(a-.03<=x<=b+.03 and d*side>0 and k!='镜头' for x,k,d in self.A.extras):continue
                if self.shape!=STONE:
                    self.strip(a,b,y-.019,y+.019,BED+.55,BED+.59,rail,self.d)
                self.strip(a,b,y-.035,y+.035,BED+1.045,BED+1.10,rail,self.d)
                self.strip(a-.036,a+.036,y-.032,y+.032,BED+(.55 if parapet else 0),BED+1.08,rail,self.d)
                if inset:self.strip(b-.036,b+.036,y-.032,y+.032,BED,BED+1.08,rail,self.d)

    def pier(self):
        if self.i==0:return
        A=self.A
        px,py,angle,track,earth,*water=A.b['墩'][self.i-1]
        if A.key=='铁48':track=self.p(self.a)[2]
        low=earth
        c,s=cos(radians(angle)),sin(radians(angle))
        def pt(x,y,z):
            return px+c*x-s*y,py+s*x+c*y,z
        def rim(x,y,z):
            return [pt(-x,-y,z),pt(x,-y,z),pt(x,y,z),pt(-x,y,z)]
        def block(w,d,lo,hi,tint,topw=None,topd=None):
            self.m.block(rim(w/2,d/2,lo),rim((topw or w)/2,(topd or d)/2,hi),tint)
        prev=A.b['跨'][self.i-1]
        depths=[-self.H,-prev['轨面到底面']]
        types=[self.shape,prev['样子']]
        for i,kind in enumerate(types):
            if kind==STONE:
                depths[i]-=abs(A.s[self.i+(1 if i==0 else -1)]-self.a)*.5-1
        widen=PLATE in types and PLATE_CLEAR>4.4
        foot=min(earth,min(ground(*p[:2]) for p in rim(1.6,2.85,0)))-.64
        height=track-foot
        if STONE in types:
            spring=track+min(depths)
            base=min(foot,spring-.54)
            # The tall south-pass piers flare beyond the preliminary 3.2 x 5.7
            # footprint. Sample their actual sloping toe, including mid-edges.
            # Keep the surveyed spring and all bridge deck vertices unchanged.
            if A.line=="雪山线" and 10985 < px < 11425 and 3330 < py < 4456:
                for _ in range(4):
                    extra=(spring-base)/80
                    corners=rim(1+extra,2.5+extra,0)
                    edges=[(x,y) for a,b in pairs(corners+corners[:1])
                           for x,y in zip(ticks(a[0],b[0],40),ticks(a[1],b[1],40))]
                    clearance=float(pass_ground()(edges).min())-base
                    if clearance>=.20:break
                    base-=.64-clearance
            spread=(spring-base)/40
            block(2+spread,5+spread,base,spring+.11,stone(self.st),2,5)
            if abs(depths[0]-depths[1])>.05:
                block(2,5,spring-.08,track+max(depths)+.053,stone(self.st))
            if widen:
                top=track+max(depths)
                block(2.04,6.02,top-.23,top+.016,self.cap)
            for i in range(1+int(spring-base>25)*floor(max(0,spring-base-.7)/15)):
                z=spring-15*i
                w=2.39+(spring-z)/40
                block(w,w+3,z-.19,z+.14,self.cap)
                if A.line=='雪山线':
                    block(w-.012,w+2.988,z+.14,z+.218,'ebf0f4')
            if A.line in ('旧城线','旧城货港支线'):
                for j in range(int((spring-base)/2.2)):
                    z=A.rng.uniform(base,spring-.36)
                    x=A.rng.uniform(-.96,.42)
                    sign=A.rng.choice(SIDES)
                    def patch(u,h):return pt(x+u,sign*(2.512+(spring-z-h)/80),z+h)
                    self.d.q(patch(0,0),patch(.49,0),patch(.49,.25),patch(0,.25),
                             tint(self.st,A.rng.choice((.91,1.1))))
            if A.line=='北岸线':
                block(2+spread+.02,5+spread+.02,foot,low+.84,'779051')
            if A.line=='眠风环线' and px>23500 and py<9000:
                for side in SIDES:
                    for j in range(10):
                        u=.44*sin(.9*j)
                        length=A.rng.uniform(.75,2.46)
                        self.d.q(pt(u-.13,side*2.54,spring),pt(u+.13,side*2.54,spring),
                                 pt(u+.26,side*2.63,spring-length),pt(u+.12,side*2.63,spring-length),'819451')
        else:
            underside=track+min(depths)
            top=track+max(depths)
            bottom=underside-1.3
            r=1.3 if BOX in types or BOW in types else .9
            highway="survey_start" in A.audit and self.i==1
            if highway:
                perimeter=[pt(r*cos(a),r*sin(a),0)[:2] for a in ticks(0.,tau,80)]
                foot=min(foot,float(south_road_ground()(perimeter).min())-.72)
            self.m.tube(px,py,min(foot,bottom-.1),r,bottom+.06,self.st,n=20)
            if highway:
                # Keep the pier centre but shorten the near cantilever so
                # its low cap stays entirely outside the 6.31 m half-width.
                def shelf(hw,z):
                    return [pt(-hw,-1.42,z),pt(hw,-1.42,z),pt(hw,2.42,z),pt(-hw,2.42,z)]
                self.m.block(rim(r,r,bottom),shelf(1.28,underside-.1),self.st)
                self.m.block(shelf(1.33,underside-.23),shelf(1.33,underside+.016),self.cap)
            else:
                block(2*r,2*r,bottom,underside+.015,self.st,2.6,4.8)
                block(2.66,6.02 if widen else 4.87,underside-.23,underside+.016,self.cap)
            if top-underside>.04:
                half=.6 if depths[0]>depths[1] else -.6
                lo,hi=half-.58,half+.58
                far=3. if widen else 2.37
                near=-1.36 if highway else -far
                def toe(z):return [pt(lo,near,z),pt(hi,near,z),pt(hi,far,z),pt(lo,far,z)]
                self.m.block(toe(underside),toe(top+.04),self.st)
            if water and A.rescue:
                self.m.tube(px,py,foot,3.1,water[0]+1.5,self.cap,n=28)
                self.m.tube(px,py,water[0]+1.35,3.14,water[0]+1.5,self.st,n=28)
                self.d.tube(px,py,water[0]-.48,3.115,water[0]+.11,'688a71',n=24)
                for _ in range(31):
                    u=A.rng.uniform(0,tau)
                    z=water[0]+A.rng.uniform(-.32,.03)
                    self.d.tube(px+3.09*cos(u),py+3.09*sin(u),z,.075,z+.09,A.rng.choice(('e8cbb5','b1a799')),6,.026)
        if water:
            z=water[0]+.036
            r=3.19 if A.rescue else 1.05
            def ripple(i,R):
                a=i*tau/34
                return px+cos(a)*R,py+sin(a)*R,z
            for j in range(34):
                if A.rng.random()<.2:continue
                a=r+.095*sin(2*j)
                b=a+A.rng.uniform(.09,.32)
                self.d.q(ripple(j,a),ripple(j+.92,a),ripple(j+.92,b),ripple(j,b),'b8ede9'+'02')

    def head(self,x,sign):
        if level.query(self.p(x))[0]<=6.:return
        # At the snow station the surveyed DEM alone misses up to seven
        # metres of cut. Seat the return walls in the actual one-metre mesh
        # and omit the buried flare where it would cut through the platform.
        px,py,_=self.p(x)
        if ("survey_start" in self.A.audit and sign<0) or (
                self.A.line=="海边线" and 8085 < px < 8121 and 8300 < py < 8310):
            self.graded_head(x,sign,south_road_ground(),False)
            return
        if self.A.line=="雪山线" and 11360 < px < 11385 and 3320 < py < 3550:
            self.graded_head(x,sign,pass_ground(),True)
            return
        # Flared wing walls follow the approach slope, including cuttings.
        for side in SIDES:
            def row(d):
                k=x+sign*d
                w=side*(2.89+.4*d)
                def pair(t):
                    u,v,z=self.p(k,t)
                    land=ground(u,v)
                    top=(z+BED+.09)*(1-d/5)+(land+.016)*(d/5)
                    if self.shift and side in self.LOW_WINGS.get((self.A.key,sign),()):
                        top=min(top,z+BED-.025)
                    return (u,v,min(z-2.5,land-.23)),(u,v,top)
                a,b=pair(w-.17)
                c,d1=pair(w+.17)
                return a,b,d1,c
            self.m.block(row(0),row(5),stone(self.st))
        landing=[self.p(x,u) for u in (-2.75,0,2.75)]
        depth=max(self.H,2.4,max(z-ground(u,v)+.52 for u,v,z in landing))
        self.strip(x-.23,x+.23,-2.75,2.75,-depth,BED-.02,self.st)

    def graded_head(self,x,sign,surface,snow):
        def ground_at(s,r):
            u,v,_=self.p(s,r)
            return surface([[u,v]])[0]
        bank=min(ground_at(x+ds,r) for ds in (-.44,0,.44) for r in ticks(-3.25,3.25,20))
        deep=self.p(x)[2]-bank
        self.strip(x-.42,x+.42,-3.18,3.18,-max(deep+.66,self.H+.5),-self.H+.12,stone(self.st))
        if deep < 1.35:return
        # The steep return holds the whole embankment up to the crossing.
        # Keep it parallel to the rail bed so the bare vertical soil skirt
        # isn't exposed between two splayed wings.
        if deep > 3.:
            for side in SIDES:
                rows=[]
                for d in ticks(.18,7.72,18):
                    s=x+sign*d
                    bottom=min(ground_at(s,side*r) for r in (2.43,2.75,3.04))-.61
                    left,right=[self.p(s,side*r,-.51) for r in (2.43,3.04)]
                    rows.append([(*left[:2],bottom),(*right[:2],bottom),right,left])
                for a,b in pairs(rows):self.m.band(a,b,stone(self.st))
                for row in (rows[0],rows[-1]):self.m.q(*row,stone(self.st))
                to=x+sign*7.73
                self.strip(x,to,side*2.46,side*3.12,-.71,-.46,self.cap)
                if snow:self.strip(x,to,side*2.50,side*3.08,-.46,-.39,'ebf0f4')
            return
        # Both sides follow the slope. No coincident faces between slices.
        for side in SIDES:
            def collar(d):
                s=x+sign*d
                r=side*(2.9+.33*d)
                ends=[self.p(s,r+e) for e in (-.18,.18)]
                floor=min(ground_at(s,r+e) for e in (-.18,0,.18))
                y=max(floor-.08,(ends[0][2]+BED+.08)*(1.-d/5.)+(floor-.08)*d/5.)
                return [(u,v,floor-.68) for u,v,_ in ends]+[(u,v,y) for u,v,_ in ends[::-1]]
            sections=[collar(d) for d in ticks(.28,5.,12)]
            for a,b in pairs(sections):self.m.band(a,b,stone(self.st))
            for end in (sections[0],sections[-1]):self.m.q(*end,stone(self.st))

    def rescue(self):
        for t,k,y in self.A.extras:
            if not self.a<=t<self.b:continue
            if k!='下水梯':
                side=1 if y>0 else -1
                self.strip(t-.53,t+.53,2.55*side,y+.29*side,BED-.16,BED+.012,self.cap,self.d)
                for u in (t-.42,t+.42):
                    self.strip(u-.04,u+.04,2.42*side,y+.16*side,BED-.287,BED-.16,'66776b',self.d)
            if k=='镜头':
                self.strip(t-.069,t+.069,y-.069,y+.069,BED,2.44,'788580',self.d)
                self.strip(t-.275,t+.225,y-.155,y+.155,2.29,2.54,'d2d6d0',self.d)
                self.strip(t+.21,t+.246,y-.1,y+.1,2.33,2.49,'3e5157',self.d)
            elif k=='求救电话':
                self.strip(t-.068,t+.068,y-.074,y+.074,BED,.69,'656962',self.d)
                self.strip(t-.205,t+.205,y-.106,y+.106,.18,.78,'e3a033',self.d)
                self.strip(t-.134,t+.134,y+.095,y+.125,.29,.66,'495e64',self.d)
                for u in (t-.51,t+.51):
                    self.strip(u-.03,u+.03,2.58*side,y+.2*side,.33,.41,self.fe,self.d)
                    self.strip(u-.03,u+.03,y-.03,y+.03,BED,.4,self.fe,self.d)
            else:
                bottom=0.09-self.p(t)[2]
                for v in (-.37,.37):
                    self.strip(t+v-.045,t+v+.045,3.18,3.265,bottom,.45,'65736a',self.d)
                    for z in (BED,.32):
                        self.strip(t+v-.041,t+v+.041,2.65,3.255,z-.032,z+.05,'f2b342',self.d)
                for z in np.arange(bottom,BED,.31):
                    self.strip(t-.37,t+.37,3.19,3.26,z-.025,z+.025,'c0c6bc',self.d)
                self.strip(t-.42,t+.42,2.48,3.265,BED-.054,BED+.009,'efbb48',self.d)


def bake(D):
    global dem,network,platforms,level
    level=cKDTree([(q["x"],q["y"],q["轨面高"]) for q in read(D,"铁路高度")["铁路和道路交叉"] if "平交" in q["方式"]])
    platforms=platform_zone(D)
    dem=np.asarray(Image.open(D/'高度图_16位.png'))
    routes=read_routes(D)
    network=cKDTree(np.concatenate([r.sample(np.arange(0,r.length+.5,.5)) for r in routes]))
    source=read(D,'铁路桥')
    rescue=read(D,'跨海铁路救援')['跨海桥']
    devices=markers(D)
    axes=[Axis(b,routes,rescue,devices) for b in source['铁路桥']]
    assert "1798528540-ff74" in source["说明"]
    assert len(axes)==111 and sum(len(a.s)-2 for a in axes)==1196
    assert all(len(a.b['跨'])==len(a.s)-1 for a in axes)
    assert len({a.key for a in axes})==len(axes)
    assert Counter(q for a in axes for _,q,_ in a.extras)=={'下水梯':25,'镜头':53,'求救电话':29}
    data={'bridges':[],'pages':[],'version':'1798528540-ff74','clearance':read(D,'桥下太矮_等地图改')['处']}
    pages=data['pages']
    chunks=[bytearray()]
    shots={}
    def save(surface):
        n,packed,count=surface.pack()
        if len(chunks[-1])+len(packed)>=44000000:chunks.append(bytearray())
        meta=[len(chunks)-1,len(chunks[-1]),n,len(packed),count]
        chunks[-1].extend(packed)
        return meta
    for A in axes:
        data['bridges'].append(A.audit)
        main,detail=Surface(),Surface()
        first=0
        for i in range(len(A.s)-1):
            g=Span(A,i,main,detail)
            g.deck()
            g.pier()
            g.rescue()
            if i==0:g.head(g.a,-1)
            if i==len(A.s)-2:g.head(g.b,1)
            if g.shape in (BOW,TRUSS) or i==min(len(A.s)//2,len(A.s)-2):
                x=(g.a+g.b)*.5
                def sample(s,y=0,h=0):
                    X,Y,Z=g.p(s,y,h)
                    return [round(X,3),round(Z,3),round(Y,3)]
                shots[f'{A.key}_{i+1}']=[sample(max(A.s[0],x-24),49,5),sample(x,0,-2),
                                        sample(max(A.s[0],x-10),0,2.2),sample(min(A.s[-1],x+16),20,1.25)]
            if g.b-A.s[first]>=105 or i==len(A.s)-2:
                xyz=np.array(main.xyz)
                low,high=xyz.min(axis=0),xyz.max(axis=0)
                center=((low+high)/2)[[0,2,1]].round(3).tolist()
                radius=round(np.linalg.norm(high-low)/2+7,2)
                pages.append([A.key,center,radius,save(main),save(detail) if detail.xyz else None])
                main,detail=Surface(),Surface()
                first=i+1
    for p in pages:
        for page in p[3:]:
            if page is None:continue
            i,offset,size,packed,count=page
            raw=zlib.decompress(chunks[i][offset:offset+packed])
            assert size==len(raw)
            assert 28*count*3==size and np.isfinite(np.frombuffer(raw,'<f4')).all()
    OUT.mkdir(exist_ok=True,parents=True)
    for i,buf in enumerate(chunks):(OUT/f'train{i}.bin').write_bytes(buf)
    assert {k.split('_')[0] for k in shots} == {a.key for a in axes}
    data['shots']=shots
    for k in ('铁44_3','铁47_12'):
        shots[k][0][1]+=52
    shots['铁92_11']=[[25760,23.74,10314],[25760,23.51,10389],[25760,23.74,10350],[25746,22.81,10402]]
    (OUT/'index.json').write_bytes(json.dumps(data,ensure_ascii=False,separators=(',',':')).encode())
    print(len(axes),'bridges',sum(len(a.s)-1 for a in axes),'spans',len(pages),'pages',
          sum(row[3][4]+(row[4][4] if row[4] else 0) for row in pages),'triangles',list(map(len,chunks)),'bytes')


if __name__=='__main__':
    bake(Path(sys.argv[1]))
