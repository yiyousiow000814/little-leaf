"""Review #740 lamps against sidewalk cross sections, actual project sidewalks and props.
From project root with the standard game tools PYTHONPATH. No gameplay writes.
"""
from pathlib import Path
from collections import Counter,defaultdict
import csv
import io
import json
import math
import argparse
import subprocess
import numpy as np
import shapely as sh
from scipy.spatial import cKDTree

import through_walk as w
import places
w.REV="6559126a"
GAME=Path('game')
with (Path(__file__).resolve().parent.parent/'grade/held.csv').open(encoding='utf-8-sig') as fp:
    HELD={int(r['id']) for r in csv.DictReader(fp)}
STREET=json.loads((GAME/'town/station/street.json').read_bytes())
TYPES={'lamp','lantern','gaslamp','glowlamp','lowlamp','leaflamp','st_lamp','sr_lamp'}
def shape(item):
    return sh.geometry.shape(item['geometry'])
def raw(fn):
    return subprocess.check_output(['git','-c','gc.auto=0','show',w.REV+':'+w.SPEC+'共用/路灯/'+fn+'.csv']).decode('utf-8-sig')
def write(fn,rows):
    with open(fn,'w',encoding='utf-8-sig',newline='') as fp:
        z=csv.DictWriter(fp,fieldnames=list(rows[0]),lineterminator='\n')
        z.writeheader()
        z.writerows(rows)
def sources(db):
    q={}
    for fn in db.ref:
        if not fn.endswith('/小物件.geojson'):continue
        area=fn.split('/')[0]
        for item in db.read(fn)['features']:
            p=item['properties']
            k=p['kind']
            if k not in TYPES:continue
            x,z=item['geometry']['coordinates']
            q[(area,k,x,z)]={'area':area,'kind':k,'x':x,'z':z,'wall':int(p.get('on_wall',False)),'status':'原位','tile':fn.rsplit('/',1)[0]}
    for i,r in enumerate(csv.DictReader(io.StringIO(raw('新加的路灯'))),1):
        key=(r['地方'],r['灯'],float(r['x']),float(r['y']))
        q[key]['status']='新增'
        q[key]['source_id']=i
    for r in csv.DictReader(io.StringIO(raw('旧灯挪了哪些'))):
        if not r['新 x']:continue
        key=(r['地方'],r['灯'],float(r['新 x']),float(r['新 y']))
        if not r['地方']:key=next((k for k in q if k[2:]==key[2:]),key)
        if key in q:q[key].update(status='移动',former=[float(r['旧 x']),0.,float(r['旧 y'])])
    return list(q.values())

