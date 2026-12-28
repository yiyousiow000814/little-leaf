# 湖尾村外景

[总览](../README.md) · [局部调整和坐标](changes.csv) · [建筑、设施及地块索引](inventory.csv) · [正上方全区](Survey.jpg) · [场景](../../../../game/wheat/huwei.tscn)

湖尾村使用木墙、木台和深檐，接入北岸线车站、水边木屋、苇编坊与栈桥。按水面边界及高度放置四艘水上船，岸上一艘倒扣。

![村庄全景](Village.jpg)

![街上](Main.jpg)

[Harbour](Harbour.jpg)  [Station](Station.jpg)  [Lake](Lake.jpg)  [Shop](Shop.jpg)  [Reed](Reed.jpg)  [Pier](Pier.jpg)  [Night](Night.jpg)

## 复查

资料包标注 #740 提交 660e2771，原包 SHA-256 为 `7ecaad95eb48a3de1ca112192a47afa46aaecee95fc009f40119c157ac1c6d85`。按 1 米为单位，地图左上 [5694, 5538]，覆盖 [480, 642] 米。建筑编号不依赖坐标。

| 项目 | 本片记录 |
|---|---:|
| 建筑资料（含边界） | 53 |
| 本地归属 | 33 |
| 道路中心线 | 23 |
| 路面 | 29 |
| 地块 | 165 |
| 地标 | 6 |
| 小物件点位 | 541 |
| 野树 | 639 |

本轮保留道路中心线和房屋锚点，只做外景。位置表为包内基准，局部修正另表列出。地面按高程插值，坡脚、铺地和植被细节由 3D 生成。未修改源地图。场景未接入室内、寻路或动态交通。数据检查不涵盖所有视角的遮挡。

```powershell
python tools/wheat/bake.py "$env:PACK"
python tools/wheat/check.py "$env:PACK"
godot --headless --path game --fixed-fps 60 --script "$PWD/tools/wheat/probe.gd" -- res://wheat/huwei.tscn
godot --path game --rendering-method forward_plus res://wheat/huwei.tscn
```

PACK 指向原始 zip。已提交场景可直接用 Godot 4.6.3 打开，Tab 更换机位，N 切换昼夜。拍摄方法与[麦丘村](../maiqiu/README.md)相同，替换场景路径即可。
