"""Village yard boundaries and rural utilities. Survey X/Y, ground Z in metres. Gates are shown open."""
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
        # Several narrow fronts have the entrance and garage side by side.
        # Keep the smaller bay fully on its wall and off the entrance trim.
        if house.get('door') and house['id'] in (12260,11302,12001,11365):
            door=edge.project(Point(house['door']))
            if edge.project(g)<door:
                width=min(width,door-1.11)
                t=min(door-.99-width*.5,edge.project(g))
            else:
                width=min(width,edge.length-door-1.11)
                t=max(door+.99+width*.5,edge.project(g))
            limit=width*.5+.078
            yield house['id'],g,edge.interpolate(max(limit,min(edge.length-limit,t))),atan2(y-v,x-u),width
            continue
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
    if kind=='fgate_o':
        return _field_gate(f,z,half,forbidden)
    sliding=kind.endswith('2')
    metal=kind.startswith('cgate_i')
    c=IRON if metal else {'cgate_g1':'e9e8d8','cgate_g2':'4f8067'}.get(kind,OAK)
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


def _wall(f,length,h,r,rng,foot,left=0.,right=0.,dressed=False):
    """A level cap and full courses to below the low side of the ground.
    left/right are mitre offsets per metre across the wall at a turn.
    """
    def point(x,y,z):
        cut=left if x<.001 else right if x>length-.001 else 0.
        return (x+y*cut,y,z)

    def band(a,b,lo,hi,t,c,solid=False):
        corners=[(a,-t),(b,-t),(b,t),(a,t)]
        top=[point(x,y,hi) for x,y in corners]
        f.q(*top,c,solid)
        for j,(x,y) in enumerate(corners):
            f.q(point(*corners[j-1],lo),point(x,y,lo),top[j],top[j-1],c,solid)

    bed=foot-f.h
    band(0,length,bed,h-.04,r-.016,'b5aa92' if dressed else '928267',True)
    pitch=(h-.09)/3
    for row in range(ceil((h-.09-bed)/pitch)):
        n=max(1,round(length/.67))
        cuts=[0]+[length*i/n for i in range(1,n)]+[length]
        if row%2 and length>.56:
            cuts=[0]+[length*(i+.5)/n for i in range(n)]+[length]
        hi=h-.098-row*pitch
        lo=max(bed,hi-pitch+.014)
        if hi-lo<.015:continue
        for k,(a,b) in enumerate(zip(cuts,cuts[1:])):
            if k:a+=.006
            if k<len(cuts)-2:b-=.006
            tone=rng.choice(['d2c6a8','c4b591','c4b591','b9ab8a'] if dressed else STONE)
            bevel=min(.014 if dressed else .024,(hi-lo)*.25)
            for sign in [-1,1]:
                v=sign*r
                mid=hi-bevel
                face=[point(a,v,lo),point(b,v,lo),point(b,v,mid),point(a,v,mid)]
                if sign>0:face.reverse()
                f.q(*face,tone)
                f.q(point(a,v,mid),point(b,v,mid),point(b,sign*(r-.016),hi),
                    point(a,sign*(r-.016),hi),tone if dressed else shade(tone,1.09))
                for x in (a,b):
                    f.q(point(x,v,lo),point(x,v,mid),point(x,sign*(r-.016),hi),
                        point(x,sign*(r-.016),lo),tone)
    if dressed:
        # Independent cut coping, 42 mm projection and 12 mm weathered
        # arris. Match the turn on both edges, including the underside.
        n=max(1,round(length/.78))
        for j in range(n):
            a=length*j/n+(.005 if j else 0)
            b=length*(j+1)/n-(.005 if j<n-1 else 0)
            col=rng.choice(['d8ccb0','d8ccb0','d5c9ad','daceb2'])
            def ring(width,z):
                return [point(x,y,z) for x,y in [(a,-width),(b,-width),(b,width),(a,width)]]
            low=ring(r+.042,h-.09)
            lip=ring(r+.042,h+.018)
            top=ring(r+.03,h+.03)
            f.q(*reversed(low),col)
            f.q(*top,col)
            for k in range(4):
                f.q(low[k-1],low[k],lip[k],lip[k-1],col)
                f.q(lip[k-1],lip[k],top[k],top[k-1],col)
        return
    n=max(1,round(length/.73))
    for j in range(n):
        band(length*j/n+(.004 if j else 0),length*(j+1)/n-(.004 if j<n-1 else 0),
             h-.09,h,r+.016,rng.choice(['d6c5a5','dacaac','cebb96']))


