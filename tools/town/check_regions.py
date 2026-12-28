"""Verify compressed Godot surfaces against #740 and publish a map-readable handoff."""
import csv, hashlib, json, sys, shutil, os
from pathlib import Path
from collections import Counter
from audit import verify
from regions import PLACES,shared
from shapely.geometry import shape

def check_ground(folder,earth,anchors):
    """Check the final stored DEM, independently of the terrain builder."""
    import struct, zlib
    import numpy as np
    from scipy.ndimage import map_coordinates
    with (folder/'ground.bin').open('rb') as fp:
        for _ in range(2):
            size,packed=struct.unpack('<II',fp.read(8))
            raw=zlib.decompress(fp.read(packed))
            assert len(raw)==size
        assert not fp.read(1)
    w,h=earth['size']
    field=np.frombuffer(raw,'<f4').reshape(h+1,w+1)
    assert np.isfinite(field).all()
    doors=[(k,v[7],v[1]) for k,v in anchors.items() if v[7]]
    if not doors:return 0
    xy=np.array([p for k,p,z in doors])-earth['origin']
    heights=map_coordinates(field,xy.T[::-1],order=1,mode='nearest')
    blocked=[(k,float(a-z)) for a,(k,p,z) in zip(heights,doors) if a>z+.1]
    assert not blocked,blocked
    return len(doors)


def check_inspection(folder,homes,objects):
    """Test the exported loading shed against the three complete truck envelopes."""
    import numpy as np
    import struct,zlib
    from math import sin,cos
    from shapely.geometry import box,Point,MultiPoint
    triangles=[]
    for i,stream in enumerate(homes['streams']):
        with (folder/('houses%02d.bin'%i)).open('rb') as fp:
            for key,owner in stream:
                for part in range(4):
                    n,length=struct.unpack('<II',fp.read(8))
                    if owner==1993 and part==0:
                        xyz=np.frombuffer(zlib.decompress(fp.read(length)),'<f4').reshape(-1,3,3)
                        triangles.append(xyz[:,:,[0,2,1]])
                    else:fp.seek(length,1)
    origin=homes['anchors']['1993']
    mesh=np.concatenate(triangles)
    # A conservative horizontal projection of all triangles through cargo height.
    near=mesh[(mesh[:,:,2].min(axis=1)<origin[1]+3.57)&(mesh[:,:,2].max(axis=1)>origin[1]-.23)]
    # #740's 10.4 x 3.3 m reservation is wider than the mesh, including the mirrors.
    footprint=box(-5.2,-1.65,5.2,1.65)
    found=0
    for item in objects:
        if item['properties']['kind']!='lorry':continue
        x,y=item['geometry']['coordinates']
        if Point(x,y).distance(Point(origin[0],origin[2]))>32:continue
        a=item['properties']['angle']
        local=(near[:,:,:2]-[x,y])@np.array([[cos(a),-sin(a)],[sin(a),cos(a)]])
        gap=min(MultiPoint(t).convex_hull.distance(footprint) for t in local)
        assert gap>.42,(x,y,gap)
        print('Shed clearance (m)',x,y,round(gap,3))
        found+=1
    assert found==3,found


