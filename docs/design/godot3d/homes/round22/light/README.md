# 站前街第二版 · 同一机位看天色

按 #740 4e1b9fef 的天色说明更新十个着色文件，门扇靠近逻辑独立运行，保留楼上向外看和后屋门洞。场景原有太阳、月亮、环境光驱动街树、路面、玻璃和屋内陈列的明暗。没有改营业时间、房子或街树位置。

Godot 4.6.3 连通世界、Forward+、3090 普通档 1920 × 1080。[机位和时刻](samples.json) 的 36 次取景均已载入，缩图不裁边。旧图取自 9d3239ba 同一地点。入夜橱窗仍可看见货品，户外石板和屋檐已经变暗。远处其他街段保持原状。未做性能计时或零闪判定。

|房号|14:00|18:48|22:00|
|---|---|---|---|
|17448 新|![sunlit](17448-sunlit.jpg)|![dusk](17448-dusk.jpg)|![night](17448-night.jpg)|
|17449 旧|![sunlit](before-17449-sunlit.jpg)|![dusk](before-17449-dusk.jpg)|![night](before-17449-night.jpg)|
|17449 新|![sunlit](17449-sunlit.jpg)|![dusk](17449-dusk.jpg)|![night](17449-night.jpg)|
|17450 新|![sunlit](17450-sunlit.jpg)|![dusk](17450-dusk.jpg)|![night](17450-night.jpg)|
|17451 新|![sunlit](17451-sunlit.jpg)|![dusk](17451-dusk.jpg)|![night](17451-night.jpg)|
|17452 旧|![sunlit](before-17452-sunlit.jpg)|![dusk](before-17452-dusk.jpg)|![night](before-17452-night.jpg)|
|17452 新|![sunlit](17452-sunlit.jpg)|![dusk](17452-dusk.jpg)|![night](17452-night.jpg)|
|17651 新|![sunlit](17651-sunlit.jpg)|![dusk](17651-dusk.jpg)|![night](17651-night.jpg)|
|17652 新|![sunlit](17652-sunlit.jpg)|![dusk](17652-dusk.jpg)|![night](17652-night.jpg)|
|17653 新|![sunlit](17653-sunlit.jpg)|![dusk](17653-dusk.jpg)|![night](17653-night.jpg)|
|17654 新|![sunlit](17654-sunlit.jpg)|![dusk](17654-dusk.jpg)|![night](17654-night.jpg)|
|17655 旧|![sunlit](before-17655-sunlit.jpg)|![dusk](before-17655-dusk.jpg)|![night](before-17655-night.jpg)|
|17655 新|![sunlit](17655-sunlit.jpg)|![dusk](17655-dusk.jpg)|![night](17655-night.jpg)|
|17656 新|![sunlit](17656-sunlit.jpg)|![dusk](17656-dusk.jpg)|![night](17656-night.jpg)|
|17657 新|![sunlit](17657-sunlit.jpg)|![dusk](17657-dusk.jpg)|![night](17657-night.jpg)|

在项目根目录运行 `& tools/country/station_view.ps1 -Godot $godot -OutputRoot $out -Gpu Nvidia -Mode views -Views "sunlit,dusk,night"`，使用空目录。
