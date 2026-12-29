"""#740 check 7: compare authored heights against the frozen walknext run. No game writes."""
from pathlib import Path
import csv
import io
import json
import re
import subprocess

from PIL import Image
from shapely.geometry import Point, LineString, shape

REV = '0f106335ae3e0f0a1d6ce018573d2dc2add4149c'
ROOT = REV + ':docs/design/world/codex/'
BASE = Path('docs/design/godot3d/homes')
OUT = BASE / 'round17/grade'


def table(file):
    with file.open(encoding='utf-8-sig') as f:
        return list(csv.reader(f))[1:]


def write(name, header, rows):
    with (OUT / name).open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)


def read(paths):
    data = {}
    with subprocess.Popen(['git', '-c', 'gc.auto=0', 'cat-file', '--batch'],
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE) as git:
        for path in paths:
            git.stdin.write((ROOT + path + '\n').encode())
            git.stdin.flush()
            info = git.stdout.readline()
            assert b' blob ' in info, info
            data[path] = git.stdout.read(int(info.split()[-1]))
            git.stdout.read(1)
        git.stdin.close()
        assert not git.wait()
    return data


# Key by the actual 6 m cell, not the order of Godot's results.
NEW = '照我们新的图'
FIT = '照你的接坡'
ISSUE = '真的不对'
DECISIONS = {
    (23175, 6933): (NEW, '老旅馆外侧邻格回到44.44，门距11米，恢复墙脚旁连续坡。'),
    (22869, 7023): (NEW, '新图与旅馆地面相合，室外土面下切偏深。'),
    (22947, 7017): (FIT, '工具棚已抬到65.2，园地沿59.78至65.16分层收口，勿把整个园地抬到棚内高度。'),
    (23349, 6933): (NEW, '园地新图支承屋脚，与东侧测点同台。'),
    (23499, 6915): (NEW, '按院内71.80接回墙脚，保留既有绕行步廊。'),
    (22863, 7023): (NEW, '同旅馆西侧外坡接回新图，不从下方道路拉高。'),
    (23205, 6783): (NEW, '庭院紧邻屋边，新图与一楼相合。'),
    (23175, 6927): (FIT, '旅馆前坡需沿42.84至44.44分层，低处石板路口另接，不能整片填到楼面。'),
    (22971, 7047): (FIT, '位于分校操场，已在车行路幅以外。北缘按三层台地处理，不搬路。'),
    (22731, 7143): (NEW, '旧址不再有房，依山坡。2381已在城外L4，原房高不能当参照。'),
    (23013, 7017): (FIT, '候车棚旁停车地，邻格64.68至70.10。停车平台与棚脚单独接台，勿全坡填到77.3。'),
    (23493, 6921): (NEW, '接71.80院面，避免墙脚悬空。'),
    (23025, 6849): (FIT, '距药草石阶轴2.5米，超过半宽1.5米。碎石边坡接梯侧，路面只按阶线。'),
    (22731, 7149): (NEW, '2381已迁至L4，取消旧址楼面约束，保留山坡。'),
    (22731, 6993): (FIT, '旅馆花园从河岸向上爬，邻格41.66至48.22，按花园坡脚分层。'),
    (23343, 6933): (NEW, '和同栋东侧一起按新图恢复台地。'),
    (24963, 7059): (FIT, '药铺后沿向东下降，隔格已降到17.36，保留石脚与岸坡。'),
    (6393, 14931): (NEW, '风车山小屋外地坪，新图与一楼差4厘米。'),
    (24963, 7041): (FIT, '东邻17.52，西邻21.76，屋侧花园短坡接住屋脚。'),
    (14463, 3105): (NEW, '中环外平台，当前新底图550.06与中环线只差4厘米。'),
    (11031, 2937): (NEW, '雪道靠屋一侧与一楼相合，不能压到低处小径高度。'),
    (3501, 10503): (NEW, '建筑轮廓内，新图29.64接一楼29.60，高架独立。'),
    (14481, 3063): (NEW, '上坡屋旁距外墙不足一米，按新平台顺接屋基。'),
    (21969, 14283): (FIT, '花园朝下路下降，前后邻格高差超过9米，分层挡土，保留院面。'),
    (25335, 11691): (FIT, '点在城壕内，西邻才是单车棚9.62米平台，保留沟槽，不填到棚高。'),
    (3483, 10431): (NEW, '住宅边院地面按新图，勿用西湾公路高程。'),
    (13953, 3135): (NEW, '面包店屋基按新图恢复到491.5。'),
    (3507, 10425): (NEW, '碎石庭院靠墙，恢复21.00，桥梁另算。'),
    (3471, 10497): (NEW, '住宅轮廓内旧土近桥面高，按26.50恢复屋基。'),
    (3507, 10431): (NEW, '离门不足2米，庭院21.00与门槛同层。'),
    (3477, 10497): (NEW, '与同栋西侧并作26.50地坪，不能向高架抬土。'),
    (3381, 10431): (NEW, '棚边园地顺新坡，保留南邻13.16。'),
    (3405, 10479): (NEW, '屋基测点旧土贴近高架层，回到19.88。'),
    (12267, 6699): (NEW, '旧参考90.8已作废，新房高94.4。实测94.98与新值差已小于1米，勿按旧表下切。'),
    (3435, 10419): (NEW, '花园北侧接新坡，独立于桥面。'),
    (3435, 10425): (NEW, '花园靠棚按15.44衔接。'),
    (3441, 10425): (NEW, '院内地坪与相邻格一起恢复到15.44。'),
    (11481, 3399): (FIT, '诊所门廊在255.76，向北雪地很快升至270.32，分开接雪坡和门廊，不移动入口。'),
    (15717, 8541): (NEW, '单车棚西边30.22，其他两邻格30.9，恢复原有台地。'),
    (3501, 10473): (NEW, '屋基高23.60，旧土已到桥面，回到23.56，桥单独架设。'),
    (14541, 3051): (NEW, '已在上环桥上人行道，按线路标高铺板，桥下土保留原图。'),
    (14547, 3075): (NEW, '已在上环桥上人行道，支承层与地表分开。'),
    (14547, 3069): (NEW, '上环桥上车行铺地，按最新纵断面，不把下方填平。'),
    (3375, 10407): (NEW, '棚体地坪依9.44，距桥轴超过80米，独立于高架。'),
    (3435, 10509): (NEW, '花园贴棚脚，按新图连到22.40。'),
    (14439, 3153): (FIT, '日出阶外台地，距梯轴超过半宽。顺接台缘，梯面按道路纵断面。'),
    (24027, 12897): (FIT, '灯船屋前方为旧船坞木桩平台；下层是水岸，不能填成屋内高度。'),
    (24021, 12897): (FIT, '同一灯船屋院前平台，岸边靠桩支撑，背街另接入口。'),
    (3435, 10491): (NEW, '保留现有门前修整，花园从22.44衔接，不向高架抬土。'),
    (3381, 10437): (NEW, '靠棚园地接13.16，和北侧园地连续。'),
    (21387, 12591): (NEW, '日式园地靠屋格恢复至42.30，南侧另降至37.76。'),
    (3513, 10425): (NEW, '与同栋另外两格接成21.00的碎石庭院。'),
}


