# 落羽村外景

[总览](../README.md) · [局部调整和坐标](changes.csv) · [建筑、设施及地块索引](inventory.csv) · [正上方全区](Survey.jpg) · [场景](../../../../game/wheat/luoyu.tscn)

落羽村按果园地块分行种植 4,615 棵果树，补齐塘边 64 只鹅、羽毛工坊和小学玻璃廊。

![村庄全景](Village.jpg)

![街上](Main.jpg)

[Pond](Pond.jpg)  [School](School.jpg)  [Orchard](Orchard.jpg)  [Night](Night.jpg)

## 复查

资料包标注 #740 提交 660e2771，原包 SHA-256 为 `e82b005321d4113759db08c52432898d1ec36ed5e4ba826d024894e591fd9604`。按 1 米为单位，地图左上 [6132, 6684]，覆盖 [690, 570] 米。建筑编号不依赖坐标。

| 项目 | 本片记录 |
|---|---:|
| 建筑资料（含边界） | 101 |
| 本地归属 | 99 |
| 道路中心线 | 27 |
| 路面 | 37 |
| 地块 | 334 |
| 地标 | 7 |
| 小物件点位 | 1471 |
| 野树 | 80 |

本轮保留道路中心线和房屋锚点，只做外景。位置表为包内基准，局部修正另表列出。地面按高程插值，坡脚、铺地和植被细节由 3D 生成。未修改源地图。场景未接入室内、寻路或动态交通。数据检查不涵盖所有视角的遮挡。

```powershell
python tools/wheat/bake.py "$env:PACK"
python tools/wheat/check.py "$env:PACK"
godot --headless --path game --fixed-fps 60 --script "$PWD/tools/wheat/probe.gd" -- res://wheat/luoyu.tscn
godot --path game --rendering-method forward_plus res://wheat/luoyu.tscn
```

PACK 指向原始 zip。已提交场景可直接用 Godot 4.6.3 打开，Tab 更换机位，N 切换昼夜。拍摄方法与[麦丘村](../maiqiu/README.md)相同，替换场景路径即可。
