# 古树室内 · 日用物件收敛

采用 #740 `cd169154f` 的[总入口](https://github.com/yiyousiow000814/little-leaf/blob/cd169154fd521da1cc200cd86cc8f526f4f5c653/docs/design/world/codex/README.md)和[古树屋子说明](https://github.com/yiyousiow000814/little-leaf/blob/cd169154fd521da1cc200cd86cc8f526f4f5c653/docs/design/world/codex/精灵森林/古树/屋子/说明.md)。故事只用作背景，不逐句布置。此表取代[第一批](../furnish15/README.md)报告中有关生活小物的记录。

## 目前游戏里保留了什么

176 间屋子中 163 间没有额外故事物件，13 间各一件。所有原设计家具、墙上物件、货架、门窗、走道和碰撞保持原样。

- 最初十户只留 1001 蘑菇桌上的一只盖盘。盘底在门面局部坐标 (2.97, 1.12)，离地 0.473 米。
- 其余 166 间里 12 间有日用品。[按屋号查位置和模型大小](marks.csv)，坐标依次为门面向右、往屋里、距首层地面高度，单位米。
- 1016、1027、1052、1074、1107 留下陶杯、煮锅、收好的伞、柜上杯子和茶杯。1128、1141、1151 保留石臼、合上的书和茶壶。
- 1205 菜铺保留交换菜篮，1210 香皂铺保留柜台茶叶碗。1024 大桌屋保留桌上的碗，1031 歇脚屋保留火塘上的水锅。

已撤掉额外刻画的脚印、手印、磨痕、水迹、虫子及按故事成排摆放的道具。去掉专为这些小物制作的微光、晃动效果和缺少桌面时自动放置的矮托。保留的日用品只在对应屋子加载时显示，不额外加入碰撞。

## 复核

使用 Python、NumPy、Shapely 和可访问上述提交的 Git 副本。烘焙工具只输出明确列出的日用品。清单之外出现附加网格、同户重复锚点、表格和二进制不符、顶点超出房间外轮廓容差都会中断复核。

```powershell
$env:PYTHONUTF8 = '1'
python -B tools/country/bough_furnish_marks.py
python -B tools/country/bough_furnish_audit.py
godot --headless --path game --script (Resolve-Path tools/country/bough_furnish_test.gd).Path --quit-after 180 -- --quality=high
```

Godot 4.6.3 逐户装卸 176 户，保留的 4,440 件家具碰撞均在，13 户各一个附加物件，其余 163 户没有这一层。另烘焙的 12 件共 11,439 个三角形，210,194 字节。独立镜头逐个检查 13 件后，修了菜篮和木碗内壁、壶把接缝与陶器曲面的法线。独立镜头仅核对道具和家具接触，未对整栋房子进行走动验收。