def grade():
    source = '共用/好走的地面_Codex地面要改的.csv'
    ref = list(csv.reader(io.StringIO(read([source])[source].decode('utf-8-sig'))))[1:]
    walk = table(BASE / 'walknext/point_results.csv')
    assert sorted(ref) == sorted(row[:7] for row in walk) and len(walk) == 96
    chosen = [r for r in walk if float(r[11]) > 1]
    assert len(DECISIONS) == len(chosen) == 52 and all(r[12]=='1' for r in chosen)
    for loc in dict.fromkeys(r[0] for r in chosen):
        prefix = loc + '/地图/'
        files = read(prefix + f for f in ['道路高度.json','房子高度.json','房子.geojson',
                     '路面.geojson','高度图_16位.png','先看这里.md','地块.geojson'])
        def load(file):
            return json.loads(files[prefix + file])
        desc = files[prefix + '先看这里.md'].decode()
        ax, ay = map(int,re.search(r'x (\d+) 到 \d+，y (\d+) 到',desc).groups())
        image = Image.open(io.BytesIO(files[prefix+'高度图_16位.png']))
        houses = {f['properties']['id']:shape(f['geometry']) for f in load('房子.geojson')['features']}
        floors = {h[0]:h[1] for h in load('房子高度.json')['房子']}
        roads = [(LineString(r['线形']), r) for r in load('道路高度.json')['道路'] if len(r['线形'])>1]
        layers = [(shape(r['geometry']), r['properties'][key]) for file,key in
                  [('路面.geojson','material'),('地块.geojson','kind')] for r in load(file)['features']]
        for n,r in enumerate(chosen,1):
            if r[0]!=loc:
                continue
            x,y=map(int,map(float,r[1:3]))
            assert (x-ax)%6==3 and (y-ay)%6==3
            p=Point(x,y)
            def pixel(dx=0,dy=0):
                return round(image.getpixel(((x-ax)//6+dx,(y-ay)//6+dy))/50.-200,2)
            target=r[6]
            category,note=DECISIONS[x,y]
            height=distance=station=side=bridge=''
            if target.startswith('房'):
                uid=int(target[1:])
                if uid in houses:
                    height=round(floors[uid],3)
                    distance=round(houses[uid].distance(p),2)
                else:
                    assert uid==2381 and uid not in floors
            else:
                name=None if target=='路None' else target[1:]
                line,obj=min((item for item in roads if item[1]['名字']==name),key=lambda item:item[0].distance(p))
                a=line.project(p)
                height=round(line.interpolate(a).z,3)
                distance=round(line.distance(p),2)
                station=round(a,2)
                assert a <= obj['分段'][-1]['止'] + .6
                side=next(s['位置'] for s in obj['分段'] if s['起']<=min(a,obj['分段'][-1]['止'])<=s['止'])
            if loc=='西湾村':
                line=next(line for line,obj in roads if obj['名字']=='西湾公路')
                a=line.project(p)
                assert 2059<=a<=2568
                bridge=f'{a:.2f}/{line.distance(p):.2f}/{line.interpolate(a).z:.2f}'
            pads='、'.join(m for g,m in layers if g.covers(p))
            ns=[pixel(-1,0),pixel(1,0),pixel(0,-1),pixel(0,1)]
            yield [n,loc,x,y,category,target,r[5],r[7],r[10],r[11],pixel(),height,distance,station,side,
                   round(abs(float(r[10])-height),3) if height!='' else '',pads,*ns,bridge,note]


def terraces():
    sites=json.loads(Path('game/terrain/terraces/site.json').read_bytes())
    specs={'渡口村':range(11215,11220),'雪山村庄':[2585,2301,4620,1969],'云端城市':[8256,8219],
           '旧城区':[3386],'沙漠绿洲':[5796],'西湾村':[11495]}
    lookup={uid:loc for loc,ids in specs.items() for uid in ids}
    files=read(loc+'/地图/房子高度.json' for loc in specs)
    for uid,x,z,y,_,_,parts in sites:
        loc=lookup[uid]
        floors=json.loads(files[loc+'/地图/房子高度.json'])['房子']
        floor=next(h[1] for h in floors if h[0]==uid)
        tiers=max(a[5] for a in parts)
        highest=max(a[6] for a in parts)
        yield [loc,uid,round(x,2),round(y,2),round(z,3),round(floor,3),len(parts),tiers,round(highest,3),
               '层高符合上限，详见 terraces 和 walknext' if highest<=4 else '需复核层高']
    assert len(sites)==14


def tunnels():
    refs=['城外/全图/'+name+'.json' for name in ['道路高度','隧道']]
    d=read(refs)
    roads=json.loads(d[refs[0]])['道路']
    portals=json.loads(d[refs[1]])['公路隧道']
    for row in table(BASE/'tunnels/map_followup.csv'):
        key,name=row[:2]
        road=roads[int(key[1:].split('-')[0])]
        a=Point(float(row[2]),float(row[3]))
        b=Point(float(row[6]),float(row[7]))
        line=LineString(road['线形'])
        assert max(line.distance(a),line.distance(b))<.1
        mid=(line.project(a)+line.project(b))/2
        segment=next(s for s in road['分段'] if s['起']<=mid<=s['止'])
        closest=min(max(p.distance(Point(q['x'],q['y'])) for p,q in zip(pair,t['洞口']))
                    for t in portals for pair in [[a,b],[b,a]])
        yield [key,name,a.x,a.y,b.x,b.y,segment['起'],segment['止'],segment['位置'],round(closest,2),
               '按明确答复做露天街，分段标记需同步' if key=='P2505-3345' else '核对分段标记与洞口表']


def bridges():
    data=read('城外/全图/'+f+'.json' for f in ['铁路桥','高速桥','城外公路桥','桥下太矮_等地图改'])
    def load(f):
        return json.loads(data['城外/全图/'+f+'.json'])
    refs={q['编号']:q for f,k in [('铁路桥','铁路桥'),('高速桥','高架'),('城外公路桥','桥')] for q in load(f)[k]}
    hold={q['桥'] for q in load('桥下太矮_等地图改')['处']}
    for uid,route,span,old,level,under,x,y in table(BASE/'trainbridges/clearance.csv'):
        now={'铁82':'铁83','铁84':'铁85','铁90':'铁91'}.get(uid,uid)
        note='跟新表'
        updated=''
        if uid=='路161':
            assert refs[uid]['两头'][0][:2]==[7956.76,8434.98]
            now='铁77'
            note='旧公路桥取消，海边线上跨。现路161另在7956.76、8434.98'
            under='南线公路'
            span='1'
        if uid=='高59':
            assert uid not in refs
            now='地面'
            span=under=''
            note='旧跨已取消，末段接双车道'
        elif uid in ('路130','路137'):
            note='旧量为路轨顶差，非净高。已抬桥梁避让接触网，见 roadbridges'
            assert refs[uid]['两头'][0][:2]==[float(x),float(y)]
        else:
            piece=refs[now]['跨'][int(span)-1]
            assert under in piece['下面']
            updated=piece['净高']
            if now in hold:
                note+='。地图已列待处理，保持标高'
        yield [uid,x,y,old,level,now,span,under,updated,note]


if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    points=sorted(grade())
    write('points.csv','编号 地区 X Y 分类 旧参照 旧参照高 游戏地表 游戏行走层 原高差 新底图 新一楼或路面 '
          '离楼体或路轴 路里程 路所在层 新参照与旧行走层差 地面类型 西邻 东邻 北邻 南邻 西湾公路里程/横距/桥面高 处理',points)
    write('rear.csv','地区 房号 X Y 现平台高 新一楼高 墙段数 最多层 最高单层 结论',terraces())
    write('bridges.csv','原编号 原X 原Y 原净高 原路轨顶差 现编号 现跨 下方 现表净高 回应',bridges())
    write('tunnels.csv','原编号 道路 起X 起Y 止X 止Y 本版段起 本版段止 路高表位置 最近洞口对偏差 回应',tunnels())
    for label in (NEW,FIT,ISSUE):
        print(label,sum(row[4]==label for row in points))
