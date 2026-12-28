# 枫林城 · 六处街屋入口

[外景相册](README.md) · [调整坐标](changes.csv) · [全部地区](../regions.md)

沿用 #740 的 `2f643644`，与 `46a79765` 中的枫林城资料一致。旧图来自修整前的 #765 `e5b56c96`，两轮均在 Godot 4.6.3 相同坐标、焦距和时刻拍摄。

六处的铺面在材质交接处下陷，原算法又按远端高点设置首层。沿人行道延续坡度，在门边接到地坪，平面坐标不动。高差为底层标高减去门口最近步道的采样高度，取整到厘米。测量用于外景筛查，未测试角色碰撞。

| 编号 | 地图坐标（米） | 原高差 | 现高差 | 修改前 | 修改后 |
|---|---|---:|---:|---|---|
| 18651 | 24768.7, 6501.7 | 142 cm | 15 cm | ![之前](BeforeBankSteps.jpg) | ![之后](BankSteps.jpg) |
| 18652 | 24774.5, 6499.9 | 114 cm | 13 cm | ![之前](BeforeBankEast.jpg) | ![之后](BankEast.jpg) |
| 5865 | 24666.8, 6168.9 | 114 cm | 22 cm | ![之前](BeforeCanalDoor.jpg) | ![之后](CanalDoor.jpg) |
| 3957 | 24994.9, 7057.9 | 88 cm | 13 cm | ![之前](BeforeEastLane.jpg) | ![之后](EastLane.jpg) |
| 3981 | 24993.7, 7042.1 | 86 cm | 15 cm | ![之前](BeforeNorthLane.jpg) | ![之后](NorthLane.jpg) |
| 18746 | 24846.3, 6729.4 | 78 cm | 12 cm | ![之前](BeforeJettyLane.jpg) | ![之后](JettyLane.jpg) |
