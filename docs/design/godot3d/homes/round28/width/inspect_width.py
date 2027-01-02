"""Check e5067615 edits against the world lamp manifest and walkable street slices."""
from pathlib import Path
import argparse
import collections
import csv
import io
import json
import math
import sys

from scipy.spatial import cKDTree
import numpy as np
import shapely as sh
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent.parent/'round27/width'))
import review as R  # noqa: E402

def get(rev):
    R.w.REV=rev
    return [list(csv.DictReader(io.StringIO(R.raw(name)))) for name in ('新加的路灯','旧灯挪了哪些')]
def delta():
    prev,moves=get('6559126a')
    latest,shifts=get('e5067615')
    def xy(row):
        return float(row['x']),float(row['y'])
    old={(r['旧 x'],r['旧 y']):(float(r['新 x']),float(r['新 y']))for r in moves if r['新 x']}
    spots={tuple(float(r[k]) for k in ['mapx','mapz']):int(r['id'])for r in csv.DictReader((ROOT.parent.parent/'round27/width/all.csv').open(encoding='utf-8-sig')) if r['id']}
    pairs={i:(xy(p),xy(q)) for i,(p,q) in enumerate(zip(prev,latest,strict=True),1)if xy(p)!=xy(q)}
    for r in shifts:
        if not r['新 x']:continue
        key=r['旧 x'],r['旧 y']
        a=old.get(key,tuple(map(float,key)))
        b=float(r['新 x']),float(r['新 y'])
        if a!=b:pairs[spots[a]]=a,b
    return pairs

def streets(slug):
    j=R.GAME/'town'/slug/'earth.json'
    for layer,path,rows,header in R.places.sources(j,R.places.read_json(j)):
        if layer!='streets':continue
        with path.open('rb') as fp:
            for _ in range(header):R.places.read(fp,False)
            for key,_ in rows:
                key=key.split('#')[0].split('_')[0]
                v=R.places.read(fp,True).reshape(-1,3,3)
                primitives=[R.places.read(fp,True)for _ in range(2 if header else 3)]
                c=np.rint(primitives[1].reshape(-1,3,4)[:,0,:3]*255).astype(int)
                yield key,v,c


def mesh(slug,ps):
    ids=sorted(ps)
    xyz=np.array([ps[i][:3] for i in ids])
    idx=cKDTree(xyz[:,[0,2]])
    allparts=collections.defaultdict(list)
    for key,v,c in streets(slug):
        if key=='SandRoad' and slug=='kiln':
            # reg_roads._palette: D4A27B is the sidewalk. Other tones are lanes.
            walk=(c==[212,162,123]).all(1)
            allparts['SandRoad'].append(v[~walk])
            v=v[walk]
            key='Sidewalk'
        if key not in ['Walk','Sidewalk','Marking','SandRoad','Asphalt']:continue
        if key=='Marking':
            v=v[np.isin(c@[65536,256,1],[0xd6a450,0xd9a74c,0xe5ad49,0xf2c55b,0xf4cb67,0xc79248,0xdaaa66])]
        allparts[key].append(v)
    path=R.GAME/'town'/slug/'earth.json'
    for layer,file,rows,header in R.places.sources(path,R.places.read_json(path)):
        if layer not in ('streets','fixtures','yards','leaves','town_traffic'):continue
        with file.open('rb') as fp:
            for _ in range(header):R.places.read(fp,False)
            for key,_ in rows:
                key=key.split('#')[0].split('_')[0]
                take=key in ('Props','Fences','Stone','Timber','Shrubs','Iron','traffic')
                v=R.places.read(fp,take)
                for _ in range(2 if header else 3):R.places.read(fp,False)
                if take:allparts[key].append(v.reshape(-1,3,3))
    data={i:[] for i in ids}
    projections={}
    for key,parts in allparts.items():
        v=np.concatenate(parts)
        if not len(v):continue
        if key in ('Sidewalk','Walk','Marking','SandRoad','Asphalt'):
            projections[key]=sh.STRtree(sh.polygons(v[:,:,[0,2]]))
        if key in ('Marking','SandRoad','Asphalt'):continue
        # Do not lose adjacent triangles on the corner shared by two lamps.
        xz=v[:,:,[0,2]]
        center=xz.mean(1)
        radius=np.linalg.norm(xz-center[:,None,:],axis=2).max(1)
        clips=collections.defaultdict(list)
        for k,near in enumerate(idx.query_ball_point(center,6+radius)):
            for j in near:clips[j].append(k)
        for j,indices in clips.items():
            vv=v[indices]
            y=xyz[j,1]
            if key in ('Walk','Sidewalk'):
                vv=vv[(vv[:,:,1].min(1)<y+1.1)&(vv[:,:,1].max(1)>y-1.1)]
            data[ids[j]].append((key,vv))
    return data,projections

def dist(tree,pt):
    if tree is None or not len(tree):return None
    return float(pt.distance(tree.geometries[tree.nearest(pt)]))

