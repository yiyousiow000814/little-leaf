# 两段夜景样板和全图树叶入夜

照 [#740 f8a58fa9](https://github.com/yiyousiow000814/little-leaf/tree/f8a58fa9/docs/design/world/codex/共用/夜光)。只做有图的两条街，加原有站前街共 77 盏新款。另有 6,537 个已放置的路灯继续用旧款。其他街道照设计顺序再换。实际灯各档有数量限制。保留 #12460 故障状态，未替换原有水面或全局天光。

[灯河步道与四处下水阶](quay/README.md) · [深夜食堂街](star/README.md) · [路灯和型号差异](lamps/README.md) · [57 区树叶夜色](trees/README.md) · [实拍脚本](views.gd)

## 请地图方核对

- 四处阶口沿河里程和级数保留，横向按实铺墙沿落点，与原图约差 2 米。每段双向实走，另有 13 个开口试过通行和两侧阻挡。请按步道表同步。
- 星川 10375 花牌让开玻璃，支撑回到墙上。15 块图案招牌、41 盏纸灯笼、16 片纸窗。保留原店门，雨后倒影随湿度消退。
- 白鹤城两对暂未启用的路灯近远能量有约 17% 差，请核原件。灯河港、小叶镇和星川以模型尺寸为准。

## 实拍

[检查用小雪](../round29/flurry.md) 仅模拟雪粒。点击原图可看不同光线下的阶边、灯笼、倒影。取景图使用高档。

|地点|日|傍晚|夜|雨|模拟雪|
|---|---|---|---|---|---|
|start|[day](views/start-day.jpg)|[dusk](views/start-dusk.jpg)|[night](views/start-night.jpg)|[rain](views/start-rain.jpg)|[snow](views/start-snow.jpg)|
|steps|[day](views/steps-day.jpg)|[dusk](views/steps-dusk.jpg)|[night](views/steps-night.jpg)|[rain](views/steps-rain.jpg)|[snow](views/steps-snow.jpg)|
|rail|[day](views/rail-day.jpg)|[dusk](views/rail-dusk.jpg)|[night](views/rail-night.jpg)|[rain](views/rail-rain.jpg)|[snow](views/rail-snow.jpg)|
|bank|[day](views/bank-day.jpg)|[dusk](views/bank-dusk.jpg)|[night](views/bank-night.jpg)|[rain](views/bank-rain.jpg)|[snow](views/bank-snow.jpg)|
|west|[day](views/west-day.jpg)|[dusk](views/west-dusk.jpg)|[night](views/west-night.jpg)|[rain](views/west-rain.jpg)|[snow](views/west-snow.jpg)|
|east|[day](views/east-day.jpg)|[dusk](views/east-dusk.jpg)|[night](views/east-night.jpg)|[rain](views/east-rain.jpg)|[snow](views/east-snow.jpg)|

![水面](views/bank-night.jpg)
![路灯](views/rail-night.jpg)
![星川](views/west-night.jpg)
![雨夜](views/east-rain.jpg)

## 1080p 定点全帧

每格 121 帧，含最慢一帧。计时时侧墙用上一轮颜色，星川花牌在调整前，机位已采用东移后的版本。兼容渲染为本机桌面驱动，未在网页测试。UHD 770 低档，3090 高档。

|设备|位置|夜间|FPS|P95 毫秒|最慢毫秒|
|---|---|---|---:|---:|---:|
|[high](high.csv)|rail|night|305.67|4.33|6.34|
|[high](high.csv)|rail|snow|335.98|3.23|3.35|
|[high](high.csv)|rail|rain|327.42|3.29|3.57|
|[high](high.csv)|east|night|289.89|3.83|4.66|
|[high](high.csv)|east|snow|290.53|3.73|5.89|
|[high](high.csv)|east|rain|286.58|3.79|3.88|
|[low](low.csv)|rail|night|43.97|25.05|28.44|
|[low](low.csv)|rail|snow|41.62|26.71|30.59|
|[low](low.csv)|rail|rain|40.39|28.74|32.06|
|[low](low.csv)|east|night|37.91|29.20|36.92|
|[low](low.csv)|east|snow|36.64|32.81|36.49|
|[low](low.csv)|east|rain|36.32|30.50|33.83|
|[compat](compat.csv)|rail|night|246.73|5.20|8.14|
|[compat](compat.csv)|rail|snow|271.41|4.32|5.57|
|[compat](compat.csv)|rail|rain|230.79|5.33|6.01|
|[compat](compat.csv)|east|night|246.77|4.74|5.49|
|[compat](compat.csv)|east|snow|191.54|6.81|8.79|
|[compat](compat.csv)|east|rain|179.87|7.63|10.10|
