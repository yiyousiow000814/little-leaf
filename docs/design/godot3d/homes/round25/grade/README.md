# 站前街两段标高复核

按 #740 的 `9942b0b0` 和 `game/town/station/street.json` 核对，海拔以米计。第二段 15 栋共 34 层，北排 4 栋下调 0.387 至 0.729 米，5 栋不变。南排 6 栋上调 0.793 至 1.290 米。最大调整在点心铺 17647，门面中心 (8892.15, 7129.06)，首层从 58.500 升至 59.790。第一段 12 栋共 29 层沿用已调整的室内原点。

- [逐栋的设计标高与加载范围](levels.csv) 列出门面中心、旧值、新值、每栋层数和远景数据位置。房间按绝对标高写入首层原点，楼层间距、水平坐标和编号沿用原值。小叶镇 2,858 个加载格中只扩展了 26 格的高度范围，格子边界和所属房号不变。复查确认各栋覆盖从地板下 3 米至地板上 5 米再加每层 4 米的加载范围。
- [Godot 实测](peaks.csv) 逐栋读取近景屋顶和砌体，包括高于屋脊的烟囱，取两者最高值与远景轮廓最高点对比。两段 27 栋的最大差为 0.000000 米。每栋远景使用原始数据与同一份标高差，抬升时保留埋入地下的底脚。脚本同时核对室内原点、轮廓只升降一次以及同页其他建筑的顶点没有变化。此项检查限于标高和加载数据，未测实际行走和画面观感。

## 复查

在仓库根目录使用安装了 NumPy、SciPy 的 Python 和 Godot 4.6.3 编辑器。只在重新生成室内索引或世界远景之后，才需要给第一个命令加 `--apply` 重写数据。默认比对已保存的数据。

```powershell
python tools/country/second_levels.py --report docs/design/godot3d/homes/round25/grade
$env:CAFE_OUT = "$PWD/docs/design/godot3d/homes/round25/grade"
godot --headless --fixed-fps 60 --path game --script "$PWD/tools/country/second_check.gd" --quit-after 20
```
