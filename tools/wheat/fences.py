"""Maiqiu yard boundaries. Survey X/Y, ground Z in metres. Gates are shown open."""
from collections import Counter
from math import atan2, ceil, cos, hypot, pi, sin
from random import Random

import shapely as sh
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import nearest_points
from mesh import Frame, shade

OAK, TIMBER, IRON, BRASS = 'ad7948','875433','3e4d4b','d8a756'
STONE = ['bda884','cbb994','ceb998','baaa91','cbbd9c','dbc79b']


def _garages(objects,houses):
    # gdoor angles point into the house, unlike the tangential yard gate angles.
    for p,g in objects:
        if p['kind']!='gdoor':
            continue
        house,wall=min(houses,key=lambda row: row[1].distance(g))
        ring=sh.orient_polygons(wall.simplify(.056)).exterior
        edges=[LineString([a,b]) for a,b in zip(ring.coords,list(ring.coords)[1:]) if hypot(a[0]-b[0],a[1]-b[1])>2.]
        edge=min(edges,key=lambda line:line.distance(g))
        (x,y),(u,v)=edge.coords
        width=2.04 if house['id']==11058 else 3.08
        limit=width*.5+.078
        t=max(limit,min(edge.length-limit,edge.project(g)))
        yield house['id'],g,edge.interpolate(t),atan2(y-v,x-u),width


def garage_centres(objects,houses):
    return [(pt.x,pt.y) for _,_,pt,_,_ in _garages(objects,houses)]


def _garage(f,width):
    # Folding board doors with a row of glazed lights and iron strap hinges.
    w=width/2
    f.b(0,.119,1.113,width,.166,2.49,'5e4736')
    f.b(0,.131,2.429,width+.195,.277,.148,TIMBER)
    f.b(0,.15,2.537,width+.273,.33,.089,'cbaf8c')
    for s in (-1,1):
        f.b(s*(w+.031),.146,1.115,.116,.211,2.53,TIMBER)
        for i in range(7):
            x=s*(i+.5)*w/7
            c=shade('906241',1.+.05*sin(i*2.31))
            f.b(x,.222,1.095,w/7-.009,.041,2.49,c)
        for y in (.207,1.553,2.183):
            f.b(s*w*.5,.259,y,w-.014,.05,.106,'af8056')
        for i in range(3):
            x=s*(i+.51)*w/3
            f.b(x,.253,1.863,w/3-.049,.037,.423,'4e6665')
            f.b(x,.274,1.918,w/3-.089,.012,.266,'90aaa4')
        f.b(.05*s,.263,1.112,.081,.059,2.49,TIMBER)
        for y in (.273,1.493):
            f.b(s*w*.803,.287,y,w*.411,.021,.058,IRON)
        f.rod((s*.106,.302,.913),(s*.106,.302,1.157),.028,IRON)
        for h in (.936,1.128):
            f.rod((s*.106,.246,h),(s*.106,.302,h),.019,BRASS)


def _rect(f,x0,x1,y0,y1):
    return Polygon([f.at(x,y)[:2]for x,y in [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]])


def _gate_leaf(f,w,s,kind,c):
    # Local +x runs down a parked sliding panel or an inward-folded gate.
    metal=kind.startswith('cgate_i')
    for x in (.033,w-.033):
        f.b(x,0,.584,.066,.067,.98,c)
    for h in (.202,.895):
        f.b(w*.5,0,h,w,.066,.085,c)
    n=max(4,round(w/(.157 if metal else .137)))
    for j in range(n):
        x=(j+.5)*w/n
        h=1.025+.082*sin(pi*(j+.5)/n)
        if metal:
            f.b(x,0,h*.5+.058,.025,.026,h-.095,c)
            if j%2==0:
                f.rod((x,0,h-.012),(x,0,h+.059),.034,BRASS,.003,5)
        else:
            f.b(x,0,h*.5+.046,w/n-.023,.043,h-.116,shade(c,.987+.035*sin(j*2.1)))
            f.b(x,0,h-.005,w/n-.031,.03,.036,shade(c,1.12))
    if not metal:
        f.rod((.048,-.032*s,.197),(w-.048,-.032*s,.914),.049,c,n=4)
    for h in (.22,.876):
        f.b(w-.156,-.042*s,h,.274,.022,.04,IRON)
        f.ball(w-.267,-.059*s,h,.014,BRASS,n=5)


