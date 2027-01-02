# 全图路灯与夜间通行

接 #740 1f6235e8 总入口第 8 项，沿用四种当地灯具。新增清单 2,710 点装入 2,709，旧图补齐 418 根此前未出现的实物，原有 3,518 处不动。合计 6,645 个位置，含 9 盏故障灯。精灵森林不加路灯。

- [给地图的 30 个位置](clear/map.csv) 与 [沿街调整的 4 点](grade/move.csv)。长桥镇慢车巷新点 2400 在 (21250.9, 7822)，沿街前后各 2 米仍碰檐口，请确认短杆。其余 29 个旧图点需要调整雨棚、隧道或外墙附近的安装位置。暂不放置，不改地图。
- [落点与原始表](grade/README.md) · [净空、桥面与隧道](clear/README.md) · [杆身和玻璃对位](mesh/README.md)。4 处底座外缘与附属构件有接触，详见 [现场抽样](clear/recheck.csv)。
- [分档和亮灯检查](light/README.md) · [枫林城和星川日夜实拍及逐帧数据](perf/README.md)。枫林城第 87 帧 RTX 3090 高档 1162.59 → 106.17 毫秒，UHD 770 低档 106.33 → 64.46 毫秒。启动时预绘室内材质后仍有卡顿。
- [近灯路线筛查](route/walk-lamps.csv) · [复走清单](route/routes.json) · [实测结果](route/walk.csv) · [路径](route/paths.jsonl.gz)。从留存的成功往返中按地区和编号取最近一次，6,661 条、7,784,367 个采样位置，与新增及补装灯杆比对。46 条进入保守筛查范围，逐条在连续世界用实际碰撞复走，全部通过，51,872 步、2,816.981 米。灯位最末轮更新只改城外高度并排除隧道冲突，复筛这 46 条编号不变。复测不计为新增路线，不代表其他缺图入口已通。

[筛查程序](clearance.py) 读取游戏灯表和一个或多个存有原始往返记录的目录。复走时把 routes.json 放入一个空目录，使用脚本和该目录的绝对路径。

```text
python clearance.py game/terrain/places/world_lamps.json <archives>
godot --headless --fixed-fps 60 --path game --script <tools/country/through_walk.gd> -- <folder>
```

![枫林七条](perf/warm-high-maple-22.jpg)
![深夜食堂街](perf/warm-high-star-22.jpg)
