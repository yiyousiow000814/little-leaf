"""Maiqiu railways, level crossings and the Hukou pedestrian overpass.

XY follows the map, Z is elevation. Heights are to the running face of the
rail. Use the detailed centre lines for plan curvature and project longitudinal
profiles onto them, including the survey stations outside the terrain tile.
"""
import json
from math import atan2, ceil, hypot, sin
import numpy as np
from scipy.spatial import cKDTree
import shapely as sh
from shapely.geometry import Point, LineString, box, shape

from mesh import Frame, collision, shade

AREA = box(7050,8286,7722,8910)
IRON = '485555'
GREEN = '507367'
STONE = 'c9bda0'
IVORY = 'eadfca'
TIMBER = '875d44'
RED = 'c65036'


def features(files,key):
    for row in json.loads(files[key+'.geojson'])['features']:
        yield row['properties'],shape(row['geometry'])


def smooth(x):
    t = np.clip(x,0,1)
    return t*t*(3-2*t)


class Track:
    def __init__(self,name,axis,profile):
        self.name = name
        self.offsets = (-1.92,1.92) if profile[0]['股道']=='双线' else (0.,)
        self.width = self.offsets[-1]+1.94
        clipped = axis.intersection(AREA)
        # Both lines run monotonically east/west in this tile. Remove the
        # backtracking trace through the turnout, x=7444.6 -> 7452.4.
        pts = [clipped.coords[0]]
        direction = np.sign(clipped.coords[-1][0]-pts[0][0])
        for x,y in list(clipped.coords)[1:]:
            if direction*(x-pts[-1][0])>0:
                pts.append((x,y))
        self.axis = LineString(pts).simplify(.113)
        self.length = self.axis.length
        start = axis.project(Point(self.axis.coords[0]))
        end = axis.project(Point(self.axis.coords[-1]))
        levels = {}
        for seg in profile:
            for x,y,h in seg['线形']:
                p = Point(x,y)
                dist = axis.project(p)
                if dist<start:
                    t = dist-start
                elif dist>end:
                    t = self.length+dist-end
                else:
                    t = self.axis.project(p)
                levels[t] = h
        keys = sorted(levels)
        self.s = np.linspace(0,self.length,ceil(self.length/.24)+1)
        self.xy = sh.get_coordinates(sh.line_interpolate_point(self.axis,self.s))
        self.h = np.interp(self.s,keys,[levels[t] for t in keys])
        self.tree = cKDTree(self.xy)
        self.bridges = []
        self.crossings = []

    def loc(self,t):
        x,y = self.axis.interpolate(float(t)).coords[0]
        a,b = self.axis.interpolate(max(0.,float(t)-2.1)).coords[0]
        u,v = self.axis.interpolate(min(self.length,float(t)+2.1)).coords[0]
        return Frame(x,y,float(np.interp(t,self.s,self.h)),atan2(v-b,u-a))


def survey(files):
    data = json.loads(files['铁路高度.json'])
    tracks = []
    for p,axis in features(files,'铁路'):
        segments = [s for s in data['铁路分段'] if s['线']==p['name']]
        tracks.append(Track(p['name'],axis,segments))
    # Single line traverses both through tracks at grade. Follow the through
    # profile in the diamond and ease back onto its own profile on the exits.
    branch,main = sorted(tracks,key=lambda r:r.width)
    distance,idx = main.tree.query(branch.xy)
    branch.h += (main.h[idx]-branch.h)*(1-smooth((distance-2.8)/2.3))
    for p,g in features(files,'桥和隧道'):
        if p.get('on')!='rail' or p['kind']!='bridge':
            continue
        r = min(tracks,key=lambda a:a.axis.distance(g.centroid))
        r.bridges.append(tuple(sorted(r.axis.project(Point(g.coords[i])) for i in (0,-1))))
    # Each xbd starts with five centre samples followed by the skew board
    # outline. The paired road crossing has a second panel on the main line.
    for p,g in features(files,'线状物'):
        if p['kind']!='xbd':
            continue
        pts = [Point(v) for v in list(g.coords)[:5]]
        r = min(tracks,key=lambda a:a.axis.distance(pts[2]))
        a,b = sorted(r.axis.project(pts[i]) for i in (0,4))
        x,y = pts[2].coords[0]
        crossing = min(data['铁路和道路交叉'],key=lambda q:hypot(q['x']-x,q['y']-y))
        h = crossing['轨面高']
        r.crossings.append((a,b,h))
        delta = np.maximum(a-r.s,r.s-b)
        # At a shallow crossing let the road follow the rail rather than
        # introducing an abrupt grade break across a long strip of boards.
        center = r.axis.project(pts[2])
        correction = h-np.interp(center,r.s,r.h)
        r.h += correction*(1-smooth(delta/16.))
    return tracks


