"""Periodic height and crack fields for the world-space terrain shader."""
from pathlib import Path
import numpy as np
from scipy.ndimage import map_coordinates, gaussian_filter
from scipy.spatial import cKDTree

rng = np.random.default_rng(740)
size = 1024
v,u = np.indices((size,size),dtype=np.float32)/size
def noise(count):
    lattice=rng.uniform(-1,1,(count,count)).astype(np.float32)
    return map_coordinates(lattice,[v*count,u*count],order=3,mode='grid-wrap')
def normalized(field):
    return (field-field.mean())/field.std()

# Three-dimensional shading uses different projections of this periodic domain.
# Bend the fracture boundaries at multiple frequencies to avoid polygonal tiles.
def joints(count,warp):
    x=u+warp*(noise(6)+.27*noise(19)+.09*noise(45)+.03*noise(133))
    y=v+warp*(noise(6)+.27*noise(19)+.09*noise(45)+.03*noise(133))
    coords=np.stack((x,y),axis=-1)
    dist,idx=cKDTree(rng.random((count**2,2)),boxsize=1).query(coords,k=2,workers=3)
    edge=(dist[:,:,1]-dist[:,:,0])*count
    surface=np.clip(edge*6,0,1)
    planes=rng.uniform(.55,1.,count**2)[idx[:,:,0]]
    return gaussian_filter((.6*surface+.4*np.minimum(1.,edge*1.45))*planes,.78,mode='wrap')

grain=normalized(sum(noise(9*2**i)*.65**i for i in range(7)))
ridges=sum((1.-abs(noise(6*2**i)))*.62**i for i in range(7))
faults=joints(10,.028)
stones=joints(39,.006)
# Correlate fissures and roughness. Store scalar channels only, no baked light.
slab=normalized(ridges+.87*faults+.1*grain)
rough=normalized(noise(55)+.63*noise(103)+.45*noise(191)+.33*noise(375))
layers=np.stack([.5+.18*slab,stones,.50+.19*grain,.5+.19*rough],axis=-1)
out=Path(__file__).resolve().parents[2]/'game/terrain/minerals.bin'
np.rint(np.clip(layers,0,1)*255).astype('uint8').tofile(out)
print(out.name,out.stat().st_size)
