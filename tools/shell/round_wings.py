"""Continuous paired cockle and limpet mantles on the surveyed shell outlines."""
from math import sin, cos, hypot, sqrt, tau, ceil, pi
from shapely.geometry import Point, Polygon
from mesh import shade

# Clockwise first and last corner of the annex in 新平面.json 边, by map ID.
# The two saddle ends coincide with the re-entrant corners. A few annexes
# continue smoothly into a shared wall and have only one sharp return.
seams={2485:(24,0),12102:(4,12),12106:(5,14),12107:(0,14),12109:(0,16),12110:(0,12),12112:(42,12),12121:(0,9),12122:(2,11),12133:(12,21),12139:(20,0),12141:(4,12),12150:(0,8),12160:(6,15),12162:(5,15)}


def _mix(a,b,t):
    return tuple(x+(y-x)*t for x,y in zip(a,b))


def _roof(skin,lining,columns,pole,height,limpet,color):
    # A sector wraps the outside rim, then returns along the shared saddle.
    # Every section shrinks monotonically along the same ray to avoid folds.
    rows=[]
    for outer,inner,rib in columns:
        path=[]
        for j in range(19):
            a=pi*j/36
            u=sin(a)
            s=cos(a)*(1-(.25 if limpet else .018)*u**4)
            # Keep the lower skirt upright for beds, shelves and wash basins.
            # The main curvature is concentrated above the shoulder.
            s=1-(1-s)*u**1.28
            if limpet and u>.68:
                # The collar rounds into a much sharper limpet crown.
                s*=sqrt(max(0.,1-((u-.68)/.32)**2))
            if j==18:s=0
            def point(p,inside):
                z=p[2]+(height-p[2]-(.222 if inside else 0))*u
                return (*_mix(pole,p[:2],s),z)
            path.append((point(outer,False),point(inner,True)))
        rows.append((path,rib))
    for i,(p,rib) in enumerate(rows):
        q,prev=rows[i-1]
        for j in range(18):
            t=(j+.5)/18
            value=1-(prev+rib)*(.098 if limpet else .156)*(1-t**3)
            c=shade(color,value*(.987+.017*sin(15*t+.24*i)))
            skin.q(p[j][0],q[j][0],q[j+1][0],p[j+1][0],c,j<9)
            lining.q(q[j][1],p[j][1],p[j+1][1],q[j+1][1],'fff1dd')


def adapt(f,row,poly,door,H,color,width,dome):
    pair=seams.get(row.get('旧编号'))
    if pair is None:
        return dome(f,row,poly,door,H,color,width)
    rim=poly.exterior
    v=list(rim.coords[:-1])
    i,j=pair
    assert not rim.is_ccw
    A,B=v[i],v[j]
    span=hypot(A[0]-B[0],A[1]-B[1])
    L=rim.length
    D=rim.project(Point(door))
    U,V=rim.project(Point(A)),rim.project(Point(B))
    half=min(L*.189,max(width*.88,L*.134))
    peak=min(H*.81,max(2.59,H*.58))
    skin,lining,glass,trim=[f.sub(0,0,key=f.key+'|'+k) for k in ('outer','nacre','glass','frame')]
    def distance(t):
        return (t-D+L/2)%L-L/2
    def arc(d):
        return .07 if abs(d)>=half else max(.07,peak*sqrt(1-(abs(d)/half)**1.66))
    def lip(t,col):
        top=_mix(col[0],col[1],.74)
        ratio=min(1,max(0,(abs(t)-width*.5)/max(.5,half-width*.5)))
        return _mix((t,door[1]-.22,top[2]),top,1-(1-ratio)**2)
    def sill(t0,t,p,q):
        a,e,_=p
        b,c,_=q
        lining.q(b,a,e,c,'fff5cf')
        if max(abs(t0),abs(t))<=half+.000001:
            left,right=lip(t0,p),lip(t,q)
            above=max(abs(t0),abs(t))<=width*.5+.000001
            h=2.15 if above else 0.
            glass.q((*left[:2],h),(*right[:2],h),right,left,'ffffff',True)
            lining.q(left,right,c,e,'ebd9b9')
            trim.rod(left,right,.046,'71432c',n=6)
            if not above:
                trim.rod((*left[:2],.064),(*right[:2],.064),.071,'946547',n=6)
        else:
            tone=shade('b8a789',.91+.068*cos((t+t0)*1.685))
            trim.q((*a[:2],-.54),(*b[:2],-.54),b,a,tone,True)
            trim.rod(a,b,.102,tone,n=7)
    # One arch, used in opposite order by the two skins. Do not put a
    # vertical partition across this joint. Tiny necks simply meet at base.
    smallH=min(H*.893,max(3.17,H*.77))
    height=min(smallH-.41,2.47+.069*span) if span>.65 else .28
    steps=max(6,2*ceil(span/.24))
    end0,end1=arc(distance(U)),arc(distance(V))
    saddle=[]
    for l in range(steps+1):
        t=(1-cos(l*pi/steps))*.5
        z=height+(end0-height)*max(0,1-2*t)**3+(end1-height)*max(0,2*t-1)**3
        inset=min(.213/span,.27)
        outer=(*_mix(A,B,t),z)
        inner=(*_mix(A,B,t+inset*(1-2*t)),z-.204*min(1.,(z-.07)/.49))
        saddle.append((outer,inner,.51))
    for minor,start,stop,m,n,bridge in [(True,U,V,i,j,saddle),(False,V,U,j,i,saddle[::-1])]:
        zone=Polygon((v*2)[m:n+(len(v) if n<m else 0)+1])
        pole=tuple(zone.centroid.coords[0]) if minor else (0.,0.)
        length=(stop-start)%L
        limpet=minor or row['贝壳'].startswith('笠')
        count=max(8,round(length/(.82 if limpet else 1.28)))
        cuts={length*k/(count*8) for k in range(1,count*8)}
        for offset in (-half,-width/2,0,width/2,half):
            d=(D+offset-start)%L
            if .00001<d<length-.00001:cuts.add(d)
        cols=[bridge[0]]
        ts=[distance(start)]
        for d in sorted(cuts):
            q=rim.interpolate((start+d)%L)
            x,y=q.x,q.y
            r=hypot(x-pole[0],y-pole[1])
            t=distance(start+d)
            rib=(.5+.5*cos(tau*count*d/length))**2
            fade=min(1,min(d,length-d)/.49)
            shift=(.021+(.104 if limpet else .169)*rib)*fade
            if row['旧编号']==2485:shift*=.43
            def pt(depth):
                a,b=_mix((x,y),pole,(shift+depth*fade)/r)
                if depth:
                    e=bridge[0] if d<length/2 else bridge[-1]
                    a+=(e[1][0]-e[0][0])*(1-fade)
                    b+=(e[1][1]-e[0][1])*(1-fade)
                z=arc(t)
                return a,b,z-depth*min(1.,(z-.07)/.49)
            cols.append((pt(0),pt(.212),rib))
            ts.append(t)
        cols.append(bridge[-1])
        ts.append(distance(stop))
        for k in range(1,len(cols)):sill(ts[k-1],ts[k],cols[k-1],cols[k])
        cols.extend(bridge[-2:0:-1])
        _roof(skin,lining,cols,pole,smallH if minor else H,limpet,color)
    return 2*half,peak
