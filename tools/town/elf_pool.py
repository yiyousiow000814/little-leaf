"""Seven horizontal pools and nine living weirs in the elven forest."""
from math import cos, sin, tau, pi, hypot
from random import Random
import numpy as np
import shapely as sh
from scipy.ndimage import distance_transform_edt, gaussian_filter, minimum_filter
from bake_town import geo, mesh, read, topo


def stages():
    data = read('萤光池.json')
    levels = [(row['水面海拔'], sh.union_all([sh.Polygon(r) for r in row['边']]))
              for row in data['层']]
    # The tiny fourth-stage pocket sits WITHIN the fifth-stage outline.
    # Keep the fifth root and its lower water visible in the cut-out.
    pocket = min(sh.get_parts(levels[3][1]), key=lambda p:p.area)
    h, body = levels[4]
    levels[4] = h, body.difference(pocket)
    return levels, data['拦水的树根']


def prepare():
    """Only refine the 1 m display mesh at the exact shore. Leave survey assets intact."""
    pools, _ = stages()
    footprint = sh.Polygon(sh.union_all([p for _,p in pools]).exterior)
    topo.wet = topo.wet.difference(footprint)
    x,y,_,_ = topo.bounds
    l,t,r,b = map(int, footprint.bounds)
    win = np.s_[t-y-12:b-y+13,l-x-12:r-x+13]
    yy,xx = np.indices(topo._bed[win].shape)
    xy = xx+l-12, yy+t-12
    shore = sh.contains_xy(footprint,*xy)
    dist, idx = distance_transform_edt(~shore, return_indices=True)
    z = np.zeros_like(xx,dtype=float)
    for h, body in pools:
        z[sh.contains_xy(body,*xy)] = h
    z = z[tuple(distance_transform_edt(z==0,return_distances=False,return_indices=True))]
    z = z[tuple(idx)]
    # Keep low-side terrain from poking through the water in a narrow bend.
    # Each soft step is concealed behind the measured root and its wet undercut.
    margin = minimum_filter(z,size=3)
    floor = np.minimum(z-.32-np.minimum(2.6,distance_transform_edt(shore)*.39), margin-.28)
    lip = gaussian_filter(z,1.18)+np.minimum(.68,dist*.38)-.14
    new = np.where(shore,floor,lip)
    # A face cut diagonally by the bank can have a corner up to sqrt(2) m
    # outside the pool. Lower only those corners, then grow a narrow bank
    # up to the original heights beyond the shoreline.
    for h, body in pools:
        band = sh.contains_xy(body.buffer(1.42), *xy)
        new[band] = np.minimum(new[band], h-.06)
    influence = topo._fade(dist,2.,7.2)
    topo._bed[win] += (new-topo._bed[win])*influence
    topo._surface[win] += (new-topo._surface[win])*influence
    topo._water[win] += (z-topo._water[win])*influence
    _rills(footprint,pools)


