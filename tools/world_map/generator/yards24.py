# big yards that lay almost empty are furnished for what they are: temple precincts, squares, works, a cinema, a hospital. exec'd by mend17.py on the finished world
import random as _r24
from shapely.geometry import Polygon,box,LineString,Point
from shapely.ops import unary_union,nearest_points
from shapely import STRtree
import shapely.affinity as _af
_n24=collections.Counter()
class Yard:
    def __init__(s,x,y,kinds,big=900):
        P=Point(x,y);A=[a for a in AR if a['k'] in kinds and a['g'].area>big and a['g'].distance(P)<3];s.a=min(A,key=lambda a:a['g'].area);s.g=s.a['g'];s.R=_r24.Random(int(x*7+y));s.used=[]
        r=s.g.minimum_rotated_rectangle.exterior.coords;e=max(((r[0],r[1]),(r[1],r[2])),key=lambda q:math.dist(*q));s.an=math.atan2(e[1][1]-e[0][1],e[1][0]-e[0][0])
        if abs(s.an)>math.pi/2: s.an-=math.copysign(math.pi,s.an)
        c=s.g.minimum_rotated_rectangle.centroid;s.c=(c.x,c.y);s.L=max(math.dist(r[0],r[1]),math.dist(r[1],r[2]))/2;s.W=min(math.dist(r[0],r[1]),math.dist(r[1],r[2]))/2
        z=s.g.buffer(25);s.B=[b for b in BL if b['g'].intersects(s.g)];s.solid=unary_union([b['g'].buffer(1) for b in s.B]+[r['l'].buffer(r['w']/2+.6) for r in RD if r['l'].intersects(z)]+[a['g'].buffer(.8) for a in AR if a is not s.a and a['g'].area<s.g.area*.6 and a['k'] not in('walk',) and a['g'].intersects(s.g)]+[Point(p[1],p[2]).buffer(1.3) for p in PT if p[0]!='grate' and s.g.contains(Point(p[1],p[2]))])
        s.free=s.g.buffer(-1.4).difference(s.solid)
    def T(s,u,v): c,q=math.cos(s.an),math.sin(s.an);return s.c[0]+u*c-v*q,s.c[1]+u*q+v*c
    def I(s,x,y): c,q=math.cos(s.an),math.sin(s.an);x-=s.c[0];y-=s.c[1];return x*c+y*q,-x*q+y*c
    def put(s,k,u,v,a=0,z=1.,r=1.2):
        x,y=s.T(u,v);p=Point(x,y).buffer(r)
        if not s.free.contains(p): return False
        s.free=s.free.difference(p);PT.append((k,x,y,a+s.an,z));_n24['things']+=1;return True
    def area(s,k,g,cut=True,**q):                         # g in world coordinates
        g=g.intersection(s.free) if cut else g;g=max(getattr(g,'geoms',[g]),key=lambda w:w.area) if not g.is_empty else g
        if g.is_empty or g.geom_type!='Polygon' or g.area<3: return None
        AR.append(dict(k=k,g=g,pri=q.pop('pri',3.3),**q));_n24['ground']+=1
        if q.get('solid',1): s.free=s.free.difference(g.buffer(.5))
        AR[-1].pop('solid',None);return g
    def path(s,pts,w=2.6):                                  # stone way; keeps things off it
        g=LineString(pts).buffer(w/2,cap_style=2,join_style=1).intersection(s.g).difference(unary_union([b['g'] for b in s.B]));AR.append(dict(k='pkwalk',g=g,pri=3.35));s.free=s.free.difference(g.buffer(.5));_n24['stone ways']+=1
    def edge(s,ks,step,inset=2.6,z=(.8,1.1),r=1.8,skip=0,rot=False):
        inset=max(inset,r+1.55);e=s.g.buffer(-inset);e=max(getattr(e,'geoms',[e]),key=lambda w:w.area).exterior;n=int(e.length//step)
        for i in range(n):
            if s.R.random()<skip: continue
            t=e.length*(i+.5)/n;p,q=e.interpolate(t),e.interpolate(t+.5);u,v=s.I(p.x,p.y);s.put(ks[i%len(ks)],u,v,(math.atan2(q.y-p.y,q.x-p.x)-s.an) if rot else s.R.uniform(0,6.28) if ks[i%len(ks)] in('rocks',) else 0,s.R.uniform(*z),r)
    def spots(s,k,n,r,seed=0):                              # free places of radius r, as far from each other as they come
        f=s.free.buffer(-r)
        if f.is_empty: return []
        x0,y0,x1,y1=f.bounds;c=[(x,y) for x,y in((s.R.uniform(x0,x1),s.R.uniform(y0,y1)) for _ in range(500)) if f.contains(Point(x,y))];o=[]
        while c and len(o)<n: q=max(c,key=lambda q:min([math.dist(q,w) for w in o],default=0)+s.R.random()*3);o.append(q);c=[w for w in c if math.dist(w,q)>2*r+1]
        return o
def _safe(f,*a,**k):
    n,m=len(PT),len(AR)
    try: f(*a,**k);_n24[f.__name__[1:]]+=1
    except Exception: import traceback;del PT[n:];del AR[m:];print('yards24',f.__name__,a,'failed',traceback.format_exc()[-300:],flush=True)
def _temple(x,y,tree='sakura'):
    s=Yard(x,y,('court','gravelc'));m=max(s.B,key=lambda b:b['g'].area)['g'];E=min([p for r in RD if r['l'].distance(s.g)<6 and r['c'] in('path','steps','trail','street','main','lane') for p in[nearest_points(s.g.exterior,Point(q[:2]))[0] for q in(r['l'].coords[0],r['l'].coords[-1])] if min(Point(q[:2]).distance(s.g) for q in(r['l'].coords[0],r['l'].coords[-1]))<8] or [nearest_points(s.g.exterior,m.centroid)[0]],key=lambda p:p.distance(m))
    c=m.centroid;d=nearest_points(m,E)[0];gu,gv=s.I(E.x,E.y);mu,mv=s.I(c.x,c.y)
    if abs(gv-mv)>abs(gu-mu): mid=[(gu,gv),(gu,(gv+mv)/2),(mu,(gv+mv)/2),(mu,mv)] if abs(gu-mu)>2 else [(gu,gv),(mu,mv)]
    else: mid=[(gu,gv),((gu+mu)/2,gv),((gu+mu)/2,mv),(mu,mv)] if abs(gv-mv)>2 else [(gu,gv),(mu,mv)]
    had=any(a['k']=='pkwalk' and a['g'].intersects(s.g) and a['g'].distance(m)<2.5 for a in AR);ax=LineString([s.T(*q) for q in mid])
    if not had: s.path(ax.coords,3.4)
    for b in s.B:
        if b['g'] is m or had or b['g'].distance(ax)<4: continue
        q=nearest_points(ax,b['g'].centroid)[0];s.path([(q.x,q.y),b['g'].centroid.coords[0]],1.8)
    for i in range(1,0 if had else int(ax.length//6)):                  # stone lanterns in pairs along the way
        p,q=ax.interpolate(i*6),ax.interpolate(i*6+.5);dx,dy=q.x-p.x,q.y-p.y;h=math.hypot(dx,dy) or 1
        for k in(-3.1,3.1): s.put('toro',*s.I(p.x-dy/h*k,p.y+dx/h*k),0,1,.6)
    p=ax.interpolate(min(9,ax.length*.3));s.put('taps',*s.I(p.x+5.5,p.y+1),0,1.3,1.6);fr=nearest_points(m,E)[0];u,v=s.I(fr.x,fr.y);s.put('omikuji',u+7,v+(2.4 if gv>mv else -2.4),0,1,1.3);s.put('bell',u-8,v+(3 if gv>mv else -3),0,1.4,1.8);s.put('stele',gu+4,gv+(-4 if gv>mv else 4),0,1,1.4)
    n=0
    for q in s.spots('raked',2 if s.g.area<9000 else 4,6.5 if s.g.area>4000 else 4.2):    # combed sand with rocks and moss
        w=9.5 if s.g.area>4000 else 5.5;g=_af.rotate(box(q[0]-w,q[1]-w*.62,q[0]+w,q[1]+w*.62),s.an,use_radians=True)
        if s.area('raked',g): n+=1
    for i in range((7 if s.g.area<9000 else 13) if s.g.area>4000 else 4):                    # islands of moss with a tree and a rock
        q=s.spots('moss',1,3.6)
        if not q: break
        g=blob24(*q[0],3.4,2.6,s.R);s.put(tree if i%3 else 'pine',*s.I(*q[0]),0,s.R.uniform(.8,1.1),2.4);AR.append(dict(k='moss',g=g,pri=3.3));PT.append(('rocks',q[0][0]+2.4,q[0][1]+1.3,s.R.uniform(0,6),.55))
    s.edge([tree,'bush','pine','bush'],7.5,2.8,(.75,1.),1.9,.12);[s.put('bench',*s.I(*q),0,1,1.2) for q in s.spots('bench',4,1.4)]
def blob24(x,y,a,b,R): f=[R.uniform(0,6.28) for _ in range(3)];return Polygon([(x+a*(1+.12*math.sin(2*t+f[0])+.08*math.sin(3*t+f[1]))*math.cos(t),y+b*(1+.12*math.sin(2*t+f[1])+.07*math.sin(5*t+f[2]))*math.sin(t)) for t in(i*math.pi/16 for i in range(32))])
def _square(x,y,tree,style):
    s=Yard(x,y,('plaza',));b=max(s.B,key=lambda b:b['g'].area) if s.B else None;c=b['g'].centroid if b is not None else s.g.centroid;r0=math.sqrt(b['g'].area/math.pi) if b is not None else 3
    inner=s.g.buffer(-.5)
    for i,(r1,w) in enumerate({'clock':((r0+4,1.1),(r0+11,.7),(r0+24,1.1)),'cloud':((r0+3,1.),(r0+13,.6),(r0+26,1.)),'small':((r0+3,.8),)}[style]):   # rings of darker stone laid in the paving
        g=c.buffer(r1+w).difference(c.buffer(r1)).intersection(inner)
        if not g.is_empty: AR.append(dict(k='pkwalk',g=g,pri=3.25));_n24['rings in the paving']+=1
    if style=='clock':                                     # twelve stones for the hours
        for h in range(12): t=h*math.pi/6;q=LineString([(c.x+(r0+12.4)*math.sin(t),c.y-(r0+12.4)*math.cos(t)),(c.x+(r0+(18 if h%3 else 23.4))*math.sin(t),c.y-(r0+(18 if h%3 else 23.4))*math.cos(t))]).buffer(.45 if h%3 else .75,cap_style=2).intersection(inner);AR.append(dict(k='pkwalk',g=q,pri=3.26))
    if style=='cloud':
        for h in range(8):                                 # curved beds like wind round the tower
            t=h*math.pi/4+.2;L=[(c.x+(r0+15+7*math.sin(j/9*math.pi)*.4+j*.75)*math.cos(t+j*.055),c.y+(r0+15+7*math.sin(j/9*math.pi)*.4+j*.75)*math.sin(t+j*.055)) for j in range(10)];g=LineString(L).buffer(1.25);k=s.area('park',g)
            if k is not None:
                for j in(2,5,8): PT.append(('flowerbed' if j==5 else 'bush',L[j][0],L[j][1],t+j*.055,.75))
    n=0;R1=r0+(29 if style!='small' else 7)
    for i in range(20 if style!='small' else 6):            # trees in a ring, a seat between every two
        t=(i+.5)*2*math.pi/(20 if style!='small' else 6);u,v=s.I(c.x+R1*math.cos(t),c.y+R1*math.sin(t));k=i%2 if style!='small' else 0
        if k==0: s.put(tree,u,v,0,.9,2)
        else: s.put('bench',u,v,t+math.pi/2-s.an,1.1,1.3)
    s.edge(['cafeset','planter','cafeset','rtable','flowerbed'],6.5,3.2,(.95,1.1),1.7,.25)
    for k,q in zip(('letterbox','mapboard','chess','well'),s.spots('x',4 if style!='small' else 2,1.6)): s.put(k,*s.I(*q),0,1,1.4)
def _cinema(x,y):
    s=Yard(x,y,('plaza',));b=max(s.B,key=lambda b:b['g'].area)['g'];x0,y0,x1,y1=b.bounds;g=s.g.bounds
    for i in range(5):                                       # film strip in the paving up to the door
        AR.append(dict(k='pkwalk',g=box(g[0]+3+i*5.2,y0+18,g[0]+6.4+i*5.2,y0+42).intersection(s.g),pri=3.25))
    for v in range(6): s.put('queue',*s.I(x0-3,y0+22+v*2.6),math.pi/2,1,.9)
    s.put('booth',*s.I(x0-5,y0+16),0,1,1.8);s.put('billboard',*s.I(x0-3,y0+8),math.pi/2-s.an,1,1.6);s.put('billboard',*s.I(x0-3,y1-9),math.pi/2-s.an,1,1.6)
    [s.put('vending',*s.I(x0-2.4,y1-16-i*1.6),math.pi/2-s.an,1,.7) for i in range(3)];s.edge(['ginkgo','planter','ginkgo','flowerbed'],7,3,(.8,1.),1.8,.05);s.put('stall',*s.I(g[0]+12,g[1]+12),0,1,2.4);[s.put('rtable',*s.I(g[0]+8+i*4.5,g[1]+18),0,1,1.5) for i in range(3)];[s.put('bench',*s.I(*q),0,1.1,1.3) for q in s.spots('b',7,1.8)]
def _works(x,y,kinds,rows,trees=('bush','round'),ways=()):          # stacks in straight rows where a yard has room, trees along the edge
    s=Yard(x,y,kinds)
    for w in ways:
        g=LineString([s.T(q[0]*s.L*.98,q[1]*s.W*.98) for q in w]).buffer(2.4,cap_style=2).intersection(s.free);AR.append(dict(k='asphalt',g=g,pri=2.9));s.free=s.free.difference(g.buffer(.6))
    done=[]
    for ks,n,m,du,dv in rows:
        best=None
        for u in range(int(-s.L)+4,int(s.L-du*n)-2,3):
            for v in range(int(-s.W)+4,int(s.W-dv*m)-2,3):
                q=Polygon([s.T(u-1.5,v-1.5),s.T(u+du*(n-1)+1.5,v-1.5),s.T(u+du*(n-1)+1.5,v+dv*(m-1)+1.5),s.T(u-1.5,v+dv*(m-1)+1.5)])
                if s.free.contains(q):
                    e=min(s.L-abs(u+du*(n-1)/2),s.W-abs(v+dv*(m-1)/2))-.35*min([math.dist((u+du*(n-1)/2,v),w) for w in done]+[60])
                    if best is None or e<best[0]: best=(e,u,v)
        if best is None: _n24['no room for a row']+=1;continue
        _,u,v=best;done.append((u+du*(n-1)/2,v))
        for i in range(n):
            for j in range(m): s.put(ks[(i+j)%len(ks)],u+i*du,v+j*dv,0,1,min(du,dv)*.42)
    s.edge(trees,8,2.6,(.7,.95),1.8,.15)
for r in RD:                                             # the stair ends at the gate of the precinct, not inside it
    if r['n']=='花瓣石阶':
        g=min((a for a in AR if a['k']=='court' and a['g'].contains(Point(21448,12330))),key=lambda a:a['g'].area)['g'];l=r['l'].difference(g);r['l']=max(getattr(l,'geoms',[l]),key=lambda q:q.length)
for q in((21448,12324,'sakura'),(22356,12488,'sakura'),(24300,6980,'maple'),(25580,11802,'pine'),(26880,8988,'pine'),(26320,9240,'pine'),(26470,9100,'maple'),(26228,11800,'maple'),(26226,11910,'pine')): _safe(_temple,*q)
_safe(_square,10125,10212,'round','clock');_safe(_square,14235,3128,'sakura','cloud');_safe(_square,9056,7132,'round','small');_safe(_cinema,25558,10525)
_safe(_works,9562,7482,('yard',),[(('bricks',),9,3,3.4,3.6),(('palletrow',),4,2,6.5,4.5),(('logs',),3,1,6,4),(('sacks','barrow'),4,1,3,3)])
_safe(_works,26400,10750,('yard',),[(('sacks',),6,2,4,4),(('barrel',),6,2,2.4,2.4),(('beamstack','cablereel'),4,1,7,4),(('gtruck',),3,1,9,5)],('round','bush','round'),ways=[((0,-1),(0,0)),((-.8,0),(.8,0))])
_safe(_works,3105,7521,('yard',),[(('logs2',),4,2,5,4),(('sacks',),4,1,3,3),(('handcart',),2,1,3.4,3)],('round',))
_safe(_works,9131,6732,('yard',),[(('bikerack',),3,1,5,3),(('bench',),4,1,5,3),(('planter',),6,1,4,3)],('round','flowerbed','bush'))
_safe(_works,24500,13450,('court',),[(('beamstack',),2,1,7,4),(('pipearm','cablereel'),2,1,5,4)],('round','bush'))
print('yards24',dict(_n24),flush=True)
