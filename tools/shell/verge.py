"""Local paving and landscaping in island metres. Never edit the atlas."""
from math import atan2, cos, sin, pi
import numpy as np
import shapely as sh
from scipy.ndimage import gaussian_filter
from mesh import Frame, groups

def tread_points(folder):
    """Local XZ coordinates from the lowest six millimetres of every tyre."""
    from pathlib import Path
    import json,struct,zlib
    folder=Path(folder)
    models={}
    with (folder/'cars.bin').open('rb') as f:
        def read():
            size,packed=struct.unpack('<II',f.read(8))
            return zlib.decompress(f.read(packed))
        for name in json.loads((folder/'cars.json').read_bytes()):
            v=np.frombuffer(read(),'<f4').reshape(-1,3)
            models[name]=np.unique(v[v[:,1]<.006,::2],axis=0)
            read();read();read()
    return models

def settle_yards(surface,xx,zz,ground,lots,hard,models):
    """Fit the smallest local soil correction beneath actual tread vertices.

    Preserve the road, walk and building foundations. Fit both triangulations
    of the terrain grid so the contact is stable even along a cell diagonal.
    """
    from scipy.optimize import lsq_linear
    ox,oz=xx[0,0],zz[0,0]
    for name,x,y,a in lots:
        tyres=models[name]
        px,py=(tyres@np.array([[cos(a),sin(a)],[-sin(a),cos(a)]])+[x-ox,y-oz]).T
        i,j=np.floor(px).astype(int),np.floor(py).astype(int)
        u,v=px-i,py-j
        # Bilinear and both possible triangle splits use the same four corners.
        cross=np.concatenate((np.minimum(u,v),np.maximum(0,u+v-1)))
        u,v=np.tile(u,2),np.tile(v,2)
        w=np.stack((1-u-v+cross,u-cross,v-cross,cross),axis=1)
        cells=j*surface.shape[1]+i
        ids,corners=np.unique(cells[:,None]+[0,1,surface.shape[1],surface.shape[1]+1],return_inverse=True)
        A=np.zeros((len(w),len(ids)))
        A[np.arange(len(w))[:,None],np.tile(corners.reshape(-1,4),(2,1))]=w
        error=ground(x,y)-A@surface.flat[ids]
        if np.max(abs(error))<.004:continue
        free=~sh.intersects_xy(hard,xx.flat[ids],zz.flat[ids])
        B=A[:,free]
        # Prefer a light touch across load-bearing corners; do not flatten
        # the entire yard to correct a single tyre.
        ridge=.18*np.eye(B.shape[1])
        dz=lsq_linear(np.vstack((B,ridge)),np.r_[error,np.zeros(len(ridge))],bounds=(-.45,.45)).x
        surface.flat[ids[free]]+=dz
        assert max(abs(error-B@dz))<.008, name

