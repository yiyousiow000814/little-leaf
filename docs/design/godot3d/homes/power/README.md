# 云影水坝、两片光伏、海上风机和输电线、垃圾总收集站

按 [#740 的四组定稿](https://github.com/yiyousiow000814/little-leaf/tree/00668b410c0374b83052c4ef5c3d1b9c9cf9f054/docs/design/world/codex/共用/发电和垃圾站) 装入连续世界。复用设计的模型和材质。混凝土基脚夜间有一圈过亮的反光，已修正背面朝向，并让反光随天色变暗。

- [水坝](dam/README.md) 6 扇闸门、两岸接坡和补水。原包缺坝线水网表，191 个水网格按坝中心线重算。9 段双向共 9,492 次采样，最大步高 19.85 厘米。两头各补 3.2 米。
- [光伏场与车棚](solar/README.md) 绿洲 150 排、椰风 14 排，按原始支脚高度装回，合计 820 处接地。另见 [屋顶板](roofs/README.md)。
- [海上风机和电网](sea/README.md) 13 台、227 座杆塔，225 跨、1,350 根线。请地图方特别看第 169 跨，(20887,7568) 到 (21751,7496) 一跨约 867 米，暂用加长格构脚避免穿地，请考虑在 (21319,7532) 增中间塔。另有三跨在高架下方，请按表核对。
- [垃圾总收集站](waste/README.md) 地形、分拣、料仓、堆肥、填埋和污水处理。三处路口接坡只改高程，保留原平面。

## 连续世界实拍

[机位及测量脚本](views.gd)。前两列机位从站立处或水面高约 1.7 米取景，第三个机位俯视。各机位同向，早 8 点、下午 2 点、夜间 9 点，RTX 3090 高档。全部 1920 × 1080。

|位置|上午|下午|夜晚|
|---|---|---|---|
|云影水坝近景一|[morning](views/dam1-morning.jpg)|[day](views/dam1-day.jpg)|[night](views/dam1-night.jpg)|
|云影水坝近景二|[morning](views/dam2-morning.jpg)|[day](views/dam2-day.jpg)|[night](views/dam2-night.jpg)|
|云影水坝空中|[morning](views/dam3-morning.jpg)|[day](views/dam3-day.jpg)|[night](views/dam3-night.jpg)|
|电塔近景一|[morning](views/mast1-morning.jpg)|[day](views/mast1-day.jpg)|[night](views/mast1-night.jpg)|
|电塔近景二|[morning](views/mast2-morning.jpg)|[day](views/mast2-day.jpg)|[night](views/mast2-night.jpg)|
|电塔空中|[morning](views/mast3-morning.jpg)|[day](views/mast3-day.jpg)|[night](views/mast3-night.jpg)|
|绿洲近景一|[morning](views/sun1-morning.jpg)|[day](views/sun1-day.jpg)|[night](views/sun1-night.jpg)|
|绿洲近景二|[morning](views/sun2-morning.jpg)|[day](views/sun2-day.jpg)|[night](views/sun2-night.jpg)|
|绿洲空中|[morning](views/sun3-morning.jpg)|[day](views/sun3-day.jpg)|[night](views/sun3-night.jpg)|
|椰风近景一|[morning](views/palm1-morning.jpg)|[day](views/palm1-day.jpg)|[night](views/palm1-night.jpg)|
|椰风近景二|[morning](views/palm2-morning.jpg)|[day](views/palm2-day.jpg)|[night](views/palm2-night.jpg)|
|椰风空中|[morning](views/palm3-morning.jpg)|[day](views/palm3-day.jpg)|[night](views/palm3-night.jpg)|
|海上风机近景一|[morning](views/sea1-morning.jpg)|[day](views/sea1-day.jpg)|[night](views/sea1-night.jpg)|
|海上风机近景二|[morning](views/sea2-morning.jpg)|[day](views/sea2-day.jpg)|[night](views/sea2-night.jpg)|
|海上风机空中|[morning](views/sea3-morning.jpg)|[day](views/sea3-day.jpg)|[night](views/sea3-night.jpg)|
|总收集站近景一|[morning](views/waste1-morning.jpg)|[day](views/waste1-day.jpg)|[night](views/waste1-night.jpg)|
|总收集站近景二|[morning](views/waste2-morning.jpg)|[day](views/waste2-day.jpg)|[night](views/waste2-night.jpg)|
|总收集站空中|[morning](views/waste3-morning.jpg)|[day](views/waste3-day.jpg)|[night](views/waste3-night.jpg)|

![坝下](views/dam1-day.jpg)
![近海](views/sea2-night.jpg)
![绿洲](views/sun3-day.jpg)
![总收集站](views/waste3-morning.jpg)

## 1080p 定点逐帧

Godot 4.6.3 Forward+，UHD 770，低档 70% 和中档 90% 内部分辨率。加载至稳定后再取样，每组 101 帧，保留所有帧。未测首次进入时的加载耗时。计时早于最后的路肩、屋顶和车棚调整，不代表所有区域。两档均未达全程目标。

|设备|位置|时段|FPS|P95 毫秒|最慢毫秒|
|---|---|---|---:|---:|---:|
|[low](low.csv)|dam2|night|40.18|26.78|30.47|
|[low](low.csv)|dam2|day|39.98|29.29|32.64|
|[low](low.csv)|mast1|night|45.81|24.72|26.26|
|[low](low.csv)|mast1|day|50.35|20.30|21.21|
|[low](low.csv)|sun1|night|42.28|25.57|27.54|
|[low](low.csv)|sun1|day|42.71|25.64|27.26|
|[low](low.csv)|sun3|night|29.38|34.82|36.41|
|[low](low.csv)|sun3|day|28.49|36.42|40.17|
|[low](low.csv)|palm1|night|50.19|22.73|27.25|
|[low](low.csv)|palm1|day|54.30|19.26|20.46|
|[low](low.csv)|sea2|night|54.89|20.37|21.59|
|[low](low.csv)|sea2|day|58.64|18.16|18.52|
|[low](low.csv)|waste1|night|41.68|26.74|29.11|
|[low](low.csv)|waste1|day|41.24|27.02|30.30|
|[low](low.csv)|waste3|night|28.29|38.16|40.61|
|[low](low.csv)|waste3|day|28.42|37.11|40.20|
|[medium](medium.csv)|dam2|night|19.30|57.47|63.49|
|[medium](medium.csv)|dam2|day|21.45|48.78|53.06|
|[medium](medium.csv)|mast1|night|21.04|51.55|57.80|
|[medium](medium.csv)|mast1|day|22.07|46.74|48.30|
|[medium](medium.csv)|sun1|night|20.43|51.74|56.74|
|[medium](medium.csv)|sun1|day|20.97|49.95|53.44|
|[medium](medium.csv)|sun3|night|14.24|73.67|81.17|
|[medium](medium.csv)|sun3|day|14.25|75.18|76.87|
|[medium](medium.csv)|palm1|night|22.03|48.04|54.74|
|[medium](medium.csv)|palm1|day|23.32|46.51|49.07|
|[medium](medium.csv)|sea2|night|25.64|43.01|49.87|
|[medium](medium.csv)|sea2|day|26.12|41.04|45.22|
|[medium](medium.csv)|waste1|night|21.20|54.19|58.05|
|[medium](medium.csv)|waste1|day|21.80|50.08|56.55|
|[medium](medium.csv)|waste3|night|13.27|78.90|82.43|
|[medium](medium.csv)|waste3|day|13.49|78.29|88.59|

## 车棚和屋顶补查

检查 520 座车棚。城外坡地两组受到旧地形影响，整平后重新落车。城镇 365 棚、1,460 柱、384 段顶，郊外 155 棚、620 柱、213 段顶。另有 226 栋房屋共 846 架、1,761 片屋顶板。按退界规则有 37 片不放，见[未放位置](roofs/unplaced.csv)。

|地点|上午|下午|夜间|
|---|---|---|---|
|坡地车棚一|[morning](views/split-morning.jpg)|[day](views/split-day.jpg)|[night](views/split-night.jpg)|
|坡地车棚二|[morning](views/steep-morning.jpg)|[day](views/steep-day.jpg)|[night](views/steep-night.jpg)|
|星川双楼|[morning](views/star-morning.jpg)|[day](views/star-day.jpg)|[night](views/star-night.jpg)|
|星川小楼|[morning](views/roof-morning.jpg)|[day](views/roof-day.jpg)|[night](views/roof-night.jpg)|
|港边屋顶|[morning](views/fogport-morning.jpg)|[day](views/fogport-day.jpg)|[night](views/fogport-night.jpg)|
|斜屋顶|[morning](views/slope-morning.jpg)|[day](views/slope-day.jpg)|[night](views/slope-night.jpg)|
