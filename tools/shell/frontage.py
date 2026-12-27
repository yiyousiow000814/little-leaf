"""Resolve #740 survey surfaces once, before generating terrain, collision and paint."""
import math
import shapely as sh
import shapely.ops
import numpy as np
from scipy.ndimage import gaussian_filter1d
from shapely.geometry import Polygon,LineString,Point
from shapely.affinity import translate,rotate

def footprint(g):
    return sh.union_all([h for h in sh.get_parts(g.buffer(0)) if h.area>.08])

def fair(g):
    # The cartographic polygons are quantized to decimetres. Fit a smooth curve in
    # metres (not by vertex count) so repeated points cannot distort the tangent.
    def ring(r):
        N=max(16,math.ceil(r.length/.125))
        xy=sh.get_coordinates(r);d=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(xy,axis=0),axis=1))]
        samples=np.array([np.interp(np.arange(N)*r.length/N,d,v)for v in xy.T]).T
        q=gaussian_filter1d(samples,2.55,axis=0,mode='wrap')
        return sh.LinearRing(q).simplify(.012).coords
    g=g.buffer(.36,quad_segs=6).buffer(-.36,quad_segs=6)
    g=g.buffer(-.19,quad_segs=5).buffer(.19,quad_segs=5)
    return footprint(sh.union_all([Polygon(ring(q.exterior),[ring(r) for r in q.interiors if Polygon(r).area>.52]).buffer(0)
                         for q in sh.get_parts(g) if q.area>.5]))

hub=Point(5708.55,15909.15)
island_radius=2.27
outer_radius=8.12
turn_centre=Point(5956.8,15839.5)
branch=LineString([(5708.55,15909.15),(5718.5,15915.63),(5720.55,15917.24),(5722.2,15919.4),(5725.65,15926.1),(5728.84,15931.15)])
east_axis=LineString([(5708.55,15909.15),(5720.,15909.58),(5726,15911.84),(5731,15912.42)])

def rejoin(line,station,knots):
    # A clamped spline rejoins the untouched road with its original tangent.
    # Keep the survey past the tie-in, particularly the driveway on R12.
    from scipy.interpolate import CubicSpline
    rest=sh.ops.substring(line,station,line.length)
    pts=np.array([*knots,rest.coords[0]])
    d=np.r_[0,np.linalg.norm(np.diff(pts,axis=0),axis=1).cumsum()]
    tangent=np.diff(np.asarray(rest.coords[:2]),axis=0)[0]
    curve=CubicSpline(d,pts,bc_type=('natural',(1,tangent/np.linalg.norm(tangent))))
    head=LineString(curve(np.linspace(0,d[-1],int(d[-1]*8)+1))).simplify(.003)
    return LineString([*head.coords[:-1],*rest.coords])

def routes(features):
    # Use continuous centre lines for the long residential links. The short
    # R17/R18 survey scribbles are not junctions. R13 doubles back at its join.
    from scipy.interpolate import CubicSpline
    for i,(p,line) in enumerate(features('道路'),1):
        if i not in (10,11,12,13,15,16,19):continue
        pts=np.array(line.coords)
        if i==10:pts=np.vstack([pts[0],[5857.44,15896.33],pts[1:]])
        if i==13:pts=np.vstack([pts[:-2],[5920.8,15809.6]])
        if i==19:pts=np.vstack([[5708.55,15905.6],[5708.42,15899.3],pts[3:]])
        if i==15:pts=np.vstack([pts[:-2],[5952,15826.2],[5955.45,15829.2],[5956.75,15832.7],turn_centre.coords[0]])
        if i==11:pts=np.vstack([pts[:-1],[5730.7,15936.5],[5729.98,15933.45],[5728.84,15931.15]])
        d=np.r_[0,np.linalg.norm(np.diff(pts,axis=0),axis=1).cumsum()]
        axis=CubicSpline(d,pts,bc_type='natural')
        line=LineString(axis(np.linspace(0,d[-1],int(d[-1]*3)+1))).simplify(.009)
        # Keep the shop approach. Take the western pair to its own crossing,
        # and terminate the NE lane on the quay instead of a second diagonal.
        west=(5845.85,15895.3357)
        if i==11:line=rejoin(line,34.,[west,(5846.78,15902.5),(5846.23,15912.25)])
        if i==12:line=rejoin(line,17.,[west,(5845.68,15889.9),(5844.6,15884.6)])
        if i==13:
            quay=next(g for p,g in features('道路') if p['kind']=='street')
            meet=line.intersection(quay)
            line=rejoin(line,33.,[meet.coords[0],(5868.72,15865.5)])
        yield i,line

