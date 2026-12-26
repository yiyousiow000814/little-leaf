# look-out decks and the playground get their path; the yard of 旧城变电站 fills its fence and has a drive
import math
from shapely.strtree import STRtree
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union,nearest_points
_pp=lambda g,m=.05:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>m]
def _link(k,x,y,w):
    a=min((a for a in AR if a['k']==k),key=lambda a:a['g'].distance(Point(x,y)));g=a['g'];rs=[r for r in RD if not r.get('gone') and r['c'] in('path','trail','steps','ped') and r['l'].distance(g)<14];F=[u for u in S['f'] if u.distance(g)<14]
    r=min(rs,key=lambda r:r['l'].distance(g.centroid));c=g.centroid;p=nearest_points(c,r['l'])[1];d=c.distance(p);ux,uy=(c.x-p.x)/d,(c.y-p.y)/d;L=LineString([(p.x,p.y),(c.x,c.y)]);z=L.buffer(w/2,cap_style=2).difference(g)
    n=[u for u in F if u.intersects(z)];
    if n: u0=max(n,key=lambda u:u.intersection(z.buffer(1)).area);m=unary_union([u0,z]).buffer(1.1).buffer(-1.1).difference(g);S['f'][:]=[u for u in S['f'] if u is not u0]+_pp(m,.5)
    else: S['f']+=_pp(z,.5)
    PT[:]=[t for t in PT if not(t[0] in('oak','olive','round','tuft','bush','shrub','bench','blooms') and z.buffer(.7).contains(Point(t[1:3])))]
    print(k,(x,y),'path',r['c'],round(z.area,1),'joined',len(n))
_link('deck',6417,14844,2.4);_link('deck',7315,14857,2.4);_link('sandlot',8608,7353,2.4)
c=Point(9969,9639);a=min((a for a in AR if a['k']=='gravelc'),key=lambda a:a['g'].distance(c));f=[l for l in LN if l['k']=='fence' and l['l'].distance(a['g'])<2];print('fence',[(round(l['l'].length),[round(v) for v in l['l'].bounds]) for l in f],[round(v) for v in a['g'].bounds])
m=unary_union([g for v in S['m'].values() for g in v if g.distance(c)<40]);gt=Point(9957.4,9640);q=nearest_points(gt,m)[1];print('gate to road',round(gt.distance(q),1))
drv=Polygon([(9957.6,9636.4),(9957.6,9643.6),(q.x-.2,9645.2),(q.x-.2,9634.8)]).difference(m)
a['g']=max(_pp(unary_union([box(9957.4,9623.4,9982.6,9656.6),drv]).difference(m)),key=lambda u:u.area)
q=Point(8345.5,5614.5)
for k in('w','f'):
    o=[]
    for g in S[k]:
        if g.distance(q)<1.2:
            D=q.buffer(3.2);h=g.buffer(-1.2).buffer(1.25);print('nub',k,round(g.area,1),round(g.difference(h).intersection(D).area,1));g=unary_union([g.difference(D),h.intersection(D).intersection(g)]).buffer(.02).buffer(-.02);o+=_pp(g,.5)
        else: o.append(g)
    S[k][:]=o
