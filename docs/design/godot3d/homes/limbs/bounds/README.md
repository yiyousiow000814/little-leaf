# 古树大枝按枝面距离切换

第一次修正了叶簇，但仍会把镜头旁的空隙认成整块大枝的近景。5 号桥低档还有 5,401,580 个近景枝面。现在用 [读取器](source.gd) 取原件的近级三角形，[烘焙](bake.py) 按第一点划格，再用三个角撑开每格的边界。烘焙逐角验证 20,242,437 个三角形均被包含。231 块共 18,916 个小范围。运行时同时查叶簇索引，保留近级的 1.5 米余量与 6 米回差。原件、远级距离和每帧至多新装两块不变。

[实测](bounds.txt) 5 号桥低档共 147,380 簇，近级 227。高档近级 2,169。跨桥折返数目相同。四档重载及卸载通过。133 门前挡眼与 139 穿门仍在，按 [给地图的门前报告](../door/README.md) 保留原件等处理。

## 同线走测

[机位、流程](../views.gd) 与 [前次](../measured/README.md) 相同。每格 161 帧，包含最慢一帧。时间不含启动与入场等待。两次都存在其他工作进程，非独占对照。本轮地图也装有水电设施。退出有 ObjectDB 提示。峰值图元包括阴影等重复绘制。高档 RTX 3090，低档 UHD 770，1080p。

|档|机位|光线|先前 FPS|目前 FPS|最慢 ms|峰值图元|失焦帧|
|---|---|---|---:|---:|---:|---:|---:|
|[high](high.csv)|bridge5|day|93.38|137.02|7.70|22,929,640|0|
|[high](high.csv)|bridge5|night|88.76|129.83|9.43|21,651,807|0|
|[high](high.csv)|bridge15|day|137.03|171.44|6.21|19,406,701|0|
|[high](high.csv)|bridge15|night|129.24|148.43|7.24|18,365,316|0|
|[high](high.csv)|bridge25|day|99.08|140.72|14.84|20,978,126|0|
|[high](high.csv)|bridge25|night|95.21|140.33|8.95|22,807,890|0|
|[high](high.csv)|bridge30|day|109.25|149.26|14.12|18,972,523|0|
|[high](high.csv)|bridge30|night|100.15|142.69|9.80|21,326,917|0|
|[high](high.csv)|way5|day|91.09|134.26|9.15|26,667,700|0|
|[high](high.csv)|way5|night|108.41|140.19|7.53|26,618,671|0|
|[high](high.csv)|way15|day|124.42|155.10|7.00|13,707,810|0|
|[high](high.csv)|way15|night|146.92|182.58|6.04|13,501,328|0|
|[low](low.csv)|bridge5|day|10.30|14.68|83.80|12,317,788|0|
|[low](low.csv)|bridge5|night|9.99|13.62|84.18|12,380,820|0|
|[low](low.csv)|bridge15|day|14.97|19.39|61.93|8,756,504|0|
|[low](low.csv)|bridge15|night|14.48|15.88|73.79|8,366,085|0|
|[low](low.csv)|bridge25|day|14.61|15.34|80.82|10,405,031|0|
|[low](low.csv)|bridge25|night|14.83|16.18|77.75|11,155,041|0|
|[low](low.csv)|bridge30|day|16.58|19.01|60.66|8,634,230|0|
|[low](low.csv)|bridge30|night|16.52|17.86|63.06|9,589,023|0|
|[low](low.csv)|way5|day|12.29|13.67|88.83|15,304,253|0|
|[low](low.csv)|way5|night|13.26|14.15|85.94|15,346,765|0|
|[low](low.csv)|way15|day|17.77|18.19|62.95|8,349,540|0|
|[low](low.csv)|way15|night|21.85|21.71|54.68|8,191,437|0|

## 复核画面

使用高档同一机位。

[bridge5 day](bridge5-day.jpg) [bridge5 night](bridge5-night.jpg)

[bridge25 day](bridge25-day.jpg) [bridge25 night](bridge25-night.jpg)

[bridge30 day](bridge30-day.jpg) [bridge30 night](bridge30-night.jpg)

[way5 day](way5-day.jpg) [way5 night](way5-night.jpg)

[133 day](133-day.jpg) [133 night](133-night.jpg)

[139 day](139-day.jpg) [139 night](139-night.jpg)

从仓库根运行 python docs/design/godot3d/homes/limbs/bounds/bake.py 加 Godot 4.6.3 路径。检查复用 [叶簇](../cells/check.gd) 及 [重载](../load/check.gd) 脚本。
