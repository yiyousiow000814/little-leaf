# 旧城区 · 室外场景

分层石屋、三处城门、八座过街石拱、修道院、街市和下城港。

需要地图配合：旧港三对空缆按清单补船，修道院补梨树。登记过街 (10235.5,10006.0) 与车位冲突，保留原位待核对。108 组石阶按落差每组分三级。

资料取自 #740 的 `c87186ff`，本次只更新 #765 草稿。场景为 `game/town/oldcity.tscn`，在仓库根目录运行 `python tools/town/regions.py "<资料目录>/旧城区"` 可重建。进入 Godot 4.6.3，Forward+，附加参数 `-- --photos`，截图输出到 CAFE_OUT 下的 Views。

[地图原始清单](inventory.csv) · [调整和特殊处理](changes.csv)

底图含 1665 条建筑、146 条道路、10349 个小物件点和 46 个命名地标。已核对底图摘要、所有建筑编号、可移动建筑锚点和门口、七层模型数据与未分类物件。清单按源记录计数，不能据此判定每个设施的通行、遮挡或角色交互。仅供外景美术评审，未做室内、人物或性能验收。

![Town](Town.jpg)

![Barrel](Barrel.jpg)

![Gate](Gate.jpg)

![BarrelNight](BarrelNight.jpg)

![Quay](Quay.jpg)

![Village](Village.jpg)

![Lane5](Lane5.jpg)
