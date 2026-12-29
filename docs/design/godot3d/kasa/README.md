# 雪笠村 · 无雪季地面

依据 [#740 的 75706166](https://github.com/yiyousiow000814/little-leaf/tree/757061666bd22e6e346ba2094e7a3a91c4d213a2/docs/design/world/codex)。「先看这里」内标地图版本 1798439385-9c90。平面范围 x 21534–22266，y 5970–6660，单位米。道路与建筑平面没有迁移。75 处建筑占地留空，等建筑设计与积雪厚度。

[改动与地图核对表](changes.csv) · [相机坐标](views.csv) · [给地图的房屋周边地面高程](heights/README.md)

![田间山坡](Water.jpg)
![雪笠村田埂上的晒架](Field.jpg)

## 地面与设施

- 54 条道路记录、74 片铺地、3 座桥。路面按无雪季专用铺装和共用材料表。南桥高差仍大，东北小桥靠近预览边界，山路和水面到图幅外未接续。
- 231 块原田按等高线分成 406 级，其中 144 级有水。逐三角形检查水面水平，并核对田面顶点及重心与下方地形间距。稻苗 170,735 丛。水光是视觉表现，未模拟灌溉。
- 2,015 棵野树和 49 棵定点树逐点核对。545 条小物件记录按类别计数核对，另有两处过街表补点。车辆静置，无人物、交通和建筑通行验收。
- 请优先看第 9–11、16、19 张。晒架与牌坊保留原坐标，南桥未改纵坡。山坡田埂仍有直边，树冠与河岸细节可继续改进。

## 30 张 Godot 实拍

1. [雪笠村全景](Aerial.jpg)
2. [垂直俯视](High.jpg)
3. [环路和山坡](Loop.jpg)
4. [东侧田野](East.jpg)
5. [南坡远望](Water.jpg)
6. [田阶与木料](Lower.jpg)
7. [绿稻近看](Wet.jpg)
8. [田埂上的晒架](Field.jpg)
9. [西南田中的晒架](Rice.jpg)
10. [东侧水田待核](Rack.jpg)
11. [小祠前红色牌坊](Temple.jpg)
12. [雪见台](Lookout.jpg)
13. [观景台的长凳](Deck.jpg)
14. [北坡林间](Grove.jpg)
15. [东河谷](Stream.jpg)
16. [南桥引道](Bridge.jpg)
17. [河谷看桥](River.jpg)
18. [西侧小桥](Rill.jpg)
19. [东北小桥](Curve.jpg)
20. [巴士总站](Station.jpg)
21. [停车棚](Canopy.jpg)
22. [两侧候车亭](Street.jpg)
23. [守火屋预留地](Hearth.jpg)
24. [棚外的梯子](Shed.jpg)
25. [木料堆近景](West.jpg)
26. [日出看田野](EastDawn.jpg)
27. [傍晚河谷](WaterDusk.jpg)
28. [日落时的牌坊](TempleDusk.jpg)
29. [路口夜色](LaneNight.jpg)
30. [夜间车站](BusNight.jpg)

## 复查

Godot 4.6.3，Forward+，1152 × 720。项目根目录使用现有 town、wheat、shell 的 Python 路径，另需 contourpy。资料目录和同级共用目录取自上述版本。

```text
python tools/town/regions.py <资料目录>/雪笠村
godot --path game --rendering-method forward_plus --resolution 1152x720 res://town/kasa.tscn -- --photos
python tools/town/check_kasa.py <资料目录>/雪笠村 <CAFE_OUT>
```

检查读取 6 个导出层、地图校验值和 53 张截图。照片目录需保留 Views 及游戏控制台输出 godot.log。
