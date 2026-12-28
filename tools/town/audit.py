"""Reconcile source ids, streams, street fixtures and agreed map corrections."""
import csv, hashlib, json, struct, sys,zlib
from pathlib import Path
from collections import Counter
import shapely as sh
from shapely.geometry import shape
import numpy as np

def verify(folder,name):
    data=json.loads((folder/(name+'.json')).read_bytes())
    count=0
    for i,stream in enumerate(data['streams']):
        with (folder/(name+'%02d.bin'%i)).open('rb') as f:
            for key,k in stream:
                def unpack():
                    n,s=struct.unpack('<II',f.read(8))
                    b=zlib.decompress(f.read(s))
                    assert len(b)==n
                    return np.frombuffer(b,'<f4')
                v,n,c,index=[unpack() for _ in range(4)]
                assert all(np.isfinite(a).all() for a in (v,n,c))
                assert v.size==n.size and v.size%9==0 and c.size*3==v.size*4
                count+=v.size//9
            assert not f.read(1)
    assert count==data['faces']
    return data

def audit(source,folder,docs):
    def read(file):
        return json.loads((source/(file+'.geojson')).read_bytes())['features']
    def csvfile(name,rows):
        with (docs/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
            csv.writer(f,lineterminator='\n').writerows(rows)
    docs.mkdir(parents=True,exist_ok=True)
    earth,road,rails,houses,yards,flora,props=[verify(folder,s) for s in
        ('earth','streets','town_traffic','houses','yards','leaves','fixtures')]
    for f,digest in earth['survey'].items():
        assert hashlib.sha256((source/f).read_bytes()).hexdigest()==digest
    homes=read('房子')
    ids={int(i) for i in houses['anchors']}
    assert {int(k) for stream in houses['streams'] for key,k in stream if k}==ids
    assert {f['properties']['id'] for f in homes}==ids.union(rails['station_parts'])
    assert len(homes)==houses['count']
    assert not props['missing']
    assert sum(yards['lines'].values())==len(read('线状物'))
    objs=read('小物件')
    kinds=Counter(f['properties']['kind'] for f in objs)
    observed=Counter(rails['counts'])+Counter(yards['objects'])+Counter(props['counts'])
    for k in kinds:
        if k in road:observed[k]+=road[k]
    for k in ['round','orange_t','birch','pine','sakura','olive','ginkgo','redmaple',
              'tallreed','bigfern','bigclover','bstep','gdoor','roofsun','roofgear','roofgarden','waterwheel']:
        observed[k]+=kinds[k]
    for f in objs:
        if tuple(f['geometry']['coordinates']) in {(8993.3,7113.1),(8988.7,7113.1),(8996.7,7112.6),(9000.2,7112.3),(9001.1,7112.3),(8999.2,7112.4)}:
            observed[f['properties']['kind']]+=1
    print('unmapped',kinds-observed,'extra',observed-kinds)
    assert observed==kinds
    assert len(flora['trees'])==flora['planted']+flora['wild']
    rows=[['编号','类型','地图x','地图y','一楼海拔','门','处理']]
    changes=[['地图坐标 (m)','原来','本次处理','原因']]
    for f in homes:
        p=f['properties']
        k=p['id']
        g=shape(f['geometry'])
        if k in ids:
            a=houses['anchors'][str(k)]
            assert abs(a[0]-g.centroid.x)<.001 and abs(a[2]-g.centroid.y)<.001 and a[7]==p.get('door')
        rows.append([k,p.get('name',p['kind']),round(g.centroid.x,2),round(g.centroid.y,2),
                     a[1] if k in ids else '',p.get('door',''),'独立建筑' if k in ids else '交通设施'])
        if k in (13308,1926,1929):
            changes.append([rows[-1][2:4],str(k)+' '+{13308:'65.9 m',1926:'64.7 m',1929:'整座棚顶'}[k],
                {13308:'桥面 70.93 m',1926:'桥面 70.52 m',1929:'y=7100.75–7117.04 留通道'}[k],'避让铁路或东口'])
    tree=sh.STRtree([shape(f['geometry']) for f in homes])
    for f in objs:
        p=f['properties']
        g=shape(f['geometry'])
        if p['kind']=='gdoor':
            i=tree.nearest(g)
            dist=tree.geometries[i].boundary.distance(g)
            if dist>2.6:changes.append([list(g.coords[0]),'车库门离墙 %.2f m'%dist,'贴靠 %s 墙面'%homes[i]['properties']['id'],'不移车位和外墙'])
    for k,x,y,w,h,u,v in yards['fitted']:
        changes.append([[x,y],'%s %.2f × %.2f'%(k,w,h),'%.2f × %.2f'%(u,v),'避让道路和建筑'])
    for k,before,after in yards['clipped']:
        changes.append([before,'围栏延伸出地形边界',after,'限本次有地面的范围'])
    for coord in ((8993.3,7113.1),(8988.7,7113.1),(8996.7,7112.6),(9000.2,7112.3),(9001.1,7112.3),(8999.2,7112.4)):
        changes.append([coord,'旧店前陈设','采用新设计的座椅和花桶','防止外摆重复'])
    csvfile('buildings',rows)
    csvfile('changes',changes)
    csvfile('landmarks',[['名称','坐标']]+[[f['properties']['name'],f['geometry']['coordinates']] for f in read('地标和店铺')])
    print('verified',len(homes),len(objs),len(read('地标和店铺')),len(read('道路')),len(changes)-1)

if __name__=='__main__':
    audit(Path(sys.argv[1])/'地图',Path(sys.argv[2]),Path(sys.argv[3]))
