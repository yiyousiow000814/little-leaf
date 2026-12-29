"""Survey road skins, dropped kerbs, crossings and vehicle markings. XY metres, Z up."""
from collections import Counter
from math import atan2, ceil, cos, sin, pi, hypot
import json
import numpy as np
import shapely as sh
from scipy.spatial import cKDTree
from mesh import groups, collision, rgb, Frame

WHITE='f1eddb'
YELLOW='edbb52'
TACT='e5ad49'
IRON='52615d'
PAVING={
    '平石收边':('Kerb','c5bda9'),
    '早市街自己的铺地':('Paving','ddceac'),
    '匠人巷自己的铺地':('Paving','cfc4ac'),
    '灯火巷自己的铺地':('Herringbone','b98f7c'),
    '巷子':('Paving','d0c6af'),
    '柏油（公路）':('Asphalt','bbbcb3'),
    '柏油（大街）':('Asphalt','b2b4af'),
    '人行道石板':('Sidewalk','d9cdb7'),
    '步道红砖':('Path','bc9075')}
KINDS={*(f'zeb{i}' for i in range(4,12)),'kbay','bayb','cbay','bayg','bay','bayh','baya','lbay','busbox','arrow',
       'yield','giveway','stopline','refuge','dropw','dropk','grate','tactile','rtable'}


def _read(D,name):
    return json.loads((D/'地图'/(name+'.geojson')).read_bytes())['features']


def _geometry(key,tri,col,solid=False):
    # Same four rows as Frame.tri, emitted in compact batches for long streets.
    if not len(tri):return
    batch=np.empty((len(tri),4,3),'f4')
    batch[:,:3]=tri
    batch[:,3]=rgb(col) if isinstance(col,str) else col
    groups[key].extend(batch)
    if solid:collision.extend(batch[:,:3])


def _split(t,maxedge):
    # Bisect long edges on both neighbours, including across paving boundaries.
    done=[]
    while len(t):
        e=t-np.roll(t,-1,axis=1)
        lengths=np.einsum('ijk,ijk->ij',e,e)
        again=lengths.max(axis=1)>maxedge**2
        done.append(t[~again])
        ix=lengths[again].argmax(axis=1)
        p,q,r=t[again][np.arange(len(ix))[:,None],(ix[:,None]+np.arange(3))%3].transpose(1,0,2)
        mid=(p+q)*.5
        t=np.concatenate([np.stack([p,mid,r],1),np.stack([mid,q,r],1)])
    return np.concatenate(done) if done else t


def _triangles(g,spacing):
    # Clip very large surfaces before triangulating. Survey rings already
    # encode islands, crossroads, fillets and the inside of each city block.
    pieces=[]
    for poly in sh.get_parts(g):
        if poly.geom_type!='Polygon' or poly.area<.0005:continue
        if sh.get_num_coordinates(poly)<3000:
            pieces.append(poly)
            continue
        a,b,c,d=poly.bounds
        for x in np.arange(a,c,120):
            for y in np.arange(b,d,120):
                cut=sh.clip_by_rect(poly,x,y,x+120,y+120)
                if not cut.is_empty:
                    pieces.extend(sh.get_parts(cut if cut.is_valid else cut.buffer(0)))
    if not pieces:return np.empty((0,3,2))
    geoms=sh.segmentize(pieces,spacing)
    try:
        faces=sh.constrained_delaunay_triangles(geoms)
    except sh.errors.GEOSException:
        # At the cut between survey layers, duplicate sub-millimetre vertices
        # can confuse the ear clipper. Triangulate clean rings before refining.
        faces=[]
        for part in pieces:
            clean=sh.set_precision(sh.make_valid(part),.001)
            for ring in sh.get_parts(sh.set_precision(clean,0)):
                if ring.geom_type=='Polygon' and ring.area>=.0005:
                    faces.append(sh.constrained_delaunay_triangles(ring.simplify(.001)))
        if not faces:return np.empty((0,3,2))
    xy=sh.get_coordinates(faces)
    t=xy.reshape(-1,4,2)[:,:3]
    # Keep upward winding in survey space.
    v=t[:,1]-t[:,0]
    u=t[:,2]-t[:,0]
    det=v[:,0]*u[:,1]-v[:,1]*u[:,0]
    t[det<0]=t[det<0,::-1]
    return _split(t[np.abs(det)>1e-7],spacing*1.58)


