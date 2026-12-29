# 第 43–56 区 · 巴士站牌

以 [#740 e3ac664e](https://github.com/yiyousiow000814/little-leaf/tree/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex) 的各村小物件为准。[坐标、旋转与检测结果](survey.csv) · [镜头参数](poses.json)

14 地共 49 个站牌，逐个按角度与位置反查已烘焙的牌壳，均有对应的 36 个面顶点。雾松哨无站牌记录。本次没有增删站点。39 个其他样式只核位置和数量，未逐站拍摄。

**潮见、风渡、东角 10 座海岸亭**的原牌顶都低于钢梁底面 27 厘米，无吊杆。保留亭子与牌面的位置和方向，用梁夹、两根吊杆和铜色销钉把牌固定在横梁下方，侧边包上浅色金属条。未占用地面或改变道路、地形和候车长凳。

| 潮见村东侧的两份模型重叠，站牌悬空 | 保留一份并装好吊架 |
| --- | --- |
| ![原来](Before-front.jpg) | ![调整后](After-front.jpg) |

### 交界处给地图维护者的记录

潮见村和樱花小镇都导出了同一对站。樱花坐标 (20753.50, 13446.40)、(20750.50, 13463.30)，潮见对应 (20753.51, 13446.36)、(20750.49, 13463.25)。两个模型相距约四至五厘米，造成亭柱、坐面和牌壳重叠。连片世界保留潮见记录，过滤樱花重复的 2 × 546 个三角面，独立预览和源地图未改。建议导出时共用同一个站点标识。潮见 nori0 另有一块限速牌在侧看时挡住部分图案，未自行挪位。

### 同机位近景

| 地点 | 地图坐标 | 原来 | 调整后 |
| --- | --- | --- | --- |
| 潮见村 nori0 | 20537.1, 13427.83 | [原图](Before-nori0.jpg) | [改后](After-nori0.jpg) |
| 潮见村 nori1 | 20532.38, 13377.84 | [原图](Before-nori1.jpg) | [改后](After-nori1.jpg) |
| 潮见村 nori2 | 20753.51, 13446.36 | [原图](Before-nori2.jpg) | [改后](After-nori2.jpg) |
| 潮见村 nori3 | 20750.49, 13463.25 | [原图](Before-nori3.jpg) | [改后](After-nori3.jpg) |
| 风渡村 sail0 | 21289.7, 8008.94 | [原图](Before-sail0.jpg) | [改后](After-sail0.jpg) |
| 风渡村 sail1 | 21308.15, 8096.39 | [原图](Before-sail1.jpg) | [改后](After-sail1.jpg) |
| 风渡村 sail2 | 21329.0, 8061.82 | [原图](Before-sail2.jpg) | [改后](After-sail2.jpg) |
| 风渡村 sail3 | 21358.41, 8022.89 | [原图](Before-sail3.jpg) | [改后](After-sail3.jpg) |
| 东角村 plum0 | 24273.54, 14257.45 | [原图](Before-plum0.jpg) | [改后](After-plum0.jpg) |
| 东角村 plum1 | 24254.99, 14282.85 | [原图](Before-plum1.jpg) | [改后](After-plum1.jpg) |

在仓库根目录执行 `python tools/country/check_sea_stops.py` 可核对地图与模型。复拍用 Godot 4.6.3 Forward+。把 poses.json 复制到独立输出目录，设 CAFE_OUT 指向该目录。

```powershell
godot --path game --resolution 1456x900 --disable-vsync --fixed-fps 30 --rendering-method forward_plus --script ../tools/country/sea_stops_review.gd -- --hour=14 --quality=high
```

这是站牌专项。学校、停车、垃圾站、水龙屋、其他村镇及每地的五景仍需单独复核。
