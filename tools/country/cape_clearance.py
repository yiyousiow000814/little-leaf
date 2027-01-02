"""Check occupied volume against every wall, hinge, grip and open rolling slat."""
import csv
import sys
import numpy as np
from math import cos, sin, pi
from pathlib import Path
from cape import read, TARGET, unpack


def overlaps(tris, lower, upper):
    """Triangle/box separating-axis test, including diagonal decorative struts."""
    lower,upper = np.array(lower),np.array(upper)
    keep = ((tris.min(1)<upper)&(tris.max(1)>lower)).all(1)
    tris = tris[keep]
    if not len(tris):
        return 0
    points = tris - (lower+upper)*.5
    edges = points - np.roll(points,1,axis=1)
    normal = np.cross(edges[:,0],edges[:,1])
    axes = np.concatenate([normal[:,None]]+[np.cross(edges,axis) for axis in np.eye(3)],axis=1)
    radius = abs(axes) @ ((upper-lower)*.5)
    dots = points @ axes.transpose(0,2,1)
    inside = (dots.min(1)<=radius+1.e-9)&(dots.max(1)>=-radius-1.e-9)
    return inside.all(1).sum()


def triangles(fp,groups):
    parts = []
    for _,count in groups:
        parts.append(unpack(fp).reshape(count,3,3))
        unpack(fp)
        unpack(fp)
    return np.concatenate(parts)


def main(folder,report):
    data = read(folder/'index.json')
    out = []
    with (folder/'shells.bin').open('rb') as fp:
        for key,(offset,groups,bounds) in data['streams'].items():
            fp.seek(offset)
            shell = triangles(fp,groups)
            for idx,(x,y,z,a,w,h,style,leaves) in enumerate(data['doors'][key]):
                right = [cos(a),0,sin(a)]
                into = [sin(a),0,-cos(a)]
                local = (shell - [x,y,z]) @ np.array([right,into,[0,1,0]]).T
                opened = []
                for j,(u,v,sign,surfaces) in enumerate(leaves):
                    p = triangles(fp,surfaces)
                    if style=='lift':
                        p = p + [0,.58 + (j+.5)*h/8+.64-.2*pi,h+.07]
                    else:
                        p = p[:,:,[2,0,1]]*[sign,sign,1]+[u,v,0]
                    opened.append(p)
                bottom = [-.29,-.20,.020]
                top = [.29,.64 if style!='porch' else .46,1.84]
                static = overlaps(local,bottom,top)
                moving = overlaps(np.concatenate(opened),[-.29,-1.5,.020],[.29,1.5,1.84])
                if static or moving:
                    print('CHECK',key,idx,style,static,moving)
                out.append([key,idx,style,*np.round([x,y,z,into[0],into[2]],6),w,h,static,moving])
    if report:
        with Path(report).open('w',encoding='utf-8-sig',newline='') as fp:
            tab = csv.writer(fp,lineterminator='\n')
            tab.writerow('编号 序号 样式 门心东 一楼 门心南 向内东 向内南 宽 高 静态侵入面数 全开门扇侵入面数'.split())
            tab.writerows(out)
    print(len(out),'openings',sum(r[-2]>0 for r in out),'wall obstructions,',sum(r[-1]>0 for r in out),'leaf obstructions')
    assert len(out)==203 and not any(r[-1] or r[-2] for r in out)


if __name__=='__main__':
    main(TARGET,sys.argv[1] if len(sys.argv)>1 else None)