def _rills(footprint,pools):
    # All three brooks are already covered by the water parcels. Rills have
    # centre lines only; taper each end where it meets the measured wet area.
    from scipy.spatial import cKDTree
    from shapely.ops import nearest_points
    from scipy.ndimage import gaussian_filter1d
    paths = sh.union_all([g for _,g in topo.paves])
    topo.elf_channels = []
    crop=sh.box(*topo.bounds)
    for rec,g in geo('线状物'):
        if rec['kind']=='brook':
            if g.intersection(crop).difference(topo.wet).length>.1:
                raise ValueError('A brook no longer follows the surveyed water parcel')
            continue
        if rec['kind']!='rill':continue
        start,end=sh.Point(g.coords[0]),sh.Point(g.coords[-1])
        inlet=start.distance(footprint)>end.distance(footprint)
        join=nearest_points(footprint,end if inlet else start)[0].coords[0]
        points=list(g.coords)
        if inlet:points.append(join)
        else:points.insert(0,join)
        line=sh.LineString(points)
        stations=np.linspace(0,line.length,int(line.length/.48)+1)
        pos=sh.get_coordinates(sh.line_interpolate_point(line,stations))
        x,y=pos.T
        path_dist=sh.distance(sh.points(pos),paths)
        width=.76+.085*np.sin(stations*.67)+.09*np.cos(stations*.29)
        upper=topo.water(*points[0]) if inlet else pools[0][0]
        lower=pools[-1][0] if inlet else topo.water(*points[-1])
        level=gaussian_filter1d(np.clip(topo.ground(x,y)-.28,lower,upper),3.)
        level=np.minimum.accumulate(level)
        level+=(upper-level)*topo._fade(stations,1.,8.)
        level+=(lower-level)*topo._fade(line.length-stations,1.,8.)
        # At the east trail the survey is below the pool's last terrace.
        # Keep the crossing dry and hide this grade discontinuity below the path.
        under=np.minimum(topo.road(x,y)-.35,level)
        level+=(under-level)*topo._fade(path_dist,.16,3.2)
        if inlet:
            # The far side of this buried crossing re-emerges at the pool
            # level. No visible inclined sheet climbing the steep survey step.
            level[x<3131.35] = lower
        x0,y0,_,_=topo.bounds
        a,b,c,d=map(int,line.bounds)
        win=np.s_[b-y0-5:d-y0+7,a-x0-5:c-x0+7]
        yy,xx=np.indices(topo._bed[win].shape)
        xy=np.stack((xx+a-5,yy+b-5),axis=2)
        dist,idx=cKDTree(pos).query(xy)
        road_clear=sh.distance(sh.points(xy),paths)
        bank=level[idx]+np.clip((dist-width[idx]-.17)*.53,-.34,.29)
        bank=np.minimum(bank,topo.road(*xy.transpose(2,0,1))+.06+
                        np.minimum(road_clear,.6)*.9)
        if inlet:
            # A short overhang masks the end of the underground section.
            lip=(xy[:,:,0]>=3128)&(xy[:,:,0]<=3130)&(dist<1.65)
            bank[lip]=np.maximum(bank[lip],lower+.18)
        soil=topo._bed[win]
        skin=topo._surface[win]
        mask=topo._fade(dist,1.3,3.9)*(1.-topo._fade(road_clear,.52,1.75))
        mask*=1.-topo._fade(sh.distance(sh.points(xy),footprint),.2,.78)
        soil+=(bank-soil)*mask
        skin+=(bank-skin)*mask
        topo._water[win]+=(level[idx]-topo._water[win])*mask
        topo.elf_channels.append((pos,level,width,path_dist))


def _streams(rng):
    stream=mesh.Frame(key='Water')
    edge=mesh.Frame(key='ElfWeir')
    for pos,heights,widths,dist in topo.elf_channels:
        old=None
        tangent=np.gradient(pos,axis=0)
        tangent/=np.linalg.norm(tangent,axis=1)[:,None]
        for i,((x,y),h,w,(tx,ty),crossing) in enumerate(zip(pos,heights,widths,tangent,dist)):
            def at(s,z):
                return x+s*ty,y-s*tx,z
            # Overlap the submerged channel by a few centimetres to meet
            # both planes without laying a second surface over the pool.
            if i==0:x,y=x-.24*tx,y-.24*ty
            if i==len(pos)-1:x,y=x+.24*tx,y+.24*ty
            row=[at(s*w,h+.007) for s in (-1.18,1.18)]
            if old and abs(h-heights[i-1])<.6 and not (3129<x<3131.36):
                stream.q(old[0],row[0],row[1],old[1],'68b5b9')
            old=row
            if crossing>1.6 and rng.random()<.39 and abs(h-topo.ground(x,y))<.75:
                r=rng.uniform(.1,.32)
                u,v,_=at(rng.choice((-1,1))*w,h)
                edge.ball(u,v,max(topo.ground(u,v),h)-.04,r,rng.choice(
                    ('aea891','8fa070','83915e','88826e')),ry=.86,rz=.72,n=6)