def _xyz(xy,fn):
    xy=np.asarray(xy)
    z=fn(*xy.reshape(-1,2).T)
    return np.concatenate([xy,np.asarray(z).reshape(*xy.shape[:-1],1)],axis=-1)


def _fit_grade(tri,fn,tolerance,minlen=.28):
    # Add detail only where the interpolated triangle departs from the
    # sampled grade. Neighbours test the same midpoint on their common edge.
    parts=[]
    for _ in range(14):
        if not len(tri):break
        mids=.5*(tri+np.roll(tri,-1,axis=1))
        delta=tri[:,:,:2]-mids[:,:,:2]
        lengths=np.einsum('ijk,ijk->ij',delta,delta)
        valid=lengths>(minlen*.5)**2
        err=np.zeros_like(mids[:,:,2])
        coords=mids[valid]
        err[valid]=fn(*coords[:,:2].T)-coords[:,2]
        split=np.max(abs(err),axis=1)>tolerance
        parts.append(tri[~split])
        if not split.any():
            tri=tri[:0]
            break
        ix=np.flatnonzero(split)
        # Cutting the longest failing edge first keeps skinny boundary
        # faces from repeatedly producing nearly coincident midpoints.
        edge=np.where(abs(err[split])>tolerance,lengths[split],0).argmax(axis=1)
        p,q,r=tri[ix[:,None],(edge[:,None]+np.arange(3))%3].transpose(1,0,2)
        mid=mids[ix,edge]
        mid[:,2]+=err[ix,edge]
        tri=np.concatenate([np.stack([p,mid,r],1),np.stack([mid,q,r],1)])
    return np.concatenate(parts+[tri])


def _materials(paves):
    # Material priority is intentional: the custom stone streets overlap the
    # continuous asphalt mask. Remove that substrate before emitting any faces.
    parts={k:[] for k in PAVING}
    for p,g in paves:
        if not g.is_valid:g=g.buffer(0)
        parts[p['material']].append(g.simplify(.027))
    used=sh.Polygon()
    areas={}
    for k,seq in parts.items():
        g=sh.union_all(seq)
        if not used.is_empty and not g.is_empty:g=g.difference(used)
        areas[k]=g
        used=used.union(g)
        if k=='柏油（大街）':road=used
    return areas,road


class _Levels:
    """A continuous 12 cm footway with drops confined to the first metre."""
    def __init__(self,topo,road,objects):
        self.topo=topo
        self.road=topo.road
        self.edge=cKDTree(sh.get_coordinates(road.boundary.segmentize(.18)))
        ramps=[]
        tactile=[]
        for k,x,y,a,s in objects:
            if k in ('dropk','dropw','tactile'):
                # Drive arrows face into the site. Warning strips run along the kerb.
                if k!='tactile':a+=pi/2
                w=(1.03 if k=='dropw' else 1.89)*s
                ramps.append((x,y,cos(a),sin(a),w))
                tactile.append(k=='tactile')
        self.ramps=np.asarray(ramps,float).reshape(-1,5)
        self.tree=cKDTree(self.ramps[:,:2])
        # Return to full height ahead of the ribs, even on a shallow pavement.
        self.depth=np.ones(len(ramps))
        if tactile:
            self.depth[tactile]=np.clip(self.edge.query(self.ramps[tactile,:2])[0]-.28,.5,1.)

    def walk(self,x,y):
        pts=np.column_stack((x,y))
        ids=self.tree.query(pts,k=4,distance_upper_bound=5.)[1]
        i,j=np.nonzero(ids<len(self.ramps))
        lift=np.full(len(pts),.12)
        if len(i):
            u,v,c,s,w=self.ramps[ids[i,j]].T
            dx,dy=x[i]-u,y[i]-v
            side=(np.abs(c*dx+s*dy)-w)/.9
            across=(np.abs(c*dy-s*dx)-1.81)/.68
            # Overlapping gates share the lower edge but never lower a warning strip.
            ramp=np.maximum(side,across)
            depth=np.ones(len(pts))
            close=ramp<1.
            np.minimum.at(depth,i[close],self.depth[ids[i[close],j[close]]])
            d=self.edge.query(pts,distance_upper_bound=1.)[0]
            slope=((d-.10)/(depth-.10))[i]
            np.minimum.at(lift,i,.012+.108*np.clip(np.maximum(slope,ramp),0.,1.))
        return self.topo.road(x,y)+lift


