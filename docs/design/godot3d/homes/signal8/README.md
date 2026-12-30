# 八款交通信号灯

[前五款](../signal/README.md) · [新增款原件](assets/README.md) · [位置和净宽](width/README.md) · [相位与碰撞](live/README.md) · [两卡逐帧](perf/README.md)

依据 [#740 f8a58fa9](https://github.com/yiyousiow000814/little-leaf/tree/f8a58fa9/docs/design/world/codex/共用/红绿灯)。小叶镇 65、枫林城 19、灯河港 3，新增 87 根，连原有 61 共 148 根。117 号旧灯和同组过街灯相反，按道路方向同步。清掉站前街的四片静止亮面。全图发现灯河港 1370958 在换路灯后旧网格长度改变，一度留下两盏黑灯，现根据实测长度匹配。143 避让灯笼，现位 x 24959.83、z 7045.05。

[在游戏里拍摄的脚本](../signal/views.gd)，通过 TARGETS 指定编号。全部机位 1920 × 1080。远摄约 48 米，保留视线上的树木和建筑。雪为检查用模拟。计时和画面分开采集。

|编号|日|近|黄|夜|远|雨|模拟雪|
|---|---|---|---|---|---|---|---|
|63|[day](views/63-day.jpg)|[face](views/63-face.jpg)|[amber](views/63-amber.jpg)|[night](views/63-night.jpg)|[far](views/63-far.jpg)|[rain](views/63-rain.jpg)|[snow](views/63-snow.jpg)|
|113|[day](views/113-day.jpg)|[face](views/113-face.jpg)|—|[night](views/113-night.jpg)|[far](views/113-far.jpg)|[rain](views/113-rain.jpg)|[snow](views/113-snow.jpg)|
|103|[day](views/103-day.jpg)|[face](views/103-face.jpg)|[amber](views/103-amber.jpg)|[night](views/103-night.jpg)|[far](views/103-far.jpg)|[rain](views/103-rain.jpg)|[snow](views/103-snow.jpg)|
|133|[day](views/133-day.jpg)|[face](views/133-face.jpg)|[amber](views/133-amber.jpg)|[night](views/133-night.jpg)|[far](views/133-far.jpg)|[rain](views/133-rain.jpg)|[snow](views/133-snow.jpg)|
|143|[day](views/143-day.jpg)|[face](views/143-face.jpg)|—|[night](views/143-night.jpg)|[far](views/143-far.jpg)|[rain](views/143-rain.jpg)|[snow](views/143-snow.jpg)|
|146|[day](views/146-day.jpg)|[face](views/146-face.jpg)|[amber](views/146-amber.jpg)|[night](views/146-night.jpg)|[far](views/146-far.jpg)|[rain](views/146-rain.jpg)|[snow](views/146-snow.jpg)|
|147|[day](views/147-day.jpg)|[face](views/147-face.jpg)|[amber](views/147-amber.jpg)|[night](views/147-night.jpg)|[far](views/147-far.jpg)|[rain](views/147-rain.jpg)|[snow](views/147-snow.jpg)|
|148|[day](views/148-day.jpg)|[face](views/148-face.jpg)|—|[night](views/148-night.jpg)|[far](views/148-far.jpg)|[rain](views/148-rain.jpg)|[snow](views/148-snow.jpg)|

## 检查时发现的问题和修复实拍

|调整前|调整后|
|---|---|
|![调整前](views/143-old.jpg)|![调整后](views/143-face.jpg)|
|![调整前](views/146-old.jpg)|![调整后](views/146-face.jpg)|
|![调整前](views/147-old.jpg)|![调整后](views/147-face.jpg)|
