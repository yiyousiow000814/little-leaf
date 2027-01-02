# 长桥镇 · 室外场景

长桥站采用地图 409 号 26 × 58 米的旧桥主跨与 410 号站房。六座站台雨棚保留原位。两面钟随游戏时间走动，傍晚信号臂分批落下，拣出一户锈住的臂。镇内排屋按造型说明补一到三层，原始地块和门向不变。

需要地图配合：请核实 409 号桥架文字约 70 米和图上 58 米的差异。按图保留站房，不更改源地图。信号以时间模拟，未接入居民行程。

资料取自 #740 的 `54502f59`，本次只更新 #765 草稿。场景为 `game/town/viaduct.tscn`，在仓库根目录运行 `python tools/town/regions.py "<资料目录>/长桥镇"` 可重建。进入 Godot 4.6.3，Forward+，附加参数 `-- --photos`，截图输出到 CAFE_OUT 下的 Views。

[地图原始清单](inventory.csv) · [调整和特殊处理](changes.csv)

底图含 291 条建筑、52 条道路、3023 个小物件点和 14 个命名地标。已核对底图摘要、所有建筑编号、可移动建筑锚点和门口、七层模型数据与未分类物件。清单按源记录计数，不能据此判定每个设施的通行、遮挡或角色交互。仅供外景美术评审，未做室内、人物或性能验收。

## 在场景里检查

按 T 让时间流动，按 Tab 切换视角。站房、站前钟柱、换车食堂分别保留。站房和食堂两面钟按场景时间走动，镇内 174 根信号臂按住家编号生成回家时刻，另有一根在慢车巷锈住。用 `godot --path game --script ../tools/town/probe_viaduct.gd` 复核 8 个时刻的姿态、转轴与钟针。加 `-- --film` 可输出 990 帧日夜演示。最新同机位复拍与地图反馈见[站前与货场](../transfer/README.md)。

当前仍为独立外景。屋顶臂没有居民行程，车站玻璃为光照近似，未模拟透过玻璃观察列车到站。边界与其他地区尚未拼接，站前车辆轮廓和部分街面重复度仍待打磨。相册为实际引擎输出，未做后期补绘。

![BridgeNight](BridgeNight.jpg)

![Platform](Platform.jpg)

![Main](Main.jpg)

![BridgeDusk](BridgeDusk.jpg)

![Tracks](Tracks.jpg)

![Hall](Hall.jpg)

![Cart](Cart.jpg)

![Cases](Cases.jpg)

![SignalDusk](SignalDusk.jpg)

![WestDusk](WestDusk.jpg)

![Sidetrack](Sidetrack.jpg)

![Depot](Depot.jpg)

![Diner](Diner.jpg)

![HomeNight](HomeNight.jpg)

![Aerial](Aerial.jpg)
