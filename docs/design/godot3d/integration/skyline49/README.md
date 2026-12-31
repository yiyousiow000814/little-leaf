# 49 区房屋远景

左边为 89684824，右边为更新后的连通世界，设计资料基于 #740 b88a68fa。每区取一个远景机位，比较屋面、墙和窗的位置。相机见 cameras.csv。没有移动房子。图中树、地面和街道是原有流送结果，本次检查不代表每栋近景验收。精灵森林、雪口驿等更换过被遮挡的机位，左右使用相同的新机位。

- 2,966 个建筑分块中，2,895 个从近景经过修正的实物网格提取，71 个含手工场景或无可简化表面，走原有完整加载路径。七村和贝壳岛保留各自的加载方式。
- 远景省略很小的三角面，窗户使用不透明近似。每个地区的 .bin 按 atlas 偏移寻址。更改 atlas 或近景建筑后需重建。新增约 144 MB，尚未完成低配帧率和移动时切换检查。
- 复现时在仓库根目录设置 SKYLINE_RAW 为一个空目录的绝对路径，执行 Godot 4.6.3 --headless --path game --script ../tools/country/skyline_dump.gd -- --quality=best，然后 python tools/country/skyline.py。需要 numpy。
- 拍照时将 cameras.csv 最后七列按顺序转为数组，以地区英文名拼接 0 为键存为 CAFE_OUT/poses.json，将 CAFE_OUT 设置为输出目录，执行 Godot 4.6.3 --path game --rendering-method forward_plus --audio-driver Dummy --script ../docs/design/godot3d/integration/skyline49/survey.gd -- --quality=best。检查 PENDING 每行第二个数为 0。
