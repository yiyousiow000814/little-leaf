# 17657 蓝屋旁的转角

[#740 第 9 项](https://github.com/yiyousiow000814/little-leaf/blob/c2593292c/docs/design/world/codex/检查/2026-12-29_小叶镇站前街第一段.md) 标出的黑缝出现在旧街尾近照。原广场面与两段人行道各有一套顶点，低处露出了背光的竖面。[此前的铺地修复](../../station12/grade2/README.md) 已让广场沿人行道的弯线和实际高度拼接。

本轮直接从 Godot 4.6.3 的世界场景重新拍摄，未修改路形、路缘或房屋。机位沿用站前街南侧第 780 帧，东 8938.771、南 7114.414、海拔 62.201 米，下午两点。

| [修复前](../../station12/grade2/OldBend780.jpg) | [当前同机位](Current780.jpg) |
|---|---|
| ![旧路缘](../../station12/grade2/OldBend780.jpg) | ![同机位复拍](Current780.jpg) |
| [近看铺地](CurrentStep.jpg) | [回看街角](CurrentApproach.jpg) |
| ![蓝屋侧](CurrentStep.jpg) | ![广场侧](CurrentApproach.jpg) |

运行 `python tools/country/station_curb_check.py` 读取实际打包的路面替换数据。[10 段接缝](seam.csv) 的端点三维坐标完全一致，且广场面和人行道面位于接缝两侧。沿东 8936.08、南 7118.73 至东 8937.27、南 7119.74 的直线采样 121 点，地面连续，相邻样点高度变化最多 0.846 毫米。该检查针对铺地几何，不含人物行走测试。
