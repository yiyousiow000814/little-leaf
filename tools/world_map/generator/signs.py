# signs of the neon streets: fixed to a wall or standing on a roof edge, never on the pavement (exec'd at the end of joints.py; also works on an older world.pkl)
import random as _rs
_sr=_rs.Random(907);_old=[p for p in PT if p[0] in('neon_a','neon_b','neon_c','neon_d','neon_e','billboard')];PT[:]=[p for p in PT if p not in _old] if len(_old)<2000 else PT
_sg=[b['g'] for b in BL];_st=STRtree(_sg);_set={};_bb=[];_all=[]
def _wall(p,R):                                          # nearest outer wall: point, outward direction, room left and right of it
    q=Point(p[1],p[2]);c=[(_sg[i].distance(q),i) for i in _st.query(q.buffer(R)) if BL[i]['k'] not in('canopy','footbridge','arcade','shed') and _sg[i].geom_type=='Polygon']
    if not c: return None
    d,i=min(c);r=list(_sg[i].exterior.coords);best=None
    for a,b in zip(r,r[1:]):
        L=math.dist(a,b)
        if L<4: continue
        s=LineString([a,b]);e=s.distance(q)
        if best is None or e<best[0]: best=(e,a,b,L,s.project(q))
    if best is None or best[0]>R: return None
    _,a,b,L,s=best;ux,uy=(b[0]-a[0])/L,(b[1]-a[1])/L;nx,ny=uy,-ux;m=((a[0]+b[0])/2,(a[1]+b[1])/2)
    if _sg[i].contains(Point(m[0]+nx*.3,m[1]+ny*.3)): nx,ny=-nx,-ny
    return i,(a,b),L,s,(ux,uy),(nx,ny)
for p in _old:
    if p[0]=='billboard': _bb.append(p);continue
    w=_wall(p,9)
    if not w: NT['sign without a wall']+=1;continue
    i,(a,b),L,s,u,n=w;k=(i,a,b);have=_set.setdefault(k,[]);dr=BL[i].get('door');ds=LineString([a,b]).project(Point(dr)) if dr and LineString([a,b]).distance(Point(dr))<2 else -99
    if len(have)>=(2 if L>16 else 1): NT['sign too many']+=1;continue
    flat=_sr.random()<.45;h=1.9 if flat else .5
    c=[t for t in np.arange(h+.8,L-h-.8,.5) if abs(t-ds)>h+1.4 and all(abs(t-z)>h+4.5 for z in have)]
    if not c: continue
    t=min(c,key=lambda z:abs(z-s));x,y=a[0]+u[0]*t,a[1]+u[1]*t;o=Point(x+n[0]*1.1,y+n[1]*1.1)
    if any(j!=i and _sg[j].distance(o)<1.2 for j in _st.query(o.buffer(1.4))): continue
    if any(math.dist((x,y),z)<11 for z in _all): NT["sign too close"]+=1;continue
    _all.append((x,y));have.append(t);PT.append(('neonw_'+p[0][-1] if flat else p[0],x,y,math.atan2(n[1],n[0]),1));NT['sign on a wall']+=1
_put=[]
for p in _bb:
    w=_wall(p,12)
    if not w: continue
    i,(a,b),L,s,u,n=w;rd=[r for r in RD if r['c'] in('main','street','hw','lane','ped')];g=_sg[i];r=list(g.exterior.coords);best=None
    for A,B in zip(r,r[1:]):                             # the long roof edge that faces a street
        l=math.dist(A,B)
        if l<11: continue
        m=Point((A[0]+B[0])/2,(A[1]+B[1])/2);e=min((z['l'].distance(m) for z in rd),default=99)
        if e<22 and (best is None or e<best[0]): best=(e,A,B,l)
    if best is None or (BL[i].get('h') or 1)<3: NT['billboard faces no street']+=1;continue
    _,A,B,l=best;ux,uy=(B[0]-A[0])/l,(B[1]-A[1])/l;nx,ny=uy,-ux;m=((A[0]+B[0])/2,(A[1]+B[1])/2)
    if g.contains(Point(m[0]+nx*.3,m[1]+ny*.3)): nx,ny=-nx,-ny
    x,y=m[0]-nx*1.1,m[1]-ny*1.1
    if any(math.dist((x,y),z)<55 for z in _put): NT['billboard too close']+=1;continue
    _put.append((x,y));f=LineString([(x-ux*5.2,y-uy*5.2),(x+ux*5.2,y+uy*5.2),(x+ux*5.2-nx*3,y+uy*5.2-ny*3),(x-ux*5.2-nx*3,y-uy*5.2-ny*3)]).convex_hull.buffer(.6)
    PT[:]=[q for q in PT if q[0] not in('roofgear','watertank','roofgarden','roofsun','helipad','pottedtree') or abs(q[1]-x)>14 or abs(q[2]-y)>14 or not Point(q[1],q[2]).buffer(3 if q[0]=='roofgear' else 1.6).intersects(f)]
    PT.append(('billboard',x,y,math.atan2(ny,nx),1));NT['billboard on a roof edge']+=1
