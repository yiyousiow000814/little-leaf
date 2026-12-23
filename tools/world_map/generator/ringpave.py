"""One surface for every roundabout: the ring and the mouths of its arms get the same material, and the change of material lies out on the arm."""
import pickle,sys
from shapely.geometry import Point
from shapely.ops import unary_union
F=sys.argv[1] if len(sys.argv)>1 else '/tmp/h/world.pkl';W=pickle.load(open(F,'rb'));S=W['surf'];M=S['m'];poly=lambda g:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and u.area>.02];n=0
for r in W['rbt']:
    C=Point(r['x'],r['y']);R=r['半径'];D=C.buffer(R+12,64);ring=C.buffer(R+3.5).difference(C.buffer(R-3.5));best=max(M,key=lambda k:sum(g.intersection(ring).area for g in M[k] if g.intersects(ring)));take=[]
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
pickle.dump(W,open(F,'wb'));print('rings in one surface',len(W['rbt']),'strips removed',n)
