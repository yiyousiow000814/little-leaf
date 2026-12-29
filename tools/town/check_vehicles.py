"""Read bottom edges of tyres back from the Godot buffers, in map metres."""
import argparse
import csv
from math import cos, sin
from pathlib import Path

import numpy as np
import shapely as sh
from scipy.spatial import cKDTree

from check_walks import GAME, block, data, topo
from town_traffic import CARS, HEAVY, SIGNS
from vehicle_support import Ground, withheld, CLIPPED

COACH = {'长桥镇','鹿鸣原','千层湾','雪笠村','雾泉乡','极光湾','雪口驿'}
WHEELS = set(CARS)|set(HEAVY)|{'coach_b','coach_g'}


def wheels(file, village):
    meta=data(file)
    groups=[meta['village']] if village else meta['streams']
    colors=['2f3436'] if village else ['303132','30323c']
    tires=np.array([list(bytes.fromhex(c)) for c in colors])
    for i,rows in enumerate(groups):
        f=file.parent/('village.bin' if village else f'town_traffic{i:02}.bin')
        with f.open('rb') as fp:
            if village:
                for _ in range(5):block(fp,True)
            for name,_ in rows:
                skip=name not in ('traffic','Props')
                xyz=block(fp,skip)
                block(fp,True)
                color=block(fp,skip)
                if not village:
                    ix=block(fp,skip)
                    if not skip:assert not ix.size
                if skip:continue
                rgb=np.rint(color.reshape(-1,4)[:,:3]*255).astype(np.uint8)
                mask=np.any((rgb[:,None]==tires).all(axis=2),axis=1)
                if mask.any():yield xyz.reshape(-1,3)[mask][:,[0,2,1]]


def dimensions(p, place, village):
    k,s=p['kind'],p.get('scale',1.)
    if village:
        from transport import FLEET, AXLES
        if k in FLEET:
            length,w=FLEET[k][:2]
            a,b=length*s*.32,w*s-.07
        elif k=='gtruck':
            return (-2.96,-1.64,2.77),1.107,(-.19,.116)
        else:
            a,b=AXLES[k]
            if k=='lorry':return (-a,-a+1.39,a),b,(-.19,.116)
        return (-a,a),b,(-.19,.116)
    if k in CARS:
        length,w=CARS[k][:2]
        a,b=length*s*.3215,w*s*.5-.047
    elif place in COACH:
        length,w=HEAVY.get(k,HEAVY['coach_o'])[:2]
        a,b=length*.32,w*.5-.079
        return (-a,a),b,(-.26,-.02)
    else:
        length,w=HEAVY.get(k,HEAVY['bus'])[:2]
        a,b=length*.32,w*.5-.054
    return (-a,a),b,(-.134,.11)


def obstacles(d):
    # Candidate overlaps in map projection only. Multi-level decks, canopies
    # and overhead links are explicitly excluded from this screening pass.
    labels=[]
    shapes=[]
    for row in data(d/'房子.geojson')['features']:
        p=row['properties']
        if p['kind'] in ('pdeck','canopy','footbridge'):continue
        key=str(p['id'])
        labels.append(p['kind']+'#'+key)
        shapes.append(sh.geometry.shape(row['geometry']))
        if p.get('door'):
            labels.append('door#'+key)
            shapes.append(sh.Point(p['door'][:2]).buffer(.65))
    for row in data(d/'线状物.geojson')['features']:
        kind=row['properties']['kind']
        if kind not in ('fence','hedge','rope','wall2') and not kind.endswith('wall'):continue
        labels.append(kind)
        shapes.append(sh.geometry.shape(row['geometry']))
    index=sh.STRtree(shapes)
    def screen(p,rot,x,y,ax,b):
        k=p['kind']
        if k in CARS:
            length,width=CARS[k][:2]
            a,w=length*.5*p.get('scale',1.),width*.5*p.get('scale',1.)
        else:
            a,w=max(ax)/.64,b+.06
        shell=sh.Polygon(np.array([[-a,-w],[a,-w],[a,w],[-a,w]])@rot+[x,y])
        # Exclude near-tangent edges against the corners of the proxy box.
        return '|'.join(sorted({labels[i] for i in index.query(shell.buffer(-.04),predicate='intersects')}))
    return screen


