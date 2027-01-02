"""One surface for every roundabout: the ring and the mouths of its arms get the same material, and the change of material lies out on the arm."""
import pickle,sys
from shapely.geometry import Point
from shapely.ops import unary_union,substring
F=sys.argv[1] if len(sys.argv)>1 else '/tmp/h/world.pkl';W=pickle.load(open(F,'rb'));S=W['surf'];M=S['m'];poly=lambda g:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and u.area>.02];n=0
def _zone(r,C,R):                                        # the ring and the first metres of each arm, cut square across the arm
    o=[C.buffer(R+4.6,64)]
    for q in W['roads']:
        if q.get('rb') or q['c'] in('ghost','trail','path','steps','track') or q['l'].distance(C)>R+3: continue
        for e in(0,-1):
            if abs(C.distance(Point(q['l'].coords[e]))-R)<4:
                L=q['l'].length;s=min(16.,L*.7);l=substring(q['l'],0,s) if e==0 else substring(q['l'],L-s,L);o.append(l.buffer(q['w']/2+9,cap_style=2))
    return unary_union(o)
for r in W['rbt']:
    C=Point(r['x'],r['y']);R=r['半径'];D=_zone(r,C,R);ring=C.buffer(R+3.5).difference(C.buffer(R-3.5));best=max(M,key=lambda k:sum(g.intersection(ring).area for g in M[k] if g.intersects(ring)));take=[]
    for k in M:
        o=[]
        for g in M[k]:
            if not g.intersects(D): o.append(g);continue
            take+=poly(g.intersection(D));o+=poly(g.difference(D)) if k!=best else [g]
        M[k]=o
    old=[g for g in M[best] if g.intersects(D)];ids={id(g) for g in old};M[best]=[g for g in M[best] if id(g) not in ids]+poly(unary_union([g.buffer(.02) for g in old+take]).buffer(-.02))
    for key in('bo',):
        o=[]
        for l in S[key]:
            d=l.difference(D) if l.intersects(D) else l;o+=[u for u in getattr(d,'geoms',[d]) if u.geom_type=='LineString' and u.length>.5]
        n+=len(S[key])-len(o);S[key]=o
for r in W['rbt']:                                       # the centre line of an arm stops before the ring
    C=Point(r['x'],r['y']);R=r['半径'];A=C.buffer(R+10).difference(C.buffer(R+1.6));o=[]
    for t,l in S['mk']:
        if t=='e' or not l.intersects(A): o.append((t,l));continue
        d=l.difference(A);o+=[(t,u) for u in getattr(d,'geoms',[d]) if u.geom_type=='LineString' and u.length>2]
    S['mk']=o
pickle.dump(W,open(F,'wb'));print('rings in one surface',len(W['rbt']),'strips removed',n)
