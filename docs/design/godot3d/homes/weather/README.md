# 雷雨 · 海边小镇、麦丘村和星川

**含闪光。** [海边小镇码头游戏实录，20 秒，静音](HarbourClips.mp4) 取四段连续的原速画面，依次从雷雨的第 58、129、258、458 秒开始，每段 5 秒。Godot 4.6.3 Forward+，1152 × 648，24 帧/秒，共 480 帧。此次没有重录整场 540 秒。[旧版整场](../../weather/Harbour.mp4) 只供对照，不包含本次修正。

| 游戏内固定机位 | 乌云 · 60 秒 | 闪电 · 130.06 秒 | 初雨 · 135 秒 | 大雨 · 260 秒 | 雨后 · 460 秒 |
|---|---|---|---|---|---|
|海边小镇码头|![云](Pier60.jpg)|![闪电](Pier130.jpg)|![雨](Pier135.jpg)|![雨幕](Pier260.jpg)|![放晴](Pier460.jpg)|
|麦丘村风车北面|![云](Mill60.jpg)|![闪电](Mill130.jpg)|![雨](Mill135.jpg)|![雨幕](Mill260.jpg)|![放晴](Mill460.jpg)|
|星川十字路口，夜间|![云](Star60.jpg)|![闪电](Star130.jpg)|![雨](Star135.jpg)|![雨幕](Star260.jpg)|![雨停](Star460.jpg)|

## 尺度与检查

沿用 [#740 的 ca22c245 版](https://github.com/yiyousiow000814/little-leaf/pull/740) 的雷雨表。种子 741 首次闪电在第 130 秒，全场 11 次，最短间隔 12.714 秒。闪电画在远景，受房屋和山体遮挡，不产生地面伤害。天气按真实秒数推进，第 450 秒雨停，屋檐滴水至第 540 秒，残留湿度和水洼在第 900 秒消退。普通场景沿用原有天气抽取，F8 可设置减少闪光和雷声音量。

- 修正高海拔麦田相机看不到雨丝的问题。云墙按云团收边，海河表面增加落雨圈，近处街灯按位置在湿路上形成拉长的倒影。
- 星川夜间检查五块大屏。盛雨只留朝向路口的一面，亮度为平常的七成，雨后五块恢复。商场的渐变屏为预留画面。
- 港口帆船按原模型的帆布顶点折叠。[盐湾展开](Sail60.jpg) · [收帆](Sail135.jpg) · [再展开](Sail460.jpg)。六个地区共 28 条帆船，2,486 个帆布三角面。另核对鹿鸣原和热带岛屿共 35 架风车，停转并卷布。麦丘村沿用专用风车。水轮不参与。
- 声音缺设计，保留雷声延迟、室内衰减与滤波、雨声及风声音量接口，未引入音源。人物、动物行程和跨存档续播未接。贝壳岛沿用独立天气。精灵森林、雪笠村、忘归谷及待独立设计的四地不触发这套雷雨。
- 固定机位抽查未覆盖每一条街的亮灯数量和每一辆车灯。录像按固定步长渲染，不能据此判断实时帧率。

## 复查

从仓库根目录运行。先把环境变量 `CAFE_OUT` 指向工作目录。逐帧文件写入其下的 `Storm`。如需整场，改用 `--full` 和 `--fixed-fps 20`，输出 10,800 帧。

```sh
godot --path game --resolution 1152x648 --fixed-fps 24 res://kit/thunder/preview.tscn -- --clips
godot --path game --resolution 1152x648 --fixed-fps 20 res://kit/thunder/preview.tscn -- --shots
godot --path game --resolution 1152x648 --fixed-fps 20 res://kit/thunder/preview.tscn -- --shots --mill
godot --path game --resolution 1152x648 --fixed-fps 20 res://kit/thunder/preview.tscn -- --shots --star
godot --path game --resolution 1152x648 --fixed-fps 20 res://kit/thunder/preview.tscn -- --shots --sail
godot --headless --path game --script res://kit/thunder/verify.gd
godot --headless --path game --script res://kit/thunder/verify_calendar.gd
godot --headless --path game --script res://kit/thunder/verify_rigging.gd
godot --headless --path game --script res://kit/thunder/verify_scene.gd -- --weather=auto --month=7 --weather-seed=290
godot --headless --path game --script res://kit/thunder/verify_scene.gd -- --weather=storm --wheat --reduced-flashes --thunder-volume=0
godot --headless --path game --script res://kit/thunder/verify_scene.gd -- --weather=storm --star
godot --headless --path game --script res://kit/thunder/verify_scene.gd -- --weather=clear
godot --headless --path game --script res://kit/thunder/verify_scene.gd -- --survey
```