def adjustments(file):
    if file.name=='village.json':
        for k,x,y,u,v in data(file).get('parking_grade',{}).get('adjustments',[]):
            yield dict(kind=k,source=[x,y],target=[u,v])
    else:
        yield from data(file.parent/'town_traffic.json').get('vehicle_adjustments',[])


def inspect(file,src):
    place=data(file)['place']
    if place=='麦丘':place='麦丘村'
    folder=file.parent
    village=file.name=='village.json'
    objects=data(src/place/'地图/小物件.geojson')['features']
    kinds=WHEELS|({'forklift','plow'} if village else set())
    vehicles=[row for row in objects if row['properties']['kind'] in kinds]
    if not vehicles:return []
    archive=file if village else folder/'town_traffic.json'
    held=data(archive).get('withheld_vehicles',[])
    shifts={(r['kind'],*r['source']):r['target'] for r in adjustments(file)}
    arrays=list(wheels(archive,village))
    xyz=np.concatenate(arrays) if arrays else np.zeros((0,3))
    tree=cKDTree(xyz[:,:2])
    ground=Ground(file)
    topo.bounds=ground.bounds
    screen=obstacles(src/place/'地图')
    out=[]
    for row in vehicles:
        p=row['properties']
        x,y=row['geometry']['coordinates']
        if (p['kind'],x,y) in shifts:
            moved=shifts.pop((p['kind'],x,y))
            if np.linalg.norm(np.asarray(moved)-[x,y])>3.:raise ValueError((place,moved))
            x,y=moved
        sn,cs=sin(p.get('angle',0)),cos(p.get('angle',0))
        ax,b,offsets=dimensions(p,place,village)
        base=[place,folder.name,p['kind'],x,y]
        pos=np.array([(u,j*b) for u in ax for j in SIGNS])
        delta=np.zeros((len(pos),2,2))
        delta[:,:,1]=np.sign(pos[:,1,None])*offsets
        rot=np.array([[cs,sn],[-sn,cs]])
        xy=(pos[:,None,:]+delta)@rot+[x,y]
        conflicts=screen(p,rot,x,y,ax,b)
        # Two bottom vertices at each tyre. Reject nearby cars at the wrong angle.
        ids=tree.query_ball_point(xy.reshape(-1,2),.003)
        hold=withheld(place,p['kind'],x,y,p.get('scale',1.))
        if hold and hold in held:
            if any(ids):raise ValueError(f'{base} held vehicle has tyre geometry')
            held.remove(hold)
            out.append(base+['','','','','','','',conflicts,'withheld'])
            continue
        if any(not v for v in ids):
            out.append(base+['','','','','','','',conflicts,'missing'])
            continue
        z=np.array([xyz[v,2].min() for v in ids]).reshape(-1,2)
        h=z[:,0]-offsets[0]*np.diff(z,axis=1).ravel()/(offsets[1]-offsets[0])
        along,across,_=np.linalg.lstsq(np.c_[pos,np.ones(len(pos))],h,rcond=None)[0]
        grade=np.hypot(along,across)
        gap=h-ground.heights(pos@rot+[x,y],h)
        worst=max(abs(gap))
        status=[]
        if grade>.05001:status.append('grade')
        if worst>.03:status.append('contact')
        out.append(base+[len(pos),round(along*100,3),round(across*100,3),
                        round(grade*100,3),round(worst,4),
                        '|'.join(f'{v:.4f}' for v in h),'|'.join(f'{v:.4f}' for v in gap),
                        conflicts,'+'.join(status) or 'ok'])
    if shifts:raise ValueError(f"{place} stale shifts {shifts}")
    if held:raise ValueError(f"{place} stale hold {held}")
    return out


def summary(rows):
    names=['区域','场景','地图车辆数','实际轮胎匹配','坡度>5%','坡度>15%','最大合坡%','离地或穿入>3厘米','最大偏差m','保留空位']
    res=[]
    for name in sorted(set(r[1] for r in rows))+['*']:
        section=[r for r in rows if r[1]==name or name=='*']
        matches=[r for r in section if r[-1] not in ('missing','withheld')]
        labels=[section[0][0]if name!='*'else'合计',name]
        res.append(labels+[len(section),len(matches),sum('grade'in r[-1] for r in matches),
             sum(float(r[8])>15 for r in matches),max((float(r[8])for r in matches),default=''),
             sum('contact'in r[-1]for r in matches),max((float(r[9])for r in matches),default=''),
             sum(r[-1]=='withheld' for r in section)])
    return [names,*res]


