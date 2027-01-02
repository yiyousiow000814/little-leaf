# 夜间两段 18 米实测

Godot 4.6.3，Forward+，1920 × 1080，关闭垂直同步。RTX 3090 高档、UHD 770 低档。站前街（8884,7107）及深夜食堂街（25006,10580）向东行走，眼高 1.67 米，22:00 各段 241 帧全部计时，不含候场和拍照。原灯用 --lamp-baseline，地图新灯用 --lamp-star-preview。重测天气时项目内已有星川舞台和信号灯的本地改动。一次短测会受其他进程和缓存影响，不推算全游戏帧数。第一次天气试跑与另一实拍并发，窗口失焦，整批排除，重拍数据单列。

[复测脚本](../probe.gd) · [上轮结果](../../round28/perf/README.md)。P95、最慢用毫秒。雪为独立测试场景叠加，未向游戏增加天气。

|灯与环境|显卡|路段与逐帧记录|FPS|P95|最慢|最慢帧|
|---|---|---|---:|---:|---:|---:|
|原灯晴|low|[leaf](again29-low-leaf.csv) · [画面](again29-low-leaf.jpg)|19.85|59.92|80.78|21|
|原灯晴|low|[star](again29-low-star.csv) · [画面](again29-low-star.jpg)|40.25|29.20|33.62|149|
|原灯晴|high|[leaf](again29-high-leaf.csv) · [画面](again29-high-leaf.jpg)|191.46|5.51|6.93|88|
|原灯晴|high|[star](again29-high-star.csv) · [画面](again29-high-star.jpg)|248.74|6.52|30.78|149|
|新灯晴|low|[leaf](after29-low-leaf.csv) · [画面](after29-low-leaf.jpg)|19.57|63.13|69.88|116|
|新灯晴|low|[star](after29-low-star.csv) · [画面](after29-low-star.jpg)|39.45|30.22|33.58|215|
|新灯晴|high|[leaf](after29-high-leaf.csv) · [画面](after29-high-leaf.jpg)|143.19|11.59|39.99|200|
|新灯晴|high|[star](after29-high-star.csv) · [画面](after29-high-star.jpg)|165.16|10.95|32.98|149|
|新灯雨|low|[leaf](wet29-low-leaf-rain.csv) · [画面](wet29-low-leaf-rain.jpg)|19.84|59.22|71.50|81|
|新灯雨|low|[star](wet29-low-star-rain.csv) · [画面](wet29-low-star-rain.jpg)|39.55|27.91|36.70|149|
|新灯雨|high|[leaf](wet29-high-leaf-rain.csv) · [画面](wet29-high-leaf-rain.jpg)|169.79|7.93|31.55|211|
|新灯雨|high|[star](wet29-high-star-rain.csv) · [画面](wet29-high-star-rain.jpg)|236.08|5.93|31.45|149|
|新灯测试雪|low|[leaf](wet29-low-leaf-snow.csv) · [画面](wet29-low-leaf-snow.jpg)|20.06|58.26|65.22|181|
|新灯测试雪|low|[star](wet29-low-star-snow.csv) · [画面](wet29-low-star-snow.jpg)|38.84|29.82|32.40|37|
|新灯测试雪|high|[leaf](wet29-high-leaf-snow.csv) · [画面](wet29-high-leaf-snow.jpg)|187.72|5.61|12.52|114|
|新灯测试雪|high|[star](wet29-high-star-snow.csv) · [画面](wet29-high-star-snow.jpg)|270.18|4.09|31.11|149|
