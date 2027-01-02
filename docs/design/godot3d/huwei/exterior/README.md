# 湖尾村 · 外景复查

灰木屋、长檐与临水木台。补渔网，调整船柜与船舷间隙。渔网 (5903.6,5893.2)，船柜 (5885.9,5862)。

[变动坐标](changes.csv) · [原版同角度截图与设施表](../README.md)

以 PR #740 的 `c152484c` 复核。场景里包含边界邻户和配套设施，53 条建筑记录，53 个独立建筑节点，天桥归交通层。道路、院地和植被沿用原场景。外墙和屋檐服从实测高度，未搬动道路或房子。画面为 Godot 4.6.3 实拍，尚待美术评审。

从仓库根目录运行。$codex 指向该版 docs/design/world/codex，$env:CAFE_OUT 为可写目录。

```powershell
python tools/wheat/bake.py "$codex/湖尾村"
python tools/wheat/check.py "$codex/湖尾村"
godot --path game --rendering-method forward_plus --resolution 1440x900 res://wheat/huwei.tscn -- --photos
```

![Village](Village.jpg)

![Survey](Survey.jpg)

![Main](Main.jpg)

![Harbour](Harbour.jpg)

![Station](Station.jpg)

![Lake](Lake.jpg)

![Shop](Shop.jpg)

![Reed](Reed.jpg)

![Pier](Pier.jpg)

![Night](Night.jpg)