def classify(src,rows):
    special=src/'共用/停车的地方/还歪的车.json'
    exceptions={tuple(row[:4]) for row in data(special)} if special.exists() else set()
    for place in sorted(set(r[0] for r in rows)):
        path=src/'共用/停车的地方/停车平台'/(place+'.json')
        pads=sh.STRtree([sh.Polygon(r['平台']).buffer(0)
                        for r in data(path)['平台']] if path.exists() else [])
        roads=data(src/place/'地图/路面.geojson')['features']
        index=sh.STRtree([sh.geometry.shape(r['geometry']) for r in roads])
        for row in rows:
            if row[0]!=place:continue
            _,_,k,x,y,*_=row
            point=sh.Point(x,y)
            if row[-1]=='withheld':kind='原位暂空'
            elif (place,k,x,y) in exceptions:kind='补点'
            elif len(pads.query(point,predicate='intersects')):kind='停车平台'
            elif len(ids:=index.query(point,predicate='intersects')):
                kind='街面' if any(roads[i]['properties']['material'] not in ('人行道石板','步道红砖')
                                   for i in ids) else '步道'
            else:kind='缺停车平台'
            yield [kind,*row]


def main():
    p=argparse.ArgumentParser()
    p.add_argument('map',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--only',nargs='+')
    args=p.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    files=sorted((GAME/'town').glob('*/earth.json'))+sorted((GAME/'wheat').rglob('village.json'))
    rows=[]
    shifts=[]
    for file in files:
        if args.only and file.parent.name not in args.only:continue
        result=inspect(file,args.map)
        for r in adjustments(file):
            shifts.append([data(file)['place'],file.parent.name,r['kind'],*r['source'],*r['target'],
                           round(np.linalg.norm(np.subtract(r['source'],r['target'])),3)])
        print(file.parent.name,len(result),sum(r[-1] not in ('ok','withheld') for r in result),flush=True)
        rows.extend(result)
    if not rows:raise ValueError('no surveyed vehicles in selection')
    for name,group in [('vehicles',rows),('inspect',[r for r in rows if r[-1] not in ('ok','withheld')]),
                       ('withheld',[r for r in rows if r[-1]=='withheld']),
                       ('clearance',[r for r in rows if r[-2]])]:
        with (args.output/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
            csv.writer(f,lineterminator='\n').writerows([
                ['地区','场景','车种','X','Y','轮数','纵坡%','横坡%','合坡%','最大离地或穿入m','逐轮底面高m','逐轮底面减地面m','平面重合待查','复核'],
                *group])
    with (args.output/'types.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['车中心位置','地区','场景','车种','X','Y','轮数','纵坡%','横坡%','合坡%','最大离地或穿入m','逐轮底面高m','逐轮底面减地面m','平面重合待查','复核'])
        writer.writerows(classify(args.map,rows))
    with (args.output/'moves.csv').open('w',encoding='utf-8-sig',newline='') as f:
        csv.writer(f,lineterminator='\n').writerows([['区域','场景','车种','原X','原Y','新X','新Y','平移m'],*shifts])
    held=[r for r in rows if r[-1]=='withheld']
    with (args.output/'map-holds.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['区域','场景','车种','X','Y','车长m','车宽m','可用中心线长度上界m','至少需要m','处理'])
        for place,slug,k,x,y,*_ in held:
            scale=CLIPPED.get((place,k,x,y),1.)
            decision=withheld(place,k,x,y,scale)
            reason='请扩大北侧图幅并补完整院内车位' if decision['reason']=='incomplete_tile' else '保留车位坐标，等地图腾出完整车位'
            if decision['reason']=='short_bay':
                reason='货车侵入仓库，请提供完整装卸位或更短的车辆'
            writer.writerow([place,slug,k,x,y,*(round(v*scale,3) for v in (CARS.get(k) or HEAVY[k])[:2]),
                             decision.get('available',''),decision.get('required',''),reason])
    with (args.output/'summary.csv').open('w',encoding='utf-8-sig',newline='') as f:
        csv.writer(f,lineterminator='\n').writerows(summary(rows))
    print('total',len(rows),'withheld',sum(r[-1]=='withheld' for r in rows),'missing',sum(r[-1]=='missing' for r in rows),
          'grade',sum('grade' in r[-1] for r in rows),'contact',sum('contact' in r[-1] for r in rows))


if __name__=='__main__':
    main()
