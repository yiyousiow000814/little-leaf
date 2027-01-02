# the places of the houses grow out of their yards: a drive with a mouth at the pavement, walls that end at it, a door with a path; loose bits of ground go to the yard beside them
import math,random,collections
import shapely
from shapely.geometry import Point,LineString,Polygon,MultiPolygon,box
from shapely.ops import unary_union,linemerge
from shapely.strtree import STRtree
_c=collections.Counter()
def _p(g): return [u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and not u.is_empty]
def _l(g): return [u for u in getattr(g,'geoms',[g]) if u.geom_type=='LineString' and u.length>.05]
def uu(L):
    L=[g for g in L if not g.is_empty]
    if not L: return Polygon()
    try: return unary_union(L)
    except Exception: return shapely.union_all([g.buffer(0) for g in L],grid_size=.01)
HARD=[g for m in S['m'] for g in S['m'][m]];MT=STRtree(HARD);WT=STRtree(S['w']);FT=STRtree(S['f']);bg=[b['g'] for b in BL];BT=STRtree(bg)
def clp(g,z):
    try: return shapely.clip_by_rect(g,*z.bounds)
    except Exception: return g.buffer(0).intersection(box(*z.bounds))
def near(T,G,z): return uu([clp(G[int(i)],z) for i in T.query(z,predicate='intersects')])
def clean(g,a=.3): return [u for u in _p(g.buffer(-.04).buffer(.04)) if u.area>a]
PAVED={'court','court_d','yard','sandlot','snowlot','raked','gravelc','asphalt','plaza','plaza_d','deck','terrace','slab'};GREEN={'garden','jgarden','green','lawn','park'}
YK=PAVED|GREEN|{'vegbed','moss','mossbed','flower','veg','farm'}
YI=[i for i,a in enumerate(AR) if a['k'] in YK];YG=[AR[i]['g'] for i in YI];YT=STRtree(YG);cutY=collections.defaultdict(list);addY=collections.defaultdict(list)
pts=[Point(p[1:3]) for p in PT];PTt=STRtree(pts);drop=set();mv={}
pads=[i for i,p in enumerate(PT) if p[0].startswith('cpad')]
WALL={'fence','hedge','lowwall','whitewall','mudwall','stonewall','adobewall','wall2','wall'};wi=[i for i,l in enumerate(LN) if l['k'] in WALL];LT=STRtree([LN[i]['l'] for i in wi])
D=[];newA=[];newP=[];GONEPADS=[]
def frame(p):
    c,s=math.cos(p[3]),math.sin(p[3]);return lambda x,y:(p[1]+c*x-s*y,p[2]+s*x+c*y)
def ride(F,x0,x1,step=.1):
    q=[F(x0+step*i,0) for i in range(int((x1-x0)/step)+1)];return q
