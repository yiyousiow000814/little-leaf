# 星川夜景与五面屏幕

按 #740 `995fb006`《检查/2026-12-29》第一组第 4 项和《星川/四等星和屏幕》复拍。下列十张均为星川独立场景 `res://town/star.tscn` 的完整画面，采用 Godot 4.6.3、Forward+、Vulkan、RTX 3090，分辨率 1600 × 900。日景取游戏时间 14.21，夜景取 20.05，均为十进制小时。

## 银河大街 30 号

4109 的弧屏仍为四等星预留，只有柔光，不播放人物。浅绿和浅橘现在落在路口能看见的弧段上，夜间保留同一渐变，降低亮度并点亮上下两条青色细边。立牌、旗和海报继续用原图。独立场景采用共用天空，日落后天顶转深蓝，地平线转青绿。星川单独调低了直射光和环境光，减轻白墙过亮和蓝光遮盖招牌的问题。

| [同机位白天](MallDay.jpg) | [同机位夜间](MallNight.jpg) |
|---|---|
| ![浅绿到浅橘](MallDay.jpg) | ![夜间柔光和细边](MallNight.jpg) |

[路口斜俯视](Square.jpg) · [四等星小舞台](StageNight.jpg)

## 其他四面与商业街

| [银河大街 29 号 · 4134 小店广告](Ad.jpg) | [剧场街 11 号 · 18293 预告片](Trailer.jpg) |
|---|---|
| ![汽水、狐狸与价格](Ad.jpg) | ![月夜小船](Trailer.jpg) |
| [电气街 48 号 · 7047 比赛](Match.jpg) | [星川大街 2 号 · 4213 天气鹅](Goose.jpg) |
| ![守门员扑救](Match.jpg) | ![天气鹅转角屏](Goose.jpg) |

[电气街招牌和比赛屏](Street.jpg) · [沿街亮招牌](Shops.jpg)

![沿街招牌与青绿色天际](Shops.jpg)

## 同机位核对

脚本从 JPEG 保存前的游戏画面读取三个像素。相机位于 (25414, 16.05, 10354)，朝向 (25395, 24, 10337)，视角 56 度。两个渲染器的三个采样点在夜间均变暗。兼容模式单独对预留屏的发光倍率做 sRGB 转换，避免夜间橘色发褐。实拍图只采用 Forward+。

| 渲染和时间 | 左 (560,396) | 中 (800,396) | 右 (1120,396) |
|---|---|---|---|
| Forward+ 日 | `#bff0e1` | `#e7eede` | `#f8cea2` |
| Forward+ 夜 | `#9ad9c6` | `#cdd7c3` | `#e0ae81` |
| 兼容日 | `#c0f0e1` | `#e7efde` | `#f8cda2` |
| 兼容夜 | `#9ddac7` | `#ced7c3` | `#e0b084` |

程序确认只有五面屏，4109 没有播放器。其他四面按原有相位错开。复拍时定位播放时刻，再前进 1.25 秒，在各屏独立视口上横纵每隔 8 像素抽样。亮度差大于 0.04 的采样点分别为广告 3623、预告 3564、比赛 148、天气鹅 157。此项检查只确认两帧内容有变化。另跑雷暴场景检查，断电阶段只剩路口预留屏亮，恢复后五面屏重新发光。

这组实拍只覆盖星川独立场景。医院走廊、中央站和医院正午墙面仍需按后续检查项单独核对。

## 复现

在仓库根目录运行。复拍脚本记录了每个相机位置和播放时刻，并会检查渲染器、屏幕数量、昼夜色差和四面活动屏的变化。兼容命令只复核商场昼夜两张。

```powershell
$env:STAR_CAPTURES = "$PWD/QA3D/StarScreen"
godot --path game --rendering-method forward_plus --rendering-driver vulkan --resolution 1600x900 --script res://town/star_test.gd -- --survey
$env:STAR_CAPTURES = "$PWD/QA3D/StarScreen/compat"
godot --path game --rendering-method gl_compatibility --resolution 1600x900 --script res://town/star_test.gd -- --survey --mall-compat
godot --path game --rendering-method forward_plus --rendering-driver vulkan --audio-driver Dummy --resolution 960x540 --script res://kit/thunder/verify_scene.gd -- --weather=storm --star
```
