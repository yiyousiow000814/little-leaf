# 小叶镇站前街 · 第一段复查

[世界俯拍与 57 地近景](../overhead/README.md) · [逐地缺口](../audit/README.md) · [店面原记录](../station12/Street.md) · [楼上实物](../station12/inside-review/craft/README.md) · [店内陈列](../station12/goods/README.md) · [精灵森林结构疑问](../arbor/README.md)

本轮按照 [#740 的 e3ac664e](https://github.com/yiyousiow000814/little-leaf/tree/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex) 交第一段复查。未获书面通过。世界底图与分区分批接入，俯拍中整图场景报告的地表快照为 7aa07995。地图和设计说明的版本分开记录。

## 街面

[游戏实录，约 106 秒](Street.mp4) · [街头](North0.jpg) · [街尾](South0.jpg) · [傍晚](Evening.jpg) · [正俯拍](../overhead/near/leaf.jpg)

![街头](North0.jpg)

门口逐栋原图。两排沿用复拍次序，门牌只作资料索引。

| 北侧 | 南侧 | 转角 |
|---|---|---|
| [17655](17655-0.jpg) | [17452](17452-0.jpg) | [17656](17656-0.jpg) |
| [17654](17654-0.jpg) | [17451](17451-0.jpg) | [17657](17657-0.jpg) |
| [17653](17653-0.jpg) | [17450](17450-0.jpg) |  |
| [17652](17652-0.jpg) | [17449](17449-0.jpg) |  |
| [17651](17651-0.jpg) | [17448](17448-0.jpg) |  |

一米内对照　[墙面](Plaster.jpg) · [木板](Wood.jpg) · [窗边](Window.jpg) · [屋檐](Eaves.jpg) · [墙脚](Stone.jpg) · [路边](Street.jpg)

近看发现原门把手单薄，补了[把手、锁、合页和玻璃压条](DoorAfter.png)，可与[旧门](DoorBefore.png)对照。12 扇门每扇取 91 个角度，复测了门框间隙。下表为四处铺地修正，保留原建筑和入口位置。门槛两边检查共 205 点。

| 门牌与地图坐标 | 原状 | 修正 |
|---|---|---|
| 17656 (8947.96, 7120.12) | [台边落差](Sills0-17656.png) | [衔接平台](Sills-17656.png) |
| 17657 (8941.31, 7120.72) | [路面偏低](Sills0-17657.png) | [平台边落差收至 0.31 米](Sills-17657.png) |
| 17451 (8973.48, 7115.93) | [原门边](Sills0-17451.png) | [铺地向内延伸](Sills-17451.png) |
| 17452 (8980.43, 7115.17) | [原门边](Sills0-17452.png) | [补铺接缝](Sills-17452.png) |

## 屋内

| 全景 | 本轮近照 |
|---|---|
| [17449](../station12/inside-review/17449.jpg) | [藤编猫窝](../station12/inside-review/craft/17449-basket.jpg) |
| [17652](../station12/inside-review/17652.jpg) | [花草台的盆土和茎叶](../station12/inside-review/craft/17652-pot.jpg) |
| [17654](../station12/inside-review/17654.jpg) | [墙角和窗帘](../station12/inside-review/craft/17654-plaster.jpg) |

## 圆塔、车站与粮仓

[圆塔和房门实录](Tower.mp4) · [三处粮仓实录](Grain.mp4) · [69 处微移检查](motion.csv)

| 位置 | 改前 | 改后 |
|---|---|---|
| 1932 门前 | [白柱挡住玻璃门](before-1932.png) | [门口净空](after-1932.png) |
| 2511 门边 | [门缝](before-2511.png) | [木收口](after-2511.png) |
| 圆墙 | [分面](before-0000.jpg) | [连续墙面法线](after-0000.jpg) |
| 楼梯 | [原视角](before-0119.jpg) | [进门复拍](after-0119.jpg) |
| 13868 | [粮堆](before-13868-0.jpg) | [落地双隔间木仓](after-13868-0.jpg)，[木铲与谷粒](after-13868-239.jpg) |
| 13864 | [麦秆穿入装卸区](wheat-before.jpg) | [装卸坪净空](wheat-after.jpg) · [13178](loading.jpg) |

给地图维护者的坐标　16633 的检票结构与 1932 的门重叠。前柱 (6698.315, 7759.382) 移到 (6699.062, 7760.483)，后柱 (6696.494, 7760.618) 移到 (6697.539, 7761.516)。玻璃门和房屋均未搬动。另请核对[古树下小梁承托](../arbor/support.csv)，以及[染井村 17170 和雪口驿](../wear/README.md)。

21 处储粮点全部复拍，三种谷面保留原占地上限，仓体约 2.48 × 2.57 × 1.35 米。挡板暂时是静态模型，储粮间仍有重复陈设。32 处卷帘门建筑排查中，13864 和 13178 需按实际装卸坪裁除麦秆。

**还有闪动。** 69 个视角各取连续 6 帧，统计相邻亮度差超过 12 又反向变化的位置。反跳 1,756 → 1,651 次，多次反跳的像素数 170 → 135。1932、2511 回望门框的重复位置分别由 14、10 降到零，但 2511 正面从 1 增至 2，13642 和 217 正面仍有 40 和 38 个。轮子、水面等变化也会被计入。此项不能证明全图不闪。站内远墙下沿、摊位水果、部分重复屋顶和村外空地仍需细查。

## 复核

Godot 4.6.3，Forward+，RTX 3090。录像由游戏按每秒 30 帧固定步长输出并编码，没有录音，不能作帧率测量。设置 CAFE_OUT 到各自的输出目录，使用 `--path game --resolution 1280x720 --rendering-method forward_plus --fixed-fps 30 --disable-vsync`。街道用 `--script ../tools/country/station_review.gd -- --hour=14 --quality=high --walk-all`，细部用 `--details-only`。粮仓用 `--script ../tools/country/grain_review.gd -- --hour=14 --quality=high --movie`，逐间检查用 `--all-grain`。网格检查用 `--headless --path game --script ../tools/country/check_workmanship.gd`。
