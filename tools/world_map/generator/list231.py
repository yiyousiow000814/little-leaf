# hedge plants, logs, carts and racks that reach into a house wall go
import shapely,math
from shapely import affinity as _af
Z_=json.load(open('/tmp/h/sz.json'));bt=STRtree([b['g'] for b in BL]);n0=len(PT);gone=[]
def _in(t):
    L,H=(float(v)*t[4]-.4 for v in Z_[t[0]]);r=_af.rotate(shapely.box(t[1]-L/2,t[2]-H/2,t[1]+L/2,t[2]+H/2),t[3],use_radians=True);a=sum(bt.geometries[int(j)].intersection(r).area for j in bt.query(r,predicate='intersects'))/r.area
    return .12<a<.9
K_={'hedge','logs','cart','bikerack','well','snowheap','seaweed'};out=[t for t in PT if t[0] in K_ and _in(t)];s_={id(t) for t in out};PT[:]=[t for t in PT if id(t) not in s_]
print('gone',len(out),[t[0] for t in out])