def _kerbs(g,level):
    # Ring normals point into the footway on both external and internal rings.
    rings=sh.get_rings(sh.get_parts(sh.orient_polygons(g).segmentize(1.29)))
    xy,ids=sh.get_coordinates(rings,return_index=True)
    mask=ids[1:]==ids[:-1]
    p,q=xy[:-1][mask],xy[1:][mask]
    close=level.edge.query((p+q)*.5)[0]<.195
    a,b=_xyz(p,level.walk),_xyz(q,level.walk)
    c,d=b.copy(),a.copy()
    c[:,2]-=.32
    d[:,2]-=.32
    _geometry('Kerb',np.concatenate([np.stack([d,c,b],1),np.stack([d,b,a],1)]),'a39179')
    # Narrow coping above the riser with individual butt joints and a light bevel.
    a,b=a[close],b[close]
    e=b-a
    length=np.linalg.norm(e[:,:2],axis=1)
    keep=length>.044
    a,b,e=a[keep],b[keep],e[keep]/length[keep,None]
    axis=np.stack([-e[:,1],e[:,0],np.zeros(len(e))],1)
    a=a+e*.005+[0,0,.003]
    b=b-e*.005+[0,0,.003]
    c=b+axis*.154+[0,0,.009]
    d=a+axis*.154+[0,0,.009]
    _geometry('Kerb',np.concatenate([np.stack([a,b,c],1),np.stack([a,c,d],1)]),'c8b99e')
    return float(length.sum())

class _Surface:
    """Sample the actual road triangles for paint, including on steep hills."""
    def __init__(self,tri,fallback):
        self.tri=tri
        self.tree=cKDTree(tri[:,:,:2].mean(axis=1))
        self.fallback=fallback

    def __call__(self,x,y):
        xy=np.column_stack([x,y])
        h=np.empty(len(xy))
        pending=np.arange(len(xy))
        for k in (6,32):
            if not len(pending):break
            pts=xy[pending]
            ids=self.tree.query(pts,k=min(k,len(self.tri)))[1].reshape(len(pts),-1)
            a,b,c=self.tri[ids].transpose(2,0,1,3)
            e,f=b-a,c-a
            p=pts[:,None,:]-a[:,:,:2]
            def cross(m,n):return m[:,:,0]*n[:,:,1]-m[:,:,1]*n[:,:,0]
            det=cross(e,f)
            safe=np.where(np.abs(det)>1e-10,det,1)
            s,t=cross(p,f)/safe,cross(e,p)/safe
            valid=(s>=-1e-6)&(t>=-1e-6)&(s+t<=1.000001)&(np.abs(det)>1e-10)
            ix=np.arange(len(pts)),np.argmax(valid,axis=1)
            h[pending]=a[ix][:,2]+s[ix]*e[ix][:,2]+t[ix]*f[ix][:,2]
            pending=pending[~valid.any(axis=1)]
        if len(pending):h[pending]=self.fallback(x[pending],y[pending])
        return h