def _gate(f,z,half,kind,forbidden):
    sliding=kind.endswith('2')
    metal=kind.startswith('cgate_i')
    c=IRON if metal else ('4f8067' if kind.startswith('cgate_g') else OAK)
    h=1.23 if metal else 1.19
    for sign in (-1,1):
        x=sign*(half+.105)
        p=f.sub(x,0,z(*f.at(x,0)[:2])-f.h)
        p.b(0,0,h*.42,.176,.176,h*1.16,'c6b594' if metal else TIMBER,True)
        p.b(0,0,h+.023,.202,.201,.066,'e1cb9e' if metal else OAK)
        p.rod((0,0,h+.056),(0,0,h+.118),.096,'b49d78' if metal else TIMBER,.053,4)
        for height in [.264,.927]:
            p.b(0,-.094,height,.162,.021,.077,IRON)
            p.ball(0,-.112,height,.018,BRASS,n=5)
    if sliding:
        for x in (-half-.055,half+.055):
            f.b(x,.27,.058,.074,.077,.114,IRON)
        # Telescoping sections behind the fence, stacked on the roomier side.
        choices=[]
        for s in [-1,1]:
            for n in (1,2,3):
                span=half*2/n
                start=half+.022
                region=_rect(f,s*start,s*(start+span),.308,.47+.091*(n-1))
                penalty=forbidden.intersection(region).area
                choices.append((penalty,n,s,span))
        _,n,s,span=min(choices)
        for j in range(n):
            offset=.389+.091*j
            p=f.sub((half+.022)*s,offset,0,0 if s>0 else pi)
            heights=[z(*p.at(span*t/10,0)[:2]) for t in range(11)]
            q=p.sub(0,0,max(heights)-f.h)
            _gate_leaf(q,span,s,kind,c)
            for x in [.117,span-.117]:
                q.rod((x,-.038,.098),(x,.038,.098),.058,IRON,n=10)
                q.b(x,0,.153,.041,.047,.103,c)
            for i in range(10):
                bottom=min(heights[i:i+2])-max(heights)
                q.b((i+.5)*span/10,0,(bottom-.057)*.5,span/10,.076,.135-bottom,IRON)
    else:
        for s in (-1,1):
            if kind=='bgate' and s==1:
                continue
            width=half*(2 if kind=='bgate' else 1)-.026
            q=f.sub(s*(half+.097),.11,0,pi/2)
            base=max(z(*q.at(t*width/6,0)[:2])for t in range(7))
            _gate_leaf(q.sub(0,0,base-f.h),width,s,kind,c)
            q.rod((0,0,base-f.h+.142),(0,0,base-f.h+.99),.034,IRON)