def fair(surface,xx,zz,streets,locked,drives,homes):
    # Minimize local changes of gradient in the built corridor. Keep the
    # original coast, door thresholds and flat floors as boundary conditions.
    old=surface.copy()
    points=sh.points(xx,zz)
    def field(polygon,reach):
        result=np.full(old.shape,float(reach))
        for poly in sh.get_parts(polygon):
            x,z,u,v=poly.bounds
            sl=np.s_[max(0,int(z-zz[0,0])-reach):int(v-zz[0,0])+reach+2,
                     max(0,int(x-xx[0,0])-reach):int(u-xx[0,0])+reach+2]
            result[sl]=np.minimum(result[sl],sh.distance(points[sl],poly))
        return result
    def ease(t):
        u=np.clip(t,0,1)
        return u*u*(3-2*u)
    # Rasterize the street footprint on the 1 m lattice only for the mask.
    from scipy.ndimage import distance_transform_edt
    distance=distance_transform_edt(~sh.intersects_xy(streets,xx,zz))
    # Keep the quay pavement at the low coastal terrace rather than
    # interpolating its vertices towards submerged terrain samples.
    shore=(distance<=1.5)&(old>0.)
    old[shore]=np.maximum(old[shore],2.03)
    surface[:]=old
    freedom=ease((10-distance)/6)*ease((old-1.66)/.35)
    freedom*=ease((field(locked,4)-.08)/.62)
    valid=(old>1.6).astype(float)
    weight=np.maximum(.001,gaussian_filter(valid,.88))
    for _ in range(25):
        smooth=gaussian_filter(surface*valid,.88)/weight
        surface[:]=old+(smooth-old)*freedom*.987
    # Retain the landing across the full width of a flat pad. The
    # approach eases out to the surrounding grade over the footway.
    flat=np.zeros_like(old)
    for plot in drives:
        x,z,u,v=plot.bounds
        sl=np.s_[int(z-zz[0,0])-4:int(v-zz[0,0])+6,
                 int(x-xx[0,0])-4:int(u-xx[0,0])+6]
        d=sh.distance(points[sl],plot)
        w=ease((3.25-d)/2.8)*freedom[sl]
        surface[sl]+=w*(old[sl]-surface[sl])
        flat[sl]=np.maximum(flat[sl],ease((1.12-d)/.99))
    # Smooth the outer corners too, without spreading the driveway's
    # level laterally into the next garden or the downhill footway.
    edge=freedom*(1-flat)*ease((3-distance)/2)
    norm=np.maximum(.001,gaussian_filter(valid,.72))
    for _ in range(6):
        surface[:]+=edge*(gaussian_filter(surface*valid,.72)/norm-surface)
    # Ease the two corners between a low porch and the high street.
    # Confine the extra support to the walk and its outer metre.
    for x,z,door_id in [(5840,15824,12162),(5983,15865,12120)]:
        sl=np.s_[z-zz[0,0]-8:z-zz[0,0]+8,x-xx[0,0]-5:x-xx[0,0]+7]
        d=sh.distance(points[sl],streets)
        w=ease((1.04-d)/.86)*ease((6.-np.hypot(xx[sl]-x,zz[sl]-z))/3.4)
        w*=1-flat[sl]
        home=next(h for h in homes if h['id']==door_id)
        normal=np.array(home['vector'])
        lip=np.array(home['door'])
        landing=sh.LineString([lip,lip+1.78*normal])
        anchor=ease((2.06-sh.distance(points[sl],landing))/1.26)
        patch=surface[sl]
        for _ in range(16):
            patch+=w*(gaussian_filter(patch,.86)-patch)
            patch+=anchor*(home['base']-.118-patch)

def tie_ins(ground,profiles):
    """Conform the back of a dropped sidewalk to the exact brick elevation."""
    def sample(x,y):
        z=ground(x,y)
        for i,u,v,a,end,edge,h in profiles:
            if i<6 or abs(x-u)>6 or abs(y-v)>6:continue
            d=(x-u)*cos(a)+(y-v)*sin(a)-edge
            across=abs((y-v)*cos(a)-(x-u)*sin(a))
            # The downhill corner of a steep apron needs the full run
            # to meet the gutter. Interpolate each lateral section to its
            # own landing, matching the pad and road tangents at the ends.
            run=end-edge
            if run>2.8 and -.25<=d<run and across<2.1:
                along=run-d
                c,s=cos(a),sin(a)
                X,Y=x+c*along,y+s*along
                gutter=ground(X,Y)
                t=max(0.,d/run)
                w=t*t*(3-2*t)
                tangent=(ground(X+.35*c,Y+.35*s)-gutter)/.35
                ramp=h-.002+w*(gutter-h+.002)+run*t*t*(t-1)*tangent
                fade=min(1.,max(0.,(across-1.22)/.88))
                return ramp+(z-ramp)*fade*fade*(3-2*fade)
            if d<-.25 or d>1.86 or across>2.1:continue
            t=min(1.,max(0.,(d-.19)/1.67,(across-1.19)/.91))
            # The dropped slabs rise 44 mm above terrain at this edge.
            return z+(h-.002-z)*(1-t*t*(3-2*t))
        return z
    return sample

