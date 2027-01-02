# 星川 · 全图五面屏幕

[返回地区索引](../README.md) · [独立场景旧对照](../starscreen/README.md) · [Forward+ 数据](final.json) · [兼容渲染数据](compat.json)

按 #740 `e3ac664e`「检查/2026-12-29」第一组第 4 项，在全图 `res://terrain/world.tscn` 复测。下图来自 Godot 4.6.3、RTX 3090、1600 × 900、高画质，主图用 Vulkan Forward+。完整截图可点击放大。

## 银河大街 30 号 · 4109

屏幕为四等星留空，只显示薄荷绿到浅橘色。以下三张使用同一机位。日落后，星川上空从深蓝向天际的青绿过渡。

| 白天 14.21 | 傍晚 18.00 | 入夜 20.05 |
| --- | --- | --- |
| ![白天](MallDay.jpg) | ![傍晚](MallDusk.jpg) | ![入夜](MallNight.jpg) |
| [兼容渲染白天](GLMallDay.jpg) | [兼容渲染傍晚](GLMallDusk.jpg) | [兼容渲染入夜](GLMallNight.jpg) |

时间为十进制小时。两种渲染都检查了左、中、右三个采样点。三点均逐次变暗，左侧留绿，右侧留橘。场景里的预留屏没有创建影片播放器。

## 广告和转角

天气鹅和广告屏前方原有楼板或挑檐穿出，天气鹅头顶被横带遮住。保留楼体，沿转角向外调整两块弧屏并将边缘封回墙面。

| 修改前 | 修改后 |
| --- | --- |
| ![横带遮住天气鹅](BeforeGoose.jpg) | ![星川大街 2 号 · 4213](Goose.jpg) |
| ![广告右缘被切断](BeforeAd.jpg) | ![银河大街 29 号 · 4134](Ad.jpg) |
| ![电气街调整前](BeforeStreet.jpg) | ![电气街调整后](Street.jpg) |

| 小店 · 雨伞 | 小店 · 大衣 |
| --- | --- |
| ![伞面展开](Umbrella.jpg) | ![转身后](Coat.jpg) |
| 剧场街 11 号 · 18293 | 电气街 48 号 · 7047 |
| ![预告](Trailer.jpg) | ![守门员](Match.jpg) |

四面动画屏在各自片段相隔 1.25 秒取两次播放器画面，每隔 8 像素检查亮度差。天气鹅、汽水广告、预告片、比赛分别有 497、3800、3564、1045 个采样点变化超过 0.04。此项只验证在播放。

## 街灯、招牌和屏幕照明

![夜间商业街](Shops.jpg)

[街口同框](Avenue.jpg) · [晴夜广场](Plaza.jpg) · [雨夜广场](Rain.jpg)

沿屏幕朝向分布近景光源，广告切换时光色缓慢过渡。保留屏的两侧光色固定。以广场前景一块路面为样本，仅关闭 4109 的附加光源后复测，晴夜和雨夜平均亮度分别下降约 0.009 和 0.011（0 到 1）。这是路面受光检查，未验收水洼中的镜像反射。

## 复测

在仓库根目录执行。每次先等待流式加载，再按固定时刻采样。兼容模式只拍预留屏。

```powershell
$env:STAR_CAPTURES = "$env:TEMP/star-forward"
godot --path game --resolution 1600x900 --disable-vsync --rendering-method forward_plus --script ../tools/country/star_screen_check.gd -- --quality=high
$env:STAR_CAPTURES = "$env:TEMP/star-compat"
godot --path game --resolution 1600x900 --disable-vsync --rendering-method gl_compatibility --script ../tools/country/star_screen_check.gd -- --quality=high
```
