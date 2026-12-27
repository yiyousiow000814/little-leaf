"""Continuous metre distances for shell paving. Each layer has independent coverage."""
from PIL import Image, ImageDraw
import numpy as np
import shapely as sh
from shapely.affinity import rotate, translate
from shapely.geometry import box
from scipy.ndimage import distance_transform_edt, gaussian_filter
from math import degrees

def bake(features,paving,emit,dest,entries):
    scale=12
    shape=(340*scale,224*scale)
    layers=[Image.new("L",shape) for i in range(6)]
    def polygon(layer,g,val=255):
        def xy(q):
            return [(round((x-5680)*scale-.5),round((y-15780)*scale-.5)) for x,y,*_ in q]
        painter=ImageDraw.Draw(layers[layer])
        # Paint enclosing rings before the smaller polygons inside their holes.
        for geom in sorted(sh.get_parts(g),key=lambda q:q.envelope.area,reverse=True):
            if geom.geom_type!="Polygon":continue
            painter.polygon(xy(geom.exterior.coords),fill=val)
            for hole in geom.interiors:painter.polygon(xy(hole.coords),fill=0)
    parts=list(paving())
    for j,names in enumerate([['柏油','巷子','石砖'],['人行道石板'],['柏油'],['步道红砖']]):
        shapes=[sh.make_valid(g) for p,g in parts if p['material'] in names]
        if j==1:shapes.extend([sh.make_valid(g) for p,g in features('地块') if p['kind'] in ('pkwalk','parking')])
        if j==2:
            # Only the material channel changes. Extend the main-road colour
            # under the kerb so the flush edging only forms at lane crossings.
            from frontage import corridor
            polygon(j,corridor(features))
            continue
        polygon(j,sh.union_all([s.buffer(0) for s in shapes],grid_size=.001).simplify(.041,preserve_topology=True))
    walk=next(g for p,g in parts if p['material']=='人行道石板')
    polygon(5,entries.buffer(.12).intersection(walk),172)
    polygon(5,entries.intersection(walk),185)
    # Signed edge distance keeps sand/grass at the verge, away from the throat.
    yards=sh.union_all([g.buffer(0) for p,g in features('地块') if p['kind'] in ('dvf','dve')])
    polygon(4,yards.union(entries.intersection(walk)))
    crossings=[]
    for p,g in features('小物件'):
        k=p['kind']
        def rect(x,y,w,d):
            return translate(rotate(box(x-w*.5,y-d*.5,x+w*.5,y+d*.5),degrees(p['angle']),(0,0)),g.x,g.y)
        if k in ('zeb4','zeb6','zeb8'):
            crossings.append(g)
            n=int(k[-1])+2
            # Fine stripes use the survey transform directly in the shader.
            polygon(5,rect(0,0,n*.78+3,3.1))
        if k=='tactile':polygon(5,rect(0,0,1.34,.52),140)
    # Mark the through road only. Crossings and side junctions interrupt the dashes.
    road=next(g for p,g in features('道路') if p['kind']=='rural')
    # The mesh pass in markings.py phases the actual dashes after road shaping.
    # Keep the two-channel signs texture layout. The lane dashes now
    # follow the road triangles, just like the junction markings.
    import json
    (dest/'centreline.json').write_text(json.dumps([list(road.coords),[]]))
    with (dest/'crossings.json').open('w') as fh:
        json.dump([[g.x,g.y,p['angle'],int(p['kind'][-1])+2] for p,g in features('小物件') if p['kind'] in ('zeb4','zeb6','zeb8')],fh)
    def field(i):
        data=np.asarray(layers[i])>0
        d=distance_transform_edt(data).astype('f')-distance_transform_edt(~data).astype('f')
        d-=np.sign(d)*.5
        return np.clip(gaussian_filter(d,1.95 if i in (0,2) else 1.18)*12+128,0,255).astype('u1')
    with (dest/'streets.bin').open('wb') as f:
        emit(f,np.stack([field(i) for i in range(4)],-1).tobytes())
        emit(f,np.stack([field(4),np.asarray(layers[5])],-1).tobytes())
