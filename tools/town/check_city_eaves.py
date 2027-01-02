"""Measure projected overlaps of pitched tile surfaces in the baked Crane archive."""
import json
from pathlib import Path
import sys
import numpy as np
import shapely as sh
from audit_facades import read_block
from city_homes import load


def check_snow(folder,designs):
    """Compare every exported tile centre with the highest specified plane."""
    from city_alpine import planes
    meta=json.loads((folder/'houses.json').read_bytes())
    low=set()
    ice=set()
    count=0
    for i,groups in enumerate(meta['streams']):
        with (folder/f'houses{i:02d}.bin').open('rb') as fp:
            for material,k in groups:
                coords=np.frombuffer(read_block(fp),dtype='<f4').reshape(-1,3,3)
                read_block(fp)
                colors=np.frombuffer(read_block(fp),dtype='<f4').reshape(-1,3,4)[:,0,:3]
                read_block(fp)
                if k==-1:k=0
                if k not in designs or material not in ('Roofs','SnowDrift'):continue
                h=designs[k]
                p=h['位置']
                u,v=p['往右']
                norm=np.hypot(u,v)
                x,y=p['门面正中']
                if material=='SnowDrift':
                    cones=np.all(np.rint(colors*255)==[199,224,238],axis=1)
                    coords=coords[cones]
                    count+=len(coords)
                dx,z,dy=coords.astype(float).transpose(2,0,1)
                a=((dx-x)*u+(dy-y)*v)/norm
                b=((dx-x)*v-(dy-y)*u)/norm
                if material=='SnowDrift':
                    if sh.intersects_xy(sh.Polygon(h['外边']),a,b).any():ice.add(k)
                else:
                    a,b,z=a.mean(1),b.mean(1),z.mean(1)-p['一楼地板海拔']
                    for area,(A,B,C),_ in planes(h['外观']['屋顶'],'插进诊所'in h['外观']):
                        mask=sh.intersects_xy(area,a,b)
                        if (mask & (A*a+B*b+C>z+.003)).any():low.add(k)
    assert count>0
    print('icicle_triangles',count,'indoors',len(ice),'low_roofs',len(low))
    if ice or low:print('ice',sorted(ice),'roofs',sorted(low))
    return ice|low


def check(folder,designs):
    meta=json.loads((folder/'houses.json').read_bytes())
    patches={}
    for i,groups in enumerate(meta['streams']):
        with (folder/f'houses{i:02d}.bin').open('rb') as fp:
            for material,k in groups:
                points=np.frombuffer(read_block(fp),dtype='<f4').reshape(-1,3,3)
                for _ in range(3):read_block(fp)
                if k not in designs or material!='Roofs':continue
                if skirt:=designs[k]['外观'].get('腰檐'):
                    # These are street-level shop awnings, not gables.
                    base=designs[k]['位置']['一楼地板海拔']
                    awning=np.isclose(points[:,:,1].min(axis=1),base+skirt['从'],rtol=0,atol=.001)
                    awning&=np.isclose(points[:,:,1].max(axis=1),base+skirt['到墙'],rtol=0,atol=.001)
                    points=points[~awning]
                triangles=sh.polygons(points[:,:,[0,2]])
                surface=sh.union_all(triangles[sh.area(triangles)>1e-7])
                patches[k]=surface if k not in patches else patches[k].union(surface)
    assert patches.keys()==designs.keys()
    owners=list(patches)
    tree=sh.STRtree(list(patches.values()))
    hits={}
    for i,k in enumerate(owners):
        for j in tree.query(patches[k],predicate='intersects'):
            if j<=i:continue
            l=owners[j]
            area=patches[k].intersection(patches[l]).area
            if area>1.e-5:hits[k,l]=area
    print('owners',len(owners),'overlaps',len(hits),'area_m2',round(sum(hits.values()),5),
          '4452/4453_m2',round(hits.get((4452,4453),0),5))
    if hits:print('largest',sorted(hits.items(),key=lambda item:-item[1])[:8])
    return hits


if __name__=='__main__':
    folder=Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).resolve().parents[2]/'game/town/crane'
    hits=check(folder,load(Path(sys.argv[1])/'白鹤城'))
    if len(sys.argv)==2:
        snow=check_snow(folder.parent/'snow',load(Path(sys.argv[1])/'雪山村庄'))
        if hits or snow:raise SystemExit(1)
