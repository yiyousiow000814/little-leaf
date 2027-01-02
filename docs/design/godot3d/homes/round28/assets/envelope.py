"""Compare the outer profiles and gaps of the two source meshes in pixels."""
from pathlib import Path
import csv
import sys
import numpy as np
import shapely

sys.path.insert(0,'tools/country')
from petal_assets import STYLES, load


def shape(tris,eye,d):
    f=540/np.tan(np.deg2rad(30))
    depth=d-tris[:,:,[0,2]]@eye
    y=f*(tris[:,:,1]-1.7)/depth
    x=f*(tris[:,:,[0,2]]@np.array([-eye[1],eye[0]]))/depth
    polygons=shapely.polygons(np.stack([x,y],axis=2))
    return shapely.union_all(polygons[shapely.area(polygons)>1e-9],grid_size=.0001)


def main(root):
    with Path(__file__).with_name('envelope.csv').open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.writer(f)
        out.writerow(['style','distance_m','azimuth_deg','max_boundary_px','p95_boundary_px','difference_sq_px','difference_percent'])
        for name in STYLES:
            meshes=[]
            for sub in ['模型','模型/远']:
                _,parts=load((root/sub/(name+'.glb')).read_bytes())
                meshes.append(np.concatenate([coords[0][idx] for _,coords,idx in parts]))
            for d in [25,27]:
                results=[]
                for deg in range(0,360,30):
                    a=np.deg2rad(deg)
                    eye=np.array([np.sin(a),np.cos(a)])
                    p,q=[shape(t,eye,d) for t in meshes]
                    samples=[]
                    for first,other in [(p,q),(q,p)]:
                        xy=shapely.get_coordinates(shapely.segmentize(first.boundary,.2))
                        samples.extend(shapely.distance(shapely.points(xy),other))
                    area=p.symmetric_difference(q).area
                    stat=np.max(samples),np.percentile(samples,95),area,100*area/p.union(q).area
                    results.append(stat)
                    out.writerow([name,d,deg,*np.round(stat,5)])
                print(name,d,'maxima',np.max(results,axis=0))


if __name__=='__main__':
    main(Path(sys.argv[1]))