# Map fallback for outlying areas. Exact mesh or supplied radii take precedence.
RADIUS={'bench':.95,'signpost':.11,'walksig':.13,'signal':.15,'bollard':.12,'woodpost':.13,'table':.53,'tableset':1.05,'cafeset':1.1,'flowerbed':.5,'planter':.4,'potrow':.66,'pot':.20,'basket':.3,'crate':.4,'barrel':.3,'bin':.27,'vending':.6,'pottedtree':.31,'round':.25,'palm':.24,'maple':.28,'old':.5,'bike':.88,'fgate':.13}
def survey(db,src,poles):
    center=np.asarray([[r['x'],r['z']] for r in poles])
    def features(n):
        key=src+'/'+n+'.geojson'
        return db.read(key)['features'] if key in db.ref else []
    paths=[shape(o) for o in features('路面') if o['properties']['material'].startswith('人行道')]
    paths=[p if p.is_valid else sh.make_valid(p) for p in paths]
    trees=src+'/加种的树.json'
    radii={}
    if trees in db.ref:
        for t in db.read(trees)['树']:
            radii[t['x'],t['y']]=t['干半径']
    blocks=[]
    for item in features('小物件'):
        prop=item['properties'];kind=prop['kind']
        xy=tuple(item['geometry']['coordinates'])
        if kind in TYPES:continue
        if src.startswith('小叶镇') and list(xy) in STREET['拿掉的旧树']:continue
        r=radii.get(xy,RADIUS.get(kind,.11 if kind.startswith('sp_') else 0)*prop.get('scale',1))
        if not r:continue
        if kind=='bench':
            a=prop.get('angle',0); d=.91*prop.get('scale',1)*np.array([math.cos(a),math.sin(a)])
            g=sh.LineString([xy-d,xy+d]).buffer(.30,cap_style='flat')
        else:g=sh.Point(xy).buffer(r,quad_segs=8)
        blocks.append((kind,g))
    for item in features('线状物'):
        prop=item['properties']
        if prop['kind'] in ('fence','hedge','wall','lowwall','hoard','railings','guard'):
            blocks.append((prop['kind'],shape(item).buffer(prop.get('thick',.1)*.5)))
    for item in features('房子'):
        if item['properties']['kind'] in ['footbridge','canopy']:continue
        g=shape(item)
        blocks.append(('house',g if g.is_valid else sh.make_valid(g)))
    if src.startswith('小叶镇'):
        for t in STREET['新的街树']:
            blocks.append(('station_tree',sh.Point(t['x'],t['z']).buffer(.28*t['大小'])))
    index=sh.STRtree(paths)
    bix=sh.STRtree([g for k,g in blocks])
    for r,xy in zip(poles,center):
        p=sh.Point(xy)
        if not paths or not len(ix:=index.query(p,predicate='dwithin',distance=.55)):
            r['map']='无紧邻人行道';continue
        near=min((paths[j] for j in ix),key=lambda x:x.distance(p))
        if near.distance(p)>.28:r['map']='道外';continue
        near=sh.union_all([paths[j] for j in ix]).intersection(sh.box(*(xy-10),*(xy+10)))
        rings=[sh.LineString(ring)for s in sh.get_parts(near) if s.geom_type=='Polygon' for ring in (s.exterior,*s.interiors)]
        if not rings:r['map']='边界异常';continue
        edge=min(rings,key=lambda l:l.distance(p))
        loc=edge.project(p);ln=edge.length
        vec=np.array(edge.interpolate((loc+.48)%ln).coords[0])-np.array(edge.interpolate((loc-.48)%ln).coords[0])
        if np.linalg.norm(vec)<.05:r['map']='尖角';continue
        axis=vec/np.linalg.norm(vec)
        norm=np.array([-axis[1],axis[0]])
        if p.distance(edge)>.28 and near.contains(p):r['distance']=round(p.distance(edge),3)
        clip=near.intersection(sh.LineString([xy-9*norm,xy+9*norm]))
        lines=[g for g in sh.get_parts(clip) if g.geom_type=='LineString']
        if not lines:r['map']='边界异常';continue
        cross=min(lines,key=lambda l:l.distance(p))
        lo,hi=((np.array(cross.coords)-xy)@norm)[[0,-1]]
        if abs(lo)>abs(hi):lo,hi,norm=-hi,-lo,-norm
        if hi<.01:r['map']='边界异常';continue
        nearby=[blocks[j] for j in bix.query(p,predicate='dwithin',distance=6)]
        r.update(map='已测',tx=float(axis[0]),tz=float(axis[1]),nx=float(norm[0]),nz=float(norm[1]),a=float(lo),b=float(hi))
        r.update(measure(r,nearby))
def measure(r,nearby):
    xy=np.array([r['x'],r['z']])
    norm=np.array([r['nx'],r['nz']])
    lo,hi=r['a'],r['b']
    band=sh.LineString([xy+lo*norm,xy+hi*norm]).buffer(.25,cap_style='flat')
    gaps=[(lo,hi)] if r['wall'] else [(lo,min(-.25,hi)),(max(.25,lo),hi)]
    kinds=[]
    for key,g in nearby:
        if not band.intersects(g):continue
        bounds=(sh.get_coordinates(band.intersection(g))-xy)@norm
        if not len(bounds):continue
        a,b=bounds.min(),bounds.max()
        gaps=[x for l,h in gaps for x in ((l,min(h,a)),(max(l,b),h)) if x[1]>x[0]]
        kinds.append(key)
    free=max([0]+[h-l for l,h in gaps])
    return dict(width=round(hi-lo,3),need=1.5 if hi-lo>=2.5 else 1.2,free=round(float(free),3),blocks='|'.join(sorted(set(kinds))))
def gather():
    db=w.Source()
    src=sources(db)
    by=defaultdict(list)
    for r in src:by[r['tile']].append(r)
    for k,v in by.items():
        survey(db,k,v)
    db.close()
    return src


