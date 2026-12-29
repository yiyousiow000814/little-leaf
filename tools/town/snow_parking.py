"""#740 snow village shared timber shelter and the two flights to chalet 1."""
from math import atan2,ceil,dist
import json

import numpy as np
import shapely as sh
from mesh import Frame


def patch(site,D):
    """Resolve the suggested 4626 move only if both public bays are clear."""
    if any(m[0]==1069 for m in site['挪动']):return
    objects=json.loads((D/'地图/小物件.geojson').read_bytes())['features']
    for slot,kind,centre in [(1189,'lbay',[11540.7,2964.9]),(1195,'kbay',[11482.,2904.5])]:
        obj=objects[slot]
        assert obj['properties']['kind']==kind and obj['geometry']['coordinates']==centre
        for row in objects:
            if row['properties']['kind'].startswith(('car','bus','coach','truck')):
                if dist(row['geometry']['coordinates'],centre)<5.1:
                    raise ValueError(f'Occupied curb bay {slot} at {centre}')
    assert objects[1069]['geometry']['coordinates']==[11543.1,2953.5]
    site['挪动'].append([1069,'car',0,0,11540.7,2964.9,objects[1189]['properties']['angle']])
    site['不要的平台'].append([11543.1,2953.5])
    site['拿掉地块'].append(473)
    site['拿掉'].extend([[1620,'cgate_w1'],[1068,'dropk'],[1072,'dropk']])
    # The seat previously sat on the final three treads. Keep it against the
    # same facade north of the sill, clear of both the rail and the approach.
    site['挪动'].append([1609,'seat_b',0,0,11486.9,2996.8,-1.571])


def _site(site):
    return site['露台车库']['车棚'][0]


def _local(g,key):
    return Frame(*g['原点'],0,atan2(*g['沿街'][::-1]),key)


def clear_area(site):
    g=_site(site)
    f=_local(g,'Timber')
    half=len(g['地面'])*g['一格宽']/2+.3
    cover=sh.Polygon([f.at(x,y)[:2] for x,y in
                      [(-half,-3.6),(half,-3.6),(half,6.55),(-half,6.55)]])
    lines=site['楼梯'][1:]
    path=[p[:2] for r in lines for p in (r['从'],r['到'])]+[lines[-1]['门']]
    return cover.union(sh.LineString(path).buffer(1.24))


def prepare(t,P,D,site):
    t.snow_openings=clear_area(site)
    # Recess the entire ground grid under the walk, with a graded snow
    # bank on either side. Preserve paved street and house interiors.
    x0,y0=t.bounds[:2]
    for row in site['楼梯'][1:]:
        a,b=np.array(row['从']),np.array(row['到'])
        axis=sh.LineString([a[:2],b[:2]])
        x,y,u,v=axis.buffer(8).bounds
        j,i=np.mgrid[int(y-y0):ceil(v-y0)+1,int(x-x0):ceil(u-x0)+1]
        pts=sh.points(i+x0,j+y0)
        k=sh.line_locate_point(axis,pts)/axis.length
        level=a[2]+k*(b[2]-a[2])
        gap=sh.distance(axis,pts)
        centre=(gap<row['宽']/2+1.1)&(k>0)
        protected=sh.union_all([s for _,s in t.paves if s.distance(axis)<9]+
            [s.buffer(1.5 if s.distance(axis)>3 else -1.2) for _,s in t._rows('房子') if s.distance(axis)<10])
        side=(gap<8)&~sh.contains(protected,pts)
        bed=t._bed[j,i]
        cut=np.where(centre,level-.75,level+np.maximum(gap-row['宽']/2-.9,0)/1.3)
        # Never fill an existing hollow or lift the stair foundation.
        low=np.where(side|centre,np.minimum(bed,cut),bed)
        t._surface[j,i]=np.where(t._surface[j,i]==bed,low,t._surface[j,i])
        t._bed[j,i]=low


def _box(f,x0,x1,y0,y1,lo,hi,c):
    f.b((x0+x1)*.5,(y0+y1)*.5,(lo+hi)*.5,x1-x0,y1-y0,hi-lo,c,True)


