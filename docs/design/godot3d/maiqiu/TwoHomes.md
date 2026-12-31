# 麦丘村两户复看

基准为 #740 `b88a68fa5`。在连通世界用 Godot 4.6.3 Forward+ 实拍。没有覆盖此前[全图初筛](../home-screen/README.md)的历史记录。两户在初筛表中「取景」均为空。计入这两户后，已多角取景 58 栋，可做范围剩 19,679 栋。麦丘村为 6 / 110 栋。取景数不能当作美术验收数。

|编号|依据|复看结果|仍需确认|
|---|---|---|---|
|11067|麦丘.json，10.9 × 11 m，晒蒜头和洋葱的一家|[室内外](Allium11067.jpg)、[后门、烟口和门廊](AlliumDetails.jpg)。后门走出 29 cm 后沿墙转向侧院，保留原墙。|与隔壁墙相距约 69 cm，只测过单人往返。勿把同名的 11084 误配到此图。|
|13607|没有街名.json，4.8 × 12.5 m，麦田里养着燕子的人家|[室内外](Swallow13607.jpg)、[门窗屋面](SwallowDetails.jpg)、[近看](SwallowClose.jpg)、[院地](SwallowGround.jpg)。按正面图在洗衣槽上开窗，主屋前窗上扇用楔撑开。后院草捆下降 46 mm。|请 Claude 确认附屋窗。正面图画有白框窗，窗表只列主屋五扇。草捆、粮仓和麦田边界仍粗，缺近景定稿。|

两张室内外表的中、右栏为同机位。左栏参考图没有复用相机参数。院地表第一排是修正取景高度，坡地未削平。屋内家具和分间沿用已有手作。七户十四个出入口及三条过街路径用角色往返检查，未测多人、长时间帧率或全图闪烁。

## 复拍

在仓库根目录，`godot` 指向 Godot 4.6.3。照片写到临时目录。

```powershell
$env:CAFE_OUT = Join-Path $env:TEMP "little-leaf-maiqiu"
New-Item -ItemType Directory -Force -Path $env:CAFE_OUT
Copy-Item docs/design/godot3d/maiqiu/wheat-homes.views $env:CAFE_OUT
godot --path game --audio-driver Dummy --rendering-method forward_plus --resolution 800x500 --disable-vsync --script ../tools/country/home_photo.gd -- wheat-homes
godot --headless --path game --max-fps 0 --script ../tools/country/mai_shop_walk.gd
```

机位表每行依次为相机位置、目标位置、垂直视角和小时。旧七列机位保留 800 × 500，第八列指定时刻时输出 1200 × 675。