def extract(folder):
    """Crop street meshes to lamp neighbourhoods, retaining object layer."""
    info=json.loads((folder/'lamps.json').read_bytes())
    points=[r for k in ('old','new') for r in info[k] if r[10] not in info['skip']]
    xyz=np.array([p[:3] for p in points])
    ids=np.array([p[10] for p in points])
    idx=cKDTree(xyz[:,[0,2]])
    files=list(sorted((GAME/'town').glob('*/earth.json')))+list(sorted((GAME/'wheat').glob('**/village.json')))+[GAME/'shell/island.json']
    for p in files:
        entries=defaultdict(list)
        for layer,path,rows,header in places.sources(p,places.read_json(p)):
            if layer not in ('village','island','fixtures','yards','streets','leaves','town_traffic'):continue
            with path.open('rb') as fp:
                for _ in range(header):places.read(fp,False)
                for key,_ in rows:
                    key=key.split('#')[0].split('_')[0]
                    walk=key in ('Walk','Sidewalk','Kerb')
                    other=key in ('Props','Fences','Stone','Timber','Shrubs','Iron','traffic')
                    take=walk or other
                    vv=places.read(fp,take)
                    for _ in range(2 if header else 3):places.read(fp,False)
                    if not take:continue
                    points3=vv.reshape(-1,3,3)
                    if not len(points3):continue
                    miny=points3[:,:,1].min(1)
                    maxy=points3[:,:,1].max(1)
                    pts=points3[:,:,[0,2]]
                    mid=pts.mean(1)
                    radius=np.maximum(abs(pts[:,0]-mid),np.maximum(abs(pts[:,1]-mid),abs(pts[:,2]-mid))).sum(1)
                    dist,j=idx.query(mid,distance_upper_bound=12.)
                    ok=dist<=radius+6.0
                    ix=np.where(ok)[0]
                    if not len(ix):continue
                    j=j[ix]
                    y=xyz[j,1]
                    keep=((miny[ix]<y+1.1)&(maxy[ix]>y-1.1)) if walk else ((miny[ix]<y+2.1)&(maxy[ix]>y+.12))
                    ix,j=ix[keep],j[keep]
                    for jj in np.unique(j):
                        sel=ix[j==jj]
                        name=f'{ids[jj]}_{key}'
                        entries[name].append(points3[sel])
        if entries:
            print(p.parent.name,len(entries),flush=True)
            np.savez(folder/(p.parent.name+'.npz'),**{k:np.concatenate(v) for k,v in entries.items()})


def sections(p,axis,normal,objects,old):
    origin=np.array(p[:3],dtype=float)
    transform=np.array([[axis[0],0.,axis[1]],[normal[0],0.,normal[1]],[0,1.,0]]).T
    floor=[]; obstacles=[]
    for tag,pts in objects:
        v=np.matmul(pts-origin,transform)
        if tag in ('Walk','Sidewalk'):
            floor.append(v)
            continue
        if tag=='Kerb':continue
        if tag in ('traffic','Props') and old is not None:
            # The game suppresses the old pole in this position.
            centre=(np.array(old[:3])-origin)@transform
            v=v[(np.abs(v[:,:,:2]-centre[:2]).max((1,2))>.53)]
        if not len(v):continue
        good=(v[:,:,2].min(1)<2.05)&(v[:,:,2].max(1)>.125)
        if not good.any():continue
        obstacles.append((tag,v[good]))
    if not floor:return
    return np.concatenate(floor),obstacles

def span(tris,offset):
    mask=(tris[:,:,0].min(1)<offset)&(tris[:,:,0].max(1)>=offset)
    cut=tris[mask]
    if not len(cut):return []
    a,b=cut,np.roll(cut,1,axis=1)
    both=(a[:,:,0]<offset)!=(b[:,:,0]<offset)
    a,b=a[both],b[both]
    t=(offset-a[:,0])/(b[:,0]-a[:,0])
    hits=(a[:,1]+t*(b[:,1]-a[:,1])).reshape(-1,2)
    spans=[]
    for x,y in sorted((min(x,y),max(x,y)) for x,y in hits):
        if not spans or x>spans[-1][1]+.006:spans.append([x,y])
        else:spans[-1][1]=max(spans[-1][1],y)
    return [r for r in spans if r[0]<.25 and r[1]>-.25]
