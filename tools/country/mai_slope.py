"""A01: sample the four supplied levels for the terrain under the two lots."""
from pathlib import Path
import json
import sys
import numpy as np
import shapely as shp
import trimesh

def bake(spec):
    game = Path('game')
    data = json.loads(Path(spec).read_bytes())
    site = data['放到世界']
    origin = np.array(site['position'])
    theta = np.deg2rad(site['rotation_y_度'])
    xz = np.array([[np.cos(theta),-np.sin(theta)],[np.sin(theta),np.cos(theta)]])
    terrain = trimesh.load(game/'slope_homes/ground.glb').to_geometry()
    patches = []
    for h in [-.12, 1.745, 2.40, 4.08]:
        tri = terrain.triangles[np.abs(terrain.triangles_center[:,1]-h)<.004]
        faces = tri[:,:,[0,2]]@xz + origin[[0,2]]
        patches.append(shp.union_all([shp.Polygon(p) for p in faces]).buffer(.01))
    pond = shp.Polygon(data['水池']['边'])
    lots = [shp.Polygon(a['边']) for a in data['地要整平的范围']]
    x, z = np.mgrid[7280:7326,8631:8668]
    points = shp.points(x,z)
    # House footprints are holes in ground.glb. The ground under both
    # upper and lower rooms of 11051 belongs below the lower floor.
    lower, upper = (shp.distance(a,points) for a in lots)
    grade = np.where(lower < upper,63.18,65.045)
    for surface, y in reversed(list(zip(patches,[63.18,65.045,65.70,67.38]))):
        grade[shp.distance(surface,points)<1.12] = y
    grade[shp.distance(pond,points)<1.15] = 62.49
    border = np.minimum(lower,upper)
    weight = np.clip((1.56-border)/.67,0,1)
    np.stack((grade,weight),axis=-1).astype('<f4').tofile(game/'terrain/places/mai_slope.bin')

if __name__ == '__main__':
    bake(sys.argv[1])
