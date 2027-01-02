# 桥头村 · 外景复查

石灰岩墙和收窄的屋檐，深绿木门。豆腐坊补石磨槽、接浆桶和水痕，茶亭扶正茶壶。豆腐坊 (7726.5,5005.5)，茶亭 (7758.6,5032.9)。

[变动坐标](changes.csv) · [原版同角度截图与设施表](../README.md)

以 PR #740 的 `c152484c` 复核。场景里包含边界邻户和配套设施，81 条建筑记录，81 个独立建筑节点，天桥归交通层。道路、院地和植被沿用原场景。外墙和屋檐服从实测高度，未搬动道路或房子。画面为 Godot 4.6.3 实拍，尚待美术评审。

从仓库根目录运行。$codex 指向该版 docs/design/world/codex，$env:CAFE_OUT 为可写目录。

```powershell
python tools/wheat/bake.py "$codex/桥头村"
python tools/wheat/check.py "$codex/桥头村"
godot --path game --rendering-method forward_plus --resolution 1440x900 res://wheat/qiaotou.tscn -- --photos
```

![Village](Village.jpg)

![Survey](Survey.jpg)

![Main](Main.jpg)

![Hive](Hive.jpg)

![School](School.jpg)

![Fish](Fish.jpg)

![Tea](Tea.jpg)

![Cherry](Cherry.jpg)

![Night](Night.jpg)
