from pathlib import Path
import sys,math,json,subprocess,struct
import numpy as np
import shapely as sh
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent.parent/'round28/width'))
from inspect_width import R,mesh,dist,streets
R.w.REV='b081c648'
rows=json.loads(subprocess.check_output(['git','-c','gc.auto=0','show',R.w.REV+':'+R.w.SPEC+'共用/红绿灯/每个路口用哪一款.json']))['红绿灯']
slugs={'星川':'star','云端城市':'cloud','沙漠绿洲':'oasis','白鹤城':'crane'}

R.RADIUS.pop('signal',None)
R.RADIUS.pop('walksig',None)
db=R.w.Source()
def foot(name):
    b=subprocess.check_output(['git','-c','gc.auto=0','show',R.w.REV+':'+R.w.SPEC+'共用/红绿灯/模型/'+name+'.glb'])
    n=struct.unpack_from('<I',b,12)[0]
    o=json.loads(b[20:20+n]); points=b[28+n:]
    vv=[]
    for node in o['nodes']:
        if 'mesh'not in node:continue
        assert 'matrix'not in node and 'rotation' not in node
        for primitive in o['meshes'][node['mesh']]['primitives']:
            a=o['accessors'][primitive['attributes']['POSITION']]
            bf=o['bufferViews'][a['bufferView']]
            p=np.frombuffer(points,dtype='<f4',count=3*a['count'],offset=bf.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,3)
            p=p*np.array(node.get('scale',[1,1,1]))+np.array(node.get('translation',[0,0,0]))
            ind=o['accessors'][primitive['indices']]
            buf=o['bufferViews'][ind['bufferView']]
            idx=np.frombuffer(points,dtype={5123:'<u2',5125:'<u4'}[ind['componentType']],count=ind['count'],
                              offset=buf.get('byteOffset',0)+ind.get('byteOffset',0)).reshape(-1,3)
            face=p[idx]
            other=np.roll(face,1,axis=1)
            mask=(face[:,:,1]<=2.1)&(other[:,:,1]>2.1)
            for cut in (mask,(face[:,:,1]>2.1)&(other[:,:,1]<=2.1)):
                d=other[cut]-face[cut]
                vv.append(face[cut]+d*((2.1-face[cut,1])/d[:,1])[:,None])
            vv.append(p[p[:,1]<=2.1])
    vs=np.concatenate(vv)
    return vs[:,[0,2]]
dims={s:foot(s)for s in sorted({r['款']for r in rows})}
def pad(i):
    r=rows[i-1]
    angle=r['朝']
    c,s=math.cos(angle),math.sin(angle)
    return dims[r['款']]@np.array([[c,-s],[s,c]])
def heights(v,x,z):
    a,b,c=v[:,0],v[:,1],v[:,2]
    b,c=b-a,c-a
    det=b[:,0]*c[:,2]-c[:,0]*b[:,2]
    ok=np.abs(det)>1e-9
    u=((x-a[:,0])*c[:,2]-(z-a[:,2])*c[:,0])[ok]/det[ok]
    w=((z-a[:,2])*b[:,0]-(x-a[:,0])*b[:,2])[ok]/det[ok]
    hit=(u>=-1e-6)&(w>=-1e-6)&(u+w<=1+1e-6)
    return (a[ok,1]+b[ok,1]*u+c[ok,1]*w)[hit]

def traffic(slug,cuts):
    """Account for the exact old batches removed by signal_moves.gd."""
    parts=[]
    p=R.GAME/'town'/slug/'earth.json'
    for layer,file,groups,header in R.places.sources(p,R.places.read_json(p)):
        if layer!='town_traffic':continue
        page=cuts.get(file.relative_to(R.GAME).as_posix(),{})
        with file.open('rb') as fp:
            assert not header
            for key,_ in groups:
                pos=str(fp.tell())
                take=key.split('#')[0]=='traffic'
                v=R.places.read(fp,take)
                for _ in range(3):R.places.read(fp,False)
                if not take:continue
                vv=v.reshape(-1,3,3)
                keep=np.ones(len(vv),bool)
                if pos in page:
                    count,spans=page[pos]
                    assert count==len(vv)
                    for a,n,*_ in spans:keep[a:a+n]=False
                parts.append(vv[keep])
    if not parts:return None
    alltris=np.concatenate(parts)
    return alltris,sh.STRtree(sh.polygons(alltris[:,:,[0,2]]))


