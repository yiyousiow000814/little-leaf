"""Compare final Godot districts with the prior revision, in metres."""
import csv, hashlib, io, json, struct, subprocess, sys, zlib
from pathlib import Path
import numpy as np
from audit import verify

ROOT=Path(__file__).resolve().parents[2]


def load(path,ref):
    if not ref:return path.read_bytes()
    return subprocess.check_output(['git','show',ref+':'+path.relative_to(ROOT).as_posix()],cwd=ROOT)


def sample(folder,ref=None):
    def read(name):return json.loads(load(folder/(name+'.json'),ref))
    town=folder.parent.name=='town'
    data=read('earth' if town else 'village')
    centers=read('houses')['anchors'] if town else data['anchors']
    w,h=data['size']
    f=io.BytesIO(load(folder/('ground.bin' if town else 'village.bin'),ref))
    def block():
        n,s=struct.unpack('<II',f.read(8))
        b=zlib.decompress(f.read(s))
        assert len(b)==n
        return b
    if town:assert len(block())==w*h*12
    field=np.frombuffer(block(),'<f4').reshape(h+1,w+1)
    assert np.isfinite(field).all()
    return data,centers,field


def gaps(info,centers,field,extra):
    # Match the triangle diagonal in game, not a bilinear image lookup.
    w,h=info['size']
    result={}
    for k,row in centers.items():
        door=row[7] if len(row)>7 else extra.get(k)
        if not door:continue
        u,v=np.clip(np.array(door)-info['origin'],0,[w,h])
        i,j=min(int(u),w-1),min(int(v),h-1)
        a,b,c,d=field[j:j+2,i:i+2].flatten().astype(float)
        u-=i
        v-=j
        z=a+(b-a)*u+(c-a)*v+(a+d-b-c)*max(0,u+v-1)
        result[k]=row[1]-z
    return result


def run(parent,ref,out):
    out.mkdir(parents=True,exist_ok=True)
    def write(name,rows):
        with (out/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as fp:
            csv.writer(fp,lineterminator='\n').writerows(rows)
    summary=[['地区','场景','建筑锚点','有门坐标','旧地面高过门槛10cm','新地面高过门槛10cm','旧落差超过1.25m','新落差超过1.25m','基底改高程','地形网格改点','来源快照']]
    changes=[['地区','编号','中心 X','中心 Y','旧地坪 m','新地坪 m','原门槛减地面 m','现门槛减地面 m']]
    flags=[['地区','编号','中心 X','中心 Y','门槛减地面 m','用途']]
    subprocess.run(['git','rev-parse','--verify',ref+'^{commit}'],cwd=ROOT,check=True,stdout=subprocess.PIPE)
    for f in sorted((ROOT/'game/town').glob('*/earth.json'))+sorted((ROOT/'game/wheat').rglob('village.json')):
        d=f.parent
        info,a,dem=sample(d)
        # Only compare paired extracts. Newly added places use check_regions.
        key=f.relative_to(ROOT).as_posix()
        if subprocess.run(['git','cat-file','-e',ref+':'+key],cwd=ROOT,stderr=subprocess.PIPE).returncode:
            print('No baseline for',key,'in',ref,flush=True)
            continue
        prev,b,old=sample(d,ref)
        assert a.keys()==b.keys() and info['origin']==prev['origin'] and info['size']==prev['size']
        slug=d.name if d.name!='wheat' else 'maiqiu'
        name='麦丘村' if slug=='maiqiu' else info['place']
        extra={}
        for src in ('c87186ff','2f643644','46a79765','54502f59','734f7b83','c152484c','7a9ecf0a'):
            root=parent/src/name/'地图'
            if not root.exists():continue
            if all((root/k).exists() and hashlib.sha256((root/k).read_bytes()).hexdigest()==sha for k,sha in info.get('survey',{}).items()):break
        else:raise ValueError(name+' missing source')
        features=json.loads((root/'房子.geojson').read_bytes())['features']
        ids={str(r['properties']['id']) for r in features}
        if 'survey' in info:
            assert info['survey']==prev['survey']
            layers={s:verify(d,s) for s in ('earth','streets','town_traffic','houses','yards','leaves','fixtures')}
            assert not layers['fixtures']['missing']
            diff=ids-set(a)-set(map(str,layers['town_traffic']['station_parts']))
            assert not diff or (slug=='canopy' and diff=={'44'}),(slug,diff)
        else:
            assert not set(a)-ids
            extra={str(r['properties']['id']):r['properties'].get('door') for r in features}
        current=gaps(info,a,dem,extra)
        prior=gaps(prev,b,old,extra)
        assert current.keys()==prior.keys()
        count=0
        for k,r in a.items():
            assert r[:1]+r[2:3]+r[5:]==b[k][:1]+b[k][2:3]+b[k][5:],(name,k)
            head=[name,k,round(r[0],3),round(r[2],3)]
            if r[1]!=b[k][1] or abs(current.get(k,0)-prior.get(k,0))>.001:
                changes.append(head+[round(b[k][1],3),round(r[1],3)]+[round(x[k],3)if k in x else '' for x in (prior,current)])
            count+=r[1]!=b[k][1]
            if k in current and not -.1<=current[k]<=1.25:
                flags.append(head+[round(current[k],3),r[6] if len(r)>6 else ''])
        row=[name,slug,len(a),len(current)]+[sum(v<-.1 for v in m.values()) for m in (prior,current)]+[sum(v>1.25 for v in m.values()) for m in (prior,current)]+[count,int((old!=dem).sum()),src]
        print(*row,flush=True)
        summary.append(row)
    write('regions',summary)
    write('changes',changes)
    write('review',flags)


if __name__=='__main__':
    run(Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3]))
