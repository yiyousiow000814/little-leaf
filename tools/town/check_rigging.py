"""Link the #740 harbour sails to their actual triangles, including tile cuts.
Usage: python tools/town/check_rigging.py <codex map directory> [--write]
"""
import argparse
from collections import defaultdict
import json
from math import cos, sin, pi
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
from check_walks import GAME, block, data


def anchors(place, dims):
    # Local seams from reg_port._sailing. Match at all three corners so a
    # mast or a stay sharing one end with the sail is never rolled up.
    for item in data(place/'地图/小物件.geojson')['features']:
        p=item['properties']
        k=p['kind']
        if k not in ('sailer','dhow'):
            continue
        x,z=item['geometry']['coordinates']
        a=p['angle']
        w=dims[k][2]*p.get('scale',1)
        mast=.113*w
        late=k=='dhow'
        h=w*(.821 if late else .904)
        if late:
            foot,head,clew=(.407*w,0,1.6),(-.294*w,0,h*1.17),(-.41*w,-.33,1.48)
        else:
            foot,head,clew=(mast,0,1.46),(mast,0,h-.344),(-.378*w,-.19,1.46)

        def place_point(P):
            u,v,y=P
            return [x+u*cos(a)-v*sin(a),y,z+u*sin(a)+v*cos(a)]
        points=[]
        for j in range(7):
            v=j/6
            for i in range(9):
                u=i/8
                q=[foot[n]*(1-v)*(1-u)+head[n]*v+clew[n]*(1-v)*u for n in range(3)]
                q[1]-=.07*w*sin(u*pi)*(1-v)
                points.append(place_point(q))
        yield 'main',points,(place_point(foot),place_point(head if late else clew)),88
        if not late:
            jib=list(map(place_point,[(mast+.168,0,h*.824),(w*.434,0,.973),(mast+.226,-.332,1.406)]))
            yield 'jib',jib,(jib[0],jib[1]),1


def cloth(folder, source, dims):
    metadata=data(folder/'streets.json')
    counts=metadata.get('harbour',{}).get('counts',{})
    count=counts.get('sailer',0)+counts.get('dhow',0)
    if not count:
        return None
    parts={}
    for i,rows in enumerate(metadata['streams']):
        with (folder/f'streets{i:02d}.bin').open('rb') as fp:
            for j,row in enumerate(rows):
                if row!=['Paint',0]:
                    for _ in range(4):block(fp,True)
                    continue
                v=block(fp).reshape(-1,3)
                block(fp,True)
                block(fp,True)
                assert not len(block(fp))
                parts[i,j]=v
    selected=defaultdict(list)
    found=0
    for kind,points,yard,num in anchors(source,dims):
        tree=cKDTree(points)
        n=0
        for key,v in parts.items():
            mask=tree.query(v,distance_upper_bound=.004)[0].reshape(-1,3)
            indices=np.nonzero(np.all(np.isfinite(mask),axis=1))[0]
            if not len(indices):
                continue
            n+=len(indices)
            for run in np.split(indices,np.flatnonzero(np.diff(indices)>1)+1):
                selected[key].append([int(run[0])*3,len(run)*3,*np.round(yard,4).tolist()])
        assert n==num,(folder,kind,points[0],n,num)
        found+=int(kind=='main')
    assert found==count
    return [{'size':len(parts[key]),'first':parts[key][0].tolist(),'cloth':spans}
            for key,spans in sorted(selected.items())]


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    dims=data(args.source/'共用/小物件名称和大小.json')['物件']
    result={}
    for path in sorted((GAME/'town').glob('*/streets.json')):
        district=path.parent
        if 'harbour' not in data(path):
            continue
        source=args.source/data(district/'earth.json')['place']
        rows=cloth(district,source,dims)
        if rows:
            result[district.name]=rows
            print(district.name,sum(span[1] for row in rows for span in row['cloth'])//3)
    assert result
    out=GAME/'kit/thunder/rigging.json'
    if args.write:
        out.write_bytes((json.dumps(result,ensure_ascii=False,indent=1)+'\n').encode())
    assert data(out)==result
