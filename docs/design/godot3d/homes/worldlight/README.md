# 全图天空与光

依据 #740 的 `995fb006` 共用画面与 12 月 29 日检查说明。这里的照片来自 **terrain/world.tscn**，使用 Godot 4.6.3 Forward+，1280 × 800。旧版全图只有固定太阳，旧图只用于对照构图，不能视为相同时间的比较。

| 海边小镇旧版 | 改后 09:00 |
| --- | --- |
| ![旧街](before.jpg) | ![海边](lane.jpg) |
| 06:43 | 20:00 |
| ![晨光](lane_dawn.jpg) | ![蓝夜与窗光](lane_night.jpg) |

| 樱花小镇 16:36 | 旧城区 16:12 |
| --- | --- |
| ![樱花](cherry_street.jpg) | ![旧城](oldcity_barrel.jpg) |
| 雪山村庄 18:42 | 枫林城 16:36 |
| ![雪山](snow_eve.jpg) | ![枫林](maple_stream.jpg) |
| 灯河港 17:54 | 灯河港 20:06 |
| ![港口](fogport_slope.jpg) | ![港口入夜](fogport_night.jpg) |

灯河港 14:00，雨量 0.8

![港口阵雨](fogport_rain.jpg)

小叶镇东侧 14:00，近处树影。全图模式关闭角度半影，保留四级滤波阴影，修复相机前方树影消失的情况。

![近处树影](forest.jpg)

## 过渡与复验

- 沿用共用天空、太阳与月亮、雨滴、窗光和昼夜色表。按相机离地高度减薄雾，远景俯瞰不套街道浓雾。地面、溪流、海面同步明暗，太阳东升西落。没有给独立地区重新设色。
- 五套地方色从边界外 160 米平滑过渡至内侧 120 米。枫林城与枫脚村等资料范围有重叠，另按邻村边界作柔和过渡，保留小村的基础颜色。没有挪动地形、道路或建筑。
- 五地四个方向各 281 个点，共 5,620 点。每米的地区权重变化最大 0.00861。其余 52 个登记区域中心都使用基础色，另测过晨昏方向、夜窗、雨天及雨后恢复。采样检查与实拍没有覆盖每条街、所有天气组合或性能验收。
- 枫林城水道中几条长色带的表现仍需单独复核。这里的天空与光不会改动水道场景摆件。

## 复现

在仓库根目录运行。截图使用 [机位表](shots.json)，全部为游戏内相机。要从旧版天空对照，可在最后一条命令末尾加 `-- --legacy-look`，先把照片输出目录切换到单独的副本。

```powershell
godot --headless --path game --script res://terrain/worldlight_review.gd
godot --path game res://terrain/world.tscn -- --hour=17.9 --rate=0.05 --rain=0.8
$env:LIGHT_QA = (Resolve-Path docs/design/godot3d/homes/worldlight).Path
godot --path game --rendering-method forward_plus --resolution 1280x800 --script res://terrain/worldlight_review.gd
```
