# 海港和麦田的雷雨

[海边小镇完整录像，540 秒，20 帧每秒](Harbour.mp4)。这是 Godot 4.6.3 Forward+ 的固定步长游戏画面，按正常时长播放，无声音。本次种子 741，有 11 道闪电，最近两次相隔 12.714 秒。**含闪光**。普通场景可用 `--reduced-flashes` 降低闪光。

| 游戏画面 | 60 秒 | 130 秒附近 | 135 秒 | 260 秒 | 460 秒 |
|---|---|---|---|---|---|
|海边小镇|![云](Pier60.jpg)|![闪电](Pier130.jpg)|![雨](Pier135.jpg)|![雨幕](Pier260.jpg)|![放晴](Pier460.jpg)|
|麦丘村|![云](Mill60.jpg)|![闪电](Mill130.jpg)|![雨](Mill135.jpg)|![雨幕](Mill260.jpg)|![放晴](Mill460.jpg)|

普通村镇的天气依游戏日、月份和地区抽取，开始后用真实秒数。默认游戏钟静止，按 T 推进。重放可在场景参数传 `--weather=storm`。禁用列表优先。精灵森林、雪笠村没有雷雨。云端城市、雪山村庄、雾泉乡、沙漠绿洲和忘归谷保留原有天气。贝壳岛有独立的天气系统，未接本次时钟。

- 已接降雨、天光、湿地表、灯光、风车和闪电。雷声及环境声只留时序接口。现有船未带可卷的帆，仅发出收帆信号。未接入跨存档的天气延续。
- 星川十字路口仍没有可复拍的城市场景。星川夜雨未拍。现有录像展示的是海边小镇。

## 重现

在工程根设置 CAFE_OUT 为输出目录，分开运行下列命令。全片由 Storm 下的 10800 张五位序号 JPEG 以每秒 20 张编码。批量录制在独立预览里完成，平时进入场景无需运行录制脚本。

```
godot --path game --resolution 960x540 --rendering-method forward_plus --rendering-driver vulkan --fixed-fps 20 --disable-vsync res://kit/thunder/preview.tscn -- --full
godot --path game --resolution 1152x648 res://kit/thunder/preview.tscn -- --mill --shots
godot --headless --path game --script res://kit/thunder/verify.gd
godot --headless --path game --script res://kit/thunder/verify_calendar.gd
godot --path game --script res://kit/thunder/verify_scene.gd -- --month=7 --weather-seed=290
```