def _shelter(t,P,g):
    """One 3.1 x 5.9 m level per bay, two rear-draining roofs."""
    w=g['一格宽']
    levels=g['地面']
    assert len(levels)==4 and w==3.1
    wood,stone,ice,lamp=(_local(g,k) for k in ('Timber','Stone','Kerb','PorchLight'))
    dark='3d2b26'
    snow='f1f5f9'
    for i,z in enumerate(levels):
        a,b=(i-2)*w,(i-1)*w
        rear=np.array([wood.at(n,6.8)[:2] for n in np.linspace(a,b,7)])
        back=float(np.clip(np.max(t._sample(P.raw,*rear.T)),z+.45,z+1.5))
        _box(stone,a,b,5.9,6.25,z-.8,back+.12,'a7a29b')
        _box(ice,a-.02,b+.02,5.85,6.3,back+.12,back+.24,snow)
        if i:_box(stone,a-.09,a+.09,.3,5.9,levels[i-1]-.4,z+.12,'b3aea6')
        _box(wood,a+.45,b-.45,5.15,5.35,z,z+.16,dark)
        _box(stone,a+.05,b-.05,.45,5.9,z-.3,z+.03,'8f9091')
    for x,z in [(-2*w,levels[0]),(2*w,levels[-1])]:
        _box(stone,x-.15,x+.15,.5,6.25,z-1.2,z+.5,'a7a29b')
        _box(ice,x-.18,x+.18,.5,6.25,z+.5,z+.6,snow)
    for i in (0,2):
        a,b=(i-2)*w,i*w
        front=levels[i+1]+3.05
        back=levels[i+1]+2.6
        for x,z,d in [(a+.1,levels[i],1),(b-.1,levels[i+1],-1)]:
            _box(wood,x-.1,x+.1,.35,.55,z-.1,front-.1,dark)
            _box(wood,x-.1,x+.1,5.9,6.1,z-.1,back+.05,dark)
            wood.rod((x,.45,front-1.),(x+d*.75,.45,front-.16),.06,dark)
        _box(wood,a-.15,b+.15,.35,.55,front-.2,front,dark)
        _box(wood,a-.15,b+.15,5.9,6.1,back-.12,back+.06,dark)
        def slab(f,x0,x1,y0,y1,lo,hi,color):
            xy=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
            def edge(d):return [(x,y,front+(back-front)*(y-.45)/5.55+d) for x,y in xy]
            top,bottom=edge(hi),edge(lo)
            f.q(*top,color,True)
            f.q(*bottom[::-1],color)
            for j in range(4):
                f.q(bottom[j-1],bottom[j],top[j],top[j-1],color)
        for x in np.arange(a+.2,b,.75):
            slab(wood,x-.05,x+.05,-.35,6.65,0,.14,dark)
        slab(wood,a-.3,b+.3,-.45,6.75,.14,.2,'6b4736')
        slab(ice,a-.27,b+.27,-.38,6.7,.2,.46,snow)
        _box(lamp,(a+b)/2-.12,(a+b)/2+.12,.6,.8,front-.4,front-.2,'ffdf9f')


def _guard(f,stones,d0,z0,d1,z1,side,half,t):
    y=side*(half+.11)
    # The sloping curbstone rests on the cut substrate below the entire run.
    points=np.array([f.at(x,y)[:2] for x in np.linspace(d0,d1,11)])
    low=min(z0,t.ground(*points.T).min())-.45
    top=[(x,v,z+.2) for x,z,v in ((d0,z0,y-.11),(d1,z1,y-.11),(d1,z1,y+.11),(d0,z0,y+.11))]
    stones.q(*top,'dfe4e8',True)
    for j in range(4):
        a,b=top[j-1],top[j]
        stones.q((*a[:2],low),(*b[:2],low),b,a,'aaa69f',True)
    pieces=max(1,ceil((d1-d0)/1.8))
    for x,z in zip(np.linspace(d0,d1,pieces+1),np.linspace(z0,z1,pieces+1)):
        f.b(x,y,z+.66,.115,.115,1.12,'644433')
    for dz in (.53,.82,1.12):
        f.rod((d0,y,z0+dz),(d1,y,z1+dz),.066,'674531',n=5)
    f.rod((d0,y,1.18+z0),(d1,y,1.18+z1),.032,'edf2f7',n=5)