def rotary(lane,outer,features):
    links=dict(routes(features))
    # Re-cut the whole fork, including the old R19 diagonal past the two
    # houses. Otherwise its surface fills the space between both mouths.
    # The old paving includes two invented stubs and a duplicate diagonal;
    # keep the surveyed main roads, regenerate the lanes from their axes.
    main=sh.union_all([g.buffer(0) for p,g in features('路面') if p['material'] in ('柏油','石砖')])
    main=main.difference(sh.box(5670,15890,5726,15927))
    # Leave a continuous footway beside the few older houses set close to the street.
    walls=sh.union_all([g for p,g in features('房子')])
    roads=[g.buffer(3.10,quad_segs=16) for g in links.values()]
    north=LineString([hub,(5708.55,15905.6)]).buffer(3.1)
    south=branch.buffer(3.18)
    east=east_axis.buffer(3.42)
    # Stop the R15 centreline INSIDE its turning head. The old stub protruded
    # into the pedestrian link to R09.
    roads.append(turn_centre.buffer(6.4,64))
    main=main.buffer(.28,quad_segs=10)
    # Survey asphalt includes long flares down the four *old* lanes. Remove
    # the complete junction footprint before inserting the new centre lines.
    patch=sh.box(5835,15862,5883,15907)
    through=next(g for p,g in features('道路') if p['kind']=='rural')
    quay=next(g for p,g in features('道路') if p['kind']=='street')
    splice=through.buffer(3.48).union(quay.buffer(4.28,cap_style=2)).intersection(patch)
    main=main.difference(patch).union(splice)
    ring=hub.buffer(outer_radius,64)
    full=sh.union_all([main,ring,north,east,south]+roads)
    full=full.buffer(.77,quad_segs=12).buffer(-.77,quad_segs=12)
    # Round the inside corners of the two crossings and the quay junction.
    # Local repair avoids widening unrelated curves and parking approaches.
    corners=sh.union_all([Point(x,y).buffer(r) for x,y,r in [
        (5845.85,15895.34,10),(5856,15891,9),(5865,15871,12),(5872.6,15884,10),(5956.8,15868.5,9)]])
    rounded=full.buffer(1.95,quad_segs=18).buffer(-1.95,quad_segs=18)
    full=full.union(rounded.intersection(corners)).difference(walls.buffer(1.33))
    original=outer
    outer=full.buffer(1.53,quad_segs=12).union(main.buffer(1.94).difference(sh.box(5680,15890,5728,15928)))
    outer=outer.buffer(.65).buffer(-.65)
    quay=next(g for p,g in features('道路') if p['kind']=='street')
    # Preserve the deeper forecourt between quay driveways and stone paving.
    outer=outer.union(original.intersection(quay.buffer(7.8)).intersection(sh.box(5830,15820,5853,15858)))
    # Taper just the outside edge beside existing building corners.
    walls=walls.buffer(.28)
    outer=outer.difference(walls.buffer(.49)).buffer(.49)
    return full.difference(hub.buffer(island_radius,48)),outer

def section(axis,d,r):
    p=axis.interpolate(d)
    v=np.subtract(axis.interpolate(d+.2).coords[0],axis.interpolate(d-.2).coords[0])
    n=np.array([-v[1],v[0]])*(r/np.linalg.norm(v))
    return LineString([p.coords[0]+n,p.coords[0]-n])

def corridor(features):
    main=next(g for p,g in features('道路') if p['kind']=='rural')
    axis=sh.ops.substring(main,main.project(Point(5728,15912)),main.length)
    return sh.union_all([hub.buffer(outer_radius,64),east_axis.buffer(3.47),axis.buffer(3.53)])

def main_surface(features,road):
    return road.intersection(corridor(features))

def envelope(features):
    parts=[(p,footprint(g)) for p,g in features('路面')]
    def union(names):return sh.union_all([g for p,g in parts if p['material'] in names],grid_size=.002)
    lane=union(('巷子','柏油','石砖'))
    outer=fair(lane.union(union(('人行道石板',))))
    lane,outer=rotary(lane,outer,features)
    outer=fair(outer)
    road=fair(lane)
    walk=footprint(outer.difference(road))
    return parts,road,walk,outer

