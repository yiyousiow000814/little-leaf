# 17449 · 从门槛到回转楼梯

[一楼改前](before-steps.png) · [一楼改后](after-steps.png) · [平台改前](before-turn.png) · [平台改后](after-turn.png) · [打开的房门](door.png)

旧楼梯的踢板厚度固定为 184 毫米，实际步高为 3.2 米除以 17。两段 16 级踏板下各露出约 4.235 毫米的墙面，侧看是一道道明线。现按同一段内的相邻踏面高度补足踢板下方，保持原踏面、鼻口及碰撞。仅处理带 36 毫米木边的连续直梯段，既不按房号也不按地图位置识别。

用 [roomscan.gd](roomscan.gd) 检查了 17,441 份室内模型数据，29 区的 7,032 份符合条件，共 129,688 级，最大缝隙 12.9233 毫米。[各区统计](districts.csv)。这是模型检查，实际近照只覆盖 17449。

高画质 Forward+，1920 × 1080，14 时。四个机位各取 6 帧，每步横移 0.75 毫米或保持静止。[微动](Flights.csv)反跳共 1,775 → 1,774 次，重复反跳位置 12 → 12。[静止](Fixed.csv)反跳共 92 → 92 次，无重复反跳。亮缝已闭合，微动反跳总量基本不变。门框近照仍有一处微动反跳，未证实为重面。货架和桌面布料另查。

复拍时指定空的 CAFE_OUT 目录，从仓库根运行以下命令。固定镜头另换目录，在末尾加 `--stationary`。改前和改后用 `tools/country/check_wall_motion.py` 比较。扫描程序写出逐户 risers.csv。

```powershell
$path = (Resolve-Path docs/design/godot3d/homes/station12/facadecheck/stairs).Path
& $god --path game --resolution 1920x1080 --disable-vsync --fixed-fps 30 --rendering-method forward_plus --script "$path/stairs49.gd" -- --hour=14 --quality=high 17449
& $god --headless --path game --script "$path/roomscan.gd"
```