def assess(surface,u,wall):
    tris,obstacles=surface
    sections=[span(tris,u+d) for d in (-.249,0.,.249)]
    if not all(sections):return
    lo=max(c[0][0] for c in sections)
    hi=min(c[0][1] for c in sections)
    if hi<lo:return
    total=sections[1][0][1]-sections[1][0][0]
    pieces=[(lo,hi)] if wall else [(lo,min(-.25,hi)),(max(.25,lo),hi)]
    tags=set()
    foot=False
    for tag,v in obstacles:
        q=v[(v[:,:,0].min(1)<u+.25)&(v[:,:,0].max(1)>u-.25)]
        if not q.size:continue
        # Clip projected triangles to both longitudinal ends of the foot.
        out=np.where(np.abs(q[:,:,0]-u)<=.25,q[:,:,1],np.nan)
        slope=np.roll(q,1,axis=1)-q
        lines=[out]
        for cut in (u-.25,u+.25):
            t=np.divide(cut-q[:,:,0],slope[:,:,0],out=np.full_like(out,np.nan),where=np.abs(slope[:,:,0])>1e-9)
            lines.append(np.where((t>=0)&(t<=1),q[:,:,1]+t*slope[:,:,1],np.nan))
        bounds=np.column_stack(lines)
        for left,right in zip(np.nanmin(bounds,axis=1),np.nanmax(bounds,axis=1)):
            if right<lo or left>hi:continue
            tags.add(tag)
            if right>-.25 and left<.25:foot=True
            pieces=[x for a,b in pieces for x in ((a,min(b,left)),(max(a,right),b)) if x[1]>x[0]]
    free=max([0]+[b-a for a,b in pieces])
    return (float(total),float(free),1.5 if total>=2.5 else 1.2,'|'.join(sorted(tags)),foot,lo,hi)
def check_meshes(folder,src):
    db=json.loads((folder/'lamps.json').read_bytes())
    positions={int(p[10]):p for k in ['new','old'] for p in db[k] if p[10] not in db['skip']}
    by_id={r['id']:r for r in src if r.get('id')}
    result=[]
    seen=set()
    for archive in sorted(folder.glob('*.npz')):
        loaded=defaultdict(list)
        with np.load(archive) as data:
            for k in data:
                id,tag=k.split('_')
                loaded[int(id)].append((tag,data[k]))
        for i,objects in loaded.items():
            if i in seen or i not in positions:continue
            p=positions[i]
            if p[6]!=archive.stem:continue
            r=by_id.get(i)
            if r is None or 'tx' not in r:continue
            axis=np.array([r['tx'],r['tz']])
            norm=np.array([r['nx'],r['nz']])
            surface=sections(p,axis,norm,objects,r.get('former',[r['mapx'],p[1],r['mapz']] if i>=10000 else None))
            if not surface:continue
            got=assess(surface,0.,r['wall'])
            if got is None:continue
            total,free,need,tags,foot,lo,hi=got
            row=dict(id=i,area=r['area'],x=p[0],z=p[2],status=r['status'],wall=r['wall'],mapwidth=r['width'],mapfree=r['free'],mapblocks=r['blocks'],
                     width=round(total,4),free=round(free,4),need=need,blocks=tags,foot=int(foot))
            result.append(row)
            seen.add(i)
    return sorted(result,key=lambda r:r['id'])


def match(src,game):
    # Deduplication and wall brackets are already resolved by the render manifest.
    added={r['source_id']:r for r in src if 'source_id' in r}
    pos=cKDTree([[r['x'],r['z']] for r in src])
    updates=defaultdict(list)
    missing=[]
    for p in game['new']+game['old']:
        i=p[10]
        if i in game['skip'] and i not in HELD:continue
        if i in added:r=added[i]
        else:
            opts=[src[j]for j in pos.query_ball_point([p[0],p[2]],2.01)
                  if src[j]['kind']==game['kinds'][p[3]] and 'source_id' not in src[j]]
            if not opts:
                missing.append(p)
                continue
            r=min(opts,key=lambda o:(math.hypot(o['x']-p[0],o['z']-p[2]),o['area']=='城外',o['status']!='移动'))
        assert 'id' not in r,(i,r)
        r['id']=i
        r['slug']=p[6]
        r['mapx'],r['mapz']=r['x'],r['z']
        if r['wall'] or math.hypot(r['x']-p[0],r['z']-p[2])<.001:continue
        r['before_free']=r.get('free','')
        r['before_need']=r.get('need','')
        r.update(x=p[0],z=p[2])
        for key in ['width','free','need','tx','tz','nx','nz','a','b','blocks']:
            r.pop(key,None)
        updates[r['tile']].append(r)
    db=w.Source()
    for tile,rows in updates.items():survey(db,tile,rows)
    db.close()
    return missing


