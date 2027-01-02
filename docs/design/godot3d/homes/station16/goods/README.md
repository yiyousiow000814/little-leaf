# 站前街首段 · 药铺与墙画

按 #740 `cd169154f` 及 [12 月 29 日检查附注](https://github.com/yiyousiow000814/little-leaf/blob/cd169154fd521da1cc200cd86cc8f526f4f5c653/docs/design/world/codex/检查/2026-12-29_小叶镇站前街第一段.md) 复核。此处只处理已在设计中出现的器物和墙画，没加痕迹类摆件。

## 17451 药铺

两座药柜各有 18 个直筒模型，照 17655 茶罐的旋制做法补上圈足、收肩、短颈、卷边口、盖沿和盖钮。药柜后板和横板收到立柱内侧，横板两端各缩短 3 厘米。另有货架 13、货桌 4、柜台 1，共 18 个透明罐套着小花瓶。改用带木色盖的青瓷罐，去掉里面的重复模型。合计 **54 个罐子**，保留各自中心、底高和总高。两座药柜共用同一款模型。

|位置|改前|改后|
|---|---|---|
|药柜|[直筒](before/Cabinet.jpg)|[有肩有盖](Cabinet.jpg)|
|货架|[原状](before/Shelf.jpg)|[新罐](Shelf.jpg)|
|货桌|[原状](before/Desk.jpg)|[新罐](Desk.jpg)|
|柜台|[原状](before/Counter.jpg)|[新罐](Counter.jpg)|

## 12 栋的 57 幅墙画

[逐幅对账](frames.csv)。设计中的图号原本已传到模型，但渲染只换颜色，所以全是同一座山。资料对这批画标了图号、尺寸、墙面和位置，未查到指定的四幅原画。保留原配色索引，给四个图号分别设计构图。相同图号仍挂同一款。保留原画框占地和位置，其他街区沿用原状。

|图号|数量|实拍位置|改前|改后|
|---|---:|---|---|---|
|0|19|17449|[原画](before/Art0.jpg)|[秋树石桥](Art0.jpg)|
|1|17|17450|[原画](before/Art1.jpg)|[月下帆船](Art1.jpg)|
|2|10|17653|[原画](before/Art2.jpg)|[麦田风车](Art2.jpg)|
|3|11|17654|[原画](before/Art3.jpg)|[雪岭松林](Art3.jpg)|

## 复核

用 #765 `fcbcc4ecd` 家具清单及本批游戏数据，逐件核对 5 件家具及站前街 12 栋全部墙画的平面位置、宽高与图号。Godot 4.6.3 Forward+ 实拍 8 个角度，覆盖每种图号各一处，未逐幅拍摄或测试运动闪烁。

```powershell
python -B tools/country/station_medicine.py
python -B tools/country/station_goods16.py
$env:CAFE_OUT=(Resolve-Path docs/design/godot3d/homes/station16/goods).Path
godot --path game --resolution 960x540 --disable-vsync --rendering-method forward_plus --fixed-fps 30 --script (Resolve-Path tools/country/station_goods16.gd).Path -- --hour=14 --quality=high
```
