# 两家水果铺的果架与货桌

[回到 17653 果蔬陈列](README.md) · [同机位参数](south-poses.json)

两家店各有三台八格斜架，每格十二件。保留原来的品种、数量、色系和架子方向。六台斜架分别安排底层和上层，梨竖放，胡萝卜横卧，圆果交错堆叠，给每件果蔬单独处理凹陷、蒂和叶片。

原参考程序 `小叶镇/房子设计/参考程序/room.js` 的货桌使用水果类别 `fruit`，但商品表没有这个类别，默认调用木制品模型。原先的木马改成果篮，木圆柱改成封口的果酱罐。两家店的篮把、摆放顺序和封口配色有区别。柜台保留纸苹果秤与另放的碰伤苹果，秤盘旁的果篮向右让出约 4 厘米。17452 的毛线篮和 17656 的试色墙也保留。

## 17656

| 位置 | 原来 | 调整后 |
| --- | --- | --- |
| 门口看全店 | [原图](Before-17656-overview.jpg) | [调整后](After-17656-overview.jpg) |
| 货桌 | [原图](Before-17656-table.jpg) | [调整后](After-17656-table.jpg) |
| 秤与柜台 | [原图](Before-17656-desk.jpg) | [调整后](After-17656-desk.jpg) |
| 门边果架 | [原图](Before-17656-rack.jpg) | [调整后](After-17656-rack.jpg) |
| 里面的果架 | [原图](Before-17656-far.jpg) | [调整后](After-17656-far.jpg) |

![17656 货桌](After-17656-table.jpg)

## 17452

| 位置 | 原来 | 调整后 |
| --- | --- | --- |
| 门口看全店 | [原图](Before-17452-overview.jpg) | [调整后](After-17452-overview.jpg) |
| 货桌 | [原图](Before-17452-table.jpg) | [调整后](After-17452-table.jpg) |
| 秤与柜台 | [原图](Before-17452-desk.jpg) | [调整后](After-17452-desk.jpg) |
| 门边果架 | [原图](Before-17452-rack.jpg) | [调整后](After-17452-rack.jpg) |
| 里面的果架 | [原图](Before-17452-far.jpg) | [调整后](After-17452-far.jpg) |

![17452 货桌](After-17452-table.jpg)


使用 `python tools/country/decor_produce.py` 从原货架色板和八格位置重新生成商品。复拍使用 Godot 4.6.3 Forward+，14 时，1440×900。将同机位参数复制为独立输出目录中的 `poses.json`，设置环境变量 `CAFE_OUT` 指向该目录后运行以下命令。

```powershell
godot --path game --resolution 1440x900 --disable-vsync --fixed-fps 30 --rendering-method forward_plus --script ../tools/country/decor_review.gd -- --hour=14 --quality=high
```

近景用于检查陈列和接触。角色碰撞和行走中的稳定度需要单独验证。

两只木箱已给墙板和钉头留出约 6.5 毫米净距。17452 的木箱与旁边果架间隔 25 毫米。