def tactile(db,src):
    """Projected footprint of the ground tiles and guiding strips in the map."""
    paving=[]
    def rect(x,z,angle,a,b):
        c,s=math.cos(angle),math.sin(angle)
        return sh.Polygon([(x+c*u-s*v,z+s*u+c*v) for u,v in ((a,b),(a,-b),(-a,-b),(-a,b))])
    for name in db.ref:
        if name.endswith('/地块.geojson'):
            for item in db.read(name)['features']:
                if item['properties']['kind']=='tact':
                    paving.append(('tact',shape(item)))
        if not name.endswith('/小物件.geojson'):continue
        area=name.split('/')[0]
        for item in db.read(name)['features']:
            p=item['properties']
            if p['kind']!='tactile':continue
            x,z=item['geometry']['coordinates']
            a,s=p.get('angle',0),p.get('scale',1.)
            if area=='小叶镇' and [x,z] in STREET['拿掉的盲道块']:continue
            if area=='贝壳岛':continue
            if area in ('海边小镇','沙漠绿洲'):size=1.795*s,.656
            elif area in ('麦丘村','东岔口','落羽村','桥头村','湖尾村','渡口村','南麦村'):size=1.5225,.3025
            else:size=1.7455*s,.2205
            paving.append(('tactile',rect(x,z,a,*size)))
    for kind,x,z,h,yaw in json.loads((GAME/'shell/island.json').read_bytes())['positions']:
        if kind=='tactile':
            paving.append(('shell',rect(x,z,yaw,1.04,.29)))
    tree=sh.STRtree([t[1] for t in paving])
    for r in src:
        if r['wall']:continue
        pt=sh.Point(r['x'],r['z'])
        kind,geom=paving[tree.nearest(pt)]
        dx,dz=sh.shortest_line(pt,geom).coords[-1]
        r.update(tact=kind,tact_gap=round(geom.distance(pt)-.25,4),tact_x=round(dx,3),tact_z=round(dz,3))
    return tree


def report(game,src,records,out):
    lookup={r['id']:r for r in records}
    diff=[]
    ledger=[]
    for r in src:
        i=r.get('id','')
        b=lookup.get(i,{})
        mx,mz=r.get('mapx',r['x']),r.get('mapz',r['z'])
        delta=math.hypot(r['x']-mx,r['z']-mz)
        if i in HELD and i in game['skip']:state='待地图答复'
        elif not i:state='未单列索引'
        elif r['wall']:state='挂墙另测'
        elif not b:state='无两份横断面'
        elif r['free']<r['need'] and b['free']<b['need']:state='两份均窄'
        elif b['free']<b['need']:state='网格偏窄'
        elif r['free']<r['need']:state='图纸偏窄'
        elif b['foot']:state='灯脚附近待查'
        else:state='断面初筛达标'
        item=dict(id=i or r.get('source_id',''),area=r['area'],status=r['status'],kind=r['kind'],mapx=mx,mapz=mz,x=r['x'],z=r['z'],offset=round(delta,4),
            reference=r['map'],drawing_full=r.get('width',''),drawing_free=r.get('free',''),drawing_need=r.get('need',''),
            objects=r.get('blocks',''),mesh_full=b.get('width',''),mesh_free=b.get('free',''),mesh_need=b.get('need',''),
            layers=b.get('blocks',''),foot=b.get('foot',''),check=state,tact=r.get('tact',''),tact_gap=r.get('tact_gap',''),tact_x=r.get('tact_x',''),tact_z=r.get('tact_z',''))
        ledger.append(item)
        if delta>.001:
            diff.append(dict(**item,before=r['before_free']))
    check=[r for r in ledger if r['id'] and r['id'] not in game['skip'] and r['tact_gap']!='']
    alerts=[r for r in check if r['tact_gap']<.30]
    print('Map warning pads, screened poles:',len(check),'closer than 0.30 m:',len(alerts),[r['id']for r in alerts])
    write(out/'all.csv',ledger)
    write(out/'changed.csv',sorted(diff,key=lambda r:r['id']))
    write(out/'review.csv',[r for r in ledger if r['check'] in ('两份均窄','网格偏窄','图纸偏窄','灯脚附近待查','待地图答复')])
    print(Counter(r['check']for r in ledger))
    print('Differences from map:',len(diff))
    return ledger


