"""Measure the treads in the packed Godot streets, including the seven wheat villages.

Run with the unpacked #740 map directory and an output CSV path. Reports actual
tread-top support, not navigation or character traversal. Road indices are zero-based.
"""
import csv
from collections import Counter
from pathlib import Path
from types import SimpleNamespace
import sys

import numpy as np
import shapely as sh

from check_walks import GAME, data, block, cross
from check_cliff_steps import support
from path_stairs import plans, _ribbon


def stones(file):
    wheat=file.name=='village.json'
    meta=data(file)
    streams=[meta['village']] if wheat else meta['streams']
    surfaces=[]
    for i,rows in enumerate(streams):
        with (file.parent/('village.bin' if wheat else f'streets{i:02}.bin')).open('rb') as fp:
            if wheat:
                for _ in range(5):block(fp,True)
            for row in rows:
                skip=row[0]!='Stone'
                v=block(fp,skip)
                block(fp,True)
                block(fp,True)
                ix=None if wheat else block(fp,skip)
                if skip:continue
                if ix is not None and ix.size:v=v.reshape(-1,3)[ix.view('<i4')]
                tri=v.reshape(-1,3,3)
                faces=tri[np.ptp(tri[:,:,1],axis=1)<.001]
                if len(faces):surfaces.append(faces)
    tri=np.concatenate(surfaces)
    xy=tri[:,:,[0,2]]
    winding=cross(xy[:,1]-xy[:,0],xy[:,2]-xy[:,0])
    tri=tri[winding>1e-6]
    xy=tri[:,:,[0,2]]
    return SimpleNamespace(tri=tri,idx=sh.STRtree(sh.box(*xy.min(axis=1).T,*xy.max(axis=1).T)))


def check(place,source,followup,offsets):
    routes=plans(place)
    report=data(source)['path_stairs']
    assert report['routes']==list(routes)
    assert [(r['road'],r['stations']) for r in report['runs']]==[
        (i,section) for i,p in routes.items() for section in p['台阶']]
    t=stones(source) if report['treads'] else None
    for run in report['runs']:
        key=run['road']
        path=routes[key]['线形']
        axis=sh.LineString(path)
        a,b=run['stations']
        x,y,_=axis.interpolate((a+b)*.5).coords[0]
        def submit(start,stop,issue,level=''):
            east,south,_=axis.interpolate((start+stop)/2).coords[0]
            alt=[axis.interpolate(m).coords[0][2] for m in [start,stop]]
            (offsets if issue=='elevation' else followup).append([place.name,key,round(start,4),round(stop,4),round(east,3),round(south,3),
                             issue,round(stop-start,4),*np.round(alt,3),level])
        if 'reason' in run:submit(a,b,run['reason'])
        pts=[]
        rise=[]
        depth=[]
        for piece in run['parts']:
            s,z=np.transpose(piece['levels'])
            end=np.r_[s[1:],piece['end']]
            depth.extend(np.round(end-s,4))
            survey=sh.get_coordinates(sh.line_interpolate_point(axis,(s+end)/2),include_z=True)
            for start,stop,h,ref in zip(s,end,z,survey[:,2]):
                if abs(h-ref)>.50:submit(start,stop,'elevation',round(h,3))
                if round(stop-start,4)<.30:submit(start,stop,'short_tread',round(h,3))
            rise.extend(np.round(abs(np.diff(z)),3))
            left,right=_ribbon(axis,(s+end)*.5,.29)
            for xy in [left,(left+right)/2,right]:
                pts.extend(np.column_stack((xy,z)))
        missing=int((support(t,np.array(pts))[0]>.012).sum()) if pts else 0
        status=run.get('reason','steps')
        if 'existing' in run:status='special_'+run['existing']
        yield [place.name,key,a,b,round(x,2),round(y,2),status,len(depth),len(pts),missing,
               min(rise,default=''),max(rise,default=''),min(depth,default=''),sum(q<.300 for q in depth)]


def main(src,out):
    table=data(src/'共用/停车的地方/补台阶.json')['小路']
    towns=sorted((GAME/'town').glob('*/earth.json'))
    files=towns+sorted((GAME/'wheat').rglob('village.json'))
    report=[]
    followup=[]
    offsets=[]
    for file in files:
        place=data(file)['place']
        if place=='麦丘':place='麦丘村'
        if place not in table:continue
        source=file if file.name=='village.json' else file.parent/'streets.json'
        if data(source).get('path_stairs',{}).get('version')!=2:
            print('Awaiting bake',place)
            continue
        report.extend(check(src/place,source,followup,offsets))
    for name,records in [('followup',followup),('elevation',offsets)]:
        with out.with_name(out.stem+'_'+name+'.csv').open('w',newline='',encoding='utf-8-sig') as fp:
            w=csv.writer(fp)
            w.writerow('地方 道路序号 起米 止米 中点东 中点南 问题 长度米 设计起高米 设计止高米 踏面高程米'.split())
            w.writerows(records)
    with out.open('w',newline='',encoding='utf-8-sig') as fp:
        w=csv.writer(fp)
        w.writerow('地方 道路序号 起米 止米 中点东 中点南 状态 踏面数 采样数 未检出 最小级高米 最大级高米 最短踏面米 短于300毫米'.split())
        w.writerows(report)
    print(Counter(r[6] for r in report))
    print('routes',len(set(tuple(r[:2]) for r in report)),'surfaces / probes / missing',
          np.sum([r[7:10] for r in report],axis=0))
    return any(r[9] for r in report) or len(report)!=sum(len(p['台阶']) for plans_ in table.values() for p in plans_)


if __name__=='__main__':
    sys.exit(main(Path(sys.argv[1]),Path(sys.argv[2])))
