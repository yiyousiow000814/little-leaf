# 站前街高低款路灯

按 [#740 b081c648](https://github.com/yiyousiow000814/little-leaf/blob/b081c6485c8b2c51eaa3d8c035ac890b40bc0481/docs/design/world/codex/共用/路灯/款式/说明.md) 换掉上次的模型库。运行时只按地图给的款名和角度装灯。原 55 个站前街点用 54 高、1 低，另有 25 个星川深夜食堂街点仅用来试装低款。其余街道、夜间招牌和隐藏灯没改。站前街 10362 现用高灯，原位的脚会探出路缘，仍用[上次的改位](../round28/grade/README.md)。

[五处实拍](views/README.md) · [灯位](styles.csv) · [落地和净空](clear/README.md) · [八份源模型与远近误差](assets/README.md) · [实际光源和各档预算](light/README.md) · [两张卡、三种环境](perf/README.md)

![站前街](views/10350-2200.jpg)

## 给地图

- 星川主光源高度表写 7.4、4.6 米，模型节点给 6.863、4.30 米，游戏取模型。高款星川只核资源，未在街上使用。站前街高低款主光源为 5.10、3.75 米。
- 同机夜走 UHD 770 低档，站前街原灯 19.85、新灯 19.57 FPS，星川 40.25、39.45。RTX 3090 高档分别为 191.46、143.19 和 248.74、165.16。站前街原灯也低于 45 的核显目标，未自行减面。两次短测不分离模型、灯光、系统负载的影响。星川是对照，其他街道按顺序等待。
- 80 处灯体近远档均未发现与设施穿插。退到 27 米切远、进到 25 米切近，沿用[原切换测试](../round28/lod.gd)，正式 165 次、加试装 240 次，Forward+ 均未改变原点。

## 复测

在仓库根目录运行，画质和显卡编号按本机调整。普通夜走不设 FLURRY，灯光对照将试装开关换为 --lamp-baseline。测天气时设置 FLURRY 后运行同一脚本。小雪仅为[能见度测试](flurry.md)，没有改游戏天气，未测积雪。

```powershell
python tools/country/lamp_styles.py
$env:CAFE_OUT = (New-Item -ItemType Directory (Join-Path $env:TEMP ([guid]::NewGuid().ToString()))).FullName
godot --path game --resolution 1920x1080 --gpu-index 0 --disable-vsync --rendering-method forward_plus --script ../docs/design/godot3d/homes/round29/probe.gd -- --quality=high --lamp-star-preview
$env:FLURRY = (Resolve-Path docs/design/godot3d/homes/round29/flurry.gd).Path
godot --path game --resolution 1920x1080 --gpu-index 0 --disable-vsync --rendering-method forward_plus --script ../docs/design/godot3d/homes/round29/close.gd -- --quality=high --lamp-star-preview
```
