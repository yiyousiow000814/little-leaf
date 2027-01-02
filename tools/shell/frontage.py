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

bend=Point(5711,15908)
planter=Point(5705.6,15914.6)
west=(5838.95656,15898.15837)
tee=(5724.,15911.6)
turn_centre=Point(5956.8,15839.5)
east_axis=LineString([tee,(5731,15912.42)])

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
        if i==11:
            line=rejoin(line,34.,[west,(5841.38,15904.4),(5843.4,15912),(5843.6,15919)])
            line=sh.reverse(rejoin(sh.reverse(line),25.,[tee,(5723.4,15917.4),
                (5723.55,15923.6),(5726.3,15931.),(5727.2,15937),(5726.4,15944)]))
        if i==12:line=rejoin(line,27.,[west,(5837.5,15892.6),(5838.65,15885.5),(5838.57,15881.9),(5836.45,15877.65)])
        if i==19:line=rejoin(line,10.,[tee,(5717,15910.8),(5712.7,15909.5),(5709.65,15906.35),(5708.6,15902.1)])
        if i==13:
            quay=next(g for p,g in features('道路') if p['kind']=='street')
            meet=line.intersection(quay)
            line=rejoin(line,33.,[meet.coords[0],(5868.72,15865.5)])
        yield i,line

def streets(outer,features):
    links=dict(routes(features))
    # Re-cut the whole fork, including the old R19 diagonal past the two
    # houses. Otherwise its surface fills the space between both mouths.
    # The old paving includes two invented stubs and a duplicate diagonal;
    # keep the surveyed main roads, regenerate the lanes from their axes.
    main=sh.union_all([g.buffer(0) for p,g in features('路面') if p['material'] in ('柏油','石砖')])
    main=main.difference(sh.box(5670,15890,5728,15927))
    # Leave a continuous footway beside the few older houses set close to the street.
    walls=sh.union_all([g for p,g in features('房子')])
    roads=[g.buffer(3.10,quad_segs=16) for g in links.values()]
    east=west_curve(links[19]).buffer(3.42,cap_style=2)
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
    full=sh.union_all([main,east]+roads)
    full=full.buffer(.77,quad_segs=12).buffer(-.77,quad_segs=12)
    # Round the inside corners of the two crossings and the quay junction.
    # Local repair avoids widening unrelated curves and parking approaches.
    corners=sh.union_all([Point(x,y).buffer(r) for x,y,r in [
        (*west,10),(*tee,9),(5856,15891,9),(5865,15871,12),(5872.6,15884,10),(5956.8,15868.5,9)]])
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
    return full,outer

def section(axis,d,r):
    p=axis.interpolate(d)
    v=np.subtract(axis.interpolate(d+.2).coords[0],axis.interpolate(d-.2).coords[0])
    n=np.array([-v[1],v[0]])*(r/np.linalg.norm(v))
    return LineString([p.coords[0]+n,p.coords[0]-n])

def west_curve(north):
    return LineString([*sh.reverse(sh.ops.substring(north,0,21)).coords,*east_axis.coords[1:]])

def corridor(features):
    main=next(g for p,g in features('道路') if p['kind']=='rural')
    axis=sh.ops.substring(main,main.project(Point(5728,15912)),main.length)
    return west_curve(dict(routes(features))[19]).buffer(3.53,cap_style=2).union(axis.buffer(3.53))

def main_surface(features,road):
    return road.intersection(corridor(features))

def envelope(features):
    parts=[(p,footprint(g)) for p,g in features('路面')]
    def union(names):return sh.union_all([g for p,g in parts if p['material'] in names],grid_size=.002)
    lane=union(('巷子','柏油','石砖'))
    outer=fair(lane.union(union(('人行道石板',))))
    lane,outer=streets(outer,features)
    outer=fair(outer)
    road=fair(lane)
    walk=footprint(outer.difference(road))
    return parts,road,walk,outer

