"""Special regional line profiles for #740. Path coordinates are always retained."""
from math import atan2, ceil, cos, hypot, sin, tau
import shapely as sh

from mesh import Frame, collision, shade
from yards import _boundary, _path
from oasis_yards import _adobe

CLAY = ('a9775a','8f5f48','b98866','b07d5a','ab7354')


def _saggars(line,p,z,roads,rng):
    # Broad, low firing vessels. Shared bands close the spaces between neighbouring
    # stacks; only the last layer needs a hollow rim and a dark interior.
    f = Frame(key='Stone')
    n = max(1,round(line.length/.468))
    width = line.length/n
    r = p['thick']*.5
    points = [line.interpolate(i*width).coords[0] for i in range(n+1)]
    for i,((x,y),(u,v)) in enumerate(zip(points,points[1:])):
        l = hypot(u-x,v-y)
        if l<.016:
            continue
        a = atan2(v-y,u-x)
        X,Y = (x+u)*.5,(y+v)*.5
        g = z(X,Y)
        t = f.sub(X,Y,g,a)
        h = p['height']-rng.uniform(.005,.112)
        if rng.random()<.053:
            h -= .252
        # The three courses have different tapers. The sides stagger slightly in the sun.
        ring = [(-.499,0),(-.31,-.885),(.267,-.932),(.5,0),(.31,.899),(-.28,.914)]
        def pt(j,scale,height):
            a,b = ring[j]
            return a*l*scale,b*r*scale,height
        for j,(low,high) in enumerate(((-.27,h*.31),(h*.31,h*.644),(h*.644,h))):
            c = rng.choice(CLAY)
            for k in range(6):
                t.q(pt(k-1,.904,low),pt(k,.904,low),pt(k,1.064,high),pt(k-1,1.064,high),
                    shade(c,1. if k in (2,5) else .91))
        for k in range(6):
            t.q(pt(k-1,1.064,h),pt(k,1.064,h),pt(k,.796,h-.009),pt(k-1,.796,h-.009),shade(c,1.25))
            t.tri((0,0,h-.118),pt(k-1,.796,h-.009),pt(k,.796,h-.009),'684333')
        left,right = z(x,y),z(u,v)
        f.q((x,y,left-.346),(u,v,right-.346),(u,v,right+h-.172),(x,y,left+h-.172),'875338',True)
        if rng.random()<.119 and not len(roads.query(sh.Point(X,Y),predicate='dwithin',distance=.31)):
            side = rng.choice((-1,1))
            level = rng.choice((.295,.633,.963))*h
            for k in (-1,0,1):
                t.tri((-.025,.121*side,level),(.018,.156*side,level),
                      (.113*k,side*rng.uniform(.198,.259),level+rng.uniform(.075,.207)),'8e994b')


def _tiles(line,p,z,rng):
    # Plaster below a pitched row of smoke-grey barrel tiles.
    coords = _path(list(line.coords),1.95)
    f = Frame(key='Stone')
    last = None
    for i,(x,y) in enumerate(coords):
        a,b = coords[max(0,i-1)]
        u,v = coords[min(len(coords)-1,i+1)]
        angle = atan2(v-b,u-a)
        g = z(x,y)
        h = p.get('height',1.8)
        def pt(offset,height):
            return x-sin(angle)*offset,y+cos(angle)*offset,g+height
        row = [pt(-.2,-.284),pt(-.2,.227),pt(-.2,h-.15),pt(-.328,h-.161),
               pt(-.328,h-.088),pt(0,h+.069),pt(.328,h-.088),pt(.328,h-.161),
               pt(.2,h-.15),pt(.2,.227),pt(.2,-.284)]
        if last:
            roof = rng.choice(('65747a','55666f','536570'))
            for k,c in enumerate(('a8a093','ede7d9','57483d','566975',roof,roof,
                                  '566975','57483d','ece7da','a8a093')):
                f.q(last[k],row[k],row[k+1],last[k+1],c,k in (0,1))
        if not i or i==len(coords)-1:
            f.q(row[0],row[1],row[9],row[10],'a8a093')
            f.q(row[1],row[2],row[8],row[9],'ede7d9')
            f.tri(row[4],row[5],row[6],'65747a')
        last = row


def _tea(line,z,rng):
    f = Frame(key='Shrubs')
    coords = _path(list(line.simplify(.075).coords),2.53)
    prev = None
    base = rng.choice(('508147','5b8744','63953c','71993e','50874c'))
    for i,(x,y) in enumerate(coords):
        a,b = coords[max(0,i-1)]
        u,v = coords[min(len(coords)-1,i+1)]
        t = atan2(v-b,u-a)
        h = rng.uniform(.749,.881)
        def at(r,d):
            X,Y = x-r*sin(t),y+r*cos(t)
            return X,Y,z(X,Y)+d
        row = [at(-.31,-.137),at(-.593,h*.71),at(-.277,h),at(.269,h+.031),
               at(.611,h*.679),at(.299,-.137)]
        if prev:
            for j,s in enumerate((.76,.98,1.19,1.045,.798)):
                f.q(prev[j],row[j],row[j+1],prev[j+1],shade(base,s))
        if not i or i==len(coords)-1:
            f.q(row[0],row[1],row[4],row[5],shade(base,.76))
            f.q(row[1],row[2],row[3],row[4],base)
        prev = row


def _rope(line,z):
    f = Frame(key='Timber')
    prev = None
    for x,y in _path(list(line.coords),2.525):
        g = z(x,y)
        f.rod((x,y,g-.195),(x,y,g+1.06),.077,'816144',.058,n=6)
        if prev:
            a,b,h = prev
            for k in (.426,.92):
                mid = ((x+a)/2,(y+b)/2,(h+g)/2+k-.116)
                f.rod((a,b,h+k),mid,.029,'be9a66',n=5)
                f.rod(mid,(x,y,g+k),.029,'be9a66',n=5)
        prev = x,y,g


def special(D,line,p,topo,roads,rng):
    k = p['kind']
    if k=='mudwall':
        if D.name=='红岩村':
            _saggars(line,p,topo.z,roads,rng)
        else:
            _adobe(list(line.coords),p,topo.z,rng)
    elif k=='whitewall':
        _tiles(line,p,topo.z,rng)
    elif k in ('stonewall','wall2'):
        _boundary(_path(list(line.coords),1.75),
                  dict(kind='lowwall',thick=.46,height=1.09),topo.z,rng)
    elif k=='tea':
        _tea(line,topo.z,rng)
    elif k=='rope':
        _rope(line,topo.z)
    else:
        raise ValueError(k)
