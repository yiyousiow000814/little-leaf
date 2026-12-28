# 麦丘村 · 外景复查

保留风车下和弯道的七块麦地。在六户门边添了露出鞋口的胶鞋，留出门前通路。

[变动坐标](changes.csv) · [原版同角度截图与设施表](../README.md)

以 PR #740 的 `c152484c` 复核。场景里包含边界邻户和配套设施，110 条建筑记录，109 个独立建筑节点，天桥归交通层。道路、院地和植被沿用原场景。外墙和屋檐服从实测高度，未搬动道路或房子。画面为 Godot 4.6.3 实拍，尚待美术评审。

从仓库根目录运行。$codex 指向该版 docs/design/world/codex，$env:CAFE_OUT 为可写目录。

```powershell
python tools/wheat/bake.py "$codex/麦丘村"
python tools/wheat/check.py "$codex/麦丘村"
godot --path game --rendering-method forward_plus --resolution 1440x900 res://wheat/village.tscn -- --photos
```

![Village](Village.jpg)

![Main](Main.jpg)

![Lane](Lane.jpg)

![Wind](Wind.jpg)

![Night](Night.jpg)

![Boots11068](Boots11068.jpg)
