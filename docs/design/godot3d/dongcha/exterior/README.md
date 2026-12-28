# 东岔口 · 外景复查

暖土色墙、宽檐缓坡、青绿门。长茶桌收进院内，饭馆挪开车道边的一桌，修车铺调整轮毂位置。茶桌 (10696.9,6879.6)，饭馆 (10669.1,6881)，修车铺 (10828.4,6842.2)。

[变动坐标](changes.csv) · [原版同角度截图与设施表](../README.md)

以 PR #740 的 `c152484c` 复核。场景里包含边界邻户和配套设施，111 条建筑记录，110 个独立建筑节点，天桥归交通层。道路、院地和植被沿用原场景。外墙和屋檐服从实测高度，未搬动道路或房子。画面为 Godot 4.6.3 实拍，尚待美术评审。

从仓库根目录运行。$codex 指向该版 docs/design/world/codex，$env:CAFE_OUT 为可写目录。

```powershell
python tools/wheat/bake.py "$codex/东岔口"
python tools/wheat/check.py "$codex/东岔口"
godot --path game --rendering-method forward_plus --resolution 1440x900 res://wheat/dongcha.tscn -- --photos
```

![Village](Village.jpg)

![Survey](Survey.jpg)

![Main](Main.jpg)

![Market](Market.jpg)

![Fruit](Fruit.jpg)

![School](School.jpg)

![Fuel](Fuel.jpg)

![Road](Road.jpg)

![Clinic](Clinic.jpg)

![Night](Night.jpg)
