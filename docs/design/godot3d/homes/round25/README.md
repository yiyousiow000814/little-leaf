# 小叶镇站前街 · 第二段

按 [#740 原图与交接清单](https://github.com/yiyousiow000814/little-leaf/blob/9942b0b0347f2687b0dffb395f4325738e0d4482/docs/design/world/codex/小叶镇/站前街第二段/说明.md) 装入，北侧 17645 到 17376，南侧 17647 到 17403。15 间店等复核。首段保留 12 间。两段共 27 间、63 层。街角和再往西未扩建。

[126 张街景、逐店近照、室内和门灯](views/README.md) · [逐户路线及 7 处落脚复测](walk/README.md) · [帧率与慢帧](frames/README.md) · [原件清单](assets.csv)

![街头](views/17376-street.jpg)
![街尾](views/17647-street.jpg)
![黄昏](views/17647-evening.jpg)

## 接合和检查

- [10 栋升降和 5 栋保持原高](grade/README.md)。楼上、后屋、门窗、近处和远处屋顶同步。门前原点的平面坐标不变。 [旧立面覆层](skin/README.md) 与新门面用同一套光，17400 侧墙背光时原先偏蓝，复拍已恢复灰泥。
- [室内](rooms/README.md)。接上 104 扇内门，保留后屋和楼上的 503 行家具。修正柜台误挡和花砖越过后墙与旧楼板重叠。两段 27 间的 5,886 次门扇检查通过，27 间均能从入口穿过首间到达后门。另用完整世界走完每层再回到路上，33,844 步，1,842.821 米。
- [门外物件](front/README.md) · [铺装、盲道和接地](paving/README.md)。保留公交站、过街口、水沟盖。石阶倒角和柏油边缘原来会让脚突然下陷，四间旧铺装穿过门槛。修后同路往返 7 处单步突变没有复现。替换第一段 17657 阶石和十二间背板。
- [9 盏路灯、车辆灯和行人灯](lamps/README.md)。原有信号状态不变。修正两处朝反的灯头。17 处门灯原件只有框，按原框补玻璃，核对 204 个肋条端点，复测 14:00、18:48、次日白天的发光值为 0、1.16、0。门前不新增隐藏照明。
- [地图入口上轮记录](../round24/README.md)。主表仍为 6,708 / 6,734，另表 253 / 306。本站前街复走不会增加任何一张表的已通数。地图检查 49 区 34,854 组、18,125 个入口与 17,416 组门扇，房间加载与卸载检查 56 区 16,981 个有效轮廓。
- 仍需复核的有照相馆大相机在橱窗后的可见程度、街口阴影和弱显卡慢帧。未改 17376 打烊时窗板的造型。照片不能证明移动时零闪动。

## 重现

在仓库根目录，Godot 4.6.3 依次运行。全程走路、定点拍摄和计时分别见上面的链接。

```text
godot --headless --fixed-fps 60 --path game --script ../tools/country/station_panel_check.gd
godot --headless --fixed-fps 60 --path game --script ../tools/country/station_rooms_check.gd -- --front
godot --headless --fixed-fps 60 --path game --script ../docs/design/godot3d/homes/round25/lamps/porch.gd
```
