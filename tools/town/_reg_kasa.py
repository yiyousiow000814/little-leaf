"""Snow-free growing season. Keep each paddy inside its mapped perimeter."""
from math import ceil, floor, sin
import contourpy
import numpy as np
import shapely as sh
from mesh import Frame, shade
from streets import _geometry, _triangles


def steps(t, poly):
    # Break steep fields along the DEM, never along an arbitrary grid.
    x,y,u,v=poly.bounds
    xx=np.arange(floor(x)-1,ceil(u)+2)
    yy=np.arange(floor(y)-1,ceil(v)+2)
    z=t.grades[np.ix_(yy-t.bounds[1],xx-t.bounds[0])]
    surface=contourpy.contour_generator(x=xx,y=yy,z=z,fill_type='OuterOffset')
    core=sh.contains_xy(poly,*np.meshgrid(xx,yy))
    if not core.any():return
    pivot=float(np.median(z[core]))
    pitch=.96
    start=floor((z.min()-pivot)/pitch+.5)
    stop=ceil((z.max()-pivot)/pitch+.5)
    for i in range(start,stop):
        level=pivot+i*pitch
        pts,indices=surface.filled(level-pitch/2,level+pitch/2)
        for xy,edges in zip(pts,indices):
            shell,*holes=np.split(xy,edges[1:-1])
            mask=sh.Polygon(shell,holes).buffer(0)
            cut=poly.intersection(mask).buffer(-.105).simplify(.055)
            for g in sh.get_parts(cut):
                if g.area<3.2 or g.buffer(-.42).is_empty:continue
                yield g,round(level+.084,3)


def riverbank(t):
    # Vertical quay edges on the bay look wrong on the river. Spread the
    # approach fill laterally and round the cut on the unpaved banks only.
    from scipy.ndimage import gaussian_filter, distance_transform_edt as distance
    water=t._mask([(t.wet,1)])>0
    d=distance(~water)
    road=t._mask([(g,1) for _,g in t.paves])>0
    side,near=distance(~road,return_indices=True)
    original=t._bed.copy()
    native=t._expand(t._image('高度图_16位.png'))
    x,y,*_=t.bounds
    yy,xx=np.indices(d.shape)
    toe=t._water+.24
    dry=native+(toe-native)*t._fade(d,1.,11.)
    dx,dy=xx+x-22047.5,yy+y-6620.2
    south=t._fade(np.abs(dx-.24*dy),18.,34.)*t._fade(np.abs(dy),26.,55.)
    fill=t._road[tuple(near)]-.145-.81*side
    dry+=south*np.maximum(0,fill-dry)*(1-t._fade(d,1.,8.))
    smooth=gaussian_filter(dry,1.35)
    bank=toe+(smooth-toe)*(1-t._fade(d,1.,6.))
    weight=np.maximum(t._fade(d,5,16),south)
    weight*=(1-t._fade(side,.35,2.2))*(1-t._fade(d,1.65,2.9))
    bank=np.minimum(bank,np.where(side<1.6,t._road-.11,bank))
    # Keep the underpass open all the way to the water. Do not lift the
    # river channel or the road surface at the two ends of a crossing.
    t._bed+=(bank-original)*weight
    # Fit the shoreline to vector banks instead of the stair steps of
    # a binary one-metre mask. Preserve the authored water elevation.
    j,i=np.where((d<=5)&(distance(water)<3.))
    pts=sh.points(x+i,y+j)
    gap=sh.distance(pts,t.wet.boundary)
    gap[sh.contains(t.wet,pts)]*=-1
    # The two-metre tributary has no independent stage raster. Smooth
    # its water profile before meshing to prevent cuts through the bed.
    creek=(xx+x<21738)&(yy+y<6170)
    level=gaussian_filter(t._water,1.6)
    t._water[creek]=level[creek]
    stage=t._water[j,i]
    profile=stage+np.clip(gap*.39,-.72,.39)
    narrow=creek[j,i]
    profile[narrow]=stage[narrow]+np.clip(.46*(gap[narrow]-.23),-.65,.36)
    falloff=t._fade(np.abs(gap),1.05,3.1)
    t._bed[j,i]+=(profile-t._bed[j,i])*falloff
    t.bank_tint=np.zeros_like(t._bed)
    t.bank_tint[j,i]=t._fade(np.abs(gap),.31,1.9)
    ground=t._surface==original
    t._surface[ground]=t._bed[ground]


