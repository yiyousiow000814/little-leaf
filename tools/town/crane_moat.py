"""White Crane's two moats. Each surveyed sill separates level pools."""
from math import atan2, ceil

import numpy as np
import shapely as sh
from scipy.ndimage import distance_transform_edt as edt

from mesh import Frame


def reaches(t):
    levels=t._image('水面高度图_16位.png')
    j,i=np.indices(levels.shape)
    x,y=t.bounds[0]+6*i+3,t.bounds[1]+6*j+3
    cuts=[]
    for p,line in t._rows('线状物'):
        if p.get('name')=='护城河的拦水石':
            # Round-off at the bank can leave the last few millimetres open.
            a,b=np.array(line.coords)
            cuts.append(sh.LineString([a+.05*(a-b),b+.05*(b-a)]))
    for p,ring in t.plots:
        if p['kind']!='moat':
            continue
        net=sh.union_all([ring.boundary,*cuts])
        for g in sh.get_parts(sh.polygonize(sh.get_parts(net))):
            if not ring.contains(g.representative_point()):
                continue
            h,=np.unique(levels[sh.contains_xy(g,x,y)])
            assert h>0
            yield g,round(float(h),2)


def grade(t):
    """Use the low side under each vertical sill. Keep the bridge decks separate."""
    t.city_rings=list(reaches(t))
    assert len(t.city_rings)==13
    labels=t._mask([(g,n) for n,(g,_) in enumerate(t.city_rings,1)])
    valley=labels>0
    distance,indices=edt(~valley,return_indices=True)
    levels=np.array([0]+[z for _,z in t.city_rings])
    stage=levels[labels[tuple(indices)]]
    weight=t._fade(distance,2.,7.6)
    t._water+=weight*(stage-t._water)
    bed=stage+np.clip(.55*distance-1.,-1.,.25)
    # Four vertices support one metre of shore. Avoid a spike emerging on
    # the lower side at a shared boundary by checking all adjacent samples.
    from scipy.ndimage import minimum_filter
    bed[valley]=minimum_filter(bed,size=3)[valley]
    t._bed+=weight*(bed-t._bed)
    t.wet=t.wet.union(sh.union_all([g for g,z in t.city_rings]))


def surfaces(t,water):
    """Flat independent water meshes. No interpolation over a stone sill."""
    import streets
    if not getattr(t,'city_rings',None):
        return water
    banks=sh.union_all([g for g,z in t.city_rings])
    other=water.difference(banks)
    occupied=sh.Polygon()
    for g,z in sorted(t.city_rings,key=lambda row:row[1]):
        # Extend under the receding banks, never over a neighbour's pool.
        edge=g.buffer(3.2).difference(banks).difference(occupied)
        occupied=occupied.union(edge)
        triangles=streets._triangles(sh.set_precision(g.union(edge),.004).simplify(.009),2.1)
        vertices=np.concatenate((triangles,np.full((*triangles.shape[:2],1),z)),axis=2)
        streets._geometry('Water',vertices,'6ab5b8')
    return sh.set_precision(other,.004)


def sill(line,props,t):
    a,b=np.array(line.coords)
    levels=sorted(z for g,z in t.city_rings if g.distance(line.centroid)<.08)
    low,high=levels
    f=Frame(*((a+b)/2),high,atan2(*(b-a)[::-1]),'Stone')
    total=line.length+.74
    columns=ceil(total/1.22)
    pitch=total/columns
    thickness=props['thick']
    # Most of the stonework is submerged on the upstream side.
    height=low-1.55
    top=high+props['height']-.74
    f.b(0,0,(height+top)*.5-high,total,thickness,top-height,'746d5c',True)
    for j in range(columns):
        u=(j+.5)*pitch-total*.5
        f.b(u,0,top-high+.014,pitch-.009,thickness+.08,.12,
            ('bcab8c','afa183','b6a983','c6ae91')[j%4],True)
        for side in (-1,1):
            for k in range(ceil((top-low+.28)/.46)):
                f.b(u,side*thickness*.5,top-high-.27-k*.46,pitch-.021,.049,.442,
                    ('978974','8b8576','958874','807974','a49880')[(j+k*2)%5])
