"""One straight grade per survey edge, shared by village walls and fences."""
from collections import defaultdict
from math import ceil, hypot
import numpy as np
import shapely as sh
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, hstack, vstack
from mesh import Frame, collision, shade


def _corners(line):
    # Retain the two gate jambs. Simplify only the interior of each joined run.
    c = list(line.simplify(.06).coords)
    ring = c[0] == c[-1]
    if ring:
        c.pop()
    while len(c) > (3 if ring else 2):
        short = next((i for i in range(0 if ring else 1, len(c))
                      if hypot(c[i][0]-c[i-1][0], c[i][1]-c[i-1][1]) < .7), None)
        if short is None:
            break
        if not ring and short == 1:
            del c[1]
        elif not ring and short == len(c)-1:
            del c[-2]
        else:
            c[short-1] = tuple((a+b)/2 for a,b in zip(c[short-1], c[short]))
            del c[short]
    if ring:
        c.append(c[0])
    return np.asarray(c, dtype=float)


def _lowest(nodes, s, ground, ring):
    # Minimise the area beneath the fence, using the exact shared corner
    # elevations as unknowns. A straight downhill run needs no solver.
    if np.ptp(ground) < .015:
        return np.full(len(nodes),ground.max())
    h = np.interp(nodes, s, ground)
    if np.all(np.interp(s,nodes,h) >= ground-1e-6):
        return h
    k = np.clip(np.searchsorted(nodes, s, side='right')-1, 0, len(nodes)-2)
    w = (s-nodes[k])/(nodes[k+1]-nodes[k])
    n = len(nodes) - int(ring)
    mat = csr_matrix((np.column_stack((1-w,w)).ravel(),
                      np.column_stack((k,(k+1)%n)).ravel(),np.arange(0,2*len(s)+1,2)),
                     shape=(len(s),n))
    span = np.diff(nodes)
    cost = np.r_[span,0.] + np.r_[0.,span]
    if ring:
        cost[0] += cost[-1]
    # A central knoll can have many equally low tangent lines. A tiny
    # worst-gap penalty selects a level rail on symmetrical ground.
    constraints = vstack([hstack([-mat,csr_matrix((len(s),1))]),
                          hstack([mat,-np.ones((len(s),1))])])
    fit = linprog(np.r_[cost[:n],1e-5*s[-1]], A_ub=constraints,
                  b_ub=np.r_[-ground,ground], bounds=(None,None), method='highs')
    if not fit.success:
        raise ValueError('Could not fit yard grade: '+fit.message)
    return np.r_[fit.x[:-1],fit.x[0]] if ring else fit.x[:-1]


def profile(line, z, wall_top=None, scalar=False):
    """Return post locations, supported grade and (lowest ground, gap) per span."""
    c = _corners(line)
    if len(c)<2:
        return
    seg = np.linalg.norm(np.diff(c,axis=0),axis=1)
    if seg.min()<.7-1e-6:
        return
    edges = np.r_[0.,np.cumsum(seg)]
    stations = [0.]
    samples = [0.]
    # A terrain triangle changes slope at x, y or x+y grid crossings.
    for i,length in enumerate(seg):
        n = max(1,round(length/2.4))
        stations.extend(np.linspace(edges[i],edges[i+1],n+1)[1:])
        samples.extend(np.arange(edges[i],edges[i+1],.26))
        for a,b in zip((*c[i],sum(c[i])),(*c[i+1],sum(c[i+1]))):
            if abs(a-b)>.00001:
                cuts=np.arange(ceil(min(a,b)),max(a,b))
                samples.extend(edges[i]+(cuts-a)*length/(b-a))
    posts = np.array(stations)
    s = np.unique(np.r_[samples,posts]).clip(0,edges[-1])
    xy = lambda at: np.column_stack([np.interp(at,edges,axis) for axis in c.T])
    q = xy(s)
    ground = np.array([z(*pt) for pt in q]) if scalar else np.asarray(z(*q.T),float)
    support = ground if wall_top is None else np.fmax(ground,wall_top(*q.T))
    ring = line.is_closed
    nodes = edges
    while True:
        b = _lowest(nodes,s,support,ring)
        clear = np.interp(s,nodes,b)-support
        add = []
        # A slope break may only occur on a post in the offending run.
        bounds = np.searchsorted(s,nodes)
        for start,end in zip(bounds,bounds[1:]):
            worst = start+np.argmax(clear[start:end+1])
            if clear[worst] <= .75:
                continue
            keep = 1.5 if clear[worst]>1.4 else 4.6
            free = posts[(posts>=s[start]+keep)&(posts<=s[end]-keep)]
            if len(free):
                add.append(free[np.argmin(abs(free-s[worst]))])
        if not add:
            break
        nodes = np.sort(np.r_[nodes,add])
    floor = np.interp(posts,nodes,b)
    excess = np.interp(s,nodes,b)-ground
    cut = np.searchsorted(s,posts)
    panels = [(ground[i:j+1].min(),excess[i:j+1].max()) for i,j in zip(cut,cut[1:])]
    return xy(posts),floor,panels