def _wall(f,length,slope,h,r,rng):
    # The load-bearing core follows the grade. Both faces carry staggered
    # fieldstones with cut corners and a brighter upper bevel.
    def band(a,b,lo,hi,t,c,solid=False):
        ends=[(x,y,slope*x)for x,y in [(a,-t),(b,-t),(b,t),(a,t)]]
        top=[(x,y,z+hi)for x,y,z in ends]
        f.q(*top,c,solid)
        for j in range(4):
            x,y,z=ends[j-1];u,v,w=ends[j]
            f.q((x,y,z+lo),(u,v,w+lo),top[j],top[j-1],c,solid)
    band(0,length,-.168,h-.091,r-.017,'928267',True)
    for row in range(3):
        n=max(1,round(length/rng.uniform(.51,.76)))
        cuts=[0]+[length*(i+rng.uniform(-.26,.26))/n for i in range(1,n)]+[length]
        for left,right in zip(cuts,cuts[1:]):
            a=left+.009;b=right-.009
            lo=row*(h-.09)/3+.009 if row else -.103
            hi=(row+1)*(h-.09)/3-.008
            bevel=min(.043,(b-a)*.21)
            tone=rng.choice(STONE)
            for sign in [-1,1]:
                v=sign*(r+rng.uniform(-.005,.005))
                def p(x,y,z):return (x,y,z+slope*x)
                f.q(p(a,v,lo),p(b,v,lo),p(b,v,hi-bevel),p(a,v,hi-bevel),tone)
                f.q(p(a,v,hi-bevel),p(b,v,hi-bevel),p(b-bevel,sign*(r-.018),hi),p(a+bevel,sign*(r-.018),hi),shade(tone,1.09))
    n=max(1,round(length/.73))
    for j in range(n):
        band(length*j/n+.005,length*(j+1)/n-.005,h-.097,h,r+.016,rng.choice(['d6c5a5','dacaac','cebb96']))


def _pickets(f,length,slope,h,r,rng):
    for i in [0,length]:
        f.b(i,0,slope*i+h*.43,.101,.101,h*1.14,TIMBER,True)
        f.b(i,0,slope*i+h,.124,.126,.059,OAK)
    for y in [.26,.787]:
        f.rod((0,.028,y),(length,.028,y+slope*length),.057,TIMBER,n=4,solid=True)
    n=max(1,round(length/.20))
    for j in range(n):
        x=(j+.5)*length/n
        t=h+rng.uniform(-.045,.018)
        c=rng.choice(['a46e43','b37a49','be8a57','bb8350'])
        p=f.sub(x,-.019,slope*x)
        p.b(0,0,t*.46,.134,.051,t-.078,c)
        p.rod((0,0,t-.091),(0,0,t+.007),.071,c,.014,4)
        p.b(0,-.047,.785,.017,.008,.018,IRON)


def _hedge(f,length,slope,h,r,rng):
    # Long dark undergrowth, with lighter facets at the tips of the shoots.
    n=max(1,ceil(length/.34))
    outline=[(-.82,-.13),(-1,.53),(-.94,.83),(-.61,.97),(.1,1),(.69,.95),(.95,.82),(1,.48),(.83,-.13)]
    last=[]
    for i in range(n+1):
        x=i*length/n
        top=h*rng.uniform(.927,1.039)
        pts=[(x,r*v*rng.uniform(.91,1.033),slope*x+t*top)for v,t in outline]
        if last:
            for j in range(1,len(pts)):
                light=(1-abs(j-4.5)*.109)*rng.uniform(.95,1.05)
                f.q(last[j-1],pts[j-1],pts[j],last[j],shade('829740',light))
            for j in (2,4,6):
                a,b,c=pts[j]
                f.tri((a,b,c),(a-.14,b,c-.034),(a-.075,b+b*.18,c+.049),rng.choice(['97ad4f','70913b','8eab42']))
        if i in [0,n]:
            for j in range(2,len(pts)):
                f.tri(pts[0],pts[j-1],pts[j],'627e35')
        last=pts
    for s in [-1,1]:
        y=s*r*.79
        f.q((0,y,-.05),(length,y,slope*length-.05),(length,y,h+slope*length-.15),(0,y,h-.15),'567533',True)

def _moved(moves,kind,g,p,reason):
    if g.distance(p)>.005:
        moves.append({'kind':kind,'from':[g.x,g.y],'to':[round(p.x,3),round(p.y,3)],'reason':reason})