def check(row,place,parts,proj,map_marks,remaining):
    i=row['id']
    x,y,z=place[:3]
    loc=np.array([x,z])
    center=sh.Point(loc)
    vx=pad(i)
    footprint=sh.MultiPoint(vx+loc).convex_hull
    norm=np.array([row['nx'],row['nz']])
    axis=np.array([row['tx'],row['tz']])
    depth=max(abs(vx@norm))
    along=max(abs(vx@axis))
    assert depth<=.25 and along<=.25
    floor=[v for k,v in parts if k=='Sidewalk'][0]
    hs=heights(floor,x,z)
    if not len(hs):raise ValueError('no pavement '+str(i))
    floor_y=hs[np.argmin(abs(hs-y))]
    cross=R.sections([x,floor_y,z],axis,norm,[('Sidewalk',floor)],None)
    _,_,_,_,_,lo,hi=R.assess(cross,0.,False)
    line=sh.LineString([loc+lo*norm,loc+hi*norm])
    band=line.buffer(.25,cap_style='flat')
    available=sh.LineString([(lo,0),(hi,0)]).difference(sh.box(-depth,-1,depth,1))
    obs=set()
    gap=99.
    scan=[(k,v) for k,v in parts if k not in ('Sidewalk','Walk','traffic')]
    if remaining:
        v,t=remaining
        scan.append(('traffic',v[t.query(band)]))
    for k,v in scan:
        mask=(v[:,:,1].min(1)<floor_y+2.1)&(v[:,:,1].max(1)>floor_y+.125)
        if not mask.any():continue
        # Hull keeps vertical triangles as segments rather than empty polygons.
        gs=sh.convex_hull(sh.multipoints(v[mask][:,:,[0,2]]))
        gs=gs[sh.intersects(gs,band)]
        if not len(gs):continue
        obs.add(k)
        gap=min(gap,sh.distance(gs,footprint).min())
        ranges=[]
        for geom in sh.intersection(gs,band):
            values=(sh.get_coordinates(geom)-loc)@norm
            if len(values):ranges.append(sh.box(min(values)-1e-6,-1,max(values)+1e-6,1))
        if ranges:available=available.difference(sh.union_all(ranges))
    free=max([0]+[s.length for s in sh.get_parts(available)])
    plan=row['free'] if row['blocks'] else max(-row['a'],row['b'])-depth
    road=min(dist(proj[k],footprint) for k in ('SandRoad','Asphalt','Paving','CloudRoad') if k in proj)
    return dict(plan=round(plan,5),paved=round(free,5),kerb=round(dist(proj['Kerb'],footprint),5),half=round(depth,5),
                strip=round(dist(proj['Marking'],footprint),5),
                guide=round(dist(map_marks,footprint),5),
                road=round(road,5),edge=round(min(-lo,hi)-depth,5),
                obj=round(float(gap),5) if gap<99 else '',
                blocks='|'.join(sorted(obs)),map_blocks=row['blocks'],
                level=round(float(floor_y),5))

def run(out):
    cfg=json.loads((R.GAME/'terrain/places/signal_moves.json').read_bytes())
    assert len(rows)==len(cfg['sites'])==61
    map_marks=R.tactile(db,[])
    measures=[]
    for area,slug in slugs.items():
        points={i:cfg['sites'][i-1] for i,row in enumerate(rows,1) if row['地方']==area}
        items=[]
        for i,p in points.items():
            row=rows[i-1]
            assert p[3:]==[row['朝'],row['款']]
            for x,z in [row['点'],p[:3:2]]:
                items.append(dict(id=i,x=x,z=z,wall=0))
        R.survey(db,area+'/地图',items)
        data,proj=mesh(slug,points)
        for tag in ('Paving','Kerb'):
            v=np.concatenate([v for k,v,c in streets(slug) if k==tag])
            proj[tag]=sh.STRtree(sh.polygons(v[:,:,[0,2]]))
        if slug=='cloud':
            # Bespoke paving replaces the street material tags here.
            paths=db.read(area+'/地图/路面.geojson')['features']
            proj['CloudRoad']=sh.STRtree([R.shape(o) for o in paths if o['properties']['material'] in
                                         ('柏油（大街）','石砖','风铃大道自己的铺地','中环自己的铺地')])
        remaining=traffic(slug,cfg['cuts'])
        for a,b in zip(items[::2],items[1::2]):
            i=a['id'];p=points[i]
            def at(r):
                return check(r,[r['x'],p[1],r['z']],data[i],proj,map_marks,remaining)
            before=at(a);now=at(b)
            move=math.hypot(b['x']-a['x'],b['z']-a['z'])
            result=dict(id=i,area=area,style=p[4],old_x=a['x'],old_z=a['z'],
                        x=b['x'],z=b['z'],y=p[1],move=round(move,5))
            result.update({'old_'+k:v for k,v in before.items() if k!='level'})
            result.update(now)
            result['dy']=round(p[1]-now['level'],5)
            measures.append(result)
    db.close()
    measures.sort(key=lambda r:r['id'])
    out.mkdir(exist_ok=True,parents=True)
    R.write(out/'checks.csv',measures)
    errors=[]
    for r in measures:
        if min(r['plan'],r['paved'])<1.5 or min(r['road'],r['edge'],r['strip'],r['guide'])<=0 or r['obj']==0 or abs(r['dy'])>.01:
            errors.append(r)
    if errors:raise ValueError(errors)
    print(len(measures),[r['id'] for r in measures if r['move']])
    for k in ['plan','paved','guide','strip','road','edge','kerb']:
        print(k,min((r[k],r['id']) for r in measures))

if __name__=='__main__':
    run(Path(sys.argv[1]))
