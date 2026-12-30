# 站前街路灯与星川对照

跟进 [#740 e5067615](https://github.com/yiyousiow000814/little-leaf/tree/e5067615c85771316d36353a773ec859f4f383c1/docs/design/world/codex/共用/路灯/款式) 和[总入口](https://github.com/yiyousiow000814/little-leaf/blob/e5067615c85771316d36353a773ec859f4f383c1/docs/design/world/codex/README.md)。小叶镇站前街按原尺寸装 55 盏子叶灯。相邻支街的 9 盏仍用原款。星川深夜食堂街的 25 盏只供试装评估。其余街道等轮到该段再换。未改地图源文件。

[六处日夜与雨天近照](views/README.md) · [两张卡的同位对照与逐帧数据](perf/README.md) · [灯位与朝向](styles.csv)

![小叶镇子叶和路面](views/10350-2200.jpg)

## 给地图

- [坐标与前后对照](grade/README.md) 51 处新图调整中 44 处直接使用，7 处按现场修正。另把 10362 移开交通设施，10 退回人行道，11283 让出净宽。请同步 [54 处变动](grade/changes.csv) 中偏离新图的 10 处。街面和房屋未动。
- [76 处路面断面](width/README.md) 实铺均通过，最近盲道间隔 0.32523 米。12965 有 0.21 毫米图纸差异，未擅自改图。星川另有 27 处未来换灯风险、87 处缺可比图纸，等设计。全图仍保留[此前 54 处暂缓](../round27/grade/README.md)。
- [130 个位置和碰撞](clear/README.md) · [旧灯撤换和复烘](move/README.md)。[盲道复查](coverage.csv) 将 6,587 个落地灯位与 57 地的 1,287,777 个铺装三角形比对，[警报](issues.csv) 为空。沿用[上轮脚本](../round27/strip/audit.py)，不含墙灯。这不代表所有道路的横向宽度达标。
- UHD 770 低档的站前街原灯与子叶灯分别为 20.30 和 19.43 FPS，星川原灯与叶片试装 37.89 和 39.12 FPS。均低于 45。保留原件，请结合逐帧记录评估站前街近景负载。雨夜已测，两地没有自然降雪场景，未外推雪天结论。

## 运行检查

[模型与材料](assets/README.md) · [照明参数和三种状态](light/README.md)。[远近检查](lod.gd) 在 Forward+ 和 Compatibility 各跑正式 165 次、预览 240 次切换。进入 25 米切近，退出 27 米切远，坐标不动，离开后回收。无显示设备的虚拟渲染后端不能回读实例变换，不用该结果替代有画面检查。

将下列示例中的脚本换成 `close.gd` 可复拍六处，换成 `lod.gd` 可复测切换。去掉最后的预览参数即为正式款式，换成 `--lamp-baseline` 对照旧灯。依照本机实际设备选择显卡，用空目录保存每次结果。

```powershell
$env:CAFE_OUT = (New-Item -ItemType Directory (Join-Path $env:TEMP ([guid]::NewGuid().ToString()))).FullName
godot --path game --resolution 1920x1080 --gpu-index 0 --disable-vsync --rendering-method forward_plus --script ../docs/design/godot3d/homes/round28/probe.gd -- --quality=high --lamp-star-preview
```

- [正式往返](walk/live/walk.csv) 站前街 27 栋 63 层、星川 30 栋 98 层，合计 71,897 步、3,995.969 米。[预览重走](walk/preview/walk.csv) 星川同 30 栋，38,043 步、2,152.912 米。保留每组请求和压缩逐步记录，以[上轮校验](../round27/route/verify.py)的 inspect 分别核对。星川 30 栋分布在城区，不全在深夜食堂街。
- 复核最终灯表和 6,978 条历史路线，8,506,033 个采样点中有 100 条路线靠近灯脚，均在[上轮实走 102 条](../round27/route/README.md)内。17375 和 18100 的最新轨迹离开了筛选范围。筛查按每处存档中最近的成功记录取样。这次 87 次往返在最后三处局部改位前完成，未将历史记录计作本轮新增，也未将筛查计作全图重走。