PT[:]=[p for p in PT if not(p[0]=='bay' and math.dist(p[1:3],(25420.35,10765))<2)]
for x in [a for a in AR if a['k'] in('walk','gravelc','court') and a['g'].distance(q)<1]: print(x['k'],round(x['g'].area),[round(v) for v in x['g'].bounds])
from shapely.ops import linemerge
_ls=lambda g,m=.3:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='LineString' and q.length>m]
def _corner(x,y,R,roads,mat,pw=2.2,side=None):
    D=Point(x,y).buffer(R);mi=[g for g in S['m'][mat] if g.intersects(D)];M0=unary_union(mi);wi=[g for g in S['w'] if g.intersects(D)];W0=unary_union(wi)
    n=unary_union([r['l'].buffer(r['w']/2) for r in roads]).buffer(4).buffer(-4);E=D.buffer(-3)
    nm=unary_union([M0.difference(E),n.intersection(E.buffer(.5))]).buffer(1).buffer(-2).buffer(1).buffer(.03)
    H=unary_union([b['g'] for b in BL if b['g'].distance(D)<1]+[a['g'] for a in AR if a['k'] in('plaza','plaza_d') and a['g'].distance(D)<1]);nm=nm.difference(H) if not H.is_empty else nm
    p=nm.buffer(pw).intersection(E);nw=unary_union([W0.difference(E),p]).difference(unary_union([nm,H]+[g for m,v in S['m'].items() if m!=mat for g in v if g.distance(D)<1])).buffer(-.4).buffer(.42)
    ids={id(g) for g in mi+wi};S['m'][mat][:]=[g for g in S['m'][mat] if id(g) not in ids]+_pp(nm,1);S['w'][:]=[g for g in S['w'] if id(g) not in ids]+_pp(nw.difference(nm),1)
    b=nm.boundary.intersection(E);S['ed'][:]=[u for g in S['ed'] for u in (_ls(g.difference(E)) if g.intersects(E) else [g])]+_ls(linemerge(b) if b.geom_type=='MultiLineString' else b)
    S['bo'][:]=[b for b in S['bo'] if not E.contains(b.centroid)];PT[:]=[t for t in PT if not(t[0] in('grate','dropk') and E.contains(Point(t[1:3])) and not nw.buffer(.5).contains(Point(t[1:3])))]
    for i,(t,g) in enumerate(S['mk']): pass
_c=list(RD[1599]['l'].coords);RD[1599]['l']=LineString([(21618.3,12638.0)]+_c[3:])
_corner(21616,12628,24,[RD[1591],RD[1599]],2)
print(RD[1591]['n'],RD[1599]['n'],RD[1578]['n'],[ (m,round(g.area)) for m,v in S['m'].items() for g in v if g.distance(Point(14226,3178))<1])
_m=min((g.distance(Point(14226,3180)),m) for m,v in S['m'].items() for g in v)[1];_corner(14226,3174,17,[RD[1578]],_m,3.6)
_E=STRtree([Point(r['l'].coords[k][:2]) for r in RD if not r.get('gone') for k in(0,-1)]);_n=0;_kp=[]
for r in RD:
    if r.get('gone') or r['c'] in('steps','trail') or r['l'].length<3: continue
    ch=True;c=list(r['l'].coords);c0=len(c)
    while ch and len(c)>2:
        ch=False
        for i in range(1,len(c)-1):
            a_,b_,d_=c[i-1],c[i],c[i+1];u=(b_[0]-a_[0],b_[1]-a_[1]);v=(d_[0]-b_[0],d_[1]-b_[1]);lu,lv=math.hypot(*u),math.hypot(*v)
            if lu*lv==0: del c[i];ch=True;break
            if (u[0]*v[0]+u[1]*v[1])/(lu*lv)<-.72 and min(lu,lv)<30:
                j=[int(k) for k in _E.query(Point(b_[:2]),predicate='dwithin',distance=.8)]
                if j: _kp.append((round(b_[0]),round(b_[1])));continue
                del c[i];ch=True;break
    if len(c)<c0: r['l']=LineString(c);_n+=1
print('lines doubling back',_n,'kept',len(_kp),_kp[:40])
_h=S['w']+[g for v in S['m'].values() for g in v];_T=STRtree(_h);_g=[]
for a in AR:
    if a['k'][:2]!='dv' or a['g'].area<14: continue
    s=sum(_h[int(i)].intersection(a['g']).area for i in _T.query(a['g'],predicate='intersects'))
    if s>.55*a['g'].area: _g.append(a)
_i={id(a) for a in _g};AR[:]=[a for a in AR if id(a) not in _i];_z=unary_union([a['g'] for a in _g]).buffer(.3);PT[:]=[p for p in PT if not(p[0][:3]=='car' and _z.contains(Point(p[1:3])))]
print('drives under the street',len(_g),[(round(a['g'].centroid.x),round(a['g'].centroid.y),round(a['g'].area)) for a in _g][:30])