def fixtures(road,walk,ramps,features):
    # Crossings are tied to the as-built kerbs, not the draft road width.
    result={}
    crossings=[(g,p["angle"]) for p,g in features("小物件") if p['kind'].startswith('zeb')]
    for p,q in features('小物件'):
        kind=p['kind']
        if kind not in ('grate','tactile'):continue
        if kind=='tactile':
            mid,a=min(crossings,key=lambda pair:q.distance(pair[0]))
            u=np.array([cos(a),sin(a)])
            base=np.array(mid.coords[0])
            if (np.array(q.coords[0])-base)@u<0:u=-u
            hits=sh.LineString([base,base+u*9]).intersection(road.boundary)
            edge=min(sh.get_parts(hits),key=mid.distance)
            pos=np.array(edge.coords[0])+u*.53
            angle=a+pi/2
            length,width=2.08,.58
            allowed=walk.intersection(ramps)
        else:
            # Search the nearest uninterrupted run of curb and use its
            # tangent. A driveway, ramp or sharp return cannot seat a grate.
            options=[]
            for ring in sh.get_rings(sh.get_parts(road)):
                if ring.distance(q)>1.2:continue
                d=ring.project(q)
                for shift in np.arange(-5,5.01,.1):
                    def at(s):
                        return np.array(ring.interpolate((d+shift+s)%ring.length).coords[0])
                    f=at(.44)-at(-.44)
                    f/=np.linalg.norm(f)
                    n=np.array([-f[1],f[0]])
                    if not road.contains(sh.Point(at(0)+.1*n)):n=-n
                    pos=at(0)+.238*n
                    footprint=sh.Polygon([pos+i*f+j*n for i,j in [(-.42,-.197),(.42,-.197),(.42,.197),(-.42,.197)]])
                    gap=footprint.distance(road.boundary)
                    if road.covers(footprint) and .019<gap<.06 and footprint.distance(ramps)>.52:
                        options.append((q.distance(sh.Point(pos)),pos,atan2(f[1],f[0])))
            assert options,q
            _,pos,angle=min(options,key=lambda item:item[0])
            length,width=.84,.394
            allowed=road
        frame=Frame(*pos,0,angle)
        shape=sh.Polygon([frame.at(i*length/2,j*width/2)[:2] for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]])
        assert allowed.covers(shape),(kind,q,shape.difference(allowed).area)
        result[kind,q.x,q.y]=(*pos,angle)
    return result

def mount(f,kind):
    """Drape the solid pieces on the final lane/footway triangles."""
    layer='Lane_' if kind=='grate' else 'Walk_'
    near=[]
    for key,faces in groups.items():
        if not key.startswith(layer):continue
        for a,b,c,_ in faces:
            if abs(f.x-a[0])<3 and abs(f.y-a[1])<3:
                near.append((a,b,c))
    triangles=np.asarray(near)
    index=sh.STRtree(sh.polygons(triangles[:,:,:2]))
    f=Frame(f.x,f.y,0,f.a,'Verge_'+str(len(groups)))
    if kind=='tactile':
        for col in range(7):
            for row in range(2):
                tile=f.sub((col-3)*.297,(row-.5)*.29)
                tile.b(0,0,-.005,.297,.29,.018,'87704d')
                tile.b(0,0,.002,.291,.284,.012,['b99a5c','bd9f62','c1a264'][(row+col)%3])
                for x in range(-2,3):
                    for y in range(-2,3):
                        u,v=x*.056,y*.056
                        tile.rod((u,v,.007),(u,v,.015),.016,'c8aa6e',.011,8)
    else:
        for j in range(12):
            x=(j-5.5)*.07
            f.b(x,0,-.005,.07,.39,.018,'182725')
            for side in (-1,1):
                f.b(x,side*.181,.004,.07,.031,.014,'777a6e')
            f.b(x,0,.006,.027,.336,.012,'70766a')
            f.b(x-.009,0,.012,.004,.33,.002,'a3a58e')
        for side in (-1,1):
            f.b(side*.409,0,.004,.022,.39,.014,'868875')
            for end in (-1,1):
                x,y=side*.377,end*.181
                f.rod((x,y,.01),(x,y,.014),.011,'40433f',.009,8)
    faces=groups[f.key]
    pts=np.array([face[:3] for face in faces]).reshape(-1,3)
    unique,inv=np.unique(pts[:,:2],return_inverse=True,axis=0)
    ids=index.nearest(sh.points(unique))
    corners=triangles[ids]
    normals=np.cross(corners[:,1]-corners[:,0],corners[:,2]-corners[:,0])
    offset=unique-corners[:,0,:2]
    level=corners[:,0,2]-(offset*normals[:,:2]).sum(1)/normals[:,2]
    pts[:,2]+=level[inv.ravel()]
    groups[f.key]=[(*points,face[3]) for points,face in zip(pts.reshape(-1,3,3),faces)]
