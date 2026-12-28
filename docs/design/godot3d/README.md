# Little Leaf · Godot 3D 制作进度

[七地外景 · 全景、街景和调整坐标](villages.md)

[通用建筑、风与天气实景 · 整栋迁移核对](elements/README.md)

[贝壳岛五批实景对照与同步坐标](shell/island-review.md) · [游戏草稿 #765](https://github.com/yiyousiow000814/little-leaf/pull/765)　·　[地图与设定 #740](https://github.com/yiyousiow000814/little-leaf/pull/740)　·　[贝壳岛路口实测与同步数据](shell/README.md)

给地图维护者：请从 #765 的最新提交看这里。地图原稿由 #740 维护，游戏场景在本分支迭代。两边需要逐项对照，合并本 PR 会把游戏改动写入地图分支，现阶段请保持草稿。[全图车辆与待核对路段](shell/README.md#checks) 已加入。两处路口已在游戏中改线，给 Claude 的坐标、同机位对照与实测见上方同步数据。

## 世界地形

![世界总览](world.jpg)

| 雪山 | 河谷 |
| --- | --- |
| ![雪山](snow.jpg) | ![河谷](mountains.jpg) |

[世界场景](../../../game/terrain/world.tscn) · [地形制作](../../../tools/terrain/README.md) · [峡谷调整](../../../tools/terrain/outlets.csv)

飞行预览覆盖世界山海，含红岩峡谷局部深化。远景地形资源记录的地图对象为 `427d3f905b6b3c012bbb66b9d43d1d3ac5bb0114`（a5cb0c6c）。海岸已包含在地图中。未将新版全部城镇和室内接入同一场景。

## 小叶镇站前街

![站前街](station.jpg)

[街区场景](../../../game/station/preview.tscn) · [来源和复现](../../../tools/station/README.md) · [另一角度](street.jpg)

早期独立建筑样板，采用 b1a6dd9d 时的地块。街道步行测试覆盖 33 道门、90 个楼层。建筑体量与新版设计仍需复核，勿据此反推地图占地。

## 贝壳岛

![主街](shell/centre.jpg)

[岛屿场景](../../../game/shell/island.tscn) · [双向出位与路缘复测](shell/two-way.md) · [道路与标线](shell/README.md) · [建筑设计数据](../../../tools/shell/plans) · [试车场景](../../../game/shell/traffic_test.tscn)

按 #740 的 acaedd35 所含地图重新生成，岛内 76 处建筑完成进出探测。精修范围包括三间店和三户住宅样板，其余建筑的通过测试仅指入口通行。西口已改为顺弯接丁字口，中央两组路口的中心间距调整为 18.49 米。

## 咖啡馆营业

![营业预览](cafe.jpg)

[营业预览](../../../game/prototype3d/preview.gd) · [原型说明](../../../tools/prototype3d/README.md)

独立启动共享游戏逻辑的营业样板。已用单客流程检查到洗碗完成。尚未和街区无缝连通。默认游戏入口未切换。

## 实际运行

Windows 上以 Godot 4.6.3 在独立的测试配置中检查。使用项目根目录，先让引擎导入资源。四个场景各自运行，保留默认存档环境之外的独立测试配置。

```powershell
$env:APPDATA = "$PWD/QA3D/review/profile"
$env:LOCALAPPDATA = "$PWD/QA3D/review/local"
New-Item -ItemType Directory -Force $env:APPDATA,$env:LOCALAPPDATA | Out-Null
godot --headless --path game --import
godot --path game --rendering-method forward_plus res://terrain/world.tscn
godot --path game --rendering-method forward_plus res://station/preview.tscn
godot --path game --rendering-method forward_plus res://shell/island.tscn
./tools/prototype3d/preview.ps1 -Godot (Get-Command godot).Source
```

上图来自同一草稿的 Godot 场景。已随分支提供运行数据。重新制作部分模型仍需原始 Blender 工程。未做全平台、完整存档或持续性能验收，暂未安排发行。
