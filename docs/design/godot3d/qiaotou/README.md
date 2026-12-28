# 桥头村外景

[总览](../README.md) · [局部调整和坐标](changes.csv) · [建筑、设施及地块索引](inventory.csv) · [正上方全区](Survey.jpg) · [场景](../../../../game/wheat/qiaotou.tscn)

桥头村以石灰黄墙和深绿门窗为主，按点位放置 41 个蜂箱、校舍旁的小船和鱼锅小馆的铁锅。

![村庄全景](Village.jpg)

![街上](Main.jpg)

[Hive](Hive.jpg)  [School](School.jpg)  [Fish](Fish.jpg)  [Tea](Tea.jpg)  [Cherry](Cherry.jpg)  [Night](Night.jpg)

## 复查

资料包标注 #740 提交 660e2771，原包 SHA-256 为 `14f82ab03e7f2294624383216de5532102a33b5f18cf9f42c47a125b39dd6aa9`。按 1 米为单位，地图左上 [7512, 4728]，覆盖 [516, 576] 米。建筑编号不依赖坐标。

| 项目 | 本片记录 |
|---|---:|
| 建筑资料（含边界） | 81 |
| 本地归属 | 80 |
| 道路中心线 | 27 |
| 路面 | 33 |
| 地块 | 254 |
| 地标 | 9 |
| 小物件点位 | 1061 |
| 野树 | 83 |

本轮保留道路中心线和房屋锚点，只做外景。位置表为包内基准，局部修正另表列出。地面按高程插值，坡脚、铺地和植被细节由 3D 生成。未修改源地图。场景未接入室内、寻路或动态交通。数据检查不涵盖所有视角的遮挡。

```powershell
python tools/wheat/bake.py "$env:PACK"
python tools/wheat/check.py "$env:PACK"
godot --headless --path game --fixed-fps 60 --script "$PWD/tools/wheat/probe.gd" -- res://wheat/qiaotou.tscn
godot --path game --rendering-method forward_plus res://wheat/qiaotou.tscn
```

PACK 指向原始 zip。已提交场景可直接用 Godot 4.6.3 打开，Tab 更换机位，N 切换昼夜。拍摄方法与[麦丘村](../maiqiu/README.md)相同，替换场景路径即可。