def prepare(t):
    riverbank(t)
    guard=sh.union_all([g for _,g in t.paves]+[g for _,g in t._rows('房子')]).buffer(.44)
    from scipy.ndimage import gaussian_filter
    t.grades=gaussian_filter(t._bed,1.95)
    t.beds=[]
    x0,y0,X,Y=t.bounds
    # Classify all plots before modifying any height sample.
    for i,(p,poly) in enumerate(t.plots):
        if not p['kind'].startswith('paddy'):continue
        for g,h in steps(t,poly.difference(guard)):
            t.beds.append((i,p['kind'],g,h))
    # The land mesh samples whole metres, while adjacent steps can be
    # closer than a metre. Lower all four corners under a touched cell.
    # A shared vertex belongs to the lower shelf, regardless of plot order.
    safe=t._mask([(guard,1)])==0
    source=t._bed.copy()
    for _,_,g,h in t.beds:
        l,b,r,u=g.bounds
        j,i=np.mgrid[max(0,int(b-y0)-1):min(Y-y0+1,ceil(u-y0)+2),
                     max(0,int(l-x0)-1):min(X-x0+1,ceil(r-x0)+2)]
        touched=sh.intersects(g,sh.box(x0+i-1,y0+j-1,x0+i+1,y0+j+1))
        a,b=j[touched],i[touched]
        t._bed[a,b]=np.minimum(t._bed[a,b],h-.09)
        keep=sh.contains_xy(g,x0+i,y0+j)&safe[j,i]
        t._surface[j[keep],i[keep]]=h
    outside=(t._surface==source)&safe
    t._surface[outside]=t._bed[outside]


def terrace(t):
    rng=np.random.default_rng(74025)
    summary=[]
    f=Frame(key='Bund')
    for index,k,g,h in t.beds:
        flooded=k=='paddyw'
        top=g.buffer(-.32,quad_segs=2)
        def sheet(poly,z,key,col):
            tri=_triangles(poly,3.6)
            if len(tri):_geometry(key,np.dstack((tri,np.full(tri.shape[:2],z))),col,True)
        sheet(top,h,'RiceMirror' if flooded or k=='paddy' else 'Field',
              '8dbdb0' if flooded else '8cba68' if k=='paddyg' else 'a0bf84')
        rim=g.difference(top)
        tint=shade('a6a35c',rng.uniform(.95,1.04))
        sheet(rim,h+.139,'Bund',tint)
        for ring in sh.get_parts(sh.orient_polygons(rim).boundary):
            xy=np.asarray(sh.segmentize(ring,1.05).coords)
            base=t.ground(*xy.T)
            for j,(a,b) in enumerate(zip(xy,xy[1:])):
                edge=b-a
                normal=np.array([edge[1],-edge[0]])/max(np.linalg.norm(edge),1e-5)
                foot=.075*normal
                low=min(h-.28,base[j]-.55,base[j+1]-.55)
                colour=shade('a2955d',.97+.036*sin(j))
                f.q((*(a+foot),low),(*(b+foot),low),(*b,h-.014),(*a,h-.014),colour)
                f.q((*a,h-.014),(*b,h-.014),(*b,h+.139),(*a,h+.139),shade(tint,.88))
        x,y,X,Y=top.bounds
        count=0
        if not flooded:
            v,u=np.mgrid[y:Y:.54,x:X:.53]
            u+=rng.uniform(-.05,.05,u.shape)
            v+=rng.uniform(-.032,.032,u.shape)
            mask=sh.contains_xy(top.buffer(-.17),u,v)
            u,v=u[mask],v[mask]
            count=len(u)
            if count:
                root=np.stack([u,v,np.full(count,h-.028)],axis=1)
                dx=np.array([.05,0,0])
                tip=root+np.array([.02,.04,1])*rng.uniform(.84,1.12,(count,1))*(.57 if k=='paddyg' else .34)
                col=np.array(shade('a8ce51' if k=='paddyg' else 'bace72',rng.uniform(.9,1.04)))
                _geometry('RiceSeed',np.stack([root-dx,root+dx,tip],axis=1),col*rng.uniform(.86,1,(count,1)))
        summary.append([index,k,*[round(v,2) for v in g.representative_point().coords[0]],h,round(top.area,2),count])
    return summary


