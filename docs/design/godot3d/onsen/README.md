# 雾泉乡 · 河谷和野外

[当前 913c9118 地面、路面和临河护栏复核](footing/README.md)

## 早期 b250e1e7 地形与照片归档

核对 PR #740 的 `b250e1e761111abc4bf47117ab9df2ea19287340`，本区地图版本为 1798439385-9c90，野树按包内另表。未写回 #740。所有建筑和旅馆汽楼等设计，保留 68 处位置。车辆为静态检查，场景没有人物。

[坐标、改动与待核项](changes.csv) · [泉田补点](extra.csv) · [相机坐标与照片校验值](views.csv) · [地面采样](grades.csv)

- 32 条道路记录，52 片铺面，6 处道路或步行桥，另有铁路高架、站台及两段缆车线。2,980 棵野树，72 棵指定树和 20 棵盆栽树。
- 4,690 条小物件记录中有 5 条等待建筑，包括三处遮棚、澡堂门及温泉蛋标记。原图保留 12 处蒸汽点。3,837 个池面按各自高度生成，白石池的投影近似，陡坡上仍有偏直的石壁。水波和雾为视觉效果，未做水力模拟。
- 需要地图配合：核对药草石阶、青石坡、绿车、两处自交及院墙坡度。缺设计：请补漏水木桶和干裂池的位置，汽楼和废弃旅馆跟建筑阶段走。
- [地面采样](grades.csv) 共 15,415 行。6 米格心与原图差约 2 厘米以上的本地渲染值，含道路下方挖方、河床、场坪和边坡。隧道路面上方另有山体网格，表中为下层路基，尤其 (22707,7191) 不可削山。仅供检查，不可当成楼面或桥面，也不可整体覆盖或叠加。
- 在已配置的项目环境下，运行 `python tools/town/regions.py <资料目录>/雾泉乡`。Godot 4.6.3 以 1152×720 启动 `--path game --quit-after 720 res://town/onsen.tscn -- --photos`，将输出目录指定给 CAFE_OUT，保存日志为 godot.log。用 `python tools/town/check_onsen.py <资料目录>/雾泉乡 <输出目录>` 核对资源、树位、池水平面、地表采样与 77 个镜头。

## 30 张 Godot 实拍

1. [雾泉乡全景](Aerial.jpg)
2. [眠风环路东洞口](Portal.jpg)
3. [两岸高差](East.jpg)
4. [红栏桥入口](Gate.jpg)
5. [桥面与新栏杆](Deck.jpg)
6. [桥下支撑](Red.jpg)
7. [沿河白石池](Rim.jpg)
8. [汤桥对岸](Tea.jpg)
9. [短桥与两侧隧道](Short.jpg)
10. [从泉田看下游](Southbank.jpg)
11. [泉田和石板街](Over.jpg)
12. [白石池近景](Low.jpg)
13. [铜槽和木架](Duct.jpg)
14. [湿石板晚照](ValleyLightDusk.jpg)
15. [泉田夜灯](HotNight.jpg)
16. [白石池入夜](SouthbankNight.jpg)
17. [桥头晨雾](GateDawn.jpg)
18. [红栏桥暮色](RedDusk.jpg)
19. [南侧隧道和步道](SouthGate.jpg)
20. [地热井口](Well.jpg)
21. [药草石阶起点](Stairs.jpg)
22. [临街停车位](Park.jpg)
23. [巴士总站](Transit.jpg)
24. [雾泉站月台](Station.jpg)
25. [西侧铁路高架](Tracks.jpg)
26. [缆车线](Cable.jpg)
27. [山体内的弯道](Tunnel.jpg)
28. [西段河桥](West.jpg)
29. [上游池群](Eastbank.jpg)
30. [清晨河谷](StreamDawn.jpg)
