# 南麦村外景

[总览](../README.md) · [局部调整和坐标](changes.csv) · [建筑、设施及地块索引](inventory.csv) · [正上方全区](Survey.jpg) · [场景](../../../../game/wheat/nanmai.tscn)

南麦村完成谷仓会堂、14 座粮仓、麦芽糖坊和田地。会堂树篱留门，铁路下穿段补上桥面支撑并让开支路。

![村庄全景](Village.jpg)

![街上](Main.jpg)

[Hall](Hall.jpg)  [Malt](Malt.jpg)  [Silos](Silos.jpg)  [Farm](Farm.jpg)  [Rail](Rail.jpg)  [Shop](Shop.jpg)  [Pond](Pond.jpg)  [Night](Night.jpg)

## 复查

资料包标注 #740 提交 660e2771，原包 SHA-256 为 `fb5099e978d14777b5b94250eee35f84fdf370127cccc225190d825bbbc7e1f5`。按 1 米为单位，地图左上 [5406, 8598]，覆盖 [630, 588] 米。建筑编号不依赖坐标。

| 项目 | 本片记录 |
|---|---:|
| 建筑资料（含边界） | 73 |
| 本地归属 | 66 |
| 道路中心线 | 35 |
| 路面 | 33 |
| 地块 | 226 |
| 地标 | 5 |
| 小物件点位 | 916 |
| 野树 | 177 |

本轮保留道路中心线和房屋锚点，只做外景。位置表为包内基准，局部修正另表列出。地面按高程插值，坡脚、铺地和植被细节由 3D 生成。未修改源地图。场景未接入室内、寻路或动态交通。数据检查不涵盖所有视角的遮挡。

```powershell
python tools/wheat/bake.py "$env:PACK"
python tools/wheat/check.py "$env:PACK"
godot --headless --path game --fixed-fps 60 --script "$PWD/tools/wheat/probe.gd" -- res://wheat/nanmai.tscn
godot --path game --rendering-method forward_plus res://wheat/nanmai.tscn
```

PACK 指向原始 zip。已提交场景可直接用 Godot 4.6.3 打开，Tab 更换机位，N 切换昼夜。拍摄方法与[麦丘村](../maiqiu/README.md)相同，替换场景路径即可。
