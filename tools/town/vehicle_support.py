"""Use rendered triangles beneath tyres, including the top of driveway paving.

Bake earth and streets before town_traffic. Samples remain in map metres.
"""
from pathlib import Path

import numpy as np
import shapely as sh

import topo
from check_walks import GAME, block, cross, data, meshes


class Ground:
    def __init__(self, file):
        info=data(file)
        folder=file.parent
        village=file.name=='village.json'
        x,y=info['origin']
        w,h=info['size']
        self.bounds=(x,y,x+w,y+h)
        with (folder/('village.bin' if village else 'ground.bin')).open('rb') as fp:
            if not village:block(fp,True)
            self.dem=block(fp).reshape(h+1,w+1)
        layers=['village'] if village else ['earth','streets']
        arrays=[tri for key in layers for tri in meshes(folder,key,info,{})]
        tri=np.concatenate(arrays) if arrays else np.empty((0,3,3))
        self._index(tri)

    @classmethod
    def from_geometry(cls,bounds,dem,tri):
        obj=cls.__new__(cls)
        obj.bounds=tuple(bounds)
        obj.dem=dem
        obj._index(tri)
        return obj

    def _index(self,tri):
        xy=tri[:,:,[0,2]]
        # Skip vertical walls and undersides of deep structures.
        mask=(np.abs(cross(xy[:,1]-xy[:,0],xy[:,2]-xy[:,0]))>1.e-6)
        self.tri=tri[mask]
        self.index=sh.STRtree(sh.box(*xy[mask].min(axis=1).T,*xy[mask].max(axis=1).T))

    def heights(self,xy,ref):
        """Prefer the top skin near the surveyed level, not a bridge overhead."""
        assert topo.bounds==self.bounds
        pts=xy.reshape(-1,2)
        expected=np.asarray(ref).reshape(-1)
        z=topo._sample(self.dem,*pts.T)
        a,b=self.index.query(sh.points(pts))
        tri=self.tri[b].astype(float)
        q=tri[:,:,[0,2]]
        u,v,w=q[:,1]-q[:,0],q[:,2]-q[:,0],pts[a]-q[:,0]
        det=cross(u,v)
        s,t=cross(w,v)/det,cross(u,w)/det
        inside=(s>=-1.e-6)&(t>=-1.e-6)&(s+t<=1.000001)
        h=tri[:,0,1]*(1-s-t)+tri[:,1,1]*s+tri[:,2,1]*t
        near=inside&(abs(h-expected[a])<.45)
        np.maximum.at(z,a[near],h[near])
        return z.reshape(xy.shape[:-1])


def support(D,fallback):
    """Bind once for a whole place, leaving non-vehicle fixtures untouched."""
    for f in (GAME/'town').glob('*/earth.json'):
        if data(f)['place']!=Path(D).name:continue
        if not (f.parent/'streets.json').is_file():break
        ground=Ground(f)
        if ground.bounds!=topo.bounds:break
        def wheel_height(x,y):
            ref=fallback(x,y)
            h=float(ground.heights(np.array([[x,y]]),[ref])[0])
            # A quay or a rail deck can be modelled in another layer.
            return h if abs(h-ref)<.45 else ref
        return wheel_height
    return fallback


# #740 bccee232. Available centreline span after reserving half body width
# against the platform perimeter, street, walls and nearby parked vehicles.
# Never suppress a different model or a car after a corrected map move.
HOLD = {
    ('雪口驿','car_g',6632.31,1160.04):1.710,
    ('云端城市','car_g',14452.68,2925.6):2.061,
    ('云端城市','car_g',14460.6,2918.9):.838,
    ('苔径口','car_g',2167.1,6287.5):1.715,
}


# Neither cutout includes the entire driveway. Do not clamp off-map wheel
# heights to the first row of terrain and display a vehicle across the seam.
CLIPPED = {
    ('沙漠绿洲','car_v',14292.94,7261.1):.95,
    ('热带岛屿','car2',6644.9,14430.):1.,
}


def withheld(place,k,x,y,scale):
    if CLIPPED.get((place,k,x,y))==scale:
        return dict(kind=k,x=x,y=y,reason='incomplete_tile',scale=scale)
    # A full lorry at these points enters warehouse 195 or 189.
    if place=='灯河港' and k=='lorry' and scale==1.0:
        available={(23787.6,13037.6):7.55,(23554.8,13117.2):8.4}.get((x,y))
        if available:
            return dict(kind=k,x=x,y=y,reason='short_bay',available=available,required=10.4)
    span=HOLD.get((place,k,x,y))
    if span is None or scale!=1.0:return None
    return dict(kind=k,x=x,y=y,reason='sidewalk_overlap',available=span,required=2.44)
