"""Recheck generated village anchors and assemble the #765 screenshot index."""
import csv
import json
import sys
import shutil
from pathlib import Path

from villages14 import PLACES,table

repo=Path(__file__).resolve().parents[2]
town=repo/'game'/'town'
proof=repo/'docs/design/godot3d/villages14'


def read(d,key):
    return json.loads((d/(key+'.json')).read_bytes())


def report(design,photos):
    proof.mkdir(parents=True,exist_ok=True)
    changes=0
    homes=0
    arches=0
    extra=0
    rows=[]
    summary=[]
    def image(slug,name,label):
        src=photos/slug/'Views'/(name+'.jpg')
        dst=proof/(slug+'-'+src.name)
        shutil.copyfile(src,dst)
        return f'[{label}]({dst.name})'
    for name,s in PLACES.items():
        d=town/s
        raw={i['编号']:i['位置']['一楼地板海拔'] for i in read(design/name/'房子',name)}
        sites=table(design/name)
        info=read(d,'houses')
        generated=set(map(int,info['anchors']))
        assert set(sites)-generated==({1954} if s=='fishnet' else set())
        assert not generated-set(sites)
        assert not read(d,'fixtures')['missing']
        assert not read(d,'streets')['parking_conflicts']
        views=read(d,'views')
        log=(photos/(s+'.txt')).read_text('utf8')
        assert 'ERROR:' not in log and all((k+' 0') in log for k in views),s
        for key,row in sites.items():
            loc=row['位置']
            x,y=loc['门面正中']
            h=loc['一楼地板海拔']
            used=''
            if key in generated:
                anchor=info['anchors'][str(key)]
                assert x==anchor[0] and y==anchor[2]
                used=anchor[1]
                assert used==(1.55 if key==13490 else h)
            rows.append([name,s,key,row['种类'],x,y,*loc['往右'],raw[key],h,used,
                        {1954:'站房待图',13490:'按栈桥高度校正',12989:'补四跑折返阶'}.get(key,'')])
            changes+=raw[key]!=h
        homes+=len(generated)
        arches+=info['arches']
        extra+=info['portals']
        wear=read(d,'town_traffic')['wear'][0]
        stats=read(d,'verges')
        urls=[image(s,'Village','俯视'),image(s,next(k for k in views if k.startswith('Lane')),'街面'),
              image(s,next(k for k in views if k.startswith('Shop')),'黄昏') ]
        for key,label in [('Switchback','门阶'),('Tower','停车塔'),('Deck','停车楼')]:
            if key in views:urls.append(image(s,key,label))
        summary.append(f"|{name}|{s}|{len(generated)}|{wear['x']}, {wear['y']}|{stats['guards']}|{' · '.join(urls)}|")
    assert (homes,arches,extra)==(829,108,7)
    with (proof/'facades.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('地点 场景 编号 类型 门面X 门面Y 右向X 右向Y 原造型标高 地图新标高 实际标高 说明'.split())
        w.writerows(rows)
    if (photos/'snow'/'Views'/'Sheepfold.jpg').exists():
        snow=read(town/'snow','houses')['anchors']['8132']
        assert snow[1]==280.4
        for shot in ('Sheepfold','SheepfoldHill'):image('snow',shot,'')
    print(homes,changes)
    table_rows='\n'.join(summary)
    (proof/'README.md').write_bytes(f"""# 十四村街景 · 第 43 至 56 区

基于 #740 的 `913c9118`，按该版道路、地形和一楼标高重烤。对照[门面定位表](facades.csv)可查全部编号和位置。造型输入中有 {changes} 个旧标高与本版不同，均先依新版地图定位。极光湾 13490 雨棚另按栈桥顶面落地。没有改变门面的平面位置。

Godot 实机截图取自各村场景的同名镜头。数字为独立外观锚点，含 827 栋与风渡 2 座停车建筑。每村保留一盏有倾斜但仍会亮的路灯。护栏数按分段统计。

|地点|场景|外观|斜灯坐标|护栏段|实拍|
|---|---|---:|---|---:|---|
{table_rows}

## 局部修正

- 竹里村 12989 的街道与门槛相差约 8.2 米，院内换成四跑、每跑 12 级的折返梯，踏步深 0.30 米。两侧用分层种植台护坡。[门前实拍](bamboo-Switchback.jpg)
- 竹里村 108 处低拱连接补横向竹弓，切掉封门的矮石墙。杉下村的铜箍绕开门窗。染井村的蓝色分带保留在外侧，去掉穿过室内的整层填片。新增 7 扇外门，室内侧按房间标高补窗框和门扇。
- 风渡村 17277 按两层 48 位布置，使用 28 辆停放样车和原模型旧车。17297 增加 36 个泊位的车板、井道和 6 跑 102 级维修梯。展示为静置状态，换车、升降机、电梯、风轮和帆布逐格灯效仍待联动。

## 同期高差复核

雪山村庄羊栏路 8132 门口 (11478.20, 3372.30) 按地图恢复至 280.40 米。通往人行道的高差约 8.5 米，在门前院里增加 6 跑 52 级木梯与中间平台，利用现有围栏开口，不改门和道路位置。右侧车库落地时取入口平台标高。[正面](snow-Sheepfold.jpg) · [俯视](snow-SheepfoldHill.jpg)

极光湾货车 (9957.60, 759.00)、雪口驿两车 (6775.93, 1316.96) 与 (6801.31, 1310.38) 以既有位置修正停车面。东望港 (16384, 5524) 的临崖处补栏杆。局部陡岸与车辆摆位仍有设计复核空间。

## 请地图侧核对

- 极光湾棚 13490 门面 (9956.98, 743.71)，地图按岸上标了 43.70 米，实测栈桥面为 1.55 米。请改成栈桥高度。
- 风渡村 17297 (21236.78, 8074.86) 每格净高 1.60 米，现有最矮小车也有 1.89 米。车格暂不塞车，请确认塔内使用何种车辆。
- 北角渔港 1954 站房标注另给，目前只保留地图位置及独立的站台、线路和连接设施。相邻城镇进入裁切范围的房屋不重复生成。
- 这里的核对覆盖锚点、各村代表镜头和生成日志。未逐户验证从街道穿门入户，未验收所有路段的可通行性或视觉质量。

## 复查

从仓库根目录，按项目外景脚本环境设置好 Python 路径。对每村运行 `python tools/town/villages14.py <map/村名>`，然后设 `CAFE_OUT=<输出根目录/场景>`，以 Godot 4.6.3 启动 `--path game --resolution 1152x720 res://town/<场景>.tscn -- --photos --survey`，日志写入 `<输出根目录>/<场景>.txt`。另用同一方法重拍雪山村庄 `snow`。全部完成后运行 `python tools/town/villages14_review.py <map> <输出根目录>`。
""".encode())


if __name__=='__main__':
    report(*map(Path,sys.argv[1:]))