def check_antler(folder,homes,earth,props,parcels,fixtures):
    """Measure the exported roof seam against the separately packed ground grid."""
    import struct,zlib
    import numpy as np
    from math import cos,sin
    from scipy.ndimage import map_coordinates
    def block(f):
        n,size=struct.unpack('<II',f.read(8))
        raw=zlib.decompress(f.read(size))
        assert len(raw)==n
        return np.frombuffer(raw,'<f4')
    with (folder/'ground.bin').open('rb') as f:
        block(f)
        w,h=earth['size']
        dem=block(f).reshape(h+1,w+1)
    models={}
    for i,stream in enumerate(homes['streams']):
        with (folder/('houses%02d.bin'%i)).open('rb') as fp:
            for key,owner in stream:
                if key=='LivingRoof' or owner==336:
                    models.setdefault(owner,[]).append(block(fp).reshape(-1,3))
                    count=3
                else:count=4
                for _ in range(count):fp.seek(struct.unpack('<II',fp.read(8))[1],1)
    roofs=[]
    for row in parcels:
        p=row['properties']
        if p['kind']!='machiya' or p.get('place')!='鹿鸣原' or (p['id']==4541 and '4541' not in homes['turf']):continue
        k=p['id']
        a=p['parts'][0]
        x,y=a['x'],a['y']
        axis=np.array([-sin(a['angle']),cos(a['angle'])])
        normal=axis*np.sign((np.array(p['door'])-[x,y])@axis)
        mesh=np.concatenate(models[k])
        info=homes['turf'][str(k)]
        if len(info)>2:
            # Dimensioned eaves extend beyond the old main rectangle. Measure
            # the independently packed outer edge, excluding adjoining sheds.
            start,end=np.asarray(info[2]).reshape(2,2)
            u=end-start
            r=(mesh[:,::2]-start)@u/(u@u)
            seam=mesh[np.linalg.norm(mesh[:,::2]-start-r[:,None]*u,axis=1)<.004]
        else:
            seam=mesh[np.abs((mesh[:,::2]-[x,y])@normal+a['d']/2)<.004]
        assert len(seam)>9,k
        xy=seam[:,::2]-earth['origin']
        # Match topo._sample's two planar triangles per cell. A bilinear
        # patch measures a different surface near sharply profiled fields.
        i,j=np.floor(xy).astype(int).T
        u,v=xy.T-[i,j]
        a,b,c,d=dem[j,i],dem[j,i+1],dem[j+1,i],dem[j+1,i+1]
        ground=a+(b-a)*u+(c-a)*v+(a+d-b-c)*np.maximum(0.,u+v-1.)
        gap=seam[:,1]-ground
        roofs.append((k,float(gap.min()),float(gap.max())))
    assert len(roofs)==(135 if '4541' in homes['turf'] else 134) and set(homes['turf'])=={str(r[0]) for r in roofs}
    lights=[f['geometry']['coordinates'] for f in fixtures if f['properties']['kind']=='lowlamp']
    got=np.array(props['low_lights'])[:,:2]
    assert len(lights)==len(got)==54
    assert (np.linalg.norm(got-np.array(lights),axis=1)>.01).sum()==1
    assert abs(np.concatenate(models[336])[:,1].max()-homes['anchors']['336'][1]-33.4)<.05
    assert len(homes['tower_lights'])==36
    assert max(t[2] for t in roofs)<.001 and min(t[1] for t in roofs)>-.09
    return roofs