def corridor(files):
    return sh.union_all([r.axis.buffer(r.width+.42) for r in survey(files)])


def grade(files,xx,yy,surface):
    # Nearest formation wins between converging tracks. Cut and fill stop at
    # the abutments, leaving the stream bed and banks under the bridge intact.
    best = np.full(surface.shape,np.inf)
    original = surface.copy()
    for r in survey(files):
        x0,y0,x1,y1 = r.axis.bounds
        near = (xx>=x0-17)&(xx<=x1+17)&(yy>=y0-17)&(yy<=y1+17)
        dist,i = r.tree.query(np.column_stack((xx[near],yy[near])))
        t = r.s[i]
        edge = dist-r.width
        level = r.h[i]-.39
        deck = np.zeros_like(level)
        for a,b,_ in r.crossings:
            deck = np.maximum(deck,1-smooth(np.maximum(a-t,t-b)/1.32))
        level += .301*deck
        reach = np.clip(abs(original[near]-level)*1.31+1.62,2.1,7.7)
        # Ease the approaches to the adjacent pair of crossings over a longer
        # distance than an ordinary cut bank. This keeps the lane driveable.
        reach = np.maximum(reach,11.85*deck)
        blend = 1-smooth((edge-.07)/reach)
        for a,b in r.bridges:
            inner = np.minimum(t-a,b-t)
            # Shallow streams sometimes arrive with terrain above the soffit.
            # Recess only the terrain within the span, never fill a low bed.
            fade = smooth(inner/1.17)
            level += fade*(np.minimum(original[near],r.h[i]-1.26)-level)
        weight = np.where(edge < best[near],blend,0.)
        surface[near] = np.where(weight>0,original[near]+(level-original[near])*weight,surface[near])
        best[near] = np.minimum(best[near],edge)
    # Keep the footing of the one very close house intact at the edge of the cut.
    for p,g in features(files,'房子'):
        if p['kind']=='footbridge':
            continue
        a,b,c,d = g.bounds
        local = (xx>a-1.8)&(xx<c+1.8)&(yy>b-1.8)&(yy<d+1.8)&(best<8)
        if np.any(local):
            dist = sh.distance(sh.points(xx[local],yy[local]),g)
            surface[local] += (original[local]-surface[local])*(1-smooth((dist-.16)/1.08))


def band(f,a,b,y0,y1,z0,z1,c,solid=False):
    f.q(a.at(0,y0,z0),b.at(0,y0,z0),b.at(0,y1,z1),a.at(0,y1,z1),c,solid)


def bridge(r,lo,hi,z):
    a,b = r.loc(lo),r.loc(hi)
    w = r.width+.25
    f = Frame(key='RailBridge')
    band(f,a,b,-w,w,-.368,-.368,'9e977f',True)
    band(f,a,b,-w,w,-.984,-.984,IRON)
    n = ceil((hi-lo)/1.55)
    for sign in (-1,1):
        y = w*sign
        band(f,a,b,y,y,-.367,-.986,GREEN)
        for h in (-.972,-.412):
            f.rod(a.at(0,y,h),b.at(0,y,h),.076,IRON,n=5)
        for i in range(n+1):
            q = r.loc(lo+(hi-lo)*i/n)
            q.key = f.key
            q.b(0,y,-.676,.096,.161,.612,'648175')
            q.b(0,y,.19,.082,.083,1.158,IRON)
        for h in (.376,.782):
            f.rod(a.at(0,y,h),b.at(0,y,h),.042,GREEN,n=6)
    for end in (a,b):
        end.key = f.key
        foot = min(z(*end.at(0,u)[:2]) for u in (-w,0,w))-1.55
        height = max(.76,end.h-.63-foot)
        end.b(0,0,-.63-height*.5,.559,2*w,height,STONE,True)
        end.b(0,0,-.607,.791,2*w+.18,.343,IVORY)
        for s in (-1,1):
            end.b(0,w*s,-.34,.736,.41,.827,'b6ab94')