def residential_survey(raw):
    """Fit the six domestic bays to the uncut public footway. Never mutate the atlas."""
    lots=list(raw('地块'))
    slots=[j for j,(p,g) in enumerate(lots) if p['kind']=='dvf']
    if len(slots)<=6:return raw
    objects=list(raw('小物件'))
    _,road,walk,_=envelope(raw)
    walls=sh.union_all([g for _,g in raw('房子')])
    for i,x,y,a,end in cuts(raw,road)[2]:
        if i<6:continue
        j=slots[i]
        p,plot=lots[j]
        def world(shape):
            return translate(rotate(shape,a,(0,0),use_radians=True),x,y)
        # Continue the landward line between the two undisturbed pavement
        # shoulders. Leave the entire central strip to people walking past.
        edges=[]
        for v in (-2.2,-1.5,0.,1.5,2.2):
            probe=world(LineString([(-2,v),(end-.45,v)]))
            edges.append(Point(probe.coords[0]).distance(probe.intersection(walk))-2)
        front=min(edges)-.015
        assert .95<end-front<4.2,(i,edges)
        # 5 m of finished brick, with subgrade beyond the header course.
        pad=world(sh.box(front-5.21,-1.77,front+.075,1.77))
        assert pad.distance(walls)>.5,(i,pad)
        lots[j]=(p,pad)
        for n,(prop,pt) in enumerate(objects):
            kind=prop['kind']
            if (kind.startswith('car') or kind=='van') and plot.covers(pt):
                objects[n]=(prop,world(Point(front-2.5,0)))
            elif kind=='dropk' and pt.distance(world(Point(end-1.,0)))<1.95:
                objects[n]=(dict(prop,angle=a),world(Point(end-1.,0)))
    # Return the west corner fence along the back of the public footway.
    lines=list(raw('线状物'))
    for j,(p,g) in enumerate(lines):
        if p['kind']=='fence' and g.coords[0]==(5836.3,15892.1):
            lines[j]=(p,LineString([(5836.3,15892.1),(5839.8,15890.64),(5840.0,15889.94),
                                  (5839.98,15887.61),(5839.26,15885.61),(5838.18,15884.55),(5833.3,15881.24)]))
    # Transfer lamp and give-way post from the retired fork to its new kerb.
    for j,(p,g) in enumerate(objects):
        if p['kind']=='lamp' and (g.x,g.y)==(5859.6,15878.3):
            objects[j]=(p,Point(5863.4,15877.25))
        if p['kind']=='lamp' and (g.x,g.y)==(5853.2,15903.9):
            objects[j]=(p,Point(5850.1,15904.45))
        if p['kind']=='yield' and g.distance(Point(5864.,15872.8))<.03:
            objects[j]=(dict(p,angle=-.517),Point(5871.,15868.6))
    def fitted(k):
        if k=='线状物':return iter(lines)
        if k=='地块':return iter(lots)
        if k=='小物件':return iter(objects)
        return raw(k)
    return fitted