def seek(folder,src,game,prev,guides,*,fine=False):
    # All plans are proposals. Recheck every lamp's actual eaves and ground before installation.
    distances=([j/20 for j in range(1,40)]+[1.98,1.999]) if fine else [.15,.30,.45,.60,.75,.90,1.05,1.20,1.35,1.50,1.65,1.80,1.90,1.98]
    margin=.001 if fine else .005
    byid={t['id']:t for t in src if 'id' in t}
    poses={t[10]:t for t in game['new']+game['old']}
    db=w.Source()
    requests=defaultdict(list)
    for r in prev:
        if not r['id'] or r['id'] not in byid:continue
        t=byid[int(r['id'])]
        requests[t['tile']].append(t)
    ledger=[]
    for tile,rows in sorted(requests.items(),key=lambda pair:-len(pair[1])):
        data={}
        pool=[]
        reason=defaultdict(Counter)
        geo=defaultdict(list)
        for t in rows:
            i=t['id']
            p=poses[i]
            if p[6] not in data:data[p[6]]=np.load(folder/(p[6]+'.npz'))
            archive=data[p[6]]
            geo[i]=[(tag,archive[f'{i}_{tag}'])for tag in ('traffic','Sidewalk','Props','Walk','Shrubs','Timber','Stone','Fences','Iron')if f'{i}_{tag}' in archive]
            axis=np.array([t['tx'],t['tz']])
            normal=np.array([t['nx'],t['nz']])
            surface=sections(p,axis,normal,geo[i],t.get('former',[t['mapx'],p[1],t['mapz']] if i>=10000 else None))
            if not surface:
                reason[i]['缺游戏断面']+=1
                continue
            for d in distances:
                for sign in (-1,1):
                    u=d*sign
                    new=assess(surface,u,False)
                    if new is None or new[-2]>-.25 or new[-1]<.25:
                        reason[i]['灯脚越界']+=1
                        continue
                    if new[4] or new[1]<new[2]+margin:
                        reason[i]['网格仍窄或灯脚有障碍']+=1
                        continue
                    xy=np.round(np.array([t['x'],t['z']])+u*axis,3)
                    if math.hypot(xy[0]-t['mapx'],xy[1]-t['mapz'])>2.:continue
                    pool.append(dict(id=i,x=float(xy[0]),z=float(xy[1]),wall=0,shift=u))
        for file in data.values():file.close()
        if pool:survey(db,tile,pool)
        def features(name):
            path=tile+'/'+name+'.geojson'
            return db.read(path)['features']if path in db.ref else []
        houses=features('房子')
        walls=sh.STRtree([shape(h) for h in houses])
        doors=sh.STRtree([sh.Point(h['properties']['door'][:2]) for h in houses if h['properties'].get('door')])
        hazards=sh.STRtree([shape(x)for x in features('小物件') if x['properties']['kind'] not in TYPES and x['properties']['kind'] not in ('grate','stone','blooms','greens')])
        options=defaultdict(list)
        for t in pool:
            i=t['id']
            pos=sh.Point(t['x'],t['z'])
            if t.get('free',0)<t.get('need',99)+margin:
                reason[i]['图纸仍窄']+=1;continue
            if len(walls.query(pos,predicate='dwithin',distance=1.0)) or len(doors.query(pos,predicate='dwithin',distance=2.5)):
                reason[i]['靠墙或门']+=1;continue
            if len(guides.query(pos,predicate='dwithin',distance=.55)):
                reason[i]['靠近盲道']+=1;continue
            if len(hazards.query(pos,predicate='dwithin',distance=2.2)):
                reason[i]['近设施或过街口']+=1;continue
            p=poses[i].copy()
            p[0],p[2]=t['x'],t['z']
            r=byid[i]
            g=assess(sections(p,np.array([t['tx'],t['tz']]),np.array([t['nx'],t['nz']]),geo[i],r.get('former',[r['mapx'],p[1],r['mapz']] if i>=10000 else None)),0.,False)
            if not g or g[1]<g[2]+margin or g[4] or g[-2]>-.25 or g[-1]<.25:
                reason[i]['转角复测偏窄']+=1;continue
            options[i].append((min(t['free']-t['need'],g[1]-g[2]),t,g))
        for r in rows:
            i=r['id']
            rec=dict(id=i,area=r['area'],x=r['x'],z=r['z'],candidates=len(options[i]),bestx='',bestz='',mapfree='',meshfree='',reason='|'.join(f'{k}×{n}'for k,n in reason[i].most_common()))
            if options[i]:
                _,t,g=max(options[i],key=lambda v:min(.15,v[0])-.045*abs(v[1]['shift']))
                rec.update(bestx=t['x'],bestz=t['z'],mapfree=t['free'],meshfree=round(g[1],4))

            ledger.append(rec)

    db.close()
    return sorted(ledger,key=lambda t:t['id'])


