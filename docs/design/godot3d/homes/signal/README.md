# 五款信号灯

[位置调整](move/README.md) · [落地、宽度、视线](width/README.md) · [模型来源和远景预算](assets/README.md) · [换色与碰撞](live/README.md) · [双卡逐帧结果](perf/README.md)

照 [#740 b081c648](https://github.com/yiyousiow000814/little-leaf/tree/b081c648/docs/design/world/codex/共用/红绿灯) 安装原款。把 70 件旧灯换成 23 支组合灯、24 支独立人行灯和 14 支新增灯。旧灯和旧碰撞同时退场。61 个位置中 52 处沿用，9 处调整。通行带最窄 1.535 米。请地图方看 [61 个坐标](move/sites.csv) 和 [18 组有遮挡风险的观察方向](width/README.md)。5、9、55 底座边缘落在平石顶，9、55 再退会挤占步行带。36 秒相位由游戏端暂定，未改车辆逻辑。

## 近看和退到 48 米

[全图机位](views.gd)。前五列为晴天和夜间，另测了雨和模拟小雪，雪粒只在检查脚本中使用。远景保持实际遮挡，部分低灯会被树或停放车辆挡住。换色全程和碰撞另用脚本验证。点击下表看原尺寸。

|灯|白天|灯面|黄灯|夜|远|雨|雪|
|---|---|---|---|---|---|---|---|
|1|[day](views/1-day.jpg)|[face](views/1-face.jpg)|[amber](views/1-amber.jpg)|[night](views/1-night.jpg)|[far](views/1-far.jpg)|[rain](views/1-rain.jpg)|[snow](views/1-snow.jpg)|
|21|[day](views/21-day.jpg)|[face](views/21-face.jpg)|—|[night](views/21-night.jpg)|[far](views/21-far.jpg)|[rain](views/21-rain.jpg)|[snow](views/21-snow.jpg)|
|48|[day](views/48-day.jpg)|[face](views/48-face.jpg)|[amber](views/48-amber.jpg)|[night](views/48-night.jpg)|[far](views/48-far.jpg)|[rain](views/48-rain.jpg)|[snow](views/48-snow.jpg)|
|54|[day](views/54-day.jpg)|[face](views/54-face.jpg)|[amber](views/54-amber.jpg)|[night](views/54-night.jpg)|[far](views/54-far.jpg)|[rain](views/54-rain.jpg)|[snow](views/54-snow.jpg)|
|56|[day](views/56-day.jpg)|[face](views/56-face.jpg)|[amber](views/56-amber.jpg)|[night](views/56-night.jpg)|[far](views/56-far.jpg)|[rain](views/56-rain.jpg)|[snow](views/56-snow.jpg)|
|58|[day](views/58-day.jpg)|[face](views/58-face.jpg)|[amber](views/58-amber.jpg)|[night](views/58-night.jpg)|[far](views/58-far.jpg)|[rain](views/58-rain.jpg)|[snow](views/58-snow.jpg)|
|42|[day](views/42-day.jpg)|[face](views/42-face.jpg)|[amber](views/42-amber.jpg)|[night](views/42-night.jpg)|[far](views/42-far.jpg)|[rain](views/42-rain.jpg)|[snow](views/42-snow.jpg)|
|44|[day](views/44-day.jpg)|[face](views/44-face.jpg)|[amber](views/44-amber.jpg)|[night](views/44-night.jpg)|[far](views/44-far.jpg)|[rain](views/44-rain.jpg)|[snow](views/44-snow.jpg)|
|45|[day](views/45-day.jpg)|[face](views/45-face.jpg)|—|[night](views/45-night.jpg)|[far](views/45-far.jpg)|[rain](views/45-rain.jpg)|[snow](views/45-snow.jpg)|
|60|[day](views/60-day.jpg)|[face](views/60-face.jpg)|[amber](views/60-amber.jpg)|[night](views/60-night.jpg)|[far](views/60-far.jpg)|[rain](views/60-rain.jpg)|[snow](views/60-snow.jpg)|

## 两处现场修正

白鹤城 42 与原有灯笼沿街错开 0.55 米。云端 56 保留树坑和树干，单独提起枝叶。观察位可见近灯，路边停放的车仍影响部分方向。

|调整前|调整后|
|---|---|
|![42](views/42-old.jpg)|![42](views/42-day.jpg)|
|![56](views/56-old.jpg)|![56](views/56-face.jpg)|

![星川横臂](views/48-night.jpg)
![剧场街](views/54-face.jpg)
![云端](views/58-face.jpg)
![白鹤城](views/44-night.jpg)
![绿洲](views/60-face.jpg)