def _spring(f,rng):
    # Small falls are point markers without a mapped downstream channel.
    # Water disappears into a crevice instead of extending a fictitious river.
    rock=f.sub(0,0,key='ElfWeir')
    fall=f.sub(0,0,key='ElfCascade')
    height=rng.uniform(.94,1.34)
    for i in range(11):
        a=i*tau/11
        r=rng.uniform(.44,.8)
        x,y=1.08*cos(a),.77*sin(a)
        high=.29+.74*height*max(0.,sin(a))
        rock.ball(x,y,-.12,r,rng.choice(('88865e','7b8564','6c735a','938e73')),
                  ry=.91,rz=(high+.12)/r,n=8)
        if high>.55:_plant(rock,x,y,high*.91,rng,.84)
    rock.ball(0,.64,.19,.96,'72845d',rz=(height-.18)/.96,n=8)
    fall.ball(0,-.55,.046,.89,'9bdaca',ry=.66,rz=.12,n=9)
    for k in range(3):
        x=(k-1)*.24
        w=rng.uniform(.052,.147)
        prev=None
        for y,h in [(.72,height*.94),(.52,height*.99),(.34,height*.97),(.20,height*.93),(.06,height*.85),(-.09,height*.72),(-.21,height*.54),(-.29,height*.345),(-.36,.085)]:
            row=[(x+s*w,y,h+.025) for s in (-1,1)]
            if prev:fall.q(*prev,row[1],row[0],'c0fff9')
            prev=row
        fall.ball(x,-.44,.141,.15,'c0fff9',rz=.62)


def _duck(f):
    f.ball(0,0,.052,.224,'f9ead0',ry=.62,rz=.55,n=12)
    f.ball(.138,0,.196,.098,'fff0cf',n=10)
    f.ball(.233,0,.18,.068,'e6a23f',ry=.7,rz=.29,n=9)
    f.rod((-.14,0,.085),(-.265,0,.151),.067,'fff4df',.012,n=7)
    for s in [-1,1]:
        f.ball(.174,s*.087,.21,.014,'342d2a',n=7)
        f.ball(-.044,s*.104,.076,.137,'e9d4b0',ry=.29,rz=.41,n=9)
        f.ball(-.044,s*.113,.082,.125,'fff3d7',ry=.29,rz=.38,n=8)


def _glint(f,x,y,h,scale):
    # Encode the billboard centre on a half-metre grid. Quad corners decode
    # in the vertex shader so all four vertices share the same motion.
    x,y,h = [round(t*2)*.5 for t in (x,y,h)]
    a = .09
    f.q((x-a,y,h-a),(x+a,y,h-a),(x+a,y,h+a),(x-a,y,h+a),
        (min(255,int(126*scale)),180,209))


def _plant(f,x,y,h,rng,scale):
    # Small fans of unequal fronds grow from the higher shoulders of the weir.
    for i in range(7):
        a = i*2.4+rng.random()*.46
        d = scale*rng.uniform(.18,.52)
        w = d*.12
        u,v = cos(a), sin(a)
        high = d*rng.uniform(.56,1.43)
        tip = x+u*d,y+v*d,h+high*.66
        base = x,y,h-.086
        p = x+u*d*.42-v*w,y+v*d*.42+u*w,h+high
        q = x+u*d*.42+v*w,y+v*d*.42-u*w,h+high
        ridge = x+u*d*.56,y+v*d*.56,h+high*1.09
        shade = rng.choice(('9cbf5f','8bbe6e','7ab077','67a973'))
        f.q(base,p,tip,ridge,shade)
        f.q(base,ridge,tip,q,mesh.shade(shade,.79))


