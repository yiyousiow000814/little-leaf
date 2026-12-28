# 渡口村外景

[总览](../README.md) · [局部调整和坐标](changes.csv) · [建筑、设施及地块索引](inventory.csv) · [正上方全区](Survey.jpg) · [场景](../../../../game/wheat/dukou.tscn)

渡口村保留河道、桥面和候船屋的高差，在老渡口门边加侧梯衔接街道。另补码头、渡船、绳缆坊及水田。

![村庄全景](Village.jpg)

![街上](Main.jpg)

[Ferry](Ferry.jpg)  [Pier](Pier.jpg)  [Steps](Steps.jpg)  [Rope](Rope.jpg)  [Diner](Diner.jpg)  [River](River.jpg)  [Garden](Garden.jpg)  [Night](Night.jpg)

## 复查

资料包标注 #740 提交 660e2771，原包 SHA-256 为 `f44371c77b5e77d24242aecc0a4f0625beeb9fc28629f48e2cab34edcfc55d58`。按 1 米为单位，地图左上 [9834, 8376]，覆盖 [570, 564] 米。建筑编号不依赖坐标。

| 项目 | 本片记录 |
|---|---:|
| 建筑资料（含边界） | 66 |
| 本地归属 | 63 |
| 道路中心线 | 38 |
| 路面 | 52 |
| 地块 | 266 |
| 地标 | 6 |
| 小物件点位 | 854 |
| 野树 | 558 |

本轮保留道路中心线和房屋锚点，只做外景。位置表为包内基准，局部修正另表列出。地面按高程插值，坡脚、铺地和植被细节由 3D 生成。未修改源地图。场景未接入室内、寻路或动态交通。数据检查不涵盖所有视角的遮挡。

```powershell
python tools/wheat/bake.py "$env:PACK"
python tools/wheat/check.py "$env:PACK"
godot --headless --path game --fixed-fps 60 --script "$PWD/tools/wheat/probe.gd" -- res://wheat/dukou.tscn
godot --path game --rendering-method forward_plus res://wheat/dukou.tscn
```

PACK 指向原始 zip。已提交场景可直接用 Godot 4.6.3 打开，Tab 更换机位，N 切换昼夜。拍摄方法与[麦丘村](../maiqiu/README.md)相同，替换场景路径即可。
