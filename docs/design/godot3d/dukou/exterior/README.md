# 渡口村 · 外景复查

黄灰墙、赭瓦和蓝绿门。货栈补晾网、倒扣的小船和挂绳。货栈 (10115.4,8557.3)、(10115,8677.3)，挂绳 (10107.5,8806.3)。

[变动坐标](changes.csv) · [原版同角度截图与设施表](../README.md)

以 PR #740 的 `c152484c` 复核。场景里包含边界邻户和配套设施，66 条建筑记录，66 个独立建筑节点，天桥归交通层。道路、院地和植被沿用原场景。外墙和屋檐服从实测高度，未搬动道路或房子。画面为 Godot 4.6.3 实拍，尚待美术评审。

从仓库根目录运行。$codex 指向该版 docs/design/world/codex，$env:CAFE_OUT 为可写目录。

```powershell
python tools/wheat/bake.py "$codex/渡口村"
python tools/wheat/check.py "$codex/渡口村"
godot --path game --rendering-method forward_plus --resolution 1440x900 res://wheat/dukou.tscn -- --photos
```

![Village](Village.jpg)

![Survey](Survey.jpg)

![Main](Main.jpg)

![Ferry](Ferry.jpg)

![Pier](Pier.jpg)

![Steps](Steps.jpg)

![Rope](Rope.jpg)

![Diner](Diner.jpg)

![River](River.jpg)

![Garden](Garden.jpg)

![Night](Night.jpg)
