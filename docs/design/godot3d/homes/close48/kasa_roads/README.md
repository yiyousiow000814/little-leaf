# 雪笠村 · 铲雪后的路面

依照 #740 `f26bba94` 的雪笠村说明与地图，以现有的 92 个道路和地块网格为基础，原地移动顶点，供画面与行走共用。房子、街区与铁路均未移位。车辙和鞋印由沿道路的距离绘制，属于场景固定痕迹。

| 机位 | 处理 |
| --- | --- |
| [雪笠道过街口](kasa.jpg) | 双向各留一对湿车辙，铲过的路面积雪 2.4 厘米，过街处避开积雪垄。 |
| [巴士总站](bus.jpg) | 出入口保留弧形车辙，泊位压雪 1.2 厘米。 |
| [水车弄](banks.jpg) | 保留出入口，雪垄末端缩窄下沉。 |
| [萱场弄](lane.jpg) | 小路压雪 6 厘米，路面有断续的脚印。 |

[雪垄清单](banks.csv)包含 62 段路肩和 10 段停车地块边角，名义宽 0.8 米，垄顶高度 0.52 至 0.874 米。垄端渐隐。校验排除区含门口、过街口、巴士停靠点、车位及进出路。298 号门下保留清扫后的原砖标高，在 (21732.922,6330.953) 把边角往门槛下延伸 7 厘米。原有门槛高差约 20 厘米，整户往返以单独的通行检查为准。

[现场高度](heights.csv)为 Godot 4.6.3 无画面加载实装区域、刷新行走碰撞后按 8 号遮罩发射的七条射线。上层标线和雪面分别记录。七处雪面最高绝对误差 0.031 毫米，限差 3 毫米。这些探点只能验证局部高度。四张图由 Forward+ 高档 1920×1080 实拍，拍后仅补了 298 的檐口小缝和 (21768.626,6430.354) 一小段垄顶，均在机位外。

未改动枕木。检索铁路分页，最近的实装枕木在第 378 页 (21799.49,6896.57)，距村界 236.57 米，已超出 150 米雪带。没有在村界外另设积雪。

## 复核

在仓库根目录执行，Python 需 numpy、shapely 2 和 scipy。须有 #740 的上述版本对象。

```powershell
python tools/country/kasa_roads.py
$qa = "$PWD/docs/design/godot3d/homes/close48/kasa_roads"
godot --headless --path game --script "$qa/check.gd" -- --quality=high
$env:CAFE_OUT = (New-Item -ItemType Directory -Force "$env:TEMP/LeafKasaRoads").FullName
Copy-Item "$qa/poses.json" $env:CAFE_OUT
godot --path game --rendering-method forward_plus --resolution 1920x1080 --script "$PWD/tools/country/street_visit.gd" -- --quality=high
```

`game/terrain/places/kasa_roads.bin` 的 SHA-256 为 `3fb13454acc893a41bf162054d41fb84ea8488185139f00c02043b5456612fa0`。
