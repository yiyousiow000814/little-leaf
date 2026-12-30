# 站前街第一段 · 五段人行道和两处门前地面

依据 [#740 7b3ac4cc 的说明](https://github.com/yiyousiow000814/little-leaf/blob/7b3ac4cc/docs/design/world/codex/小叶镇/站前街第一段/说明.md)和[原始街段数据](../../../../../../../game/town/station/street.json)。没有移动道路、商铺或街树。旧资源保留在原档，运行时按街段轮廓裁去叠面。切口沿新地砖底板的实际边界，包含 17656、17657 向店门延伸的铺砖以及车行道边的低槽。

- [原有路面修整](../../../../../../../game/terrain/places/street_fix.gd)先应用原先的高程和店前修整，再裁掉新铺装范围内旧石板、导向条、路边石和重合的路面底层。旧碰撞来自这些显示网格，裁切在生成碰撞之前完成。茶馆 17655 斑马线方向的原提示砖保留，末端与新石板相接处最多垫高 12 毫米。未删排水口。
- 只在原街段所属的 11_9 地形页改了 160 个一米采样点，其中 105 个抬高，55 个压低。两处旧下沉门前地面随新步道抬升。五段按 9 厘米间距检查地面高程，地形到原底板的最小采样净距均超过 5 厘米。
- [步道碰撞](../../../../../../../game/town/station/pavement.gd)采用原五段石缝底板，按砖面中位厚度抬高 8 毫米。南北两段原底板为路边石留了 20 厘米宽槽，补齐石顶后再过渡到低 13.2 厘米的排水槽。店前两级台阶属于门面，需由门面碰撞覆盖。
- Godot 4.6.3 无界面复核了原网格的 33 段覆盖数据。对新步道每个碰撞面中心垂直投射，允许 3 毫米误差。总计 914 次，未漏点。该检查单独载入铺装和旧路面数据，不能代替整街运行、门口走测或实拍验收。

| 原街段 | 碰撞面投射 | 漏点 | 地表最小采样净距（米） |
|---|---:|---:|---:|
| S | 540 | 0 | 0.0584 |
| N | 294 | 0 | 0.0588 |
| N3 | 24 | 0 | 0.0590 |
| S2 | 28 | 0 | 0.0584 |
| N2 | 28 | 0 | 0.0586 |

## 重建和检查

在仓库根目录指定 Godot 4.6.3 路径和独立的绝对路径临时目录。Python 需有项目的 NumPy、SciPy、Shapely 和城镇工具依赖。首条命令读取五份原始 joint 资源。第二条重建 station_paving.bin 和 station_fill.bin。最后一条只检查 Godot 的网格切片与物理投射。重复导出和重建后，两份文件指纹均相同。

```powershell
& $godot --headless --path game --script "$PWD/tools/country/station_paving.gd" -- $work
python -B tools/country/station_paving.py $work
& $godot --headless --path game --script "$PWD/tools/country/station_paving_test.gd"
```

## 17657 西侧转角复查

S2 段与旧院子交界处原来有一条窄缝。路径从街道走向服装店时先落在旧石面，随后才踏上新步道。回程在同一水平位置落在另一层。沿[原路线逐步对照](corner.csv)可见，第 134 至 136 步原来从 60.3649 米升到 60.684 米。现在依次为 60.6832、60.6827、60.6840 米，往返高度一致。两次采样同一步的水平位置相差约 0.49 毫米。

沿旧院面逐渐抬高石条和坡道，接到新铺装边缘，调整量在车道边收至零。视觉和物理共用同一组修整后的顶点。沿转角接缝在旧铺装一侧距裁切线 3 毫米处抽查 200 个断面，均有落脚面，最大高差 10.526 毫米。四个[原街道起点](routes.json)都完成两层往返，回点误差为零。[走测结果](walk.csv) · [测量记录](metrics.json)。

门口另有 24 厘米的单次升高，位于东 8939.884、南 7120.734，来自店面门槛，保留原设计。未修改走测判据。未在此项测试中进行显卡画面验收。

```powershell
New-Item -ItemType Directory -Path $replay
Copy-Item -LiteralPath docs/design/godot3d/homes/round19/station/pavement/routes.json -Destination $replay
& $godot --headless --fixed-fps 60 --path game --script "$PWD/tools/country/through_walk.gd" -- $replay
```
