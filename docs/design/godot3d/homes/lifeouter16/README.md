# 城外 · 七户的日用品

[家具和地图坐标](ledger.csv) · [#740 新版总说明](https://github.com/yiyousiow000814/little-leaf/blob/cd169154fd521da1cc200cd86cc8f526f4f5c653/docs/design/world/codex/README.md) · [散屋说明](https://github.com/yiyousiow000814/little-leaf/blob/cd169154fd521da1cc200cd86cc8f526f4f5c653/docs/design/world/codex/城外/房子/散屋/说明.md)

按 `cd169154f` 的新要求，旧表里的生活故事不再逐句计完成率。这次在 20 户试做中只保留 7 户，每户一组日用品。没有动原家具、平面、碰撞和通行空间。

| 房号 | 原场景 | 游戏实拍 | 保留内容 |
| --- | --- | --- | --- |
| 13840 | [原图](BeforeMarkLamps.jpg) | [灯架](MarkLamps.jpg) | 值夜灯下的搁板放一把壶和一只杯子。壶把留出握持空间。 |
| 9855 | [原图](BeforeMarkWeaveA.jpg) | [席面](MarkWeaveA.jpg) | 编织纹理沿用原席面，减弱配色对比。 |
| 9893 | [原图](BeforeMarkWeaveB.jpg) | [席面](MarkWeaveB.jpg) | 花边收进席沿。 |
| 9925 | [原图](BeforeMarkWeaveC.jpg) | [席面](MarkWeaveC.jpg) | 桌脚和坐垫仍在原处。 |
| 9881 | [原图](BeforeMarkKettleA.jpg) | [灶台](MarkKettleA.jpg) | 给原锅位补锅盖、锅耳和握柄。 |
| 9907 | [原图](BeforeMarkKettleB.jpg) | [灶台](MarkKettleB.jpg) | 两侧把手留在灶面内。 |
| 9921 | [原图](BeforeMarkKettleC.jpg) | [灶台](MarkKettleC.jpg) | 锅身不碰旁边的小碟。 |

## 撤回的内容

这批另 13 户撤掉了糖滴和蚂蚁、红土染色、床脚拼接、钥匙石、吊床绳饰及成排的袜子和手套。三张编席也去掉了刻意错一格的图案。两处没有指定落点的椅子不再作为地图缺项。

上一批在同三户灶台附近做过床边脚印，这次也一起移除。当前地面请看 [9881](MarkStepsA.jpg)、[9907](MarkStepsB.jpg)、[9921](MarkStepsC.jpg)。其他地区和旧批次尚未轮到的房子这次没动。

## 复核

在 Godot 4.6.3 Forward+ 的实际场景中复拍 20 户。最终保留的 7 户再拍 10 个机位，每处增加左右各 7 厘米的侧移。上表留同角度对照和三处床边实拍。这些静帧只用于查看摆放和材质，不能判断连续移动时的闪烁。

```powershell
python tools/country/lifeouter16.py
$env:CAFE_OUT = "$env:TEMP/LittleLeafOuter16"
godot --path game --script "$PWD/tools/country/lifeouter16.gd" --resolution 1088x612 --rendering-method forward_plus -- --quality=high --parallax
```
