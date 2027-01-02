# 南麦村 · 外景复查

浅石墙、灰色屋面与深红门。麦芽房补发芽盘、干麦和木耙，粮仓补麦秆。麦芽房 (5565.9,8900.9)。

[变动坐标](changes.csv) · [原版同角度截图与设施表](../README.md)

以 PR #740 的 `c152484c` 复核。场景里包含边界邻户和配套设施，73 条建筑记录，73 个独立建筑节点，天桥归交通层。道路、院地和植被沿用原场景。外墙和屋檐服从实测高度，未搬动道路或房子。画面为 Godot 4.6.3 实拍，尚待美术评审。

从仓库根目录运行。$codex 指向该版 docs/design/world/codex，$env:CAFE_OUT 为可写目录。

```powershell
python tools/wheat/bake.py "$codex/南麦村"
python tools/wheat/check.py "$codex/南麦村"
godot --path game --rendering-method forward_plus --resolution 1440x900 res://wheat/nanmai.tscn -- --photos
```

![Village](Village.jpg)

![Survey](Survey.jpg)

![Main](Main.jpg)

![Hall](Hall.jpg)

![Malt](Malt.jpg)

![Silos](Silos.jpg)

![Farm](Farm.jpg)

![Rail](Rail.jpg)

![Shop](Shop.jpg)

![Pond](Pond.jpg)

![Night](Night.jpg)