def grocery_landing():
    # Overlap the back edge of the curved public slab all along the front.
    return translate(rotate(sh.box(-4.7,-.07,4.7,3.24),2.73530902493,
                            (0,0),use_radians=True),5869.51,15894.96)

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
            lines[j]=(p,LineString([(5832.25,15893.6),(5832.1,15890.4),(5832.75,15886.4),(5832.93,15881.44)]))
        if p['kind']=='fence' and g.coords[0]==(5831.9,15879.9):
            lines[j]=(p,translate(g,-.36,.84))
    # Keep both lamp bases and the two old dropped kerbs off the new running surface.
    returns={(5861.7,15898.5):(5860.72,15893.89),
             (5839.6,15893.8):(5841.91,15891.65),(5711.4,15895.7):(5712.1,15898.6),
             (5844.8,15886.1):(5842.27,15886.1),(5722.9,15927.8):(5721.,15928.9),
             (5834.5,15894.9):(5832.2,15895.7)}
    # Transfer lamp and give-way post from the retired fork to its new kerb.
    for j,(p,g) in enumerate(objects):
        if (g.x,g.y) in returns and p['kind'] in ('lamp','dropk'):
            objects[j]=(p,Point(returns[g.x,g.y]))
        if p['kind']=='lamp' and (g.x,g.y)==(5859.6,15878.3):
            objects[j]=(p,Point(5863.4,15877.25))
        if p['kind']=='lamp' and (g.x,g.y)==(5853.2,15903.9):
            objects[j]=(p,Point(5850.1,15904.45))
        if p['kind']=='yield' and g.distance(Point(5864.,15872.8))<.03:
            objects[j]=(dict(p,angle=-.517),Point(5871.,15868.6))
    # Keep the unloading entrance on R10, extending the private pad back
    # to the moved shop. All changes are local to this edition of the survey.
    buildings=list(raw('房子'))
    for j,(p,g) in enumerate(buildings):
        if p['id']!=12108:continue
        assert p['door']==[5866.2,15893.7], "Check whether the grocery has already moved"
        dx,dy=3.31,1.31
        parts=[dict(a,x=a['x']+dx,y=a['y']+dy) for a in p['parts']]
        buildings[j]=(dict(p,parts=parts,door=[5869.51,15894.96]),translate(g,dx,dy))
        for n,(prop,pt) in enumerate(objects):
            if prop['kind']=='car_v' and pt.distance(Point(5869.5,15903.7))<.02:
                objects[n]=(prop,translate(pt,dx,dy))
        for n,(prop,lot) in enumerate(lots):
            if prop['kind']=='dve':
                link=LineString([(5865.,15905.4),(5867.1,15906.98),(5872.81,15905.01)])
                bay=translate(lot.buffer(0),dx,dy)
                lots[n]=(prop,bay.union(link.buffer(1.67)).difference(buildings[j][1].buffer(.09)))
    # Keep a 1.5 m walking strip past lamp bases. Use the yard side of
    # narrow slabs, never place a post in a driveway or through a wall.
    from shapely.ops import nearest_points
    pads=sh.union_all([g.buffer(0) for p,g in lots if p['kind'] in ('dve','dvf','dvg')])
    facades=sh.union_all([g for p,g in buildings])
    for j,(p,g) in enumerate(objects):
        if p['kind']!='lamp' or g.distance(road)>2.35:continue
        edge=nearest_points(g,road.boundary)[1]
        direction=np.array(g.coords[0])-np.array(edge.coords[0])
        if road.contains(g):direction=-direction
        if np.linalg.norm(direction)<.001:continue
        direction/=np.linalg.norm(direction)
        for depth in (.32,1.72,1.85):
            pos=Point(np.array(edge.coords[0])+depth*direction)
            if depth<1 and not walk.covers(Point(np.array(edge.coords[0])+1.96*direction)):continue
            if pos.distance(facades)<.63 or pos.distance(pads)<.28 or pos.distance(road)<depth-.02:continue
            if any(pos.distance(q)<.65 for prop,q in objects if prop['kind']=='dropk'):continue
            objects[j]=(p,pos)
            break
    def fitted(k):
        if k=='房子':return iter(buildings)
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
        # On the outside of a bend the far shoulder can lag the near one.
        # Carry the shared slab into the walk on both sides without a fold.
        assert all(depth-.03<t<end-.45 for t in shoulder),(i,depth,shoulder)
        join=max(shoulder)+.09
        patch=world(Polygon([(shoulder[0],-2.2),(depth,-1.47),(depth,1.47),
                             (shoulder[1],2.2),(join,2.2),(join,-2.2)]))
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
            r=int(kind[-1])*.5+2.55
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
