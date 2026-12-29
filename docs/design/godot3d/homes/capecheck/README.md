# 南角院草与路边灌木

按 #740 的 `e3ac664e` 检查记录复查。记录写了看过六张，未列图号。以下从 `f83b228a` 公开图中选六个可重现的机位，另补 12177。用原来的南角脚本在整图里跑完 18 个视角。旧图的天空、光照、植被和分辨率也有变化，单看草边请对照下面这两对同规格截图。

| 机位 | 本轮调整前 | 调整后 |
|---|---|---|
| 12177 院门到路边 | ![](Before12177.jpg) | ![](Final12177.jpg) |
| 12168 车旁、篱边 | ![](Before12168.jpg) | ![](Final12168.jpg) |

南角这两页的草地类别按整米读取。原先在非草地格立即停止绘制，院子里可见直角台阶。现在从类别单独取出草地覆盖率，让同一条边两侧都参与过滤，保留笔触并压低些草色亮度。只影响南角，未改植被点位、道路、建筑、地形高度或碰撞。

按下述两条原图边界取样，两侧相隔 6 像素的 RGB 平均绝对差，12177 由 39.88 降到 9.85，12168 由 39.95 降到 9.20。数值只描述这两条边，仍有明确的铺装边界。坐标起点为左上角，结果取整后采样。

- 12177，x 取 580 到 760，y = round(559 − (x − 559) × 0.279)，上下各取 3 像素。
- 12168，y 取 470 到 580，x = round(551 − (y − 445) × 1.075)，左右各取 3 像素。

## 六个原机位

12168 右下和 12187 门旁的折面灌木此前已在 `5545a249` 换为多簇带叶模型。近看叶面仍有明显的明暗反差，14 时白石路面局部过亮，保留作后续复核。

| 旧图 | 本轮原机位 |
|---|---|
| [12168](https://github.com/yiyousiow000814/little-leaf/blob/f83b228a6f3cd03057ce7cc8e4353d821ac1262d/docs/design/godot3d/homes/cape/12168.jpg) | [查看原图](Final12168.jpg) |
| [12187](https://github.com/yiyousiow000814/little-leaf/blob/f83b228a6f3cd03057ce7cc8e4353d821ac1262d/docs/design/godot3d/homes/cape/12187.jpg) | [查看原图](Final12187.jpg) |
| [12183](https://github.com/yiyousiow000814/little-leaf/blob/f83b228a6f3cd03057ce7cc8e4353d821ac1262d/docs/design/godot3d/homes/cape/12183.jpg) | [查看原图](Final12183.jpg) |
| [12186](https://github.com/yiyousiow000814/little-leaf/blob/f83b228a6f3cd03057ce7cc8e4353d821ac1262d/docs/design/godot3d/homes/cape/12186.jpg) | [查看原图](Final12186.jpg) |
| [17255](https://github.com/yiyousiow000814/little-leaf/blob/f83b228a6f3cd03057ce7cc8e4353d821ac1262d/docs/design/godot3d/homes/cape/17255.jpg) | [查看原图](Final17255.jpg) |
| [overview](https://github.com/yiyousiow000814/little-leaf/blob/f83b228a6f3cd03057ce7cc8e4353d821ac1262d/docs/design/godot3d/homes/cape/overview.jpg) | [查看原图](Finaloverview.jpg) |

## 整图复拍

Godot 4.6.3，Forward+，从仓库根目录运行。将 `$godot` 指向本机可执行文件，每轮使用独立输出目录。

```powershell
$env:CAPE_OUT = (New-Item -ItemType Directory -Force "$env:TEMP/LeafCapeReview").FullName
& $godot --path game --resolution 1120x630 --disable-vsync --rendering-method forward_plus --fixed-fps 30 --script res://terrain/cape/check.gd -- --hour=14 --quality=high --capture
```
