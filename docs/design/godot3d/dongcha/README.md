# 东岔口外景

[总览](../README.md) · [局部调整和坐标](changes.csv) · [建筑、设施及地块索引](inventory.csv) · [正上方全区](Survey.jpg) · [场景](../../../../game/wheat/dongcha.tscn)

东岔口按 12 个原摊位点搭建集市，保留喷泉和通道。三翼学校、卫生所、加油站、配货场和人行天桥按建筑编号落位。花田、菜田使用分片实例。

![村庄全景](Village.jpg)

![街上](Main.jpg)

[Market](Market.jpg)  [Fruit](Fruit.jpg)  [School](School.jpg)  [Fuel](Fuel.jpg)  [Road](Road.jpg)  [Clinic](Clinic.jpg)  [Night](Night.jpg)

## 复查

资料包标注 #740 提交 660e2771，原包 SHA-256 为 `f0ae594eadcdabcfffac0c99bbd0617dd7e390364b56584f4db778a27cf2d226`。按 1 米为单位，地图左上 [10428, 6582]，覆盖 [636, 558] 米。建筑编号不依赖坐标。

| 项目 | 本片记录 |
|---|---:|
| 建筑资料（含边界） | 111 |
| 本地归属 | 111 |
| 道路中心线 | 38 |
| 路面 | 47 |
| 地块 | 440 |
| 地标 | 11 |
| 小物件点位 | 1704 |
| 野树 | 28 |

本轮保留道路中心线和房屋锚点，只做外景。位置表为包内基准，局部修正另表列出。地面按高程插值，坡脚、铺地和植被细节由 3D 生成。未修改源地图。场景未接入室内、寻路或动态交通。数据检查不涵盖所有视角的遮挡。

```powershell
python tools/wheat/bake.py "$env:PACK"
python tools/wheat/check.py "$env:PACK"
godot --headless --path game --fixed-fps 60 --script "$PWD/tools/wheat/probe.gd" -- res://wheat/dongcha.tscn
godot --path game --rendering-method forward_plus res://wheat/dongcha.tscn
```

PACK 指向原始 zip。已提交场景可直接用 Godot 4.6.3 打开，Tab 更换机位，N 切换昼夜。拍摄方法与[麦丘村](../maiqiu/README.md)相同，替换场景路径即可。
