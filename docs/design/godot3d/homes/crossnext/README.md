# 千层湾 56 号平交道复访

核对 #740 的 e3ac664e 第 5 条。基于 #765 的 f9dbd5b0，在完整世界场景里由两个方向靠近 (23269.3, 14297.3)，两条停车线、木板和路面均未再被草皮遮挡。按本版桥面实际边界重新检查 215.6 平方米，未发现需要清除的草叶格。

[北侧](north.jpg) · [南侧](south.jpg) · [俯视](center.jpg) · [轨道侧](deck.jpg)

## 新发现和调整

当前地图里这里的桥是铁 97。旧工具按编号找铁 96，会取到其他地方的桥。改为先按道口位置匹配唯一的桥段，再核对模型。前次让出车道时，四段护栏均按轨道中心距离裁短。由于斜交，两段离公路过远，另两段压线，东端留有单边支撑的横杆。已沿桥边原坡度延长两段、缩短两段，补齐端柱和中间立柱。

| 西侧 | 东侧 |
|---|---|
| ![之前](before-bridge.jpg) | ![之前](before-side.jpg) |
| ![之后](bridge.jpg) | ![之后](side.jpg) |

| 末端地图坐标（米） | 调整后长度 | 护栏外缘到柏油最小距离 |
|---|---:|---:|
| 23273.654, 14299.011 | 5.40 | 1.017 |
| 23263.438, 14303.303 | 0.51 | 0.388 |
| 23275.791, 14291.017 | 0.40 | 0.455 |
| 23265.385, 14295.316 | 5.43 | 0.677 |

仅替换近景四段护栏，加载时校验源模型。未修改轨道、桥面、自动栏杆、道路、草地或地图。静态测量不代表列车通行测试。

## 六处过街提示砖

[东岔口](dongcha.jpg) · [枫林城北](maple1.jpg) · [枫林城南](maple2.jpg) · [落羽村](luoyu.jpg) · [雾泉乡](onsen.jpg) · [鹿鸣原与麦笛村共用位置](antler.jpg)

六处提示砖仍在人行道上，雾泉乡路灯没有占住提示砖。枫林城南的导向条在转角处收成尖头，步道内边有细缝。雾泉乡原有桥头急坡和阶梯未重做。道口一角木板与柏油交接仍露出斜切端，未改桥梁结构。

## 复拍

从仓库根目录运行，Godot 4.6.3 Forward+。仅重建本次四段护栏可在 tools/country 目录使用 `python -c "import crossing56 as c; c.finish_rails(c.deck_and_refs()[0])"`。

```powershell
$env:CAFE_OUT = (New-Item -ItemType Directory -Force "$env:TEMP/LeafCrossings").FullName
& $godot --path game --resolution 960x600 --rendering-method forward_plus --disable-vsync --fixed-fps 30 --script ../docs/design/godot3d/homes/crossnext/review.gd -- --hour=9.3 --quality=high --capture world
```