def _dam(row,level,lower,high,split,rng):
    """Ribbed root, moss cap, rolled spillways and small skirts of whitewater."""
    bark = mesh.Frame(key='ElfWeir')
    fall = mesh.Frame(key='ElfCascade')
    leaves = mesh.Frame(key='ElfWeir')
    curve = np.array(row['中线'])
    radius = row['半径']
    old = None
    # Face positive s toward the lower pool even on the reverse-oriented islands.
    tangent = np.gradient(curve[:,:2],axis=0)
    tangent /= np.linalg.norm(tangent,axis=1)[:,None]
    sides = tangent[:,[1,0]]*[-1,1]
    scores = [np.count_nonzero(sh.contains_xy(lower,*(curve[:,:2]+k*sides*1.65).T) &
                               sh.contains_xy(high,*(curve[:,:2]-k*sides*.84).T)) for k in (-1,1)]
    if scores[0]>scores[1]: sides *= -1
    wet = sh.contains_xy(lower,*(curve[:,:2]+sides*1.65).T) & sh.contains_xy(high,*(curve[:,:2]-sides*.84).T)
    spills = set()
    next_index = 2
    for sample in np.flatnonzero(wet):
        if sample<next_index or sample>=len(curve)-2: continue
        if split and 11<=sample<=20: continue
        spills.add(sample)
        next_index=sample+rng.randint(5,13)
    run = 0.
    for i,((x,y,h),(nx,ny)) in enumerate(zip(curve,sides)):
        if i: run += hypot(x-curve[i-1,0],y-curve[i-1,1])
        def pt(s,d):
            return (x+s*nx,y+s*ny,d)
        cap = h+.19+.12*sin(run*.94)+.087*sin(run*.33)+.133*sin(.178*run+.7)
        # Worn scuppers, with a wider split in the first root.
        cracked = split and abs(i-16)<=1
        spill = i in spills or cracked
        if spill:cap = level-.04
        rr = radius*(1+.125*sin(run*.41)+.07*sin(run*.93))
        ring = []
        for a,d in [(-.81,-3.55),(-.99,-.58),(-.92,-.25),(-.78,-.1),(-.4,.02),
                    (-.13,.06),(.18,.04),(.4,0),(.62,-.06),(.8,-.15),(.93,-.3),
                    (.91,-.49),(.84,-.63),(.91,-.79),(.86,-1),(.73,-1.15),
                    (.67,-1.29),(.78,-1.64),(.88,-1.85),(.94,-2.06),(1,-3.55)]:
            ring.append(pt(a*rr,cap+d+.048*sin(1.71*run+d*3.3)+min(.22,abs(d)*.21)*sin(run*.52+d*1.2)))
        if old:
            for j,col in enumerate(('564938','6b5b3e','847355','819057','72944e',
                                    '8fb960','6e9d53','788448','82704d','736047',
                                    '5f4c3c','443e32','594a38','796449','655239',
                                    '4d4236','564a3c','675438','5a4c3e','494538')):
                if cracked and j>7:col=mesh.shade(col,.57 if i==16 else .86)
                bark.q(old[j],old[j+1],ring[j+1],ring[j],
                       mesh.shade(col,.97+.055*sin(run*.47+j)))
        old = ring
        if not spill and rng.random()<.55:
            leaves.ball(*pt(-.17,cap+.022),rng.uniform(.19,.53),
                        rng.choice(('709e54','97bb5d','87ab5d')),rz=.31,n=7)
            if rng.random()<.84:_plant(leaves,x,y,cap+.06,rng,rng.uniform(.52,1.12))
            if rng.random()<.48:
                u,v = tangent[i]
                for k in range(rng.randrange(2,6)):
                    a=rng.uniform(-.31,.31)
                    b=a+rng.uniform(-.17,.17)
                    tail=rng.uniform(.28,1.34)
                    def hanging(s,t,d):
                        return x+s*nx+t*u,y+s*ny+t*v,cap+d
                    colour=rng.choice(('72934e','69904e','557a4f','729e54'))
                    leaves.rod(hanging(.42*rr,a,-.016),hanging(1.005*rr,b,-.24),.095,colour,.08,5)
                    leaves.rod(hanging(1.005*rr,b,-.24),hanging(rr+.04,a,-tail),.081,colour,.009,5)
        # Old buttresses split at the water line. Build in the moving normal
        # frame, so no dangling ends on inside bends, and leave every fall open.
        if wet[i] and not spill and not {i-1,i+1}.intersection(spills):
            sprout = Random(3801+i+round(curve[0,0]*730.))
            if sprout.random()<.29+.21*sin(.159*run):
                u,v=tangent[i]
                drift=sprout.uniform(-.69,.69)
                bulge=sprout.uniform(.13,.49)
                def rootpoint(t,b,across,w):
                    X,Y,Z=pt(t*rr+b,cap+across)
                    return X+u*w,Y+v*w,Z
                split_width=sprout.uniform(.36,.93)
                for side in (-1,1):
                    sense=side*split_width
                    strength=sprout.uniform(.39,.79)
                    chain = [(rootpoint(.36,0,-.09,0),.23),
                             (rootpoint(.95,.055,-.3,drift*.26),.21),
                             (rootpoint(.89,bulge*.51,-.79,drift+.1*sense),.166),
                             (rootpoint(.84,bulge,-1.37,.76*drift+.29*sense),.129),
                             (rootpoint(.96,bulge*1.4,-1.94,.5*drift+.43*sense),.093),
                             (rootpoint(1.,bulge*2.,-2.82,.3*drift+.81*sense),.038)]
                    for idx,((a,r0),(b,r1)) in enumerate(zip(chain,chain[1:])):
                        c=('748941','645338','6f553a','544432','403e31')[idx]
                        bark.rod(a,b,r0*strength,c,r1*strength,8)
                        if idx<4:bark.ball(*b,r1*strength,c,n=7)
                for _ in range(sprout.randint(2,5)):
                    d=sprout.random()
                    leaf=rootpoint(.63+.23*d,.07,-.052-.17*d,sprout.uniform(-.38,.38))
                    leaves.ball(*leaf,sprout.uniform(.21,.39),sprout.choice(('658442','7d9e55','90a955')),rz=.54,n=7)
                    if d<.5:_plant(leaves,*leaf,sprout,sprout.uniform(.8,1.58))
        if not spill:continue
        u,v = tangent[i]
        low = level-2.2
        scale = rng.uniform(.105,.36) if not cracked else (.48 if i==16 else .23)
        drift=.124*sin(i*.67)
        # Flow curves over the lip. Alternate broad sheets with single threads.
        prev = None
        for s,d,w in [(-.92,.025,1.25),(.25,.051,1.12),(.76,.023,1.09),(.97,-.082,1),
                      (1.1,-.28,.83),(1.27,-.76,.71),(1.48,-1.42,.65),(1.6,-2.24,.75)]:
            a,b,z = pt(s*rr,level+d)
            width = w*scale*(.93+.15*sin(4*d+i))
            shift = -d*drift
            strip=[]
            for t in (-1.,-.6,.0,.47,1.):
                ridge=max(0.,-d)*.034*sin(6*t+i)-.051*t*t
                strip.append((a+u*(t*width+shift)+nx*ridge,b+v*(t*width+shift)+ny*ridge,z))
            if prev:
                for j in range(4):
                    fall.q(prev[j],prev[j+1],strip[j+1],strip[j],'c0fff9')
            prev=strip
        x1,y1,_ = pt(rr*1.6,low)
        x1,y1=x1+u*2.24*drift,y1+v*2.24*drift
        if sh.contains_xy(lower,x1,y1):
            for radius in (.41,.68):
                last=None
                for angle in np.linspace(-1.39,1.39,19):
                    tx,ty=cos(angle)*nx+sin(angle)*u,cos(angle)*ny+sin(angle)*v
                    arc=[(x1+tx*d,y1+ty*d,low+.018) for d in (radius,radius+.024)]
                    if last and sin(5.*angle+i)<.78:fall.q(*last,arc[1],arc[0],'a6ebe2')
                    last=arc
            for j in range(5):
                fall.ball(x1+rng.uniform(-.27,.27),y1+rng.uniform(-.27,.27),
                          low+.01,rng.uniform(.1,.35),'dbfffe',rz=.32,n=5)


