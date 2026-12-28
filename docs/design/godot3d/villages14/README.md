# 十四村街景 · 第 43 至 56 区

基于 #740 的 `913c9118`，按该版道路、地形和一楼标高重烤。对照[门面定位表](facades.csv)可查全部编号和位置。造型输入中有 105 个旧标高与本版不同，均先依新版地图定位。极光湾 13490 雨棚另按栈桥顶面落地。没有改变门面的平面位置。

Godot 实机截图取自各村场景的同名镜头。数字为独立外观锚点，含 827 栋与风渡 2 座停车建筑。每村保留一盏有倾斜但仍会亮的路灯。护栏数按分段统计。

|地点|场景|外观|斜灯坐标|护栏段|实拍|
|---|---|---:|---|---:|---|
|潮见村|nori|69|20724.31, 13449.47|10|[俯视](nori-Village.jpg) · [街面](nori-Lane6.jpg) · [黄昏](nori-Shop2488Dusk.jpg)|
|染井村|indigo|69|22196.46, 13160.48|104|[俯视](indigo-Village.jpg) · [街面](indigo-Lane5.jpg) · [黄昏](indigo-Shop12414Dusk.jpg)|
|杉下村|cedar|67|26260.72, 12462.59|341|[俯视](cedar-Village.jpg) · [街面](cedar-Lane4.jpg) · [黄昏](cedar-Shop12916Dusk.jpg)|
|麦笛村|barley|64|26865.2, 9338.82|179|[俯视](barley-Village.jpg) · [街面](barley-Lane2.jpg) · [黄昏](barley-Shop12865Dusk.jpg)|
|竹里村|bamboo|64|21842.31, 14313.42|205|[俯视](bamboo-Village.jpg) · [街面](bamboo-Lane2.jpg) · [黄昏](bamboo-Shop12958Dusk.jpg) · [门阶](bamboo-Switchback.jpg)|
|风渡村|sail|62|21275.62, 8212.73|32|[俯视](sail-Village.jpg) · [街面](sail-Lane0.jpg) · [黄昏](sail-Shop12779Dusk.jpg) · [停车塔](sail-Tower.jpg) · [停车楼](sail-Deck.jpg)|
|东角村|plum|58|24277.09, 14266.93|334|[俯视](plum-Village.jpg) · [街面](plum-Lane9.jpg) · [黄昏](plum-Shop13023Dusk.jpg)|
|枫脚村|persimmon|52|25782.44, 6550.85|45|[俯视](persimmon-Village.jpg) · [街面](persimmon-Lane2.jpg) · [黄昏](persimmon-Shop2370Dusk.jpg)|
|东望港|oyster|93|16518.51, 5402.12|353|[俯视](oyster-Village.jpg) · [街面](oyster-Lane1.jpg) · [黄昏](oyster-Shop11838Dusk.jpg)|
|极光湾|aurora|53|9853.24, 789.7|379|[俯视](aurora-Village.jpg) · [街面](aurora-Lane2.jpg) · [黄昏](aurora-Shop2010Dusk.jpg)|
|松林牧场|dairy|19|11995.57, 5013.96|8|[俯视](dairy-Village.jpg) · [街面](dairy-Lane3.jpg) · [黄昏](dairy-Shop2481Dusk.jpg)|
|北角渔港|fishnet|91|5153.83, 1369.35|55|[俯视](fishnet-Village.jpg) · [街面](fishnet-Lane5.jpg) · [黄昏](fishnet-Shop11548Dusk.jpg)|
|雪口驿|snowgate|38|6838.84, 1214.3|56|[俯视](snowgate-Village.jpg) · [街面](snowgate-Lane4.jpg) · [黄昏](snowgate-Shop12020Dusk.jpg)|
|雾松哨|resin|30|1819.08, 2790.18|40|[俯视](resin-Village.jpg) · [街面](resin-Lane4.jpg) · [黄昏](resin-Shop2009Dusk.jpg)|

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
