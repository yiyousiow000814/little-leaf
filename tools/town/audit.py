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
    harbour=road.get('harbour',{})
    assert sum(harbour.get('lines',{}).values())+sum(yards['lines'].values())+sum(houses.get('lines',{}).values())==len(read('线状物'))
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
    oasis=folder.name=='oasis'
    if oasis:
        observed.update(road['waterworks']['objects'])
        observed.update({k:kinds[k] for k in ('palm','pottedtree')})
    if harbour:
        observed.update(harbour['counts'])
        assert sum(road['supplement'].get(k,0) for k in ('zeb9','zeb5'))==len(road['registry_only'])+road['supplement'].get('refuge',0)
        observed.subtract(road['supplement'])
        observed.update({k:kinds[k] for k in ('palm','pottedtree','bamboo_t')})
        assert len(rails['lamps'])+sum(v['state'] in ('out','weakA','weakB') for v in rails['wear'])==kinds['lamp']
        assert len(flora['trees'])==flora['surveyed']+len(flora['park_pines'])+len((source/'野树.csv').read_text('utf-8-sig').splitlines())-1
        x,y=earth['origin']
        w,h=earth['size']
        assert flora['outside_trees']==[t for t in flora['trees'][flora['planted']:]
                                        if not (x<=t[0]<=x+w and y<=t[1]<=y+h)]
        assert sum(harbour['designs'].values())==len(json.loads((source/'街上的造型.json').read_bytes())['东西'])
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
        if folder.name=='leaf' and k in (13308,1926,1929):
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
    for k,*coords,after in yards['clipped']:
        before=coords if oasis else coords[0]
        changes.append([before,k+' 延伸出地形边界',after,'限本次有地面的范围'])
    for coord in () if folder.name!='leaf' else ((8993.3,7113.1),(8988.7,7113.1),(8996.7,7112.6),(9000.2,7112.3),(9001.1,7112.3),(8999.2,7112.4)):
        changes.append([coord,'旧店前陈设','采用新设计的座椅和花桶','防止外摆重复'])
    if oasis:
        changes.extend([
          [(13909,7406),'溪岸六米格高程起伏挤入菜畦','按湖水位与溪线平滑，井、道路与房屋位置不改','防止菜畦近乎竖直'],
          [(14274,7478),'环湖路两条纵断面高差约 4 米','20 米范围内平滑插值','消除接缝处陡坡'],
          [(14272.2,8214.3),'109 天桥 83.1 m','走面 91.31 m','给列车留出通行净空'],
          [(14237,8194.4),'路灯和升降机重叠','改为升降机外壁灯','让出升降机入口'],
          [(14094.3,7681.17),'空石槽','增加一头饮水的骆驼','按说明表现取水生活'],
          [(14107.8,7684.0),'井旁空位','增加乔木一棵','遮阴'],
          [(14224.3,7694.9),'集会堂首层 109.8','外门槛 110.58','衔接步道，保留原首层'],
          [(13954.3,7662.1),'挂毯架','长 1.092 m','避让车道'],
          [(13993.3,7889.9),'挂毯架','长 0.698 m','避让车道'],
          [(13939.8,7725),'灯具摊','宽 1.767 m','保留 9463 门前通道'],
          [(14276,7260),'北侧图幅边界雨水口','沿边界裁切','不伸出地面'],
        ])
        for f in homes:
            prop=f['properties']
            if prop['id'] in range(110,116):
                ctr=shape(f['geometry']).centroid
                changes.append([[round(ctr.x,1),round(ctr.y,1)],'站棚 '+str(prop['id']),'随站台 85.85–86.66','柱脚贴站台'])
    if harbour:
        changes.extend([
            [[6342.4,11227.7],'诊所附近普通桶盖','坏铰链和红绳','海风吹开桶盖后绑牢'],
            [[6567.1,11443.3],'旧渔网','剪开破洞','好绳取走补网'],
            [[6515.8,11451.5],'约 6513,11451','拆桨的待修船','距草图点 2.84m，避开栈桥'],
            [[6764.1,11565.5],'16129 工具棚','废弃船棚、断梁和半成品船','按原建筑编号定位'],
        ])
        changes.append([[6811.3,11416.6],"坡面植树","石砌树池","树根接地"])
        for x,y,h,variation in earth['bowls']:
            changes.append([[x,y],'鱼池及外沿水面落差 %.2f m'%variation,'水平池水 %.2f m'%h,'原位砌池沿，阻止水面沿山坡外挂'])
        for k,p in houses['elevations'].items():
            changes.append([[p['x'],p['y']],k+' 原%s层 %sm'%(p['survey_floors'],p['survey_height']),'%s层 %sm'%(p['floors'],p['height']),'沿港高屋和商住分层，保留首层与门位'])
        for q in rails['wear']:
            changes.append([[q['x'],q['y']],'普通路灯',dict(lean='锈穿且歪向岸边，仍亮',out='熄灭',weakA='间歇减光',weakB='间歇减光',repaired='修补后点亮')[q['state']],q['why']])
        for xy in road['registry_only']:changes.append([xy,'仅在过街登记表','补画标线','沿用登记位置'])
        for xy in flora['park_pines']:changes.append([xy,'公园空地','补松树','沙堤公园设定'])
        for x,y,z,*_ in flora['outside_trees']:changes.append([[x,y],'在地形外','补边至调查高度 '+str(z),'野树根部接地'])
        for _,xy,w,u in yards['trimmed']:changes.append([xy,'树篱宽 '+str(w),str(u),'给巷道留空间'])
        for k in road['stair_wall_contacts']:changes.append([houses['anchors'][str(k)][:3:2],k,'台阶按墙角裁切','避让建筑'])
        for xy in [[6128.5,10676.2],[6146.6,10736.5]]:changes.append([xy,'道岔两表高差','沿共轨段顺接','同一轨顶'])
        for xy in [[6718,11263],[6722,11270]]:changes.append([xy,'公园空地','翻扣旧船','沙堤公园设定'])
        changes.append([[6241.9,10795.5],'球网深 1.57m','1.16m','让出步道'])
    csvfile('buildings',rows)
    csvfile('changes',changes)
    csvfile('landmarks',[['名称','坐标']]+[[f['properties']['name'],f['geometry']['coordinates']] for f in read('地标和店铺')])
    print('verified',len(homes),len(objs),len(read('地标和店铺')),len(read('道路')),len(changes)-1)

if __name__=='__main__':
    audit(Path(sys.argv[1])/'地图',Path(sys.argv[2]),Path(sys.argv[3]))