class _Marks:
    def __init__(self):
        self.tris=[]
        self.colors=[]

    def tri(self,f,pts,c=WHITE):
        self.tris.append(tuple(f.at(*p) for p in pts))
        self.colors.append(rgb(c))

    def rect(self,f,x,y,w,d,c=WHITE,h=.014):
        nx,ny=ceil(w/.81),ceil(d/.81)
        for i in range(nx):
            for j in range(ny):
                u,v=x-w*.5+i*w/nx,y-d*.5+j*d/ny
                a,b,l,r=[f.at(u+s*w/nx,v+t*d/ny,h)for s,t in ((0,0),(1,0),(1,1),(0,1))]
                self.tris.extend(((a,b,l),(l,r,a)))
                self.colors.extend((rgb(c),rgb(c)))

    def emit(self,fn,key):
        for start in range(0,len(self.tris),18000):
            t=np.asarray(self.tris[start:start+18000])
            xy,inv=np.unique(t[:,:,:2].reshape(-1,2),axis=0,return_inverse=True)
            t[:,:,2]+=fn(*xy.T)[inv].reshape(-1,3)
            # A long stroke over a ridge needs a support point in the middle.
            # Keep the same colour and local lift across both halves.
            cols=np.array(self.colors[start:start+18000])
            for _ in range(6):
                mid=t.mean(axis=1)
                diff=fn(*mid[:,:2].T)-mid[:,2]
                split=diff>-.003
                if not split.any():break
                _geometry(key,t[~split],cols[~split])
                v=t[split]
                lengths=np.linalg.norm((v-np.roll(v,-1,axis=1))[:,:,:2],axis=2)
                ix=lengths.argmax(axis=1)
                a,b,c=v[np.arange(len(v))[:,None],(ix[:,None]+np.arange(3))%3].transpose(1,0,2)
                m=(a+b)*.5
                m[:,2]=np.maximum(m[:,2],fn(*m[:,:2].T)+.013)
                t=np.concatenate([np.stack([a,m,c],1),np.stack([m,b,c],1)])
                cols=np.tile(cols[split],(2,1))
            _geometry(key,t,cols)
        self.tris.clear()
        self.colors.clear()


def _centrelines(D,road,marks,objects):
    # Interrupt the run before a junction or crosswalk, and ease the line
    # 1.3 m away from roadside parking where only one side has spaces.
    lanes=[]
    crossings=[]
    parked=[]
    for k,x,y,a,s in objects:
        if k in ('kbay','lbay'):parked.append((x,y))
        if k.startswith('zeb') or k in ('refuge','stopline','yield'):
            crossings.append((x,y))
    spots=cKDTree(parked or [(0.,0.)])
    cross=cKDTree(crossings or [(0.,0.)])
    for row in _read(D,'道路'):
        p=row['properties']
        if p['kind'] not in ('main','street','hw','rural','lane','ramp'):continue
        g=sh.geometry.shape(row['geometry'])
        lanes.append((p,g))
    nodes=cKDTree([q for p,g in lanes for q in (g.coords[0],g.coords[-1])])
    sh.prepare(road)
    dashes=0
    for p,g in lanes:
        if p['kind'] in ('lane','ramp') or p['width']<7:continue
        for axis in sh.get_parts(g.intersection(sh.box(*road.bounds))):
            if axis.geom_type!='LineString' or axis.length<10:continue
            samples=np.arange(4.2,axis.length-3,6.45)
            pos=sh.get_coordinates(sh.line_interpolate_point(axis,samples))
            tang=sh.get_coordinates(sh.line_interpolate_point(axis,samples+.41))-pos
            ok=(nodes.query(pos)[0]>6.6)&(cross.query(pos)[0]>5.85)
            if p['kind']=='hw':ok[:]=True
            for (x,y),(u,v) in zip(pos[ok],tang[ok]):
                a=atan2(v,u)
                side=0.
                if 8.5<=p['width']<12.2:
                    dist,i=spots.query((x,y))
                    if dist<23:
                        px,py=spots.data[i]-(x,y)
                        side=(1 if px*sin(a)-py*cos(a)>0 else -1)*1.3*min(1,(23-dist)/14)
                f=Frame(x,y,0,a)
                if not sh.contains_xy(road,*f.at(0,side)[:2]):continue
                marks.rect(f,0,side,2.64,.122)
                dashes+=1
    return dashes