def stone_run(xyz,lows,h,r,rng,dressed=False):
    from fence_grade import courses
    panels=list(courses(xyz,lows))
    ring=xyz[0][:2]==xyz[-1][:2]
    for i,((x,y,base),length,foot,(dx,dy)) in enumerate(panels):
        def mitre(j):
            if not ring and not 0<=j<len(panels):return 0.
            u,v=panels[j%len(panels)][3]
            den=1+dx*u+dy*v
            return (dy*u-dx*v)/den if den>.34 else 0.
        frame=Frame(x,y,base,atan2(dy,dx),'Fences')
        _wall(frame,length,h,r,rng,foot,mitre(i-1),mitre(i+1),dressed)


def _pickets(f,length,slope,h,r,rng):
    for i in [0,length]:
        f.b(i,0,slope*i+h*.43,.101,.101,h*1.14,TIMBER,True)
        f.b(i,0,slope*i+h,.124,.126,.059,OAK)
    for y in [.26,.787]:
        f.rod((0,.028,y),(length,.028,y+slope*length),.057,TIMBER,n=4,solid=True)
    n=max(1,round(length/.20))
    for j in range(n):
        x=(j+.5)*length/n
        t=h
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

def _field_gate(f,z,half,forbidden):
    # The orchard entry has one long, open five-bar gate on a braced oak stile.
    width=2*half-.09
    for s in (-1,1):
        x=s*(half+.14)
        post=f.sub(x,0,z(*f.at(x,0)[:2])-f.h)
        post.b(0,0,.605,.229,.229,1.57,TIMBER,True)
        post.rod((0,0,1.386),(0,0,1.474),.158,OAK,.081,4)
        for h in (.25,1.093):
            post.b(0,0,h,.248,.252,.082,IRON)
            post.ball(0,-.128,h,.023,BRASS,n=5)
    options=[]
    for side in (-1,1):
        for s in (-1,1):
            leaf=f.sub(s*(half+.14),.137*side,0,side*pi/2)
            options.append((forbidden.intersection(_rect(leaf,0,width,-.1,.1)).area,leaf))
    leaf=min(options,key=lambda o:o[0])[1]
    base=max(z(*leaf.at(x*width/12,0)[:2])for x in range(13))
    q=leaf.sub(0,0,base-f.h)
    for t in (.06,width*.5,width-.06):
        q.b(t,0,.685,.115,.083,1.096,TIMBER,True)
    for j in range(5):
        q.b(width/2,.051,.219+.232*j,width,.05,.105 if j==4 else .079,OAK,True)
    q.rod((.026,-.051,.19),(width-.026,-.051,1.176),.062,'b58952',n=4)
    for h in (.25,1.093):
        q.b(.218,-.064,h,.447,.045,.07,IRON)
        q.ball(.375,-.094,h,.02,BRASS,n=6)


def _school_wall(f,length,slope,h,r,rng):
    # Limewashed panels, a stone plinth and a two-step cap.
    for lo,hi,t,c in [(-.19,.26,r+.025,'998671'),(.26,h-.123,r,'ddd2b8'),
                      (h-.123,h-.077,r+.014,'9b8060'),(h-.077,h,r+.04,'bd865e')]:
        for s in [-1,1]:
            f.q((0,s*t,lo),(length,s*t,slope*length+lo),
                (length,s*t,slope*length+hi),(0,s*t,hi),c,True)
        f.q((0,-t,hi),(length,-t,slope*length+hi),(length,t,slope*length+hi),(0,t,hi),c)
    for x in (0,length):
        f.b(x,0,slope*x+h*.45,.316,.343,h*1.12,'d0bd9f')
        f.b(x,0,slope*x+h+.042,.392,.414,.097,'ac7353')


