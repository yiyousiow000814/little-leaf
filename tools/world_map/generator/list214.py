# painted arrows step away from a zebra
from shapely.affinity import rotate as _r,translate as _t
_Z=[]
for t in PT:
    if t[0][:3]=='zeb': L=int(t[0][3:])*.95;_Z.append(_t(_r(Polygon([(-1.5,-L/2),(1.5,-L/2),(1.5,L/2),(-1.5,L/2)]),t[3],origin=(0,0),use_radians=True),t[1],t[2]))
zT=STRtree(_Z);aP=[(i,t) for i,t in enumerate(PT) if t[0]=='arrow'];AS=STRtree([a['g'] for a in AR if a['k']=='asphalt']);IS=STRtree([a['g'] for a in AR if a['k'] in('pkisle','pkwalk')]);mv=0;rm=set()
for i,t in aP:
    if not len(zT.query(Point(t[1],t[2]),predicate='dwithin',distance=2.2)): continue
    ok=None
    for d in(1,1.8,2.6,3.4,4.2,5):
        for s in(1,-1):
            for h in(0,math.pi/2):
                p=Point(t[1]+s*d*math.cos(t[3]+h),t[2]+s*d*math.sin(t[3]+h))
                if ok is None and not len(zT.query(p,predicate='dwithin',distance=2.4)) and not len(IS.query(p,predicate='dwithin',distance=1.6)) and any(AS.geometries[int(j)].buffer(-1.8).contains(p) for j in AS.query(p,predicate='intersects')): ok=p
    if ok is not None: PT[i]=(t[0],round(ok.x,2),round(ok.y,2),*t[3:]);mv+=1
    else: rm.add(i)
PT[:]=[t for i,t in enumerate(PT) if i not in rm];print('arrows',len(aP),'moved',mv,'gone',len(rm))
