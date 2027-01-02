"""Rebuild only hospital 2350's visible wall skin and existing door schedule.
Run from repo root using Python with NumPy and Shapely 2.2. The original
interior collision bank and the street doors remain authoritative.
"""
from pathlib import Path
import json
import struct
import subprocess
import zlib

import numpy as np
import shapely as sh

SOURCE = '83ed1729:docs/design/world/codex/星川/房子设计/大房子/大房子.json'
TARGET = Path('game/terrain/rooms/hospital.bin')
HOME = next(h for h in json.loads(subprocess.check_output(
    ['git','-c','gc.auto=0','show',SOURCE])) if h['编号']==2350)


def paint(value):
    return np.r_[np.array(list(bytes.fromhex(value[1:]))),5]/255.


def footprint(layer):
    return sh.union_all([sh.Polygon(ring[0],ring[1:])
                         for block in layer['块'] for ring in block['形']])


def door_row(d):
    m,a,w=d['中'],d['在'],d['宽']
    tangent=np.array([1.,0.]) if d['向']=='u' else np.array([0.,1.])
    normal=np.array([-tangent[1],tangent[0]])
    center=np.array([m,a] if d['向']=='u' else [a,m])
    return center,tangent,normal,w


def schedule(level):
    wall=sh.union_all([footprint(r) for r in level['墙'] if r['底']<2.1])
    fixed=wall.union(sh.union_all([sh.box(*f['范围']) for f in level['家具']+level['楼梯']]))
    sh.prepare(fixed)
    halls=sh.union_all([sh.box(*q['范围']) for q in level['房间'] if q['类']=='过道'])
    swings=[]
    result=[]
    for d in level['门']:
        center,tangent,normal,w=door_row(d)
        if d.get('大门'):continue
        kind={'木门':0,'lift':1,'没有门扇的门口':2}[d['式']]
        rotation=0 if tangent[0] else 1
        pivot=side=0
        if kind==0:
            options=[]
            for sign in [1,-1]:
                for direction in [1,-1]:
                    pin=center-sign*(w*.5-.042)*tangent
                    t=np.linspace(0,np.pi*.5,49)
                    path=pin+(w-.058)*(np.cos(t)[:,None]*sign*tangent+np.sin(t)[:,None]*direction*normal)
                    # Leave 16 mm at both stops. The far corner's sweep
                    # adds less than a millimetre to the long radius.
                    sector=sh.Polygon([pin,*path]).buffer(.003).union(sh.Point(pin).buffer(.034))
                    # Rounded jamb end and the door handle stay clear of adjacent furniture.
                    handle=pin+(w-.165)*(np.cos(t)[:,None]*sign*tangent+np.sin(t)[:,None]*direction*normal)
                    sector=sector.union(sh.LineString(handle).buffer(.095))
                    if sh.intersects(fixed,sector):continue
                    if any(q.intersects(sector) for q in swings):continue
                    inside=not halls.contains(sh.Point(center+normal*.4*direction))
                    options.append((inside,sign,direction,sector))
            assert options,(level['地板高'],d)
            _,pivot,side,sector=max(options,key=lambda item:item[0])
            swings.append(sector)
        result.append([float(center[0]),level['地板高'],-float(center[1]),rotation,w,d['高'],kind,pivot,side,d['墙厚']])
    # The gaps at both stair landings are listed under stairs rather
    # than doors. The original floor rectangles end at each wall face.
    for stair in level['楼梯']:
        side=stair['口子']
        assert side in ('E','W')
        left,front,right,rear=stair['范围']
        x=left-.075 if side=='W' else right+.075
        slit=sh.LineString([(x,front),(x,rear)]).difference(footprint(level['墙'][0]))
        assert slit.geom_type=='LineString' and abs(slit.length-2.5)<.001
        result.append([x,level['地板高'],-slit.centroid.y,1,slit.length,0,3,0,0,.15])
    return result


def walls(level):
    # Extrude the boundaries of the merged wall polygons. The old wedges
    # generated two coplanar quads along every hidden triangulation edge.
    face=[]
    white=paint(level['墙色'])
    lining=paint(level['护墙板'])
    rooms=sh.union_all([sh.box(*r['范围']) for r in level['房间']
                        if r['类'] not in ('厕所','储藏','楼梯','lift','洗澡')])
    sh.prepare(rooms)
    z=level['地板高']
    last=sh.Polygon()
    def cap(area,height,up):
        for triangle in sh.constrained_delaunay_triangles(area).geoms:
            corners=list(sh.orient_polygons(triangle,exterior_cw=up).exterior.coords)[:3]
            for u,v in corners:face.append((u,z+height,-v,0,1 if up else -1,0,*white))
    bands=level['墙']
    for layer in bands:
        base=layer['底']
        top=layer['顶']
        body=sh.orient_polygons(footprint(layer))
        if base>0:
            cap(last-body,base,True)
            cap(body-last,base,False)
        for ring in sh.get_rings(sh.get_parts(body)):
            points=np.array(ring.coords)
            for a,b in zip(points[:-1],points[1:]):
                delta=b-a
                if np.linalg.norm(delta)<.0001:continue
                nx,ny=np.array([delta[1],-delta[0]])/np.linalg.norm(delta)
                edge=(a+b)*.5+np.array([nx,ny])*.025
                lined=base<1.05 and rooms.covers(sh.Point(edge))
                levels=[base,1.05,top] if lined and top>1.05 else [base,top]
                for lo,hi in zip(levels[:-1],levels[1:]):
                    ink=lining if lined and hi<=1.05 else white
                    for (u,v),h in [(a,lo),(a,hi),(b,hi),(a,lo),(b,hi),(b,lo)]:
                        face.append((u,z+h,-v,nx,0,-ny,*ink))
        last=body
    return np.asarray(face,'<f4')


def bake():
    schedules=[]
    parts=[]
    for level in HOME['里面']:
        schedule_rows=schedule(level)
        surface=walls(level)
        print(level['地板高'],len(schedule_rows),len(surface)//3)
        schedules.append(schedule_rows)
        body=b''.join(surface[:,a:b].tobytes() for a,b in [(0,3),(3,6),(6,10)])
        zipped=zlib.compress(body,5)
        parts.append(struct.pack('<II',len(body),len(zipped))+zipped)
    meta=json.dumps(schedules,separators=(',',':')).encode()
    TARGET.write_bytes(struct.pack('<I',len(meta))+meta+b''.join(parts))


if __name__=='__main__':
    bake()