def timber(p,f,t):
    # Tapered bark, exposed sapwood, end grain and chocks on both bearers.
    from random import Random
    rng=Random(round(f.x*10)*100000+round(f.y*10))
    s=p['scale']
    sample=[t.z(*f.at(x*s,y*s)[:2]) for x in (-3.8,0,3.8) for y in (-2.35,0,2.35)]
    base=max(sample)-f.h
    for x in (-3.44,0,3.44):
        f.b(x*s,0,base+.096*s,.31*s,5.64*s,.202*s,'724c36')
        for y in (-2.68,2.68):
            low=t.ground(*f.at(x*s,y*s)[:2])-f.h-.15
            f.b(x*s,y*s,(low+base+s)/2,.24*s,.18*s,base+s-low,'714830')
        for y in (-1.76,0,1.76):
            lo=t.ground(*f.at(x*s,y*s)[:2])-f.h-.12
            if lo<base:f.b(x*s,y*s,(lo+base)/2,.28*s,.28*s,base-lo,'553a2e')
    for row in range(3):
        for j in range(8-row):
            y=(j+.5*row-3.5)*.644*s
            z=base+(.502+.541*row)*s
            r=rng.uniform(.316,.328)*s
            left,right=-rng.uniform(3.83,4.24)*s,rng.uniform(3.8,4.24)*s
            bark=shade('845039',rng.uniform(.76,1.23))
            f.rod((left,y,z),(right,y,z),r,bark,.94*r,n=11)
            for x,d in [(left,-1),(right,1)]:
                for m,(w,col) in enumerate([(.83,'d7ad74'),(.59,'b77d49'),(.53,'d4a165'),(.14,'97613b')]):
                    f.rod((x+d*.005*m,y,z),(x+d*.005*(m+1),y,z),r*w,col,n=10)


def fixture(p,f,t):
    if p['kind']=='logs':
        timber(p,f,t)
        return True
    if p['kind']=='torii':
        from reg_banks import shrine
        shrine(f,p['scale'])
        for x in (-2.85,2.85):
            x*=p['scale']
            low=t.ground(*f.at(x,0)[:2])-f.h
            if low<-.2:f.rod((x,0,low-.1),(x,0,-.16),.432,'7b7670',n=12)
        return True
    if p['kind']!='ricerack':return False
    # A-frame poles reach the bed even on the irrigated plot.
    for x in (-3.08,0,3.08):
        for d in (-1,1):
            low=t.ground(*f.at(x,d*.68)[:2])-f.h
            f.rod((x,d*.68,low-.17),(x,-d*.08,2.14),.068,'865135',.048,n=9)
            f.rod((x,d*.34,1.03),(x+(.86 if x<1 else -.86),d*.11,1.81),.04,'975d3e')
        for z in (1.79,1.84,1.89):
            f.rod((x,0,z),(x,0,z+.044),.127,'d7b47e',n=9)
    for z in (.9,1.91):
        f.rod((-3.6,0,z),(3.6,0,z),.072,'a16c41',n=10)
        for side in (-1,1):
            f.rod((3.6*side,0,z),(3.61*side,0,z),.05,'dfb578')
    return True