def railway(r):
    # Longitudinal watertight strips use common cross sections at all joins.
    f = Frame(key='RailFormation')
    marks = {s for s in np.linspace(0,r.length,ceil(r.length/2.31)+1)
             if not any(a-.09 < s < b+.09 for a,b,_ in r.crossings)}
    for a,b,h in r.crossings:
        marks.update(np.linspace(a,b,ceil((b-a)/.296)+1))
    for a,b in r.bridges:
        marks.update((a,b))
    stations = sorted(marks)
    a = r.loc(0)
    for lo,hi in zip(stations,stations[1:]):
        mid = (lo+hi)/2
        b = r.loc(hi)
        crossing = any(x<=mid<=y for x,y,h in r.crossings)
        w = r.width
        if crossing:
            # Planks lie just below the running faces, with room for flanges.
            for offset in r.offsets:
                for left,right in ((-1.922,-.795),(-.647,.647),(.795,1.922)):
                    band(f,a,b,left+offset,right+offset,-.009,-.009,
                         shade('ae825b',.88+.12*sin(11*mid)),True)
        else:
            band(f,a,b,-w+.42,w-.42,-.235,-.235,shade('877d70',.96+.067*sin(2*mid)),True)
            for sign in (-1,1):
                band(f,a,b,sign*(w-.42),sign*w,-.235,-.428,'988d78',True)
        for offset in r.offsets:
            for sign in (-1,1):
                y = offset+.755*sign
                band(f,a,b,y-.038,y+.038,0,0,'b3b4a9')
                for edge in (y-.038,y+.038):
                    band(f,a,b,edge,edge,-.156,0,'655a50')
        a = b
    # Dark hardwood and occasional newer replacement sleepers.
    n = 0
    for t in np.arange(.32,r.length,.702):
        if any(a-.131<t<b+.131 for a,b,h in r.crossings):
            continue
        q = r.loc(t)
        q.key = 'RailSleepers'
        for offset in r.offsets:
            q.b(0,offset,-.182,.224,2.624,.125,shade(TIMBER,.82+.088*sin(t*1.37)))
            n += 1
    return n


def barrier(p,g,z):
    x,y = g.coords[0]
    f = Frame(x,y,z(x,y),p['angle'],'RailGates')
    f.b(0,0,.591,.274,.286,1.389,IRON,True)
    f.b(0,0,.806,.342,.323,.61,'dfa442')
    f.rod((0,-.211,1.135),(0,.211,1.135),.139,IVORY,n=9)
    # Open gate, clear of the mapped traffic lane.
    length = 5.1*p['scale']
    for i in range(10):
        def tip(t):
            return (.315*length*t,0,1.135+.949*length*t)
        f.rod(tip(i/10),tip((i+1)/10),.079,RED if i%2 else IVORY,n=4)
    f.b(-.105,0,.932,.217,.257,.37,IRON)
    f.b(-.203,0,1.408,.126,.124,1.42,IRON)
    f.b(-.203,0,1.968,.602,.136,.312,IRON)
    for dx in (-.145,.145):
        for side in (-1,1):
            f.rod((dx-.203,0,1.968),(dx-.203,side*.096,1.968),.111,'802e27',n=8)


def railing(f,a,b,n):
    # Continuous handrail and low kick rail. The middle rail stops the player
    # without requiring separate collision triangles on every baluster.
    def point(t,h):
        x,y,z = (u+(v-u)*t for u,v in zip(a,b))
        return x,y,z+h
    for i in range(n+1):
        f.rod(point(i/n,0),point(i/n,1.154),.037,GREEN,n=5)
    for h,r,c in [(.096,.041,IRON),(.563,.035,GREEN),(1.153,.053,GREEN)]:
        f.rod(point(0,h),point(1,h),r,c,n=6)
    v = [f.at(*pt) for pt in (a,b,point(1,1.146),point(0,1.146))]
    collision.extend([(v[0],v[1],v[2]),(v[0],v[2],v[3])])


def stairs(p,g,z,deck):
    f = Frame(g.x,g.y,0,p['angle'],'BridgeStairs')
    start,end = -5.56,5.5
    bottom = z(*f.at(end,0)[:2])+.026
    step = (deck-bottom)/32
    width = 1.15
    run = .301
    for side in (-1,1):
        y = side*width
        for x in (-.45,.45):
            bed = z(*f.at(x,y)[:2])-.31
            cap = bottom+16*step
            f.b(x,.84*y,(cap+bed)/2,.23,.24,cap-bed,STONE,True)
        for lo,hi,h0,h1 in [(start,start+16*run,deck,deck-16*step),
                             (start+16*run,end-16*run,deck-16*step,deck-16*step),
                             (end-16*run,end,deck-16*step,bottom)]:
            railing(f,(lo,y,h0),(hi,y,h1),max(2,ceil((hi-lo)/.63)))
            f.q((lo,y,h0),(hi,y,h1),(hi,y,h1-.293),(lo,y,h0-.293),GREEN)
            f.rod((lo,y,h0-.278),(hi,y,h1-.278),.047,IRON,n=5)
            if side==1:
                # Walk on a continuous ramp just inside the tread noses.
                f.q((lo,-y,h0),(hi,-y,h1),(hi,y,h1),(lo,y,h0),STONE,True)
                f.q((lo,-y,h0-.257),(lo,y,h0-.257),(hi,y,h1-.257),(hi,-y,h1-.257),STONE)
    f.b(0,0,deck-16*step-.124,1.44,2*width,.248,STONE)
    for i in range(32):
        x = start+run*i if i<16 else end-run*(32-i)
        top = deck-step*i
        f.b(x+run/2,0,top-step/2,run+.003,2*width,step,STONE)
        f.b(x+run-.024,0,top+.004,.047,2*width,.008,'e9bc64' if i%16==0 else IVORY)
    return dict(x=g.x,y=g.y,steps=32,rise=step,base=bottom)