def _stairs(t,rows):
    result=[]
    for index,row in enumerate(rows):
        a=np.array(row['从'])
        b=np.array(row['到'])
        length=dist(a[:2],b[:2])
        direction=atan2(*((b-a)[:2][::-1]))
        tread,side,rail=(Frame(*a[:2],0,direction,key) for key in ('Paving','Stone','Timber'))
        half=row['宽']/2
        n=ceil((b[2]-a[2])/.17)
        assert n==23
        rise=(b[2]-a[2])/n
        run=(length-1.2)/(n-2)
        # Step 12 is a resting tread. Step 23 reaches the surveyed terminus
        # and continues over the full turning pad to the next flight.
        station=0.
        knots=[(station,a[2])]
        for j in range(1,n+1):
            z=a[2]+rise*j
            span=1.2 if j==12 else row['平台'] if j==n else run
            end=station+span
            tone=('c6cacc','d2d7d8','d9dbdc')[j%3]
            _box(tread,station,end+.025,-half,half,z-.95,z,tone)
            if j in (12,n):knots.extend([(station,z),(end,z)])
            station=end
        for sign in (-1,1):
            # Leave the inside of the turning pad open for pedestrians.
            line=knots[:-1] if sign==-1 else knots
            for (u,h),(v,k) in zip(line,line[1:]):
                _guard(rail,side,u,h,v,k,sign,half,t)
        if index==0:
            for dz in (.53,.82,1.12):
                rail.rod((station,-.7,z+dz),(station,.81,z+dz),.066,'674531',n=5)
            rail.b(station,-.7,z+.58,.115,.115,1.16,'644433')
            # Fill the inside corner between the slightly oblique flights.
            outgoing=np.array(rows[1]['从'][:2])
            onward=np.array(rows[1]['到'][:2])-outgoing
            landing=Frame(*outgoing,0,atan2(*onward[::-1]),'Paving')
            _box(landing,-.37,.025,-half,half,z-.88,z-.006,'c6cacc')
        else:
            # The design stops the last tread 1.78 m from the door.
            # Extend the flat apron under the sill without changing its level.
            door=np.array(row['门'])
            pad=Frame(*b[:2],0,atan2(*(door-b[:2])[::-1]),'Paving')
            _box(pad,.4,dist(door,b[:2])+.06,-half,half,z-1.1,z-.006,'d2d7d8')
        result.append([n,float(rise),float(run)])
    return result


def build(t,P,D,site):
    _shelter(t,P,_site(site))
    return _stairs(t,site['楼梯'][1:])


def gallery(f,length,width,site):
    """Keep the surveyed gallery roof. Notch only the deck at the new stair."""
    row=site['楼梯'][-1]
    a,b=np.array(row['从'][:2]),np.array(row['到'][:2])
    unit=(b-a)/dist(a,b)
    notch=sh.LineString([a,b+.24*unit]).buffer(row['宽']/2+.23,cap_style='flat')
    deck=Frame(key='Timber')
    count=round(length/.245)
    for j in range(count):
        x0,x1=j*length/count,(j+1)*length/count-.005
        plank=sh.Polygon([f.at(x,y)[:2] for x,y in ((x0,0),(x1,0),(x1,width),(x0,width))])
        for piece in sh.get_parts(plank.difference(notch)):
            if piece.area<.001:continue
            tone=('ae8054','ac7a52','b6865a','ac7b4e')[j%4]
            for tri in sh.get_parts(sh.constrained_delaunay_triangles(piece)):
                points=list(sh.orient_polygons(tri).exterior.coords)[:3]
                deck.tri(*[(x,y,f.h) for x,y in points],tone,True)
                deck.tri(*[(x,y,f.h-.18) for x,y in points[::-1]],'725139')
            ring=list(sh.orient_polygons(piece).exterior.coords)
            for p,q in zip(ring,ring[1:]):
                deck.q((*p,f.h-.18),(*q,f.h-.18),(*q,f.h),(*p,f.h),'725139')
    return notch
