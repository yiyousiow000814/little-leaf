# 星川 · 第 57 区

数据基线为 #740 的 `ca22c245`。单独启动 `res://town/star.tscn` 可检查整座城。马路沿用测绘的走向。中央车站在地面层买票，铁路高架从上面通过。空中的站台不再把地面抬到轨道上。医院、车站相接的楼翼合并了外墙，避免把走廊截断。

## 实拍

Godot 4.6.3，兼容渲染，1600 × 900。用下表打开未裁切截图。

| 地点 | 地图坐标 | 游戏画面 |
|---|---|---|
| 全城 | 25623, 10425 | [俯视](Survey.jpg) · [远景](Village.jpg) |
| 银河大街和星川大街 | 25414, 10354 | [日间](Cross.jpg) · [夜间](CrossNight.jpg) · [斜俯视](SquareNight.jpg) |
| 四等星舞台 | 25397.3, 10338.1 | [白天](Stage.jpg) · [晚上](StageNight.jpg) |
| 剧场街 | 25316, 10130 | [红幕和月亮](Theatre.jpg) |
| 银河大街 | 25454, 10350 | [傍晚](GinzaDusk.jpg) |
| 星川中央站 | 25732, 10350 | [站前](Station.jpg) · [拱顶和高架](StationHigh.jpg) |
| 综合医院 | 25444.8, 11063.99 | [正面](Hospital.jpg) · [一楼通道](Clinic.jpg) |
| 10404 号住家 | 25607.1, 10915.2 | [饭桌、鱼缸和走廊](Kitchen.jpg) |

![剧场街](Theatre.jpg)
![住家](Kitchen.jpg)

## 核对和地图反馈

- `房子.geojson` 里标记星川的 2,038 个编号已逐一核对。另有 21 个鹿鸣原编号落在裁切范围内，由鹿鸣原负责。三座余热温室 13404、13405、13406 没有地区标签，星川公共建筑清单里已有三座，沿用清单门面锚点，每座只建一次。建议地图补齐这三条地区字段。
- 6971 和 18258 的两半分别用尾号 1、2，中央站 13307 上方的大楼用 1330702。连同三个温室，共有 2,044 个可移动建筑根节点。
- 核对 1,987 份有室内资料的设计，共 7,793 层、91,379 个房间记录、85,691 处门洞记录。家具目录覆盖 1,070 种型号，摆放 342,043 件，另有 54,987 处窗帘。共享室内按层号展开，复用同一套家具模型。只检查了数据、锚点和抽样实拍，未逐户行走验收。
- 51 件街饰、9 根杆和独立小舞台组成清单中的 52 件布置及其支撑。舞台前原有高 1 米的矮墙挡住观看位置，已在圆心 (25397.3, 10338.1) 周围 4.9 米范围留出口。建议同步地图围墙切口。路口和建筑没有平移。
- 4109 的大屏按要求留空。四位成员用原始立牌、海报和旗图。夜窗按原设计的开关时刻、颜色和亮度变化。63 款图标、街道装饰和其余屏幕由星川专用组件载入。
- 中央站和医院的白墙在正午仍偏亮，站前车辆和公共空间陈设有简化。室内还需要核验电梯、每个楼梯转向、所有门扇动态和大型公共建筑陈设。当前画面用于审阅，未作美术终验。

## 复现

运行现有场景无需重新生成。用 Godot 4.6.3 在仓库根目录执行下列命令。

```powershell
$env:CAFE_OUT = "$PWD/QA3D/Star"
godot --path game --rendering-method gl_compatibility --resolution 1600x900 res://town/star.tscn -- --photos --survey
```

重建时令 `$env:DESIGN` 指向含星川和共用文件的 #740 地区资料根目录。在已有共享家具目录和工具依赖的工作区中运行下列命令。合并生成的 `star_regions.json` 数组到 `game/town/furnish/regions.json` 的 `star` 键后再核对。

```powershell
$env:PYTHONPATH = "tools/town;tools/wheat;tools/shell"
New-Item -ItemType Directory -Force $env:CAFE_OUT
python tools/town/star.py "$env:DESIGN/星川"
python tools/town/star_inside.py "$env:DESIGN" "$env:CAFE_OUT"
python tools/town/entry_soil.py "$env:DESIGN" "$env:CAFE_OUT" star --apply
python tools/town/star_check.py "$env:DESIGN"
```