def check_corners(folder,game,ledger,out):
    # The 50 cm wide clearance test uses a square. Separately report distance
    # to the actual centreline for the circular base, without waiving flags.
    poses={t[10]:t for t in game['new']+game['old']}
    corners=[]
    for r in ledger:
        if r['check']!='灯脚附近待查':continue
        i=r['id']
        p=poses[i]
        with np.load(folder/(p[6]+'.npz')) as archive:
            for tag in r['layers'].split('|'):
                v=archive[f'{i}_{tag}']-p[:3]
                v=v[(v[:,:,1].min(1)<2.05)&(v[:,:,1].max(1)>.125)]
                if i>=10000 and tag in ('traffic','Props'):
                    v=v[(np.abs(v[:,:,[0,2]]).max((1,2))>.53)]
                if not len(v):continue
                d=sh.distance(sh.polygons(v[:,:,[0,2]]),sh.Point(0.,0.))
                k=np.argmin(d)
                corners.append(dict(id=i,layer=tag,centre_m=round(d[k],5),clear_m=round(d[k]-.25,5),
                    low=round(v[k,:,1].min(),4),high=round(v[k,:,1].max(),4)))
    if corners:write(out/'corners.csv',corners)
    else:(out/'corners.csv').write_text('id,layer,centre_m,clear_m,low,high\n',encoding='utf-8-sig')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('work',type=Path,help='empty scratch directory for temporary mesh crops')
    parser.add_argument('--output',type=Path,help='output folder for CSV files (default: work/report)')
    parser.add_argument('--search',action='store_true',help='repeat along-street screening on unresolved locations')
    args=parser.parse_args()
    folder=args.work
    folder.mkdir(parents=True,exist_ok=True)
    out=args.output or folder/'report'
    out.mkdir(parents=True,exist_ok=True)
    if any(folder.glob('*.npz')):parser.error('use a fresh scratch directory')
    cfg=GAME/'terrain/places/world_lamps.json'
    (folder/'lamps.json').write_bytes(cfg.read_bytes())
    extract(folder)
    game=json.loads((folder/'lamps.json').read_bytes())
    assert HELD.issubset(set(game['skip']))
    src=gather()
    missing=match(src,game)
    db=w.Source()
    guides=tactile(db,src)
    db.close()
    (folder/'rows.json').write_text(json.dumps(src,ensure_ascii=False),encoding='utf-8')
    records=check_meshes(folder,src)
    print('No map row:',missing)
    ledger=report(game,src,records,out)
    check_corners(folder,game,ledger,out)
    if args.search:
        selected=[r for r in ledger if r['check'] in ('两份均窄','网格偏窄','图纸偏窄','灯脚附近待查')]
        scans=seek(folder,src,game,selected,guides)
        fine=seek(folder,src,game,[r for r in scans if not r['bestx']],guides,fine=True)
        found={r['id']:r for r in scans+fine}
        if found:write(out/'search.csv',[found[k]for k in sorted(found)])
        print('Proposed for further height and clearance checks:',sum(bool(r['bestx']) for r in found.values()))

if __name__=='__main__':
    main()