def _beam(f,a,b,width,thick,tone):
    x,y,u = a
    dx,dy,h = b[0]-x,b[1]-y,b[2]-u
    l = hypot(dx,dy)
    wx,wy = -width*dy/l,width*dx/l
    bottom = [(x+dx*i+wx*j,y+dy*i+wy*j,u+h*i) for i,j in [(0,1),(1,1),(1,-1),(0,-1)]]
    top = [(a,b,c+thick) for a,b,c in bottom]
    f.q(*reversed(top),shade(tone,1.08))
    f.q(*bottom,shade(tone,.82))
    for i in range(4):
        f.q(bottom[i],bottom[i-1],top[i-1],top[i],tone)


def plinth(a,b,lo,width,snow=False):
    f=Frame(key='Stone')
    x,y,z=a
    u,v,h=b
    w=width/hypot(u-x,v-y)
    dx,dy=(y-v)*w,(u-x)*w
    base=[(x+dx,y+dy,lo),(u+dx,v+dy,lo),(u-dx,v-dy,lo),(x-dx,y-dy,lo)]
    top=[(x,y,g+.025) for (x,y,_),g in zip(base,(z,h,h,z))]
    f.q(*reversed(top),'dce4ec' if snow else 'c7bba6',True)
    for i in range(4):
        f.q(base[i],base[i-1],top[i-1],top[i],'a7a9a9' if snow else 'a79781',True)


def _timber(xyz,h,tone,snow,woven):
    f=Frame(key='Timber')
    for x,y,g in xyz[:-1] if xyz[0]==xyz[-1] else xyz:
        f.b(x,y,g+h*.5-.088,.106,.106,h+.226,shade(tone,.85))
    for a,b in zip(xyz,xyz[1:]):
        x,y,z=a
        u,v,h2=b
        if woven:
            n=max(2,2*round(hypot(u-x,v-y)/1.16))
            dx,dy=(u-x)/n,(v-y)/n
            for i in range(n+1):
                p=(x+dx*i,y+dy*i,z+(h2-z)*i/n)
                if 0<i<n:
                    f.rod((*p[:2],p[2]-.13),(*p[:2],p[2]+h),.031,'775034',n=5)
                braid=[]
                for j in range(5):
                    off=.026*(-1)**(i+j)/hypot(dx,dy)
                    pt=(p[0]-dy*off,p[1]+dx*off,p[2]+.073*j+.061)
                    if i:
                        f.rod(last[j],pt,.022,'e6c28e' if j%2 else 'b58558',n=4)
                    braid.append(pt)
                last=braid
        else:
            for level,w,thick,t in ((.29,.025,.116,.9),(.60,.025,.115,.96),(h-.124,.044,.124,1.04)):
                _beam(f,(x,y,z+level),(u,v,h2+level),w,thick,shade(tone,t))
            if snow:
                _beam(Frame(key='Stone'),(x,y,z+h),(u,v,h2+h),.059,.046,'e6f0fa')
        collision.extend((((x,y,z-.2),(u,v,h2-.2),(u,v,h2+h)),((x,y,z-.2),(u,v,h2+h),(x,y,z+h))))


def courses(xyz, lows=None):
    """Level panels on the survey polyline. The foot is independent of the cap."""
    for i, (a,b) in enumerate(zip(xyz,xyz[1:])):
        dx,dy,dz=np.subtract(b,a)
        length=hypot(dx,dy)
        if length<.001:
            continue
        count=1
        if abs(dz)>=.03*length:
            count=max(round(length/(1.2 if abs(dz)>.15*length else 2.3)),ceil(abs(dz)/.35))
        bottom=min(a[2],b[2],lows[i] if lows is not None else a[2])-.32
        for j in range(count):
            start=j/count
            yield (a[0]+dx*start,a[1]+dy*start,a[2]+dz*(j+.5)/count), length/count, bottom, (dx/length,dy/length)