def lift(p,g,z,deck):
    # The survey yaw is along the shaft's long axis, facing away from the
    # deck. Both pairs of sliding panels face back towards the crosswalk.
    f = Frame(g.x,g.y,0,p['angle'],'BridgeLift')
    base = z(g.x,g.y)
    top = deck+2.56
    f.b(0,0,(base+top)/2-.175,2.406,2.405,top-base+.35,'94b0ae',True)
    f.b(0,0,top+.059,2.736,2.725,.155,GREEN)
    f.b(0,0,top+.16,2.544,2.544,.069,'dfe3e2')
    for side in (-1,1):
        for end in (-1,1):
            f.b(side*1.18,end*1.18,(base+top)/2,.155,.155,top-base+.067,IRON)
        for i in range(6):
            f.b(0,side*1.203,base+i*(top-base)/6,2.418,.082,.106,GREEN)
        f.b(0,side*1.205,(base+top)/2,.062,.078,top-base,GREEN)
    for h in (base,deck):
        f.b(-1.221,0,h+1.118,.083,1.986,2.254,GREEN)
        for side in (-1,1):
            f.b(-1.281,side*.407,h+1.033,.052,.797,2.059,'d8dbcc')
            f.b(-1.311,side*.407,h+1.476,.023,.489,.587,'739199')
        f.b(-1.305,1.01,h+1.068,.036,.159,.30,IRON)
        f.rod((-1.32,1.01,h+1.076),(-1.356,1.01,h+1.076),.046,'e9b860',n=8)
    return dict(x=g.x,y=g.y,base=base,roof=top+.195)


def overpass(p,level,objects,z):
    part = p['parts'][0]
    w,d = part['w'],part['d']
    f = Frame(part['x'],part['y'],0,part['angle'],'Footbridge')
    pavement = max(z(*f.at(x,y)[:2])+.07 for x in np.arange(-6.,6.01,.4) for y in (-1.6,0.,1.6))
    # Keep the bottom of the girders at least 5.20 m above the high side
    # of the crown. The main parapet should finish at the surveyed roof level.
    deck = max(level[-1]-1.2,pavement+5.20+.375)
    f.b(0,0,deck-.112,w,d,.224,part['color'].lstrip('#'),True)
    for side in (-1,1):
        y = side*(d/2-.064)
        f.b(0,y,deck-.219,w,.13,.31,GREEN)
        railing(f,(-9.43,y,deck),(9.43,y,deck),31)
        x = side*(w/2-.089)
        railing(f,(x,-1.524,deck),(x,1.524,deck),5)
        for y0 in (-1.11,1.11):
            x0 = side*10.638
            bed = z(*f.at(x0,y0)[:2])-.339
            f.b(x0,y0,(deck+bed)/2-.124,.432,.486,deck-bed-.248,STONE,True)
            f.b(x0,y0,deck-.462,.721,.604,.484,IVORY)
            f.b(x0,y0,bed+.594,.73,.631,1.186,'ada38d')
        f.b(side*10.638,0,deck-.27,1.096,2.801,.151,GREEN)
    stairs_meta = []
    lifts = []
    for obj,g in objects:
        if obj['kind']=='fbstair':
            stairs_meta.append(stairs(obj,g,z,deck))
        if obj['kind']=='fblift':
            lifts.append(lift(obj,g,z,deck))
    return dict(id=p['id'],deck=deck,clearance=deck-.375-pavement,stairs=stairs_meta,lifts=lifts)


def build(files,z,houses,levels,objects):
    tracks = survey(files)
    meta = dict(lines={},bridges=[],boards=[],gates=[],footbridges=[])
    for r in tracks:
        meta['lines'][r.name] = dict(length=r.length,tracks=len(r.offsets),sleepers=railway(r),
                                     max_grade=float(max(abs(np.gradient(r.h,r.s)))))
        for a,b in r.bridges:
            bridge(r,a,b,z)
            meta['bridges'].append([r.name,r.loc(a).at(0,0),r.loc(b).at(0,0)])
        for a,b,h in r.crossings:
            meta['boards'].append([r.name,r.loc((a+b)/2).at(0,0),b-a])
    for p,g in objects:
        if p['kind']=='boom':
            barrier(p,g,z)
            meta['gates'].append((g.x,g.y))
    for p,g in houses:
        if p['kind']=='footbridge':
            meta['footbridges'].append(overpass(p,levels[p['id']],objects,z))
    return meta