def _wire(path,z,forbidden,hv):
    # Short spans follow hills. Match the wire ends to each crossarm even
    # when a pole has to step sideways off the pavement.
    posts=[]
    points=list(path.segmentize(65 if hv else 36).coords)
    h,w=(15.4,2.79) if hv else (7.38,1.26)
    for j,(x,y) in enumerate(points):
        a,b=points[max(0,j-1)]
        u,v=points[min(j+1,len(points)-1)]
        pole=Frame(x,y,z(x,y),atan2(v-b,u-a)+pi/2,'Fences')
        for i in range(41):
            p=pole.sub((1 if i%2 else -1)*((i+1)//2)*.46,0)
            if forbidden.distance(Point(p.x,p.y))>.45:
                break
        p.h=z(p.x,p.y)
        color='667673' if hv else TIMBER
        p.rod((0,0,-.39),(0,0,h+.24),.233 if hv else .153,color,.116 if hv else .083,8,True)
        p.b(0,0,.25,.52,.52,.79,'99968b')
        p.b(0,0,h,2*w+.37,.163,.152,color)
        for s in (-1,1):
            p.rod((0,0,h-w*.58),(s*w*.78,0,h),.064,color,n=5)
        tips=[]
        for s in (-1,0,1):
            top=h+(.398 if s else .816)
            p.rod((s*w,0,h),(s*w,0,top),.052,IRON,n=5)
            for m in range(3):
                p.rod((s*w,0,top-.079*m-.063),(s*w,0,top-.079*m),.108,'a8b8ae',.067,6)
            tips.append(p.at(s*w,0,top))
        if posts:
            for start,end in zip(posts,tips):
                last=start
                sag=.032*hypot(end[0]-start[0],end[1]-start[1])
                for n in range(1,13):
                    t=n/12
                    x,y,H=[a+(b-a)*t for a,b in zip(start,end)]
                    nxt=(x,y,H-4*sag*t*(1-t))
                    Frame(key='Fences').rod(last,nxt,.029 if hv else .021,'404d4c',n=4)
                    last=nxt
        posts=tips


def _channel(path,z,kind,r):
    # A shallow dark bed and raised banks, sampled across the slope too.
    colors=('8a9553','717b46','667447') if kind=='swale' else ('a89975','877e61','648a80')
    points=list(path.segmentize(.73).coords)
    last=[]
    f=Frame(key='Fences')
    for i,(x,y) in enumerate(points):
        a,b=points[max(0,i-1)]
        u,v=points[min(i+1,len(points)-1)]
        angle=atan2(v-b,u-a)
        row=[]
        for dx,dz in ((-1,.012),(-.81,.09),(-.49,.029),(0,.031),(.49,.029),(.81,.09),(1,.012)):
            px,py=x-r*dx*sin(angle),y+r*dx*cos(angle)
            row.append((px,py,z(px,py)+dz+(.012 if kind=='notch' else 0)))
        if last:
            for j in range(6):
                f.q(last[j],last[j+1],row[j+1],row[j],colors[min(j,5-j)])
        last=row


def _utilities(lines,z,forbidden,counts):
    # Brook centre lines already have water polygons. Rail crossings are in rail.py.
    widths={'drain':.69,'ditch':.55,'canal':1.16,'notch':.237,'swale':.493}
    for p,g in lines:
        kind=p['kind']
        if kind not in widths and kind not in ('hv','power','rope2'):
            continue
        counts[kind]+=1
        if kind in widths:
            g=g.difference(forbidden.buffer(widths[kind]))
        for path in sh.get_parts(g):
            if path.geom_type!='LineString' or path.length<.067:
                continue
            if kind in widths:
                _channel(path,z,kind,widths[kind])
            elif kind in ('hv','power'):
                _wire(path,z,forbidden,kind=='hv')
            else:
                _rope(path,z)


def _rope(path,z):
    # Ferry guide line between piers, paired drying lines beside the ropewalk.
    pier=path.length>60
    posts=[path.interpolate(i/(1 if pier else 5),normalized=True)for i in range(2 if pier else 6)]
    f=Frame(key='Fences')
    for i,p in enumerate(posts):
        h=z(p.x,p.y)+(2.68 if pier else 1.54)
        f.rod((p.x,p.y,z(p.x,p.y)-.96),(p.x,p.y,h+.18),.142,TIMBER,.113,9,True)
        for a in (-.092,0,.092):
            f.rod((p.x,p.y,h+a-.043),(p.x,p.y,h+a+.043),.146,'c79857',n=9)
        if i:
            last=(q.x,q.y,H)
            for j in range(1,25):
                t=j/24
                end=(q.x+(p.x-q.x)*t,q.y+(p.y-q.y)*t,H+(h-H)*t-t*(1-t)*(3.21 if pier else .91))
                f.rod(last,end,.058,'b88747' if j%2 else 'c39555',n=6)
                last=end
        q,H=p,h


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
        if tag not in ('bgate','fgate_o') and not tag.startswith('cgate_'):
            continue
        counts[tag]+=1
        half=.6 if tag=='bgate' else (1.95 if tag=='fgate_o' else 1.75)*p['scale']
        angle=p['angle']
        f=Frame(g.x,g.y,z(g.x,g.y),angle,'Fences')
        # Some surveys reverse the tangent. Keep the threshold, but fold
        # the leaves towards the yard instead of across the pavement.
        if (not tag.endswith('2') and hard.intersects(_rect(f,-half-.22,half+.22,.41,.95))
                and not hard.intersects(_rect(f,-half-.22,half+.22,-.95,-.41))):
            angle+=pi
            f=Frame(g.x,g.y,z(g.x,g.y),angle,'Fences')
        # Three back gates fall inside buildings or just on the walk. Keep the
        # tangent and shift only the line of the sill clear of these surfaces.
        if tag=='bgate':
            for v in [0]+[side*.05*i for i in range(1,19) for side in (1,-1)]:
                if not obstacles.intersects(_rect(f,-half-.22,half+.22,v-.133,v+.115)):
                    x,y,_=f.at(0,v)
                    _moved(moves,tag,g,Point(x,y),'clear wall or sidewalk')
                    f=Frame(x,y,z(x,y),angle,'Fences')
                    break
        if tag!='bgate':
            # The returns of angled drives can be closer to the kerb than the
            # centre of the gate. Move both jambs together by the smallest step.
            for step in range(17):
                v=.025*step
                if not hard.intersects(_rect(f,-half-.218,half+.218,v-.142,v+.111)):
                    x,y,_=f.at(0,v)
                    _moved(moves,tag,g,Point(x,y),'jamb clear of sidewalk')
                    f=Frame(x,y,z(x,y),angle,'Fences')
                    break
        if angle!=p['angle']:
            moves.append({'kind':tag,'from':[g.x,g.y],'to':[round(f.x,3),round(f.y,3)],
                          'reason':'turn leaves inward 180 degrees to clear pavement'})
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

    _utilities(lines,z,forbidden,counts)
    # The seven older villages also use the shared survey-edge grade.
    import sys
    from pathlib import Path
    town=str(Path(__file__).resolve().parents[1]/'town')
    if town not in sys.path:
        sys.path.append(town)
    import fence_grade
    for kind,fn in [('wall2',_school_wall),('lowwall',_wall),('fence',_pickets),('hedge',_hedge)]:
        gap={'wall2':.303,'fence':.102,'hedge':.372,'lowwall':.168}[kind]
        avoid=openings.buffer(gap).union(buildings.buffer(gap*.7)).union(hard.buffer(gap-.009))
        runs={}
        for p,g in lines:
            if p['kind']!=kind:
                continue
            counts[kind]+=1
            for part in sh.get_parts(g):
                if part.geom_type!='LineString':continue
                path=_setback(part,hard,gap).difference(avoid)
                for piece in sh.get_parts(path):
                    if piece.geom_type!='LineString' or piece.length<.08:continue
                    if kind!='hedge':
                        runs.setdefault((p.get('height',1.39),p.get('thick',.26)*.5),[]).append(piece)
                        continue
                    xy=piece.segmentize(1.87).coords
                    for (x,y),(u,v) in zip(xy,list(xy)[1:]):
                        length=hypot(u-x,v-y)
                        if length<.064:continue
                        f=Frame(x,y,z(x,y),atan2(v-y,u-x),'Shrubs' if kind=='hedge' else 'Fences')
                        fn(f,length,(z(u,v)-f.h)/length,p.get('height',1.39),p.get('thick',.26)*.5,rng)
        for (h,r),pieces in runs.items():
            for run in fence_grade.joined(pieces):
                fit=fence_grade.profile(run,z,getattr(z,'wall_top',None),scalar=True)
                if fit is None:
                    continue
                xy,grade,panels=fit
                if kind=='lowwall':
                    stone_run([(x,y,a) for (x,y),a in zip(xy,grade)],
                              [low for low,_ in panels],h,r,rng)
                    continue
                for i,(low,clear) in enumerate(panels):
                    x,y=xy[i]
                    u,v=xy[i+1]
                    a,b=grade[i:i+2]
                    length=hypot(u-x,v-y)
                    if clear>.2:
                        fence_grade.plinth((x,y,a),(u,v,b),low-.2,max(.111,r))
                    f=Frame(x,y,a,atan2(v-y,u-x),'Fences')
                    fn(f,length,(b-a)/length,h,r,rng)
    return dict(counts,moves=moves)