def _masonry(xyz,kind,h,r,tone,lows=None):
    f=Frame(key='Stone')
    if kind=='whitewall':
        section=[(-.2,-.26),(-.2,.22),(-.2,h-.15),(-.328,h-.16),(-.328,h-.088),
                 (0,h+.069),(.328,h-.088),(.328,h-.16),(.2,h-.15),(.2,.22),(.2,-.26)]
        colors=['a8a093','ede7d9','57483d','566975','637278','55666f','566975','57483d','ece7da','a8a093']
    elif kind=='mudwall':
        section=[(-r,-.37),(-r,.26),(-r*.8,h-.1),(-r*.5,h),(r*.5,h),(r*.8,h-.1),(r,.26),(r,-.37)]
        colors=[shade(tone,t) for t in (.82,.98,1.04,1.09,1.03,.97,.81)]
    else:
        section=[(-r,-.21),(-r,h-.077),(-.85*r,h),(.85*r,h),(r,h-.077),(r,-.21)]
        colors=[shade(tone,t) for t in (.86,1.01,1.09,.98,.89)]
    panels=list(courses(xyz,lows))
    ring=xyz[0][:2]==xyz[-1][:2]
    for i,((x,y,g),length,foot,(dx,dy)) in enumerate(panels):
        def end(distance,neighbor):
            nx,ny=-dy,dx
            if ring or 0<=neighbor<len(panels):
                u,v=panels[neighbor%len(panels)][3]
                den=1+dx*u+dy*v
                if den>.34:
                    nx,ny=(nx-v)/den,(ny+u)/den
            return [(x+dx*distance+nx*w,y+dy*distance+ny*w,
                     foot if j in (0,len(section)-1) else g+e)
                    for j,(w,e) in enumerate(section)]
        left,right=end(0,i-1),end(length,i+1)
        for j,col in enumerate(colors):
            f.q(left[j],right[j],right[j+1],left[j+1],col)
        # Exposed jambs and the higher end at a change of level.
        for row,neighbor in [(left,i-1),(right,i+1)]:
            if (ring or 0<=neighbor<len(panels)) and panels[neighbor%len(panels)][0][2]>=g-1e-6:
                continue
            for j in range(len(row)//2-1):
                f.q(row[j],row[j+1],row[-2-j],row[-1-j],colors[j])
            if len(row)%2:
                j=len(row)//2
                f.tri(row[j-1],row[j],row[j+1],colors[j])
        p,q=(x,y),(x+length*dx,y+length*dy)
        collision.extend((((*p,foot),(*q,foot),(*q,g+h)),((*p,foot),(*q,g+h),(*p,g+h))))


def joined(lines):
    # line_merge requires touching ends. No buffer or endpoint snapping across gates.
    for line in sh.get_parts(sh.line_merge(sh.MultiLineString(lines))):
        if line.length>=.7:
            yield line


class Batch:
    def __init__(self,D,topo,trees=None):
        self.trees=trees
        self.name,self.t=D.name,topo
        self.by_style=defaultdict(list)

    def add(self,g,p):
        kind=p['kind']
        if kind not in ('fence','lowwall','whitewall','mudwall','stonewall','wall2'):
            return False
        if self.name=='红岩村' and kind=='mudwall':
            kind='saggars'
        if self.name=='鹿鸣原' and kind in ('fence','whitewall') and g.centroid.x<26900:
            kind='woven'
        if g.length>.001:
            self.by_style[kind,p.get('height',1.09),p.get('thick',.46)].append(g)
        return True

    def build(self):
        from yards import OAK
        snow=self.name in ('雪山村庄','雪口驿','雪笠村')
        for (kind,h,w),lines in self.by_style.items():
            woven=kind=='woven'
            for line in joined(lines):
                result=profile(line,self.t.z,getattr(self.t,'wall_top',None))
                if result is None:
                    continue
                xy,floor,gaps=result
                xyz=[(float(x),float(y),float(z)) for (x,y),z in zip(xy,floor)]
                key=int(sum(map(abs,xy[0])))
                for a,b,(low,gap) in zip(xyz,xyz[1:],gaps):
                    if gap>.2 and kind in ('fence','woven','saggars'):
                        plinth(a,b,low-.20,.111 if woven else max(.111,w*.52),snow)
                if kind in ('fence','woven'):
                    _timber(xyz,.444 if woven else h,'775034' if woven else OAK[key%len(OAK)],snow,woven)
                elif kind=='saggars':
                    from reg_yard_lines import _saggars
                    from random import Random
                    for a,b in zip(xyz,xyz[1:]):
                        segment=sh.LineString([a[:2],b[:2]])
                        def z(x,y):
                            return a[2]+(b[2]-a[2])*hypot(x-a[0],y-a[1])/segment.length
                        _saggars(segment,dict(height=h,thick=w),z,self.trees,Random(key))
                else:
                    colors=('c79c6a','caa171','c59665','be9365','cfaa7a','cda172') if kind=='mudwall' else ('c2b39b','b08872','bcb39d')
                    _masonry(xyz,kind,h,w*.5,colors[key%len(colors)],[lo for lo,_ in gaps])