def plan(features,doors):
    parts,road,walk,outer=envelope(features)
    drives=[g.buffer(0) for p,g in features('地块') if p['kind']=='dvf']
    # Only the old forecourts share a slab with the pavement.
    aprons=sh.union_all([g.buffer(.085) for g in drives[:6]])
    pads=sh.union_all([g.buffer(-.07) for g in drives[:6] if g.area>10])
    walk=walk.difference(pads)
    walk=walk.union(walk.buffer(.081).intersection(aprons)).difference(road).difference(pads)
    for i,x,y,a,end in cuts(features,road)[2]:
        if i<6:continue
        def world(poly):
            return translate(rotate(poly,a,origin=(0,0),use_radians=True),x,y)
        depth=Point(x,y).distance(world(LineString([(0,0),(end,0)])).intersection(drives[i].boundary))-.075
        # Extend public slabs to the exact first row of setts, including
        # the small wedges on curved streets. Never notch the public strip.
        shoulder=[]
        for v in (-2.20,2.20):
            probe=world(LineString([(depth-.45,v),(end-.45,v)]))
            shoulder.append(Point(probe.coords[0]).distance(probe.intersection(walk))+depth-.45)
        assert all(depth-.03<t<depth+.55 for t in shoulder),(i,depth,shoulder)
        patch=world(Polygon([(shoulder[0],-2.2),(depth,-1.47),(depth,1.47),
                             (shoulder[1],2.2),(depth+.62,2.2),(depth+.62,-2.2)]))
        walk=walk.union(patch).difference(road)
    tar=main_surface(features,road)
    pieces=[({'material':'柏油'},tar),({'material':'石砖'},road.difference(tar)),({'material':'人行道石板'},walk)]
    removed=[]
    for p,g in parts:
        if p['material']!='步道红砖':continue
        # R08 duplicated a footway in front of 2023. Retain just the door link.
        if g.covers(Point(5800.5,15898.1)) or g.distance(Point(5801.4,15897.1))<.2:
            # The church faces west while 2473 faces south. Join both stoops
            # directly to the public paving instead of slicing through the lawn.
            a=Point(5801.4,15897.1)
            b=sh.ops.nearest_points(Point(5790.2,15899.2),doors)[1]
            church=LineString([a,(5799.26,15898.12),(5798.28,15899.28),(5798.97,15904.13)])
            home=LineString([b,(5791.27,15905.68)])
            g=church.buffer(1.06,cap_style=2,join_style=1).union(home.buffer(.84,cap_style=2))
            g=g.difference(road).difference(walk)
        elif g.intersects(sh.box(5960,15849,5963,15860)):
            # The surveyed R06 path is the pedestrian continuation of R15.
            g=LineString([(5959,15844.7),(5960.82,15850.9),(5961.48,15856.65),(5961.4,15863.6)]).buffer(1.22)
        elif g.distance(doors)>1.1:
            ends=[z for z in sh.get_parts(g.boundary.intersection(walk.buffer(.2))) if z.length>1.]
            # A footpath must reach a door or bridge two different destinations.
            if not any(a.distance(b)>5 for a in ends for b in ends):
                removed.append(list(g.centroid.coords[0]))
                continue
        g=footprint(g.difference(outer))
        if g.area>.05:pieces.append((p,g))
    return pieces,road,walk,removed

def cuts(features,road):
    entries=[];cross=[];probes=[]
    def strip(x,y,a,start,end,width):
        return translate(rotate(sh.box(start,-width,end,width),a,origin=(0,0),use_radians=True),x,y)
    for p,q in features('小物件'):
        kind=p['kind'];a=p.get('angle',0)
        if kind.startswith('zeb'):
            r=int(kind[-1])*.5+1.85
            cross.append(strip(q.x,q.y,a,-r,r,1.29))
        elif kind in ('dropk','dropw'):
            # A drop point is on the pavement, not on the kerb. Project to
            # both edges to ensure the lowered slab actually reaches the street.
            entries.append(strip(q.x,q.y,a,-2.54,2.12,1.46 if kind=='dropk' else 2.34))
    cars=[(p,g)for p,g in features('小物件') if p['kind'].startswith('car')or p['kind']=='van']
    drives=[g.buffer(0)for p,g in features('地块')if p['kind']=='dvf']
    for i,plot in enumerate(drives):
        if plot.area<10:continue
        center=plot.centroid
        ring=list(plot.minimum_rotated_rectangle.exterior.coords)
        x,y=max(zip(ring,ring[1:]),key=lambda v:math.dist(*v))
        a=math.atan2(y[1]-x[1],y[0]-x[0])
        for p,q in cars:
            if plot.covers(q):center=q;a=p['angle'];break
        x,y=center.coords[0]
        if Point(x+4*math.cos(a),y+4*math.sin(a)).distance(road)>Point(x-4*math.cos(a),y-4*math.sin(a)).distance(road):a+=math.pi
        line=LineString([(x,y),(x+9*math.cos(a),y+9*math.sin(a))])
        end=line.intersection(road).distance(center)
        if not math.isfinite(end):continue
        if i>=6:
            # Give the front corners room to sweep in from the near lane.
            # Widen only the dropped stones, never the parking or footway.
            lower=[(0.,-1.54),(end-2.,-1.54),(end-1.42,-1.72),(end,-1.92),(end+.65,-1.92)]
            fan=Polygon(lower+[(u,-v) for u,v in reversed(lower)])
            entries.append(translate(rotate(fan,a,(0,0),use_radians=True),x,y))
        else:
            entries.append(strip(x,y,a,.0,end+.65,1.54))
        probes.append([i,x,y,a,end])
    for p,q in features('地块'):
        if p['kind']=='parking':entries.append(q.buffer(.26))
    return sh.union_all(entries),sh.union_all(cross),probes