def _shore(outline,pools,rng):
    edge = mesh.Frame(key='ElfWeir')
    ports = [xy[i] for xy,_,_,_ in topo.elf_channels for i in (0,-1)]
    pts = list(outline.segmentize(.76).coords)
    prev = None
    for i,(x,y) in enumerate(pts):
        h = min(reversed(pools),key=lambda row: row[1].distance(sh.Point(x,y)))[0]
        a,b = pts[i-1 if i else -2]
        c,d = pts[(i+1)%(len(pts)-1)]
        dx,dy = c-a,d-b
        size = max(.001,hypot(dx,dy))
        nx,ny = dy/size,-dx/size
        if not outline.is_ccw: nx,ny=-nx,-ny
        x1,y1 = x+nx*2.22,y+ny*2.22
        if min(hypot(x-u,y-v) for u,v in ports)<1.1:
            prev=None
            continue
        rim = [(x,y,h-3.5),(x,y,h+.018),(x+nx*.34,y+ny*.34,h+.12),
               (x+nx*1.34,y+ny*1.34,h+.19),(x1,y1,topo.ground(x1,y1)-.16)]
        if prev:
            for j,col in enumerate(('586447','7a894e','88a861','87a965')):
                edge.q(prev[j],rim[j],rim[j+1],prev[j+1],col)
        prev=rim
        if rng.random()<.4+.34*sin(x*.72+y*.31):
            scale=rng.uniform(.12,.59)
            edge.ball(x+nx*.12,y+ny*.12,h+.02,scale,rng.choice(
                ('8a9c72','879b55','819266','b3ac8d','97af5b')),ry=.83,rz=.53,n=8)
            if scale>.39:_plant(edge,x,y,h+.21,rng,.8)