def _bay(m,f,k,s):
    # Street and coach bay angles follow the long side. Ordinary off-street
    # stalls are measured along the line of the row.
    long,short={
        'bay':(5.2,3.1),'baya':(5.2,3.1),'bayb':(12.,3.9),'cbay':(12.,3.9),
        'bayg':(6.3,4.4),'bayh':(6.3,4.4),'busbox':(13.,2.79),
        'kbay':(6.8,2.6),'lbay':(6.8,2.6)}[k]
    if k in ('bay','baya','bayg','bayh'):f=f.sub(0,0,0,pi/2)
    c=YELLOW if k in ('lbay','busbox') else WHITE
    w=long*s-.092
    d=short*s-.091
    for sign in (-1,1):
        m.rect(f,sign*w/2,0,.092,d,c)
        if k=='busbox':
            for j in range(10):m.rect(f,(j-4.5)*w/10,sign*d/2,.79,.099,c)
        else:m.rect(f,0,sign*d/2,w,.093,c)
    if k=='lbay':
        m.rect(f,.06,0,1.15,.122,c)
        m.rect(f,-.476,-.221,.109,.511,c)
        for i in (-1,1):m.rect(f,.359*i,.187,.193,.191,c)
        for i in (0,1):m.rect(f,-.157+.366*i,-.232,.337,.304,c)
    if k in ('bayh','baya'):
        m.rect(f,-w/2+.94,0,1.44,1.43,'447da3')
        q=f.sub(-w/2+.92,0,.004)
        for j in range(12):
            a=j*.366
            m.rect(q.sub(-.11+.39*cos(a),.068+.39*sin(a),0,a),0,0,.074,.149)
        m.rect(q,.006,-.204,.09,.583)
        m.rect(q,.215,.007,.509,.091)
        m.rect(q,.437,.127,.089,.303)
        m.rect(q,-.031,-.497,.176,.174)


def _details(objects,marks,tiles,grates,lots,topo):
    for k,x,y,a,s in objects:
        f=Frame(x,y,0,a)
        if k.startswith('zeb'):
            width=int(k[3:])*s
            n=max(3,round(width/.96))
            for i in range(n):
                marks.rect(f,width*((i+.5)/n-.5),0,.52,3.2)
        elif k=='refuge':
            # Leave the entire pedestrian strip flush between the raised noses.
            for sign in (-1,1):
                p=f.sub(sign*2.299*s,0,0,pi if sign<0 else 0)
                x,y,_=p.at(0,0)
                p.h=topo.road(x,y)
                p.key='Kerb'
                p.b(0,0,.048,1.08,.882,.151,'b6aa92',True)
                p.rod((.54,0,-.022),(.54,0,.124),.439,'b6aa92',n=10)
                p.b(-.474,0,.135,.112,.865,.027,YELLOW)
                p.rod((.39,0,.125),(.39,0,.661),.069,IRON,n=7)
                p.rod((.39,0,.485),(.39,0,.602),.072,YELLOW,n=7)
        elif k=='stopline':marks.rect(f,0,0,3.92*s,.297)
        elif k in ('yield','giveway'):
            m=marks if k=='yield' else lots
            n=7 if k=='yield' else 10
            for j in range(n):
                u=(j-(n-1)/2)*.52*s
                for v in (.061,.354):m.rect(f,u,v,.311*s,.117)
                m.tri(f,[(u-.155*s,-.139,.015),(u,-.468,.015),(u+.155*s,-.139,.015)])
        elif k=='arrow':
            lots.rect(f,-.21,0,1.69*s,.21*s)
            lots.tri(f,[(.54*s,-.495*s,.016),(1.37*s,0,.016),(.54*s,.495*s,.016)])
        elif k in ('bay','baya','bayg','bayh','bayb','cbay','kbay','lbay','busbox'):
            _bay(marks if k in ('kbay','lbay','busbox') else lots,f,k,s)
        elif k=='grate':
            grates.rect(f,0,0,.694,.346,'4d5654',.011)
            grates.rect(f,0,0,.636,.286,'283636',.014)
            for j in range(8):grates.rect(f,(j-3.5)*.078,0,.029,.292,'747970',.017)
        elif k=='tactile':
            for j in range(10):
                u=(j-4.5)*.35*s
                tiles.rect(f,u,0,.341*s,.441,TACT,.022)
                for t in (-1,1):
                    tiles.rect(f,u+.079*t,0,.043,.307,'f2c55b',.027)
        elif k=='rtable':
            # The three raised crossings are in the station plaza.
            for i in range(16):
                h=.093*min(1,(min(i,15-i)+.5)/3)
                lots.rect(f,(i-7.5)*.488*s,0,.489*s,6.09*s,'c7b59b',h)
            for j in range(6):lots.rect(f,0,(j-2.5)*.98*s,3.2,.52,WHITE,.108)

