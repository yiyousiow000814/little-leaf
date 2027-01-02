# 海边小镇与五座城的光色复核

[全图光影与南角室内、门口对照](world.md)

参照 #740 ca22c245 共用画面。海边小镇保留坡道和房屋位置。样板街从 (6796.5, 11562.9) 下坡，花盆收向 16133 墙脚，给脚下留路。检查 8,082 个新增实体三角形，车道上方衣物和灯串最低顶点约 3.71 米，门口路缘到盆边约 0.72 米。只在这里布置晾衣绳、球灯、石墙、花架、自行车和渔具。

## 帧时间

Godot 4.6.3 Forward+ Vulkan，RTX 3090，1600×1000。每个固定机位预热 30 帧，再计连续 180 帧，按 frame_post_draw 间隔统计，未剔除慢帧。原版回退太阳、光色和树叶。第一步只改光色、材质和树叶。机器共享，样板街那轮另有多个 Godot 进程，**这组数字不能证明性能差异或稳定 60 帧**。采样后还修了天际接缝和花盆退化三角形。

|机位|方案|平均 FPS|P95 毫秒|最长毫秒|绘制次数|
|---|---|---:|---:|---:|---:|
|lane|原版|60.00|17.84|19.17|1326|
|lane|第一步|59.95|18.86|22.64|1444|
|lane|样板街|59.86|19.60|47.06|1480|
|shutters|原版|59.94|21.35|24.79|3867|
|shutters|第一步|59.85|23.63|37.58|4675|
|shutters|样板街|51.61|29.76|62.00|4683|
|shutters_pm|原版|59.65|24.59|26.17|4939|
|shutters_pm|第一步|60.02|23.61|27.64|4523|
|shutters_pm|样板街|40.72|36.58|45.58|4531|

[原始计时，微秒](frames.json) · [全部机位](views.json)

复测时设环境变量 TOWN 为 coast，SHOTS 指向从 views.json 选出的机位数组，CAFE_OUT 指向空目录，FRAMES 为 180。复测原版追加 --legacy-look，第一步追加 --plain-lane。

`godot --path game --rendering-method forward_plus --rendering-driver vulkan --disable-vsync --resolution 1600x1000 res://look/review.tscn -- --photos`

## 码头路三巷与天气

|上午|傍晚|
|---|---|
|![lane_am](sample-lane_am.jpg)|![mid_pm](sample-mid_pm.jpg)|
|![hill_am](sample-hill_am.jpg)|![lane_nt](sample-lane_nt.jpg)|
|![rise](weather-rise.jpg)|![set](weather-set.jpg)|
|![rain](weather-rain.jpg)|![moon](weather-moon.jpg)|

## 海边小镇

|原版|第一步|
|---|---|
|![lane](perfBefore-lane.jpg)|![lane](perfAfter-lane.jpg)|
|![shutters](perfBefore-shutters.jpg)|![shutters](perfAfter-shutters.jpg)|
|![shutters_pm](perfBefore-shutters_pm.jpg)|![shutters_pm](perfAfter-shutters_pm.jpg)|

## 樱花小镇

|原版|第一步|
|---|---|
|![cherry_street](cherryBefore-cherry_street.jpg)|![cherry_street](cherry-cherry_street.jpg)|
|![cherry_walkeve](cherryBefore-cherry_walkeve.jpg)|![cherry_walkeve](cherry-cherry_walkeve.jpg)|

## 雪山村庄

|原版|第一步|
|---|---|
|![snow_eve](snowBefore-snow_eve.jpg)|![snow_eve](snow-snow_eve.jpg)|
|![snow_lane1](snowBefore-snow_lane1.jpg)|![snow_lane1](snow-snow_lane1.jpg)|

## 灯河港

|原版|第一步|
|---|---|
|![fogport_lane](fogportBefore-fogport_lane.jpg)|![fogport_lane](fogport-fogport_lane.jpg)|
|![fogport_slope](fogportBefore-fogport_slope.jpg)|![fogport_slope](fogport-fogport_slope.jpg)|

## 旧城区

|原版|第一步|
|---|---|
|![oldcity_barrel](oldcityBefore-oldcity_barrel.jpg)|![oldcity_barrel](oldcity-oldcity_barrel.jpg)|
|![oldcity_lane5](oldcityBefore-oldcity_lane5.jpg)|![oldcity_lane5](oldcity-oldcity_lane5.jpg)|

## 枫林城

|原版|第一步|
|---|---|
|![maple_lantern](mapleBefore-maple_lantern.jpg)|![maple_lantern](maple-maple_lantern.jpg)|
|![maple_stream](mapleBefore-maple_stream.jpg)|![maple_stream](maple-maple_stream.jpg)|