SK={'a':['dvf','dvg','dvb','dvw','dvf','dvg'],'b':['dvc','dvc','dvb','dvd','dvc','dvw'],'c':['dvg','dvg','dvw','dvg','dve','dvw'],'d':['dvs','dvs','dvb','dvg','dvs','dvf'],'e':['dvp','dvp','dvs','dvp','dvg','dvp']}
for i in pads:
    p=PT[i];r=random.Random(int(p[1]*10)*7919+int(p[2]*10));F=frame(p);z=Point(p[1:3]).buffer(14)
    W_=near(WT,S['w'],z);M_=near(MT,HARD,z);B_=near(BT,bg,z);hard=uu([W_,M_]);ph=shapely.prepare(hard)
    # where the plot begins: first point behind the pavement on the way in, coming from the car
    xs=None
    for k in range(0,125):
        x=1.5-k*.1
        if hard.contains(Point(F(x,0))): xs=x;break
    if xs is None: xs=-3.2
    kx=None                                                   # the kerb: where the carriageway begins
    for k in range(0,150):
        x=xs+.3-k*.1
        if M_.contains(Point(F(x,0))): kx=x;break
    ps=[int(j) for j in PTt.query(Point(F(-4.5,0)).buffer(9),predicate='contains') if PT[int(j)][0] in('dropk',) or PT[int(j)][0].startswith('cway')]
    me=[j for j in ps if abs(math.sin(PT[j][3]-p[3]))<.05 and math.cos(PT[j][3]-p[3])>0 and abs(-(PT[j][1]-p[1])*math.sin(p[3])+(PT[j][2]-p[2])*math.cos(p[3]))<.35]
    drop|={j for j in me if PT[j][0].startswith('cway')}
    for j in me:
        if PT[j][0]=='dropk' and kx is not None: mv[j]=F(kx+.1+1.5,0)
    # a place between two streets, in nobody's yard, is no place to park
    back=Polygon([F(3.0,-1.6),F(4.3,-1.6),F(4.3,1.6),F(3.0,1.6)])
    if hard.intersection(back).area>1.2 or hard.intersection(Polygon([F(-1.5,-1.6),F(3,-1.6),F(3,1.6),F(-1.5,1.6)])).area>2.5:
        drop.add(i);drop|=set(me);[mv.pop(j,None) for j in me];GONEPADS.append((p[1],p[2]));_c['taken out: between two streets']+=1
        drop|={int(j) for j in PTt.query(Point(p[1:3]).buffer(.6),predicate='contains') if PT[int(j)][0].startswith('car')};continue
    h=1.5+.3*r.random();e=3.0+(.45*r.random());m=min(1.5,max(.5,(e-xs)*.3));f=.75
    side=lambda s:[F(xs-.9,s*(h+f)),F(xs,s*(h+f)),F(xs+m*.3,s*(h+f*.42)),F(xs+m*.65,s*(h+f*.12)),F(xs+m,s*h),F(e-.55,s*h),F(e-.16,s*(h-.16)),F(e,s*(h-.55))]
    g=Polygon(side(-1)+side(1)[::-1]).buffer(0).difference(B_)
    g=max(_p(g),key=lambda u:u.area) if _p(g) else None
    if g is None: continue
    D.append(dict(i=i,g=g,p=p,xs=xs,h=h,e=e,r=r,F=F,k=p[0][-1]));drop.add(i)
print('drives',len(D),dict(_c),flush=True)
DT=STRtree([d['g'] for d in D])
for n,d in enumerate(D):                                      # narrow strips between a drive and the house, the next drive or the pavement are paved with it
    g=d['g'];z=g.buffer(3);o=[D[int(j)]['g'] for j in DT.query(g,predicate='dwithin',distance=1.3) if int(j)!=n];B_=near(BT,bg,z);W_=uu([near(WT,S['w'],z),near(MT,HARD,z)]);U=uu([g,B_,W_]+o);c=U.buffer(.62,join_style=2).buffer(-.62,join_style=2).difference(uu([B_,W_]+[D[int(j)]['g'] for j in DT.query(g,predicate='dwithin',distance=1.3) if int(j)<n]))
    c=c.intersection(g.buffer(1.0,join_style=2));q=[u for u in _p(uu([g,c]).buffer(.02).buffer(-.02)) if u.intersects(g)];d['g2']=max(q,key=lambda u:u.area) if q else g;d['twin']=min([int(j) for j in DT.query(g,predicate='dwithin',distance=1.3)]+[n])
for n,d in enumerate(D):
    d['mat']=D[d['twin']].get('mat') or SK.get(d['k'],SK['c'])[d['r'].randrange(6)]
# yards: a paved yard simply runs on to the street, a green one is cut
for n,d in enumerate(D):
    g=d['g2'];pad=box(-3,-1.6,3,1.6);best=None
    for j in YT.query(g,predicate='dwithin',distance=.7):
        j=int(j);a=AR[YI[j]]
        if a['k'] in PAVED:
            s=YG[j].buffer(.7).intersection(g).area
            if s>max(2.6,.22*g.area) and (best is None or s>best[0]): best=(s,j)
    if best and AR[YI[best[1]]]['k'] in('court','court_d','yard','sandlot','snowlot'): addY[best[1]].append(g);d['yard']=best[1];_c['part of a paved yard']+=1
    for j in YT.query(g.buffer(.15),predicate='intersects'):
        if not(best and int(j)==best[1]): cutY[int(j)].append(g)
wc=collections.defaultdict(list)
for d in D:
    for j in LT.query(d['g2'].buffer(.45),predicate='intersects'): wc[wi[int(j)]].append(d['g2'].buffer(.42,join_style=2))
exec(open('/tmp/h/list154b.py').read())