def _surfaced(poly,spacing,fn,topo):
    def target(x,y):
        return np.maximum(fn(x,y),topo.ground(x,y)+.027)
    accuracy=.009 if getattr(fn,'__name__',None)=='walk' else .037
    tri=_fit_grade(_xyz(_triangles(poly,spacing),target),target,accuracy)
    # A crest can also occur inside a face while all three edges are clear.
    centres=tri.mean(axis=1)
    z=topo.ground(*centres[:,:2].T)
    clipped=centres[:,2]<z+.005
    if not clipped.any():return tri
    m=centres[clipped]
    m[:,2]=z[clipped]+.019
    a,b,c=tri[clipped].transpose(1,0,2)
    return np.concatenate([tri[~clipped],np.stack([a,b,m],1),np.stack([b,c,m],1),np.stack([c,a,m],1)])


def _trails(D,topo,occupied,counts):
    # Dirt tracks only exist in the centreline file. Do not use '地块.track',
    # which means the school running track and has a different surface.
    bounds=sh.box(*topo.bounds)
    tracks=[]
    for row in _read(D,'道路'):
        p=row['properties']
        if p['kind'] not in ('trail','track'):continue
        axis=sh.geometry.shape(row['geometry'])
        tracks.append(axis.buffer(p['width']/2,quad_segs=4).intersection(bounds))
        counts[p['kind']]+=1
    if tracks:
        dirt=sh.union_all(tracks).difference(occupied)
        path=_surfaced(dirt,1.29,topo.road,topo)
        _geometry('Kerb',path,'c7ac83',True)
        counts['dirt_m2']=round(dirt.area,2)

    # The profile reports chainage, so keep the surveyed centreline bends
    # and cut a timber nosing across each tread, following the cross slope.
    profiles=json.loads((D/'地图'/'道路高度.json').read_bytes())['道路']
    from path_stairs import apply
    revised=apply(D,topo,counts)
    for i,p in enumerate(profiles):
        if i in revised:continue
        if D.name=='小叶镇' and i in getattr(topo,'special_steps',{}):continue
        if not p['台阶']:continue
        axis=sh.LineString(p['线形'])
        for lo,hi in p['台阶']:
            if not bounds.contains(axis.interpolate((lo+hi)/2)):continue
            counts['stair_runs']+=1
            delta=abs(axis.interpolate(hi).z-axis.interpolate(lo).z)
            n=max(1,ceil((hi-lo)/.59),ceil(delta/.16))
            s=np.linspace(lo,hi,n+1)
            xy=sh.get_coordinates(sh.line_interpolate_point(axis,s))
            tangent=np.gradient(xy,axis=0)
            norm=tangent[:,::-1]*[-1,1]/np.maximum(.0001,np.linalg.norm(tangent,axis=1))[:,None]
            ribbon=xy[:,None,:]+norm[:,None,:]*np.linspace(-.424,.424,7)[None,:,None]*p['宽']
            v=_xyz(ribbon,topo.road)
            for a,b in zip(v,v[1:]):
                z=np.maximum(a[:,2],b[:,2])+.043
                f=Frame(key='Kerb')
                for j in range(6):
                    corners=np.array([a[j],b[j],b[j+1],a[j+1]])
                    corners[:,2]=[z[j],z[j],z[j+1],z[j+1]]
                    f.q(*corners,'b49b79',True)
                    u,w=([0,3] if a[j,2]<b[j,2] else [1,2])
                    if p['种类']=='trail':
                        f.rod(corners[u],corners[w],.033,'8b6345',n=5)
                    f.q(corners[u],corners[w],corners[w]-[0,0,.29],corners[u]-[0,0,.29],'89755c',True)
                    if j in (0,5):
                        l,t=(0,1) if j==0 else (2,3)
                        f.q(corners[l],corners[t],corners[t]-[0,0,.29],corners[l]-[0,0,.29],'89755c')
                counts['treads']+=1


