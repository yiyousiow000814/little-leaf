# 城外 · 第 15 批历史记录

> #740 的新版说明生效后，9881、9907、9921 的床边脚印已停用。以下三张脚印图和清单只记当时的版本，当前情况见[第 16 批复拍](../lifeouter16/README.md)。

[原句、编号、坐标和实装家具](ledger.csv) · [上一轮记录](../lifenext/README.md) · [城外原始清单](../outland/marks.md)

按 #740 `e3ac664e` 的[散屋](https://github.com/yiyousiow000814/little-leaf/tree/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/城外/房子/散屋)逐户核对。城外旧表 315 条中，本批核查新增 14 条，不重计上一轮 12 条，也不含城镇的 3,917 条。**11 条新增游戏内可见细节，3 条缺少对应冰箱，0 条靠确认已有物件直接核销**。每条只按编号和句序计一次，静态画面不代表人物行为、来历和交互都已实现。

| 房子 | 改前 | 实拍 | 这次做了什么 |
| --- | --- | --- | --- |
| 16592 坡顶暖手屋 | [原墙](BeforeGloves.jpg) | [炉边](MarkGloves.jpg) · [夹子](MarkGlovesNear.jpg) | 在两扇窗之间固定下垂的绳子，挂五对不同大小的连指手套。 |
| 13163 白绒山顶站 | [门边](BeforeStaves.jpg) | [手杖](MarkStaves.jpg) | 三根不同高度的弯柄手杖有缠绳和脚套，挂靠在门边的横杆内。 |
| 13293 采石头的人 | [床下](BeforeStone.jpg) | [藏石](MarkStone.jpg) | 十块不同轮廓的石头沿床架排开。 |
| 13514 巴士司机休息室 | [凳下](BeforeTray.jpg) | [鱼篮](MarkTray.jpg) | 鱼和浅篮放在用餐长凳下，位于两只凳脚之间。 |
| 13254、13288 割草棚 | [13288 原凳](BeforeSeatB.jpg) | [13254](MarkSeatA.jpg) · [13288](MarkSeatB.jpg) | 长凳坐面两头露出更浅的木色，中间保留原色。沿用坐面，未叠加木板。 |
| 9881、9907、9921 种芋头的人家 | — | [9881](MarkStepsA.jpg) · [9907](MarkStepsB.jpg) · [9921](MarkStepsC.jpg) | 按各户小孩房的门和单人床方向，分别留下 6、5、7 个由浓到淡的脚印。 |
| 13105 看星星的老人 | — | [杯子](MarkCups.jpg) | 望远镜支架旁两只不同颜色的搪瓷杯。 |
| 13317 修模子的大间 | — | [锻炉旁](MarkIron.jpg) | 螺钉固定的弧形马蹄铁，保留铁边、钉孔和旧铜色挂钩。 |

## 给地图设计方

13290、13235、13256 三间周末小屋都写了冰箱便条。设计家具和游戏实装的型号列表里都没有冰箱，暂不把便条移到灶台或柜子上。请明确冰箱是否藏在组合家具里，或在布局中指定位置。三处的门面坐标见表末。

## 复核

Godot 4.6.3 Forward+ 运行全图，1088 × 612，高画质。12 个机位各拍中央和左右偏移 7 厘米，共 36 张，逐组看过，未发现本批物件随视角消失。这里只保留中央画面和 5 个改前对照。不是连续移动时的闪烁验收，未测试行走碰撞和借取物件。全部改动只用于渲染，没有重排家具或新增阻挡。

仓库根目录运行 `python tools/country/lifeouter15.py` 核对句序、去重、家具及原图。复拍时设置输出目录 `CAFE_OUT`，从仓库根目录启动游戏，脚本路径用绝对路径。

```powershell
$env:CAFE_OUT = "$env:TEMP/LittleLeaf-Life15"
godot --path game --script "$PWD/tools/country/lifeouter15.gd" --resolution 1088x612 --rendering-method forward_plus -- --quality=high --parallax
```