def check(t,p,parts,proj):
    pt=sh.Point(t['x'],t['z'])
    mark=dist(proj.get('Marking'),pt)
    extra=.05 if p[6]=='star' else 0.
    info=dict(id=t['id'],slug=p[6],x=t['x'],y=p[1] if t['at']=='游戏'else '',z=t['z'],body_m=.6 if extra else .5,
              draw_free='',draw_need='',mesh_free='',mesh_need='',obstacles='',draw_tact=t['tact_gap'],
              mesh_tact=round(mark-.25,5) if mark is not None else '',road_m='',paving_m='',edge_m='',verdict='')
    road_d=[dist(proj[k],pt) for k in ['SandRoad','Asphalt'] if k in proj]
    if road_d:info['road_m']=round(min(road_d),6)
    if proj.get('Sidewalk') is not None:info['paving_m']=round(dist(proj['Sidewalk'],pt),6)
    if 'tx' not in t:
        info['verdict']='无图纸横断面'
        return info
    # Preserve the 50 cm longitudinal test band. For Star subtract an
    # additional 5 cm on the usable side for the 60 cm body.
    # The older report rounded plan values to millimetres; preserve the
    # original edge distances for the unobstructed sections near the limit.
    clear=max(0,t['free']-extra)
    if not t['blocks']:
        clear=max(0,max(-t['a'],t['b'])-.25-extra)
    info.update(draw_free=round(clear,6),draw_need=t['need'])
    old=t.get('former',[t['mapx'],p[1],t['mapz']] if t['id']>=10000 else None)
    surface=R.sections(p,np.array([t['tx'],t['tz']]),np.array([t['nx'],t['nz']]),parts,old)
    g=R.assess(surface,0.,False) if surface else None
    if not g:info['verdict']='无烘焙横断面'
    else:
        info.update(mesh_free=round(max(0,g[1]-extra),4),mesh_need=g[2],obstacles=g[3],
                    edge_m=round(min(-g[-2],g[-1]),4))
        if g[1]-extra<g[2]:info['verdict']='窄'
        elif clear<info['draw_need']:info['verdict']='图纸偏窄'
        elif g[4]:info['verdict']='灯脚附近待查'
        else:info['verdict']='断面达标'
    if t['tact_gap']<.3 or mark is not None and mark<.55:info['verdict']='盲道警报'
    return info

def run(out,cfg):
    delta28=delta()
    active=json.loads(cfg.read_bytes())
    poses={p[10]:p for p in active['new']+active['old'] if p[10]not in active['skip'] and str(p[10])not in active['wall']}
    old={int(r['id']):r for r in csv.DictReader((ROOT.parent.parent/'round27/width/all.csv').open(encoding='utf-8-sig')) if r['id']}
    streetsample={int(r['id']) for r in csv.DictReader((ROOT.parent/'styles.csv').open(encoding='utf-8-sig'))if r['street']=='深夜食堂街'}
    updates={i for i,p in poses.items() if i in old and math.dist([p[0],p[2]],(float(old[i]['x']),float(old[i]['z'])))>.001}
    ids=set(delta28)|streetsample|updates
    db=R.w.Source()
    current={(r['x'],r['z']):r for r in R.sources(db)}
    group=collections.defaultdict(list)
    for i,p in poses.items():
        if i not in ids and p[6]!='star':continue
        r=old[i]
        x,z=delta28[i][1] if i in delta28 else (float(r['mapx']),float(r['mapz']))
        m=current[x,z]
        group[p[6]].append(dict(m,id=i,mapx=x,mapz=z,x=p[0],z=p[2],pose=p,at='游戏'))
        if i in ids and math.hypot(p[0]-x,p[2]-z)>.001:
            pp=p.copy()
            pp[0],pp[2]=x,z
            group[p[6]].append(dict(m,id=i,mapx=x,mapz=z,pose=pp,at='原图'))
            px,pz=float(r['x']),float(r['z'])
            if math.hypot(px-x,pz-z)>.001 and math.hypot(px-p[0],pz-p[2])>.001:
                before=p.copy()
                before[0],before[2]=px,pz
                group[p[6]].append(dict(m,id=i,mapx=x,mapz=z,pose=before,x=px,z=pz,at='上轮'))
    rows=[r for vv in group.values() for r in vv]
    R.tactile(db,rows)
    result=[]
    for slug,items in group.items():
        R.survey(db,items[0]['tile'],items)
        data,proj=mesh(slug,{r['id']:poses[r['id']] for r in items})
        for t in items:
            i=t['id']
            r=check(t,t['pose'],data[i],proj)
            r.update(sample=t['at'],map_x=t['mapx'],map_z=t['mapz'],
                     along_m=round(math.hypot(t['mapx']-r['x'],t['mapz']-r['z']),5),
                     in_delta=int(i in delta28),in_lane=int(i in streetsample),previous=old[i]['check'])
            result.append(r)
    db.close()
    if len(delta28)!=51 or not set(delta28).issubset(poses):
        raise ValueError('Verify lamp IDs against #740 survey')
    if any(r['along_m']>2 for r in result if r['sample']=='游戏' and r['id']in ids):
        raise ValueError('A checked pole moved over 2 m from the map')
    result.sort(key=lambda r:(r['id'],r['sample']))
    out.mkdir(exist_ok=True,parents=True)
    for name,test in [('changes',lambda r:r['id'] in ids),('future',lambda r:r['id'] not in ids)]:
        rows=[r for r in result if test(r)]
        R.write(out/(name+'.csv'),rows)
        print(name,collections.Counter(r['verdict']for r in rows if r['sample']=='游戏'))
        if name=='changes':
            print('Missing or held',sorted(ids-{r['id']for r in rows}))
            for r in rows:
                if r['sample']=='游戏'and r['verdict']!='断面达标':print(r)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out',type=Path)
    parser.add_argument('--config',type=Path,default=R.GAME/'terrain/places/world_lamps.json')
    args=parser.parse_args()
    run(args.out,args.config)