def build(D,topo):
    objects=[]
    for row in _read(D,'小物件'):
        p=row['properties']
        k=p['kind']
        if k in KINDS or k.startswith('zeb'):
            objects.append((k,*row['geometry']['coordinates'],p['angle'],p['scale']))
    counts=Counter(k for k,*_ in objects)
    areas,road=_materials(topo.paves)
    level=_Levels(topo,road,objects)
    main=[]
    for material,poly in areas.items():
        key,c=PAVING[material]
        if poly.is_empty:continue
        if key=='Sidewalk':
            tri=_surfaced(poly,1.29,level.walk,topo)
            sidewalk=_Surface(tri,level.walk)
            counts['kerb_metres']=round(_kerbs(poly,level),2)
        elif key=='Path':
            # The reed boardwalk crosses a low riverbank. Stay on the
            # surveyed deck even where the terrain mask blends into the river.
            tri=_surfaced(poly,1.63,topo.road,topo)
        else:
            tri=_surfaced(poly,2.26,topo.road,topo)
            main.append(tri)
        _geometry(key,tri,c,True)
    _trails(D,topo,sh.union_all(list(areas.values())),counts)
    if D.name=='小叶镇':__import__('cliff_steps').build(D,topo,counts)
    crown=_Surface(np.concatenate(main),topo.road)
    marks,tiles,grates,lots=(_Marks() for i in range(4))
    _details(objects,marks,tiles,grates,lots,topo)
    counts['divider_dashes']=_centrelines(D,road,marks,objects)
    marks.emit(crown,'Marking')
    grates.emit(crown,'Drain')
    tiles.emit(sidewalk,'Marking')
    # Match the 24 mm overlay used by the town's off-street paving.
    # Guiding ribbons are polygons, unlike the warning tiles at crossing ends.
    guides=[]
    parking=[]
    for row in _read(D,'地块'):
        kind=row['properties']['kind']
        if kind=='tact':
            guides.append(sh.geometry.shape(row['geometry']).buffer(0))
        elif kind in ('parking','asphalt','plaza'):
            patch=_triangles(sh.geometry.shape(row['geometry']),1.6)
            if len(patch):parking.append(_xyz(patch,topo.z))
    base=_Surface(np.concatenate(parking),topo.z) if parking else topo.z
    lots.emit(lambda x,y:np.maximum(base(x,y),topo.ground(x,y))+.028,'Marking')
    if guides:
        strips=_xyz(_triangles(sh.union_all(guides).simplify(.025),.89),sidewalk)
        strips[:,:,2]+=.016
        _geometry('Marking',strips,'d6a450')
    counts['tact']=len(guides)
    counts['crossings']=len(json.loads((D/'地图'/'停车和过马路.json').read_bytes())['斑马线'])
    counts['surface_m2']={k:round(g.area,2) for k,g in areas.items()}
    return dict(counts)