def check_sheaves(folder,earth,homes,yards,props,features,changes,table):
    """Measure the baked bay, including both triangles of every DEM cell."""
    import struct,zlib
    import numpy as np
    from math import sin,cos
    from town_traffic import CARS

    def block(f):
        n,size=struct.unpack('<II',f.read(8))
        raw=zlib.decompress(f.read(size))
        assert len(raw)==n
        return np.frombuffer(raw,'<f4')
    with (folder/'ground.bin').open('rb') as f:
        block(f)
        w,h=earth['size']
        dem=block(f).reshape(h+1,w+1)

    def sample(x,y,a,u,v):
        xx=x+cos(a)*u-sin(a)*v-earth['origin'][0]
        yy=y+sin(a)*u+cos(a)*v-earth['origin'][1]
        i,j=xx.astype(int),yy.astype(int)
        dx,dy=xx-i,yy-j
        p,q,r,s=dem[j,i],dem[j,i+1],dem[j+1,i],dem[j+1,i+1]
        return p+(q-p)*dx+(r-p)*dy+(p+s-q-r)*np.maximum(dx+dy-1,0)

    terraces=yards['terraces']
    assert Counter(v[0] for v in terraces)=={'stubble':44,'paddy':250,'paddyg':90,'leak':1,'paddyw':228}
    water=[]
    for i,stream in enumerate(yards['streams']):
        with (folder/('yards%02d.bin'%i)).open('rb') as fp:
            for key,owner in stream:
                if key=='RiceMirror':
                    water.append(block(fp).reshape(-1,3,3))
                for _ in range(3 if key=='RiceMirror' else 4):
                    fp.seek(struct.unpack('<II',fp.read(8))[1],1)
    sheet=np.concatenate(water)
    assert np.ptp(sheet[:,:,1],axis=1).max()<.0001
    assert set(np.round(sheet[:,0,1].astype(float),2))=={v[3] for v in terraces if v[0]=='paddyw'}
    assert props['counts']['strawstack']==44 and props['counts']['ricerack']==1
    table('terraces',[['状态','地图 x','地图 y','田面海拔 m','内圈面积 m²']]+terraces)
    slips=[]
    for record in features('房子'):
        p=record['properties']
        if p['kind']!='funaya':continue
        a=p['parts'][0]
        u,v=np.mgrid[-1.25:1.251:.25,0:a['d']/2+5:.25]
        depth=-sample(a['x'],a['y'],a['angle'],u,v).max()
        assert depth>1.,p['id']
        layers,tone=homes['thatch'][str(p['id'])]
        assert 2<=layers<=6
        slips.append([p['id'],a['x'],a['y'],round(float(depth),3),layers,tone])
        changes.append([[a['x'],a['y']],str(p['id'])+' 水岸地面','底层开敞，船道床面不高于 -1.13 米','局部接海，房子平面不动'])
    assert len(slips)==58
    table('slips',[['舟屋','地图 x','地图 y','中央 2.5 米范围最小水深 m','屋顶层数','配色']]+slips)
    cars=[]
    import shapely as sh
    from shapely.affinity import rotate
    footprints=[(row['properties']['id'],shape(row['geometry'])) for row in features('房子')
                if row['properties']['kind']!='canopy']
    clearance=[]
    for row in features('小物件'):
        p=row['properties']
        k=p['kind']
        if k not in CARS:continue
        x,y=row['geometry']['coordinates']
        length,width=CARS[k][:2]
        axle=length*.3215*p['scale']
        track=width*.5*p['scale']-.047
        z=sample(x,y,p['angle'],np.array([[-axle],[axle]]),np.array([-track,track]))
        pitch=np.ptp(z.mean(1))/(2*axle)
        roll=np.ptp(z.mean(0))/(2*track)
        assert max(pitch,roll)<.08,(x,y,pitch,roll)
        cars.append([x,y,round(100*pitch,2),round(100*roll,2)])
        a,b=length*p['scale']/2,width*p['scale']/2
        box=rotate(sh.box(x-a,y-b,x+a,y+b),p['angle'],use_radians=True)
        gap,key=min((box.distance(g),key) for key,g in footprints)
        assert gap>0,(x,y,key)
        clearance.append([x,y,key,round(gap,3)])
    table('clearance',[['地图 x','地图 y','最近建筑编号','车身外接矩形至建筑占地 m（不含雨棚）']]+sorted(clearance,key=lambda a:a[3]))
    assert len(cars)==98
    print('Wheel points: max longitudinal / lateral %',np.max(np.array(cars)[:,2:],axis=0))
    table('wheel-grade',[['地图 x','地图 y','四轮处地面纵坡 %','四轮处地面横坡 %']]+cars)
    for what,x,y in props['bay_props']:
        changes.append([[x,y],'浅滩','旧船和水鸟','按地区说明保留已做的浅滩预览'])
    changes.extend([
        [[22990,14728.4],'2419 门前碎石地','保留，暂不补田','地图未标蓄水田轮廓'],
        [[23092.8,14421.7],'车站附近一处 ricerack 及舟屋街未标位置的低晒架','均未摆放','按 #740 7928af7c 第 24 行等位置'],
        [[22891.95,14730.61],'三色回收箱','旁边补海漂瓶箱','学校收瓶做风铃'],
        [[23375.1,14744.9],'7961','废屋灰草顶下沉','东头空屋'],
        [[22961.2,14781],'363','船道裂，外柱系船','保留外泊点'],
        [[22939.8,14781.2],'361','竹栏断处绑绳','只修这一户'],
        [[22953.7,14771.9],'362 入口与屋体有间距','木桥接后门','保留原入口点'],
        [[22770.37,14524.68],'水田','缺口和干田','暴雨冲毁石埂'],
        ['全区 613 块田','斜坡','按每块田中位高程分层，见 terraces.csv','水平田面并避让道路']])


