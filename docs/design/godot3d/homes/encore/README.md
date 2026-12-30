# 银河大街 · 四等星新演出服

[地区索引](../README.md) · [图纸与参考图 2–5](https://github.com/yiyousiow000814/little-leaf/tree/b081c6485c8b2c51eaa3d8c035ac890b40bc0481/docs/design/world/codex/星川/四等星和屏幕) · [校验清单](assets.csv) · [全图检查记录](check.txt)

按 #740 `b081c648` 的[换图说明](https://github.com/yiyousiow000814/little-leaf/blob/b081c6485c8b2c51eaa3d8c035ac890b40bc0481/docs/design/world/codex/星川/四等星和屏幕/给Codex_换图.md)更新星川。下图为 Godot 全图场景实拍，商场 4109 的大屏继续保留浅绿到浅橘的空白柔光。

| 小舞台正面 | 台侧的白边和支架 |
| --- | --- |
| [![左起弯弯、微微、安可、阿拍](Close.jpg)](Close.jpg) | [![右侧支架](Profile.jpg)](Profile.jpg) |
| **微微的旗** | **安可橱窗海报** |
| [![微微与灯杆](Pennant.jpg)](Pennant.jpg) | [![安可橱窗](Window.jpg)](Window.jpg) |

[背板近看](Reverse.jpg) · [暖光下的舞台](StageNight.jpg) · [夜间路口](Street.jpg) · [远景](Approach.jpg)

## 同机位对照

| 上一轮留档 | 本轮实拍 |
| --- | --- |
| [![原矮墙](../starnext/Posters.jpg)](../starnext/Posters.jpg) | [![完整画面与窗下收边](Posters.jpg)](Posters.jpg) |
| [![原舞台](../starnext/StageDay.jpg)](../starnext/StageDay.jpg) | [![四人新装](StageDay.jpg)](StageDay.jpg) |

上一轮留档来自 starnext，期间已有台面尺寸与街景改动。以上对照用于观察遮挡与图案，不能单独归因于本次换图。

## 现场细节

- 舞台中心仍为 (25397.30, 10338.10)，沿用已缩到 3.70 米的底座，台后 4109 入口未动。四个立牌保持原坐标，台前两侧的音箱改成靠后的小箱体，避免挡住外侧两人的衣裙和鞋子。
- 立牌按原图外轮廓切成厚 20 毫米的封闭板，安可尾巴与裙子之间保留镂空。正面直接印在板上，背面和侧边为不透光白色。保留原图，取消与板面重复的画片。板脚用夹具、底座和背面斜撑连接。
- 南侧同一段橱窗前的矮墙从 (25376.73, 10340.65) 延至 (25393.03, 10340.50)。两端顺坡，墙高由 1.21 米降至 0.36 米，保留压顶轮廓及海报位置。独立星川场景与全图加载均调用同一段调整。
- 5 处旗杆与现有路灯 11457–11461 的平面坐标逐项吻合。保留原有横杆、抱箍和橱窗托架偏移。旗子下缘仍高 3.60 米。
- 13 张图逐字节匹配新版，尺寸与上一轮一致，全部与旧版内容不同。4 块立牌、5 面旗和 5 处橱窗共用 13 张图，微微海报用在两面橱窗。远景从同一批图生成缩小纹理，没有另一套旧图。

## 复查

Godot 4.6.3，Vulkan Forward+，高画质，1600 × 900。复核 23 个机位、14 处图案、4 块厚板、日夜的 0 / 2 盏射灯和离开星川后重新载入。检查脚本还校验该段墙顶的 186 个顶点及两端墙高。

## 同时排查的家具材质问题

拍摄到安可旗子时，星川 (25416.20, 15.77, 10305.70) 附近报了 494 次全局实例参数用尽。原来站前街的木纹开关让其他地区的每件家具也预留了实例参数。现在只给站前街的对应材质设置开关，复用原有纹理。项目仍按默认容量 65536 运行。在相同路线和安可旗机位复测时，这项错误为 0。弯弯旗的先前机位进入遮篷，已单独改到路口另一侧，安可旗机位未动。

[站前街材质核对记录](boards.txt)涵盖两段街道共 27 户、935 个使用家具调色板的表面。两种常规材质和九种烟管配置共用原先的纹理及参数。核对了材质引用、烟管伸长量和高度，未逐屋拍照或复测其他街区的性能。

## 重现

从仓库根目录运行，重建工具使用 NumPy、Pillow 和 Shapely 2.1 以上。

```powershell
python tools/town/plaza_art.py --revision b081c648
$env:CAFE_OUT = Join-Path $env:TEMP 'LittleLeaf-Encore'
godot --path game --rendering-method forward_plus --script ../tools/country/station_boards_check.gd -- --quality=high
godot --path game --resolution 1600x900 --fixed-fps 30 --disable-vsync --rendering-method forward_plus --script ../tools/country/star_plaza_check.gd -- --quality=high
```

`game/town/star/plaza.bin` 的 SHA-256 为 `6254ba0964f513cecaae1693b886dfaa18dab30ddd91d7b54e876dd2b5a3cef3`。
