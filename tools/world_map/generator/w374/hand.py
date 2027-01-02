import math
from shapely.geometry import Point,LineString,box,Polygon
from shapely.ops import unary_union
def hand(AR,PT,LN,BL):
    def cut(p,r,kinds=('fence','hedge','lowwall','mudwall','whitewall')):
        z=Point(p).buffer(r)
        for l in list(LN):
            if l['k'] in kinds and l['l'].distance(Point(p))<r:
                g=l['l'].difference(z);q=[x for x in getattr(g,'geoms',[g]) if x.length>.3];LN.remove(l);LN.extend(dict(l,l=x) for x in q)
    def drop(k,x,y,r=.5):
        n=len(PT);PT[:]=[p for p in PT if not(p[0]==k and math.hypot(p[1]-x,p[2]-y)<r)];assert len(PT)<n,(k,x,y)
    def line(k,*c):LN.append(dict(k=k,l=LineString(c)))
    # 12247: gate at the mouth of its drive
    a=math.atan2(3.3,4.0);u=(math.cos(a),math.sin(a));m=(6324.,7058.05);PT.append(('cgate_w1',*m,a,1))
    line('fence',(6322.,7056.4),(m[0]-1.8*u[0],m[1]-1.8*u[1]));line('fence',(m[0]+1.8*u[0],m[1]+1.8*u[1]),(6326.,7059.7))
    PT.append(('cgate_g1',9113.85,10654.55,.88,.86))                                  # 11405
    cut((22872.85,14738.1),1.8);PT.append(('cgate_w1',22872.85,14738.1,3.142,1));drop('bgate',22878.8,14738.0);line('fence',(22878.1,14738.1),(22879.4,14738.1))   # 7991
    AR[:]=[q for q in AR if not(q['g'].area<9 and q['g'].buffer(.2).contains(Point(22878.8,14737.2)))]
    cut((7478.15,8525.1),1.8);PT.append(('cgate_i1',7478.15,8525.1,-1.52,1));drop('bgate',7477.95,8531.45,.6);line('lowwall',(7477.9,8530.4),(7477.8,8532.5))        # 11066
    w=box(7478.7,8526.0,7479.9,8531.9).difference(BL[11066]['g'].buffer(.05));k=next((q['k'] for q in AR if q['g'].area<8 and q['g'].distance(Point(7479,8531.3))<.2),'walk')
    old=[q for q in AR if q['k']==k and q['g'].area<8 and q['g'].distance(Point(7479,8531.3))<.2]
    if old:w=unary_union([w,old[0]['g'].intersection(box(7478.3,8500,7499,8560))])
    for q in AR:
        if q['g'].intersects(w) and q not in old:
            g=q['g'].difference(w);q['g']=max(getattr(g,'geoms',[g]),key=lambda x:x.area)
    if old:old[0]['g']=w
    else:AR.append(dict(k=k,g=w))
    h=BL[11812];z=h['g'].buffer(.2)                                                    # 11812
    for l in list(LN):
        if l['l'].intersects(z):
            g=l['l'].difference(z);LN.remove(l);LN.extend(dict(l,l=x) for x in getattr(g,'geoms',[g]) if x.length>.5)
    drop('bgate',h['door'][0]-1.1,h['door'][1]+2.6)
