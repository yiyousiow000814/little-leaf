# 房屋、室内与入口核对

[56 地区汇总](anchors.csv) · [室内标高变化](levels.csv) · [门槛修整](soil.csv) · [Godot 绑定测试](bindings.csv) · [地图边界交接](thresholds.csv)

对照 #740 的 `f84f795c`，按房屋编号核验门面中点、朝向、室内标高、楼层数、台阶数和家具索引。已有 16,803 个室内记录，16,802 个与建筑基准面同高。小叶镇 13308 的室内在铁路上方的旅客通廊，保留 70.93 米标高。旧城区 16 座另待设计的具名建筑暂不生成室内或家具。

- **修正室内标高**。与 `3bb3b9a3` 对比，旧城区 361 处、小叶镇 34 处、海边小镇 28 处、枫林城 24 处、云端城市 13 处、沙漠绿洲 8 处、樱花小镇 45 处，共 513 处。另移除海边小镇过期的 62、8758 两份室内。只随实际外墙重新放置室内，没有凭此移动建筑。
- **入口和停车**。按游戏三角形对角线采样一楼正门中心。20 个地区共 76 处用局部门槛修整，雾泉乡、雪笠村另用专用地形。局部修整只降低门口的裸土，并且允许处理独立停车板外缘下方的土，锁定平台核心区域，核对每块平台中心地表值不变。车位网格和车辆、路面、人行道数据均不由此步骤改写。未以此推断所有车辆的行车表现。
- **复核结果**。17,891 个取样点有 17,888 个位于地形内，未见门中心裸土高出门槛超过 10 厘米。此项没有测试整条入户路径、门扇扫掠区或家具可达性。热带岛屿 9865、麦丘村 13614 和 13612 的门中心超出当前地形裁片，待核对地图边界，不平移房屋。
- **Godot 4.6.3 无界面测试**。按 56 个地区的真实外观坐标建锚点，逐一解析 16,803 份 ID。抽 72 份实际室内加载几何、家具和碰撞，检查地板有水平碰撞三角面，整体平移 (0.25, 0.40, −0.35) 米后室内位置偏差最大 2.02 毫米以内。测试包含森林小镇由 54 号车站承载的 5401、5402、5403，以及跨楼层站房。

## 复测

在仓库根目录运行。资料目录指向 #740 的 codex 导出根目录，Python 模块路径沿用地形烘焙环境。

```powershell
python tools/town/interior_check.py "$env:DESIGN" "$env:QA"
python tools/town/check_anchors.py "$env:DESIGN" "$env:QA"
$env:BIND_REVIEW = "$env:QA/bindings.csv"
godot --headless --path game --script ../tools/town/room_bind_check.gd
```

如重烘地形，需在地面、室内、家具数据同步后复跑门槛修整及核验。以下命令的地区列表仅覆盖本次通用修整，移除 `--apply` 只测算不写游戏数据。

```powershell
python tools/town/entry_soil.py "$env:DESIGN" "$env:QA/relief" oldcity coast cloud canopy breeze crane fogport sheaves plum persimmon aurora fishnet luoyu westbay strand heron coconut leaf oasis star --apply
```
