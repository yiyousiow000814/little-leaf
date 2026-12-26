# mouth of the farm lane at (15194,9695) drawn again; long tapering nicks beside the highways filled
from shapely.geometry import Point,LineString,Polygon
from shapely.ops import unary_union,linemerge
_pp=lambda g,m=.05:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>m]
_ls=lambda g,m=.3:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='LineString' and q.length>m]
D=Point(15196,9694).buffer(17);mi=[g for g in S['m'][1] if g.intersects(D)];M0=unary_union(mi)
l=[r for r in RD if not r.get('gone') and r['c'] in('lane','alley') and r['l'].distance(Point(15190,9696))<2];print([(r['c'],r['w']) for r in l])
n=unary_union([r['l'].buffer(r['w']/2,cap_style=2) for r in l]+[Point(15189.5,9696).buffer(2)]).buffer(2.5).buffer(-2.5)
gate=[b for b in S['bo'] if b.distance(Point(15190,9697))<14];print('gate',[(round(b.centroid.x,1),round(b.centroid.y,1),round(b.length,1)) for b in gate])
nm=unary_union([M0.difference(D),n.intersection(D.buffer(.5))]).buffer(.05).buffer(-.05);ids={id(g) for g in mi};S['m'][1][:]=[g for g in S['m'][1] if id(g) not in ids]+_pp(nm,.5)
S['ed'][:]=[u for g in S['ed'] for u in (_ls(g.difference(D)) if g.intersects(D) else [g])]+_ls((lambda b:linemerge(b) if b.geom_type=='MultiLineString' else b)(nm.boundary.intersection(D)))
k=0
W_=unary_union([g for g in S['w']]) if 0 else None
from shapely.strtree import STRtree
TW=STRtree(S['w']);HWY=[r for r in RD if r['c'] in('hw','main') and not r.get('gone') and not r.get('tn')];TH=STRtree([r['l'] for r in HWY]);don=[]
for m in list(S['m']):
    for i,g in enumerate(S['m'][m]):
        if g.area<150: continue
        c=g.buffer(3).buffer(-3.02).difference(g)
        for u in _pp(c,.8):
            q=u.representative_point()
            r=[HWY[int(j)] for j in TH.query(u,predicate='dwithin',distance=9)]
            if not r or u.length<7: continue
            # long and thin beside a straight road, nothing standing in it, no pavement beside
            if u.buffer(-.9).area>.02*u.area or 4*u.area/u.length>2.2: continue
            if min(abs(a['l'].distance(q)-a['w']/2) for a in r)>1.6: continue
            if len(TW.query(u,predicate='dwithin',distance=.05)) and sum(S['w'][int(j)].intersection(u).area for j in TW.query(u))>.1: continue
            S['m'][m][i]=max(_pp(unary_union([S['m'][m][i],u.buffer(.05)])),key=lambda z:z.area);e=S['m'][m][i].boundary.intersection(u.buffer(.8));z=u.buffer(.8);don.append((round(q.x),round(q.y),round(u.area,1)))
            S['ed'][:]=[v for s in S['ed'] for v in (_ls(s.difference(z)) if s.intersects(z) else [s])]+_ls(linemerge(e) if e.geom_type=='MultiLineString' else e)
print('filled',len(don),don[:30])
_n=len(S['bo']);q=Point(25141,9931);S['bo'][:]=[b for b in S['bo'] if b.distance(q)>7];print('bands off',_n-len(S['bo']))
L=next(r for r in RD if r.get('n')=='仓前坊二巷' and r['l'].distance(q)<3);z=q.buffer(8)
rr=unary_union([r['l'].buffer(r['w']/2,cap_style=2) for r in RD if r.get('n')=='仓前坊二巷' and not r.get('gone') and r['l'].distance(q)<9]).buffer(1.2).buffer(-1.2)
hs=unary_union([b['g'] for b in BL if b['g'].distance(q)<20]);side=rr.buffer(1.5).intersection(z).difference(unary_union([rr,hs]+[g for v in S['m'].values() for g in v if g.distance(q)<10]+[g for g in S['w']+S['f'] if g.distance(q)<10]))
S['w']+=_pp(side.buffer(-.15).buffer(.15),.6);e=unary_union([g for g in S['m'][1] if g.distance(q)<10]).boundary.intersection(z);S['ed'][:]=[u for g in S['ed'] for u in (_ls(g.difference(z)) if g.intersects(z) else [g])]+_ls(linemerge(e) if e.geom_type=='MultiLineString' else e)