def _setback(line,hard,width):
    # Where the survey rounds to a sidewalk edge, retain the line and move
    # its centre just enough for the full thickness to stay on the garden side.
    if line.distance(hard)>=width:
        return line
    points=[]
    for x,y in line.segmentize(.68).coords:
        q=Point(x,y)
        if hard.distance(q)<width:
            edge=nearest_points(q,hard.boundary)[1]
            d=q.distance(edge)
            if d>.00001:
                ratio=(-1 if hard.contains(q) else 1)*(width+.007)/d
                x=edge.x+(x-edge.x)*ratio;y=edge.y+(y-edge.y)*ratio
        points.append((x,y))
    return LineString(points).simplify(.006)


def build(lines,objects,z,hard,houses,levels):
    counts=Counter()
    moves=[]
    rng=Random(71663)
    buildings=sh.union_all([g.buffer(0) for p,g in houses])
    obstacles=buildings.union(hard)
    entrances=[]
    for p,g in objects:
        tag=p['kind']
        if tag!='bgate' and not tag.startswith('cgate_'):
            continue
        counts[tag]+=1
        half=.6 if tag=='bgate' else 1.75*p['scale']
        f=Frame(g.x,g.y,z(g.x,g.y),p['angle'],'Fences')
        # Three back gates fall inside buildings or just on the walk. Keep the
        # tangent and shift only the line of the sill clear of these surfaces.
        if tag=='bgate':
            for v in [0]+[side*.05*i for i in range(1,19) for side in (1,-1)]:
                if not obstacles.intersects(_rect(f,-half-.22,half+.22,v-.115,v+.115)):
                    x,y,_=f.at(0,v)
                    _moved(moves,tag,g,Point(x,y),'clear wall or sidewalk')
                    f=Frame(x,y,z(x,y),p['angle'],'Fences')
                    break
        if tag!='bgate':
            # The returns of angled drives can be closer to the kerb than the
            # centre of the gate. Move both jambs together by the smallest step.
            for step in range(17):
                v=.025*step
                if not hard.intersects(_rect(f,-half-.218,half+.218,v-.142,v+.111)):
                    x,y,_=f.at(0,v)
                    _moved(moves,tag,g,Point(x,y),'jamb clear of sidewalk')
                    f=Frame(x,y,z(x,y),p['angle'],'Fences')
                    break
        door=_rect(f,-half,half,-.43,1.2)
        entrances.append((f,half,tag,door))
    openings=sh.union_all([v[3]for v in entrances])
    forbidden=obstacles.union(openings)
    for f,half,tag,door in entrances:
        _gate(f,z,half,tag,forbidden)
    for k,src,pt,a,width in _garages(objects,houses):
        counts['gdoor']+=1
        _moved(moves,'gdoor',src,pt,'garage jamb on exterior wall '+str(k))
        _garage(Frame(pt.x,pt.y,levels[k][0],a,'Fences#'+str(k)),width)

    for kind,fn in [('lowwall',_wall),('fence',_pickets),('hedge',_hedge)]:
        gap={'fence':.102,'hedge':.372,'lowwall':.168}[kind]
        avoid=openings.buffer(gap).union(buildings.buffer(gap*.7)).union(hard.buffer(gap-.009))
        for p,g in lines:
            if p['kind']!=kind:
                continue
            counts[kind]+=1
            for part in sh.get_parts(g):
                if part.geom_type!='LineString':continue
                path=_setback(part,hard,gap).difference(avoid)
                for piece in sh.get_parts(path):
                    if piece.geom_type!='LineString' or piece.length<.08:continue
                    xy=piece.segmentize(1.87).coords
                    for (x,y),(u,v) in zip(xy,list(xy)[1:]):
                        length=hypot(u-x,v-y)
                        if length<.064:continue
                        f=Frame(x,y,z(x,y),atan2(v-y,u-x),'Shrubs' if kind=='hedge' else 'Fences')
                        fn(f,length,(z(u,v)-f.h)/length,p['height'],p['thick']*.5,rng)
    return dict(counts,moves=moves)
