"""Seed only surveyed parcels; hydrology and the canopy layer use map metres."""
import io,random
import numpy as np
from PIL import Image
import shapely as sh
from scipy.ndimage import gaussian_filter,distance_transform_edt,map_coordinates
from mesh import Frame

COLORS=dict(meadow='9ab75f',plaza='d4b787',flower='839d50',fallow='b99762',
            schoolyard='c8ad86',grass_p='8eb258',asphalt='938f82',sandp='e5cc9d',
            paddy='86ab4e',paddyw='76a998',paddyg='cfb44e',gravel='cab795',
            stall_b='c1b097',stall_k='9c9788',stall_s='c6a98e',dvl='c6bca8')

def basin(files,water,bed,z,xx,yy,original):
    def stream(x,y):
        return min(z(x,y),z(x,y,original))-.41
    if '水面高度图_16位.png' not in files:
        return water,stream
    grid=np.asarray(Image.open(io.BytesIO(files['水面高度图_16位.png'])),float)
    valid=grid>0
    # Extrapolate wet cells to the bank, never mix in the zero sentinel.
    water_heights=grid[tuple(distance_transform_edt(~valid,return_distances=False,return_indices=True))]/50-200
    x0,y0,_,_=files['bounds']
    ij=[(yy-y0-3)/6,(xx-x0-3)/6]
    heights=map_coordinates(water_heights,ij,order=1,mode='nearest')
    mask=map_coordinates(valid.astype(float),ij,order=1,mode='nearest')
    wet=gaussian_filter(mask,1.65)>.43
    bed[wet]=np.minimum(bed[wet],heights[wet]-.28)
    # Merge contiguous wet runs before smoothing the shoreline.
    runs=[]
    for j,row in enumerate(wet):
        edges=np.flatnonzero(np.diff(np.r_[False,row,False]))
        for a,b in edges.reshape(-1,2):
            runs.append(sh.box(x0+a-.5,y0+j-.5,x0+b-.5,y0+j+.5))
    lake=sh.union_all(runs).buffer(2.3).buffer(-2.1).simplify(.23)
    zone=lake.buffer(1.4)
    sh.prepare(zone)
    def surface(x,y):
        return z(x,y,heights) if sh.contains_xy(zone,x,y) else stream(x,y)
    return water.union(lake),surface

def grow(meta,plots,z,area,avoid):
    r=random.Random(110)
    count={}
    margins={True:avoid.buffer(1.9),False:avoid.buffer(.32)}
    for p,g in plots:
        t=p['kind']
        orchard=t.startswith('fr_')
        if not orchard and t not in ('flower','paddy','paddyg','paddyw','veg'):continue
        field=g.intersection(area).buffer(-1.9 if orchard else -.51).difference(margins[orchard])
        if field.is_empty:continue
        sh.prepare(field)
        a,b,c,d=field.bounds
        spacing=5.95 if orchard else 1.57 if t=='veg' else 1.22
        palette=r.choice([('f9d483','ed9944'),('c87a85','f3bfac'),('8479ad','bcaade'),('f4f2d2','ffcf56')])
        for j,y in enumerate(np.arange(b+.24,d,spacing)):
            for x in np.arange(a+.23,c,spacing):
                u=x+r.uniform(-.15,.15)
                v=y+r.uniform(-.1,.1)
                if not sh.contains_xy(field,u,v):continue
                count[t]=count.get(t,0)+1
                h=z(u,v)
                if orchard:
                    radius=r.uniform(1.72,2.28)*(.59 if t=='fr_young' else 1.)
                    meta['trees'].append([u,h,v,radius,t,r.random()*6.28])
                else:
                    f=Frame(u,v,h,0,'Shrubs')
                    for k in range(4):
                        dx,dy=(k%2-.5)*spacing*.49,(k//2-.5)*spacing*.49
                        q=f.sub(dx,dy,z(u+dx,v+dy)-h,r.random()*.5)
                        top=r.uniform(.29,.57)
                        for side in (-1,1):
                            q.q((0,-.05,-.06),(.16*side,-.09,top*.72),(.21*side,.015,top),(.01,.081,0),
                                r.choice(['7d9b46','698d3f','93af4f']) if t!='paddyg' else 'cdaa50')
                        if t=='flower':
                            q.ball(.19,0,top,.128,r.choice(palette),n=4)
    meta['plantings']=count
