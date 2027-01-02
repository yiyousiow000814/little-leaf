# works yards, freight yards and quays get their use: lorry bays, staff cars, goods on pallets, planted islands with a lamp; lanes stay free
import math,random
from collections import Counter
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union
from shapely import affinity
from shapely.strtree import STRtree
IND={'lorry','forklift','railcar','cont_r','cont_b','cont_w','gtruck','cranecar','logs','portcrane','flatcar','logpile'}
YD=[a for a in AR if a['k'] in('yard','asphalt','gravelc','court','sandlot','court_d','quay','concrete') and a['g'].area>2500]
B_=[b['g'] for b in BL];TB=STRtree(B_);P_=[Point(p[1:3]) for p in PT];TP=STRtree(P_);A_=[a['g'] for a in AR if a['g'].area<2400 or a['k'] in('parking','park','urban_g')];TA=STRtree(A_)
L_=[l['l'] for l in LN if l['k'] not in('contour','ridge')]+[r['l'] for r in W['rails']]+[t[1] for t in S['mk']];TL=STRtree(L_);H_=[u for u in S['w']+S['f']+[x for v in S['m'].values() for x in v]];TH=STRtree(H_)
R_=[r for r in RD if not r.get('gone')];TR=STRtree([r['l'] for r in R_]);done=Counter();spots=[]
CARS=['car_w','car_g','car_r','car_y','car_v','car','car2']
def _put(k,x,y,r,s=1): PT.append((k,x,y,r,s))
for a in YD:
    g=a['g'];ins=[p for p in (PT[int(i)] for i in TP.query(g,predicate='contains'))];n=sum(p[0] in IND for p in ins);bs=[int(i) for i in TB.query(g,predicate='intersects')]
    if n<2 or not bs: continue
    if any(BL[i].get('k') in('palace','temple','school','shrine','church') for i in bs): continue
    if any(q.get('k') in('palace','licence','school') and g.contains(Point(q['x'],q['y'])) for q in W['pois'] if isinstance(q,dict)): continue
    ob=[B_[i].buffer(4.5) for i in bs]+[Point(p[1:3]).buffer(7 if p[0] in('portcrane',) else 6 if p[0][:4]=='cont' or p[0] in IND else 3) for p in ins]+[A_[int(i)].buffer(1.5) for i in TA.query(g,predicate='intersects')]+[L_[int(i)].buffer(4) for i in TL.query(g,predicate='dwithin',distance=3)]+[H_[int(i)].buffer(2) for i in TH.query(g,predicate='dwithin',distance=2)]
    c=g.representative_point()
    for i in TR.query(g,predicate='dwithin',distance=1.5):        # the way in: from every road end or road beside the yard to the middle and to each house door
        r=R_[int(i)]
        if r['c'] in('path','steps'): continue
        q=min((Point(r['l'].coords[0]),Point(r['l'].coords[-1])),key=lambda q:q.distance(g))
        if q.distance(g)<2: ob+=[LineString([q,u]).buffer(4.5) for u in [c]+[B_[j].centroid for j in bs][:6]]
    F=g.buffer(-3).difference(unary_union(ob));
    if F.is_empty or F.area<120: continue
    e=max(zip((e_:=max((u for i in bs for u in getattr(B_[i],'geoms',[B_[i]])),key=lambda u:u.area).exterior.coords),e_[1:]),key=lambda e:math.dist(*e));an=math.atan2(e[1][1]-e[0][1],e[1][0]-e[0][0]);rnd=random.Random(int(g.area)+int(c.x))
    G=affinity.rotate(F,-an,origin=c,use_radians=True);W2=lambda x,y:(c.x+(x-c.x)*math.cos(an)-(y-c.y)*math.sin(an),c.y+(x-c.x)*math.sin(an)+(y-c.y)*math.cos(an))
    order=['L','I','C','P','I','P'];m=0;lim=min(26,max(2,int(g.area/900)));nc=0;miss=0
    while m<lim and miss<7 and not G.is_empty:
        t=order[(m+miss)%6];t='L' if t=='C' and nc>=3 else t;x0,y0,x1,y1=G.bounds;best=None
        if t=='L': nb=rnd.choice((6,5,4,3));w,h=nb*4.2,15
        elif t=='C': nb=rnd.choice((12,10,8,6));w,h=nb*2.7,5.6
        elif t=='P': nb=rnd.choice((4,3));w,h=nb*6.4,8.4
        else: w,h=rnd.choice(((16,5),(12,4.4),(9,4.4)))
        for tw,th in((w,h),(h,w)):
            E=G.buffer(.01)
            for _ in range(130):
                x=rnd.uniform(x0,x1);y=rnd.uniform(y0,y1);z=box(x-tw/2,y-th/2,x+tw/2,y+th/2)
                if E.contains(z):
                    s=z.distance(E.boundary)-(0 if t!='I' else 0)
                    if best is None or s<best[0]: best=(s,x,y,tw,th)
        if best is None: miss+=1;continue
        _,x,y,tw,th=best;v=tw<th;G=G.difference(box(x-tw/2,y-th/2,x+tw/2,y+th/2).buffer({'L':8,'C':6.5,'P':5,'I':5}[t]));m+=1;done[t]+=1;nc+=t=='C'
        ax=lambda u,q:W2(x+(q if v else u),y+(u if v else q));ro=an+(math.pi/2 if v else 0)
        if t in'LC':
            for i in range(nb+1): u=-w/2+i*w/nb;S['mk'].append(('e',LineString([ax(u,-h/2),ax(u,h/2)])))
            for i in range(nb):
                if rnd.random()<(.5 if t=='L' else .6): X,Y=ax(-w/2+(i+.5)*w/nb,rnd.uniform(-.3,.3));_put('lorry' if t=='L' else rnd.choice(CARS),X,Y,ro+math.pi/2+(math.pi if rnd.random()<.4 else 0))
        elif t=='P':
            for i in range(nb):
                for q in(-2.6,2.6):
                    X,Y=ax(-w/2+(i+.5)*w/nb,q);_put(rnd.choice(('palletrow','palletrow','crates')),X,Y,ro+rnd.uniform(-.04,.04))
        else:
            z=affinity.rotate(box(-w/2,-h/2,w/2,h/2).buffer(-1.6).buffer(1.6),ro,origin=(0,0),use_radians=True);X,Y=W2(x,y);AR.append(dict(k='pkisle',g=affinity.translate(z,X,Y),pri=max(1.84,(a.get('pri') or 1.5)+.05)))
            for u in([-w/3,0,w/3] if w>13 else [-w/4,w/4]): X,Y=ax(u,rnd.uniform(-.4,.4));_put('olive' if u else 'lamp',X,Y,rnd.random()*6,rnd.uniform(.8,1.05) if u else 1)
    if m: spots.append((round(c.x),round(c.y),m,a['k']))
print(done,len(spots),spots)

# a trail does not run through the freight yard: it ends at the yard's hut
r=RD[2333];Yg=[a['g'] for a in YD if a['g'].distance(Point(10033,5816))<9];z=unary_union(Yg)
if not z.is_empty:
    L=r['l'].difference(z);L=max(getattr(L,'geoms',[L]),key=lambda l:l.length);old=r['l'].intersection(z).buffer(2);r['l']=L
    S['f'][:]=[u for g in S['f'] for u in ([q for q in getattr(g.difference(old),'geoms',[g.difference(old)]) if q.area>4] if g.intersects(old) else [g])];print('trail',round(L.length))