def check(D,views,note,todo):
    slug=PLACES[D.name]
    folder=shared.ROOT/'game/town'/slug
    docs=shared.ROOT/'docs/design/godot3d'/slug
    docs.mkdir(parents=True,exist_ok=True)
    def features(name):return json.loads((D/'地图'/(name+'.geojson')).read_bytes())['features']
    def table(name,rows):
        with (docs/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
            csv.writer(f,lineterminator='\n').writerows(rows)
    earth,roads,traffic,homes,yards,flora,props=[verify(folder,s) for s in
        ('earth','streets','town_traffic','houses','yards','leaves','fixtures')]
    for file,sha in earth['survey'].items():
        assert hashlib.sha256((D/'地图'/file).read_bytes()).hexdigest()==sha
    assert not props['missing'],props['missing']
    anchors=homes['anchors']
    assert {str(0 if i==-1 else i) for stream in homes['streams'] for k,i in stream if i}==set(anchors)
    assert all(str(r[0]) in anchors for r in homes['shutters'])
    doors=check_ground(folder,earth,anchors)
    itinerary=json.loads((folder.parent/'itinerary.json').read_bytes())[slug]
    assert set(itinerary)<=json.loads((folder/'views.json').read_bytes()).keys()
    assert len(itinerary)==len(set(itinerary))
    exceptions=set(traffic['station_parts'])
    if slug=='canopy':exceptions.add(44)
    ids={f['properties']['id'] for f in features('房子')}
    assert ids==set(map(int,anchors))|exceptions,(ids-set(map(int,anchors))-exceptions)
    inventory=[['类别','编号或名称','地图 x','地图 y','底层高程','门口']]
    changes=[['位置 (x,y 米)','原来','改后','原因']]
    levels={k:v for k,*v in json.loads((D/'地图/房子高度.json').read_bytes())['房子']}
    for f in features('房子'):
        p=f['properties']
        g=shape(f['geometry']).centroid
        i=p['id']
        x,y=round(g.x,3),round(g.y,3)
        row=anchors.get(str(i))
        h=levels[i][0]
        if row:
            assert abs(row[0]-x)<.001 and abs(row[2]-y)<.001 and row[7]==p.get('door')
            if abs(row[1]-h)>.001:changes.append([[x,y],str(i)+' 地坪 '+str(h),row[1],'衔接站台或门前道路'])
        inventory.append([p['kind'],i,x,y,row[1] if row else h,p.get('door','')])
        if slug=='breeze' and (p['parts'][0]['w']*p['parts'][0]['d']>=80.6 or i in (118,119,2294)) and levels[i][3]>5:
            changes.append([[x,y],str(i)+' 屋面参考','双层屋面候选','街上造型未逐户列出通气顶，按面积、总高及用途选取'])
    for key in ['道路','地标和店铺','小物件','地块','线状物']:
        for f in features(key):
            p=f['properties']
            c=shape(f['geometry']).centroid
            inventory.append([key,p.get('name') or p.get('kind'),round(c.x,3),round(c.y,3),'',''])
    for item in json.loads((D.parent/'共用/坏掉的东西.json').read_bytes())['东西']:
        if item['地方']!=D.name:continue
        x,y=item['x'],item['y']
        new=props['repairs'].get(item['东西'],[x,y])[:2]
        changes.append([[x,y],item['地图上的种类'],item['东西']+' '+str(new),item['样子和原因']])
    for k,x,y,w,d,u,v in yards['fitted']:
        changes.append([[x,y],f'{k} {w} × {d}',f'{u} × {v}','避让邻近通道'])
    for k,*ps,after in yards['clipped']:changes.append([ps,k,after,'限本次地图范围'])
    for r in flora['outside_trees']:changes.append([r[:2],r[3],'保留原点和调查高程','点位在高程裁切范围外，待拼接'])
    for r in flora.get('merged_wild',[]):changes.append([r[:2],r[2],'合用一棵树','同点重复'])
    for k,v in homes['changes'].items():
        if isinstance(v,dict) and 'survey_floors' in v:
            changes.append([[v['x'],v['y']],f"{k} 原{v['survey_floors']}层 高{v['survey_height']}米",
                            f"{v['floors']}层 高{v['height']}米",'按造型说明保留楼下入口，调整上层和屋面'])
        else:
            changes.append([anchors.get(str(k),[None,None,None])[:3:2],k,v,'依地区外观要求调整'])
    if slug in ('maple','crane'):
        import reg_banks
        for xy in sorted(reg_banks.OUT[D.name]):
            changes.append([list(xy),'石灯笼','保留原位，纸灯熄灭','按造型说明保留待修灯'])
        harbour=roads['harbour']
        if slug=='maple':
            assert len(harbour['drying_towers'])==14 and len(harbour['old_piles'])==8
            for k,x,y,h in harbour['drying_towers']:
                changes.append([[x,y],str(k)+' 染坊',str(h)+' 米晾架','依街上的造型实测值'])
            for x,y,h in harbour['old_piles']:
                changes.append([[x,y],'旧桥',str(h)+' 米残桩','保留冲毁桥址'])
            changes.append([[24670,6700],'市场中部空地','石板铺地','玻璃拱廊下贯通摊位，扣除已有路面'])
        else:
            assert len(homes['flights'])==434
            for x,y,a in harbour['tidal_cranes']:
                changes.append([[x,y],'岸外水域','浅滩白鹤','退潮后觅食'])
            changes.append([[25685,12027],'两条桥线有重合','合并为一座桥','消除桥面重叠'])
            changes.append([[25580,11798],'原来内外环各一片水','外环3至17.1米，内环15.9至20.8米','13道拦水石分段，按水面高度图分别找平'])
    if slug=='viaduct':
        from _reg_viaduct import STUCK,CART,REPAIR
        from audit_world import sample,gaps
        info,centers,field=sample(folder)
        offsets=gaps(info,centers,field,{})
        assert len(offsets)==doors and min(offsets.values())>=-.1 and max(offsets.values())<=1.25
        assert len(homes['clocks'])==2 and len(homes['arms'])==175
        assert [int(k) for k,v in homes['arms'].items() if v[7]]==[STUCK]
        check_inspection(folder,homes,features('小物件'))
        assert traffic['bus_platforms']==4
        assert traffic['platforms']==3 and traffic['profiles']==14 and len(traffic['weak'])==1
        assert len(ids)==291 and len(features('小物件'))==3023
        changes.extend([
            [[21290,7548.5],'409 主跨文字约 70 米','以图上 26 × 58 米为准','不拓宽原占地'],
            [[21290,7579],'410 前站房','正面设走时钟和入口廊','保留站前广场的独立钟柱'],
            [[21185,7536.8],'西端路灯','接触不良','夜间灯泡和光斑同步减弱'],
            [[21167,7536],'西侧草地','短段弃轨','与现役轨道分开'],
            [anchors[str(STUCK)][:3:2],'慢车巷 '+str(STUCK),'信号臂锈住','其余按黄昏时刻依次放下'],
            [anchors[str(REPAIR)][:3:2],'接站大街 '+str(REPAIR),'局部换浅色布边','雨棚修补'],
            [anchors[str(CART)][:3:2],'行李街 '+str(CART),'独轮花车，下垫木箱','坏掉的行李车改作花架']])
    if slug=='sheaves':check_sheaves(folder,earth,homes,yards,props,features,changes,table)
    if slug=='antler':
        seams=check_antler(folder,homes,earth,props,features("房子"),features("小物件"))
        table('seams',[['编号','后檐相对地面最低值 m','最高值 m']]+[[k,round(a,4),round(b,4)] for k,a,b in seams])
        changes.extend([
            [[26470,9074],'335 鹿鸣大殿','三层环形草檐和通天老树','首层四面敞开，保留前庭'],
            [[26320,9236],'336 鹿影塔','六圈螺旋坡道，第三圈两板松动','中心线坡度约 9%，松板绑定角色接触触发'],
            [[26193.4,9446],'4519 三条街','左侧塌角，加支撑和绳','绕开受损草檐'],
            [[26161.9,9521.7],'10930 饼屋弄','一格纸窗改贴暖色纸','窗格修补'],
            [[26732.56,9239.33],'灯笼步道矮灯','灯头横偏 0.212 米，底座不动','鹿角碰歪后仍向下照明'],
            [[26015,9273],'站台边无单列草棚坐标','增加 4.3 × 3.12 米弃棚和一只鹿','按说明落在空地，单独记录供补图'],
            [[26013.5,9310],'339 车站无门口点','两翼间留 4.36 米通道，柱间略窄','接站前和站台'],
            [[26000,9310],'双线站段纵断面','y 9257 至 9363 轨高 32.5 米，平台 33 米','顺接站台与外段，平面不变'],
            [[26400,8860],'13458 望火塔','十字木撑与高位瞭望室','区别于普通楼房'],
            [[26386.4,9428.2],'4541 栗团鹿饼铺','草坡顶、双高度货架' if '4541' in homes['turf'] else '灰褐瓦双坡顶、双高度货架','新版房子设计优先于旧占位造型']])
        for k in homes['turf']:
            changes.append([anchors[k][:3:2],k+' 临街屋顶','后缘压入草地，临街纸窗','保留地块和门向，按鹿行方向覆草'])
    if slug=='cherry':
        assert len(flora['street_sakura'])==250 and roads['harbour']['river_petals']>0
        changes.extend([
            [[21220.675,12859.264],'4930 落水管开裂','竹管引流','临时修补'],
            [[21385.2,12739.1],'路灯','鸟窝，灯不亮','保留待修'],
            [[21297,12558.43],'河岸','八级洗衣阶','近水处留青苔'],
            [[20596.5,13437.5],'12375 门口超出地形范围','保留原门，修低切片边缘','相邻地区拼接时复核']])
        for k in (2668,2789,4967,8597,19003):
            changes.append([anchors[str(k)][:3:2],str(k)+' 铜屋顶','局部补铜','区分新旧铜皮'])
    if slug=='fogport':
        assert len(homes['beacon_windows'])==504 and homes['canal_lights']
        changes.extend([
            [[24038.95,12927.85],'旧船坞','七层看台，保留两处缺角','沿用旧石阶'],
            [[23843.7,12817],'系船桩倾斜','缆绳改系到 (23845.6,12818.9)','保留旧桩'],
            [[23750.7,13117.8],'煤气灯','缺罩熄灯','等更换玻璃'],
            [[23697,13453.1],'7564 琥珀色灯窗','一格绿玻璃','按街坊维修说明'],
            [[24279.7,12832.3],'货场低于装卸面','抬至 7.75 米','货柜、车辆与树池落地，保留海床'],
            [[24022.6,12894],'19732 灯船屋','台阶接平台','衔接高低差'],
            [[23704,13262],'旧海关钟楼','四面钟快七分钟','跟随场景时间']])
    if slug=='kiln':
        changes.append(['15168.4,6809.4 → 15169.4,6742.2','桥头原有高差','南189.7 / 中188.5 / 北189.7 米','按修订纵断面保持谷底净空'])
    if slug=='oldcity':
        for x in (11122,11138,11154):changes.append([[x,10509],'系船绳无船点','补拖网船','按码头清单与绳端'])
        changes.append([[10168.1,10413.8],'修道院梨树无坐标','药草畦西侧','按说明补种'])
    if slug=='westbay':changes.append([[3402.2,10334.15],'绳端无船点',[3400.9,10336.35],'补小船，避开滑道'])
    for r in json.loads((folder/'thresholds.json').read_bytes()):
        changes.append([r['xy'],str(r['id'])+' 门口地面 '+str(r['ground']),
                        str(r['after'])+' / 底层 '+str(r['corrected']),'入口衔接 '+r['surface']])
    for xy,h,z in json.loads((folder/'bays.json').read_bytes()):
        changes.append([xy,h,z,'院内停车坡接人行道，原地整平'])
    if len(changes)==1:changes.append(['全区','地图平面','保留','仅新增三维外景'])
    table('inventory',inventory)
    table('changes',changes)
    stats=dict(doors=doors,houses=len(ids),objects=len(features('小物件')),roads=len(features('道路')),trees=len(flora['trees']),
               landmarks=len(features('地标和店铺')),lamps=len(traffic['lamps']),shutters=len(homes['shutters']))
    out=Path(os.environ['CAFE_OUT'])
    print(stats)
    (out/'stats.json').write_text(json.dumps(stats))
    if not views:return
    body=f"""# {D.name} · 室外场景

{note}

需要地图配合：{todo}

资料取自 #740 的 `{os.environ['DESIGN'].split('/')[-1]}`，本次只更新 #765 草稿。场景为 `game/town/{slug}.tscn`，在仓库根目录运行 `python tools/town/regions.py "<资料目录>/{D.name}"` 可重建。进入 Godot 4.6.3，Forward+，附加参数 `-- --photos`，截图输出到 CAFE_OUT 下的 Views。

[地图原始清单](inventory.csv) · [调整和特殊处理](changes.csv)

底图含 {len(ids)} 条建筑、{stats['roads']} 条道路、{stats['objects']} 个小物件点和 {stats['landmarks']} 个命名地标。已核对底图摘要、所有建筑编号、可移动建筑锚点和门口、七层模型数据与未分类物件。清单按源记录计数，不能据此判定每个设施的通行、遮挡或角色交互。仅供外景美术评审，未做室内、人物或性能验收。

"""
    if slug=='sheaves':
        body+='[舟屋水深](slips.csv) · [每块田](terraces.csv) · [四轮处坡度](wheel-grade.csv) · [车与建筑间距](clearance.csv)\n\n'
    if slug=='maple' and (docs/'slopes.md').exists():
        body+='[六处坡口同机位对照和实测](slopes.md)\n\n'
    if slug in ('cherry','crane','maple','fogport') and (docs.parent/'streetcraft/README.md').exists():
        body+='[街面细节同机位对比](../streetcraft/README.md)\n\n'
    for key in views:
        shutil.copyfile(out/'Views'/(key+'.jpg'),docs/(key+'.jpg'))
        body+=f'![{key}]({key}.jpg)\n\n'
    (docs/'README.md').write_bytes((body.rstrip()+'\n').encode())
if __name__=='__main__':
    check(Path(sys.argv[1]),sys.argv[4:],sys.argv[2],sys.argv[3])