def _living_water(pools,rng):
    f=mesh.Frame(key='ElfWeir')
    glints=mesh.Frame(key='ElfGlimmer')
    def stage(x,y):
        for h,p in reversed(pools):
            if sh.contains_xy(p,x,y): return h
        return topo.water(x,y)
    for rec,g in geo('小物件'):
        kind=rec['kind']
        if kind not in ('lily','reeds','firefly','fall','duck'):continue
        x,y=g.coords[0]
        z=stage(x,y)
        scale=rec.get('scale',1.)
        if kind=='duck':
            _duck(f.sub(x,y,z,rec['angle']))
        elif kind=='fall':
            _spring(f.sub(x,y,topo.z(x,y),rec['angle']),rng)
        elif kind=='reeds':
            base=max(z,topo.z(x,y))
            for j in range(4):
                _plant(f,x+rng.uniform(-.19,.19),y+rng.uniform(-.19,.19),base-.05,rng,scale*1.82)
        elif kind=='firefly':
            for j in range(19):
                _glint(glints,x+rng.uniform(-4,4),y+rng.uniform(-4,4),
                       z+rng.uniform(.75,3),rng.uniform(.54,1.2)*scale)
        else:
            for j in range(7):
                a=j*2.4
                u,v=x+scale*.136*j*cos(a),y+scale*.136*j*sin(a)
                r=scale*rng.uniform(.12,.29)
                leaf=f.sub(u,v,z+.019+j*.002,a)
                for k in range(11):
                    p,q=k*tau/12,(k+1)*tau/12
                    leaf.tri((r*cos(p),r*sin(p),.014),(r*cos(q),r*sin(q),.014),
                             (0,0,0),'6aaf70' if j%2 else '8aba68')
            for j in range(12):
                a=j*2.4
                f.ball(x+.082*cos(a),y+.082*sin(a),z+.083,.046,'f7eddd',rz=1.37,n=5)
            f.ball(x,y,z+.109,.061,'f7d373')
    for h,body in pools:
        x,y,X,Y=body.bounds
        for _ in range(325):
            a,b=rng.uniform(x,X),rng.uniform(y,Y)
            if sh.contains_xy(body,a,b):
                _glint(glints,a,b,h+rng.uniform(.49,2.1),rng.uniform(.47,1.37))


def build():
    pools, roots = stages()
    rng = Random(2707)
    water = mesh.Frame(key='ElfPool')
    footprint=sh.union_all([p for _,p in pools])
    for h,body in pools:
        water.flat(body,h,'54bfae')
        # Exposed banks behind the measured root when its outline diverges.
        bank = mesh.Frame(key='ElfWeir')
        for poly in sh.get_parts(body):
            for ring in (poly.exterior,*poly.interiors):
                pts=list(ring.coords)
                for (x,y),(u,v) in zip(pts,pts[1:]):
                    bank.q((x,y,h),(u,v,h),(u,v,h-3.45),(x,y,h-3.45),'574837')
    for gap in footprint.interiors:
        tile=sh.Polygon(gap)
        h = max(pools,key=lambda row:row[1].intersection(gap).length)[0]
        water.flat(tile,h,'54bfae')
    for i,(k,row) in enumerate(zip((1,2,3,4,4,5,6,6,6),roots,strict=True)):
        _dam(row,pools[k][0],pools[k-1][1],pools[k][1],i==0,rng)
    _shore(footprint.exterior,pools,rng)
    _living_water(pools,rng)
    _streams(rng)
